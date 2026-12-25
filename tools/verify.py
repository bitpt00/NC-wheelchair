"""Check the release independently, optionally including three private archives. Python 3.11+."""
from pathlib import Path
import csv,hashlib,json,zipfile,argparse
from collections import Counter
repo=Path(__file__).resolve().parent.parent
d=repo/'data/2026-12-25'
def items(name):
    with open(d/(name+'.csv'),encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
def check(ok,what):
    if not ok:raise ValueError(what)
def digest(f):return hashlib.file_digest(f,'sha256').hexdigest()
def check_static():
    for ln in (d/'SHA256SUMS.txt').read_text().splitlines():
        h,rel=ln.split('  ',1)
        with open(repo/rel,'rb')as f:check(digest(f)==h,rel)
    def unique(k,v,n):
        r=items(k);check(len(r)==len({z[v] for z in r})==n,k);return r
    s=unique('sources','来源编号',81);keys={x['来源编号'] for x in s}
    check(Counter(x['研究进度']for x in s)=={'已试算或配对':11,'已读数据':22,'目录或接口':20,'其他线索':28},'source counts')
    unique('cities_15','地点',15)
    cc=unique('china_71','城市',71);both=[v for v in cc if v['数据组合']=='两项都有']
    check(len(both)==52 and sum(int(r['街区记录数'])for r in both)==125392,'cross-list counts')
    check(sum(int(v['街区记录数']or '0')for v in cc)+637==141375,'BCL source counts')
    sc=unique('screening_359','代码',359)
    check(len({r['国家或地区']for r in sc})==22 and sum(r['原道路级别']=='A' for r in sc)==65,'historical screen')
    unique('services_874','服务网址',874);l=unique('layers_196','图层链接',196)
    take=[v for v in l if v['实际读取记录']!='']
    check(sum(bool(r['服务端计数'])for r in l)==191 and len(take)==47,'layer counts')
    check(all(v['实际读取记录']==v['服务端计数']for v in take)and sum(int(v['实际读取记录'])for v in take)==59922,'layer totals')
    rr=unique('downloads','标识',188)
    check(all(v['关联来源']in keys|{''}for v in rr),'source IDs')
    check(Counter(r['本次状态']for r in rr)=={'已随包':14,'补存同版':145,'同版仅核验':3,'返回内容不同':25,'请求未成功':1},'receipts')
    ft=[v for v in rr if v['类别']=='数据文件或分页']
    check(len(ft)==99 and sum(r['本次状态']=='补存同版' for r in ft)==82,'data files')
    unique('replayed_16','复算文件',16)
    e=json.loads((d/'evidence.json').read_text());g=json.loads((d/'bayonne_figure.json').read_text())
    check(len(g['paths'])==1947 and sum(t[0] for t in g['paths'])==337 and len(g['points'])==10,'map geometry')
    check(sum(v<=30 for v in e['bayonne']['gaps_m'])==4,'park proximity')
    check(sum(e['lorient']['wheelchair'].values())==49638,'Lorient')
    row=next(v for v in e['sea'] if v['分钟']=='15' and v['接点']=='共同接点')
    check([int(row[k]) for k in ('街区组','原无园','原一园','原多园','多园有损失')]==[537,219,201,117,32],'Seattle')
    print('OK: public inventory, evidence, map and checksums')
def check_packages(folder):
    for v in items('packages'):
        path=Path(folder)/v['工作包']
        with path.open('rb')as f:check(digest(f)==v['压缩包SHA256'],path.name)
        with zipfile.ZipFile(path)as z:
            check(z.testzip() is None,'CRC')
            if v['代号']=='C':
                hashes={'05_复算/data/'+r['标识']: r['原SHA256'] for r in items('downloads') if r['本次状态']=='补存同版'}
            else:
                target=next(p for p in z.namelist() if p.endswith(v['清单']))
                prefix=target[:-len(v['清单'])]
                hashes={prefix+name:h for h,name in (line.split('  ',1)for line in z.read(target).decode('utf-8-sig').splitlines())}
            check(len(hashes)==int(v['条目总数']),path.name)
            for k,h in hashes.items():
                with z.open(k)as f:check(digest(f)==h,k)
            print('OK:',v['代号'],len(hashes))
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--packages',help='Optional directory containing the original ZIPs A, B and C')
    opts=parser.parse_args()
    check_static()
    if opts.packages:check_packages(opts.packages)
