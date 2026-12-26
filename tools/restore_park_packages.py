"""Restore an individual park study package from matching source files. Offline by default."""
import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import tempfile
import time
from datetime import datetime
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data' / '2026-12-26'
CAT = DATA / 'catalog'
OPEN = DATA / 'open'
NOTES = DATA / 'notes'
CHUNK = 1024 * 1024


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def digest(src):
    h = hashlib.sha256()
    with src.open('rb') as inp:
        for block in iter(lambda: inp.read(CHUNK), b''):
            h.update(block)
    return h.hexdigest()


def check(src, entry):
    if src.stat().st_size != int(entry['bytes']) or digest(src) != entry['sha256']:
        raise ValueError(f'{src.name} differs from the catalogued version')


def acquire(entry, cache, url, fetch):
    """Save by digest only. Refuse changed sources and never overwrite local data."""
    file = cache / entry['sha256']
    if file.exists():
        check(file, entry)
        return file
    if not fetch:
        raise FileNotFoundError(f'No cached copy: {file}. Source: {url}')
    if urlsplit(url).scheme != 'https' or urlsplit(url).username is not None:
        raise ValueError(f'Invalid published URL: {url}')
    cache.mkdir(parents=True, exist_ok=True)
    time.sleep(0.3)
    with tempfile.TemporaryDirectory(dir=cache) as temp:
        tmp = Path(temp) / 'source'
        request = Request(url, headers={'User-Agent': 'NC-wheelchair/1.0 research replication'})
        with urlopen(request, timeout=120) as response, tmp.open('xb') as out:
            if urlsplit(response.geturl()).scheme != 'https':
                raise ValueError('Expected HTTPS after redirect')
            size = 0
            for b in iter(lambda: response.read(CHUNK), b''):
                size += len(b)
                if size > int(entry['bytes']):
                    raise ValueError(f'Size changed: {url}')
                out.write(b)
        check(tmp, entry)
        os.link(tmp, file)
    return file


def inventory(items):
    buffer = io.StringIO(newline='')
    writer = csv.DictWriter(buffer, fieldnames=list(items[0])[:8], extrasaction='ignore')
    writer.writeheader()
    writer.writerows(items)
    return buffer.getvalue().encode('utf-8-sig')


def seoul_photo(name, row, cache, fetch, archives):
    """Accept an individual JPEG by digest or an original Zenodo imagery_N.zip."""
    local = cache / row['sha256']
    if local.is_file():
        check(local, row)
        return local.open('rb')
    index = archives['photos'][name]
    source = index['来源']
    if source not in archives:
        record = archives['sources'][source]
        candidate = cache / source
        if candidate.is_file():
            check(candidate, record)
        else:
            candidate = acquire(record, cache, record['url'], fetch)
        archives[source] = zipfile.ZipFile(candidate)
    z = archives[source]
    match, = (k for k in z.namelist() if '__MACOSX' not in k.split('/')
              and Path(k).name.casefold() == name.casefold())
    return z.open(match)


def rebuild(code, out, cache, fetch=False):
    package = next(x for x in rows(CAT / 'packages.csv') if x['id'] == code)
    out.mkdir(parents=True, exist_ok=True)
    dest = out / package['filename']
    if dest.exists():
        check(dest, package)
        print(f'Already verified: {dest}')
        return dest
    cache.mkdir(parents=True, exist_ok=True)
    if code == 'E01':
        source = acquire(package, cache, 'https://ndownloader.figshare.com/files/64000606', fetch)
        with tempfile.TemporaryDirectory(dir=out) as tmp:
            tmpfile = Path(tmp) / 'parks.zip'
            shutil.copyfile(source, tmpfile)
            check(tmpfile, package)
            os.link(tmpfile, dest)
        return dest
    manifest = {r['member']: r for r in rows(CAT / 'members.csv') if r['package'] == code}
    layout = [item for item in json.loads((CAT / 'layout.json').read_text(encoding='utf-8'))
              if item[0] == code]
    if len(layout) != len(manifest) or set(manifest) != {item[1] for item in layout}:
        raise ValueError(f'Incomplete ZIP layout: {code}')
    items = [x for x in rows(NOTES / '四个原始包_逐文件.csv') if x['包名'] == dest.name]
    by_name = {x['包内路径']: x['源地址'] for x in reversed(items)}
    archives = {'photos': {x['影像']: x for x in rows(NOTES / 'Seoul_影像清单.csv')},
                'sources': {x['filename']: x for x in rows(OPEN / 'seoul/sources.csv')}}
    with zipfile.ZipFile(OPEN / 'project-sidewalk-37.zip') as ps, tempfile.TemporaryDirectory(dir=out) as d:
        def stream(name, entry, extra):
            if 'text' in extra:
                return io.BytesIO(extra['text'].encode('utf-8'))
            if code == 'R06' and name in ps.namelist():
                return ps.open(name)
            if name == 'inventory.csv':
                return io.BytesIO(inventory(items))
            if name == 'summary_attributes.csv':
                return (OPEN / 'seoul' / name).open('rb')
            if name in archives['photos']:
                return seoul_photo(name, entry, cache, fetch, archives)
            # Two exact files in the government and research package also ship with this repo.
            if name == 'R3/R3_Seoul1.csv':
                return (OPEN / 'seoul/summary_attributes.csv').open('rb')
            if name == 'R3/R3_Seoul0.zip':
                return (OPEN / 'seoul/ground_truth_protocol.zip').open('rb')
            if name == 'R3/R3_file31_0.zip':
                return (OPEN / 'NoVA_ADA_Curb_Ramp_Compliance.zip').open('rb')
            url = extra.get('url') or by_name[name]
            return acquire(entry, cache, url, fetch).open('rb')

        tmp = Path(d) / 'rebuild.zip'
        try:
            with zipfile.ZipFile(tmp, 'x') as z:
                for _, name, timestamp, method, attrs, extra in layout:
                    entry = manifest[name]
                    info = zipfile.ZipInfo(name, datetime.fromisoformat(timestamp).timetuple()[:6])
                    info.create_system = 3
                    info.external_attr = attrs
                    info.compress_type = method
                    # Python 3.11/3.12 only expose this setting through the legacy field.
                    if hasattr(info, 'compress_level'):
                        info.compress_level = 5
                    else:
                        info._compresslevel = 5
                    h = hashlib.sha256()
                    with stream(name, entry, extra) as src, z.open(info, 'w') as sink:
                        for block in iter(lambda: src.read(CHUNK), b''):
                            h.update(block)
                            sink.write(block)
                    if h.hexdigest() != entry['sha256']:
                        raise ValueError(f'Source version mismatch: {name}')
        finally:
            for obj in archives.values():
                if isinstance(obj, zipfile.ZipFile):
                    obj.close()
        check(tmp, package)
        os.link(tmp, dest)
    print(f'Exact ZIP verified: {dest.name}')
    return dest


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('package', choices=['E01'] + [f'R{i:02}' for i in range(2, 17)])
    p.add_argument('--out', type=Path, required=True, help='Directory for verified ZIP files')
    p.add_argument('--cache', type=Path, required=True, help='Directory for same-version input files')
    p.add_argument('--fetch', action='store_true', help='Contact original data providers for missing files')
    args = p.parse_args()
    print(rebuild(args.package, args.out, args.cache, args.fetch))


if __name__ == '__main__':
    main()
