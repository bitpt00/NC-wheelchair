"""Check the public snapshot, then optionally audit 27 external ZIPs. No network."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import io
from pathlib import Path
import sys
import zipfile

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / 'data' / '2026-12-26'


def csv_data(f):
    with f.open('r', encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def digest(stream):
    h = hashlib.sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b''):
        h.update(block)
    return h.hexdigest()


def require(ok, label):
    if not ok:
        raise ValueError(label)


def verify_public():
    sums = (DATA / 'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines()
    for line in sums:
        sha, name = line.split('  ', 1)
        path = BASE / name
        require(path.resolve().is_relative_to(BASE), name)
        with path.open('rb') as stream:
            require(digest(stream) == sha, name)
    packs = csv_data(DATA / 'catalog/packages.csv')
    members = defaultdict(dict)
    for r in csv_data(DATA / 'catalog/members.csv'):
        group = members[r['package']]
        require(r['member'] not in group, r['member'])
        group[r['member']] = r['sha256']
    require(len(packs) == 27 and len(members) == 27, 'package count')
    for group, number, size in [('前期', 11, 522671392), ('六轮', 16, 5842391038)]:
        part = [r for r in packs if r['batch'] == group]
        require(len(part) == number and sum(int(r['bytes']) for r in part) == size, group)
    for r in packs:
        require(len(members[r['id']]) == int(r['files']), r['filename'])
    ids = {r['filename']: r['id'] for r in packs}
    for r in csv_data(DATA / 'notes/四个原始包_逐文件.csv'):
        require(members[ids[r['包名']]][r['包内路径']] == r['SHA256'], r['编号'])
    photos = csv_data(DATA / 'notes/Seoul_影像清单.csv')
    require(len(photos) == 514, 'Seoul count')
    for r in photos:
        require(members[ids[r['压缩包']]][r['影像']] == r['sha256'], r['影像'])
    layer = csv_data(DATA / 'notes/ArcGIS_去重后的744层.csv')
    require(len({x['url'] for x in layer}) == len(layer) == 744, 'ArcGIS URLs')
    require(Counter(r['状态'] for r in layer) == {'整层数量吻合': 655, '有部分记录': 35, '空层': 34,
                                            '未取得记录': 20}, 'ArcGIS counts')
    op = DATA / 'open'
    with zipfile.ZipFile(op / 'project-sidewalk-37.zip') as z:
        total = 0
        sites = csv_data(op / 'project-sidewalk-37.csv')
        for r in sites:
            data = z.read(r['path'])
            require(hashlib.sha256(data).hexdigest() == r['sha256'], r['city'])
            recs = csv.DictReader(io.StringIO(data.decode('utf-8-sig')))
            codes = [x['label_cluster_id'] for x in recs]
            require(len(codes) == len(set(codes)) == int(r['rows']), r['id'])
            total += len(codes)
        require(len(sites) == 37 and total == 209943, 'Project Sidewalk')
    net = op / 'hong-kong'
    start = b'{"type":"FeatureCollection","features":['
    h = hashlib.sha256(start)
    parts = csv_data(net / 'index.csv')
    count = 0
    for ix, part in enumerate(parts):
        with zipfile.ZipFile(net / part['file']) as z:
            block = z.read(Path(part['file']).stem + '.geojson')
            require(hashlib.sha256(block).hexdigest() == part['geojson_sha256'], part['file'])
            require(block.startswith(start) and block.endswith(b']}'), part['file'])
            count += block.count(b'"type":"Feature"')
            if ix:
                h.update(b',\n')
            h.update(block[len(start):-2])
    h.update(b']}')
    require(count == 465892 and h.hexdigest() == members['E05']['data/HK_pedestrian.geojson'],
            'Hong Kong reassembly')
    print(f'Public checks OK: {len(sums)} files, 27 package records, 744 layers, '
          f'{total} label clusters, {count} network features.')
    return packs, members


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--packages', type=Path, help='Folder with the original ZIPs')
    p.add_argument('--deep', action='store_true', help='Read each member and check its SHA-256 and CRC')
    args = p.parse_args()
    if args.deep and not args.packages:
        p.error('--deep requires --packages')
    packs, members = verify_public()
    if args.packages:
        errors = 0
        for r in packs:
            path = args.packages / r['filename']
            try:
                require(path.stat().st_size == int(r['bytes']), 'size mismatch')
                with path.open('rb') as f:
                    require(digest(f) == r['sha256'], 'ZIP hash mismatch')
                if args.deep:
                    expected = members[r['id']]
                    with zipfile.ZipFile(path) as z:
                        files = [it for it in z.infolist() if not it.is_dir()]
                        require(len(expected) == len(files) and
                                set(expected) == {i.filename for i in files}, 'ZIP contents differ')
                        for item in files:
                            with z.open(item) as stream:
                                require(digest(stream) == expected[item.filename], item.filename)
                print('OK', r['id'], path.name)
            except (OSError, ValueError, zipfile.BadZipFile) as exc:
                print('FAIL', r['id'], path.name, exc, file=sys.stderr)
                errors += 1
        print(f'External ZIPs OK: {len(packs)-errors}/{len(packs)}')
        return int(bool(errors))
    print('External ZIP storage not checked. Use --packages DIR --deep to audit it.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
