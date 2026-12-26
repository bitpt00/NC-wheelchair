from core import *
exclude=r'phone|name|contact|email|photo|editor|creator|person|username|author|contractor|comment|remark|notes|attach|address|surveyor|inspector|team|technician|assigned|user|initials'
include=r'objectid|^fid|^id$|globalid|oid|^gid|slope|width|largeur|pente|ramp|detect|warn|ada|condition|compli|curb|access|survey|inspec|year|date|surface|pass|fail|kerb|height|quality|type|cross|land|length|level|material|gutter|obst|tact|status|grade|steep|walk|disab|pram|signal|raised|asphalt|barrier|chair|ada_|steps|riser|direction|approach|pavem|code|vertical|hazard|angle|incline|safety|pliant|^city$|built|install|traver|ampel|breite|entrada|entrada|barrie|toegang|rebaix|bord|bordillo|vado|acera|sentido|estado|ancho|alto|anchu|[^a-zA-Z0-9_ ]'
def run(x):
 u=x.get('图层链接',x.get('链接'));rid=x.get('轮次','R1')+'_a'+short(u)
 fn='private/'+rid+'.json'
 if P(fn).exists() and load(fn).get('完成')=='yes':return load(fn)
 a=dict(轮次=rid[:2],id=rid,服务=x.get('服务名',x.get('服务名称')),图层=x.get('图层'),url=u,基线计数=x.get('服务端计数',''),计数='',读取=0,有几何=0,唯一数='',完成='',字段='',范围='',原因='')
 def end(s):
  a['原因']=s;dump(fn,a);return a
 try:
  d={} if x.get('字段') else js(u+'?f=json',rid,'meta',22)
  if not d.get('fields'):
   t=js(u.rsplit('/',1)[0]+'/layers?f=json',rid[:2]+'_meta'+short(u.rsplit('/',1)[0]),'meta')
   d=next((l for l in t.get('layers',[]) if str(l['id'])==u.split('/')[-1]),{})
  if not d.get('fields'):return end('no schema')
  oid=d.get('objectIdField') or next((z['name'] for z in d['fields'] if z.get('type')=='esriFieldTypeOID'),'')
  fields=[z['name'] for z in d['fields'] if z['name']!=oid and not re.search(exclude,z['name'],re.I) and re.search(include,z['name'],re.I) and z.get('type')!='esriFieldTypeGeometry'][:50]
  if oid:fields.insert(0,oid)
  if not fields:return end('no suitable fields')
  a['字段']='|'.join(fields);a['类型']=d.get('geometryType');a['编辑时间']=(d.get('editingInfo') or {}).get('lastEditDate','')
  q=u+'/query?where=1%3D1&'
  n=js(q+'returnCountOnly=true&f=json',rid,'meta',20).get('count')
  if n is None and a['基线计数']:n=int(a['基线计数']);a['计数依据']='12-25'
  a['计数']=n
  if n==0:return end('empty')
  limit=min(int(x.get('上限自定',150000)),n or 6000);page=min(d.get('maxRecordCount',2000),2000)
  if page<1:page=1000
  ids=set();rect=[180,90,-180,-90];offset=0
  def coords(c):
   if not c:return
   if isinstance(c[0],list):
    for z in c:coords(z)
   elif len(c)>=2 and c[0] is not None and c[1] is not None:
    rect[0]=min(rect[0],c[0]);rect[1]=min(rect[1],c[1]);rect[2]=max(rect[2],c[0]);rect[3]=max(rect[3],c[1])
  while offset<limit:
   query=q+'outFields='+','.join(fields)+'&returnGeometry=true&outSR=4326&f=geojson&resultOffset='+str(offset)+'&resultRecordCount='+str(page)
   t=js(query,rid,'arc',38,40)
   if not t.get('features') and offset==0:
    query=q+'outFields='+','.join(fields)+'&outSR=4326&f=geojson'
    t=js(query,rid,'arc',44,40)
   if not t.get('features'):return end(str(t.get('error','no features'))[:150])
   old=len(ids)
   for ft in t['features']:
    p=ft.get('properties') or {};i=p.get(oid,ft.get('id'));ids.add(i if i!=None else sha(str(ft).encode()))
    g=ft.get('geometry')
    if g and g.get('coordinates'):
     a['有几何']+=1;coords(g.get('coordinates'))
   a['范围']=','.join('%.5f'%z for z in rect);a['读取']+=len(t['features']);a['唯一数']=len(ids);offset=a['读取']
   if len(ids)==old:return end('repeated page')
   if n and n==len(ids):a['完成']='yes';return end('matched')
   dump(fn,a)
   if len(t['features'])<page and not t.get('exceededTransferLimit'):break
  return end('subset or no count')
 except Exception as e:return end(str(e)[:120])
if __name__=='__main__':
 q=[x for x in rows('base/layers_196.csv') if not x['实际读取记录']] if len(sys.argv)<2 else rows(sys.argv[1]);q=sorted(q,key=lambda x:int(x.get('服务端计数') or 0),reverse=True)
 par(run,q,int(sys.argv[2]) if len(sys.argv)>2 else 12)
