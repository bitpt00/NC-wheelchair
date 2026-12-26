from mine import *
def check(x):
 rid=x['id'];files=sorted(P('vault/'+rid[:2]+'/arc').glob(rid+'_*.gz'))
 if len(files)==0:return x
 oid=x['字段'].split('|')[0];ids=set();n=0;valid=0;h=hashlib.sha256();fields=collections.Counter();rect=[180,90,-180,-90];seen=set();pages=0
 def coords(c):
  if not c:return
  if isinstance(c[0],list):
   for z in c:coords(z)
  elif len(c)>=2 and c[0] is not None and c[1] is not None:
   rect[0]=min(rect[0],c[0]);rect[1]=min(rect[1],c[1]);rect[2]=max(rect[2],c[0]);rect[3]=max(rect[3],c[1])
 for fp in files:
  try:b=gzip.open(fp).read();d=json.loads(b.decode('utf-8-sig'))
  except:continue
  if not d.get('features'):continue
  pages+=1
  for z in d['features']:
   p=z.get('properties') or {};v=p.get(oid,z.get('id'));geo=z.get('geometry') or {}
   if v==None:v=sha(str(z).encode())
   if v in ids:continue
   ids.add(v)
   if geo.get('coordinates'):
    valid+=1;coords(geo['coordinates'])
   if x['计数'] and x['计数']<90000:seen.add(hashlib.sha256(str(geo).encode()).digest()[:12])
   if rid in ('R1_a0a25f14797c87f','R1_a1e4e0b060f9ef4','R1_afe3948ecdb04be'):
    fields.update(k for k,v in p.items() if v not in ('',None))
  n+=len(d['features'])
 if n==0:return x
 if fields:dump('notes/'+rid+'_non_null.json',fields)
 x.update(读取=n,有几何=valid,唯一数=len(ids),完成='yes' if x['计数']==len(ids) else 'partial',原因='matched' if x['计数']==len(ids) else 'subset or no count',范围=','.join('%.5f'%z for z in rect),有效页=pages,几何集摘要=sha(b''.join(sorted(seen))) if seen and len(seen)>1 else '')
 return x
if __name__=='__main__':
 v=sorted([load(f) for f in P('private').glob('R*_a*.json')],key=lambda a:a['id'])
 a=par(check,v,4)
 put('notes/ArcGIS_逐层复核.csv',a)
 for i in ['R1','R4','R5','R6']:
  w=[x for x in a if x['轮次']==i];print(i,len(w),sum(z['完成']=='yes' for z in w),sum(z['读取']>0 for z in w),sum(z['唯一数'] or 0 for z in w),sum(z['有几何'] for z in w))
 print('old',collections.Counter((x['完成'],x['原因'][:14]) for x in a if x['url'] in {k['图层链接'] for k in rows('base/layers_196.csv')}))
