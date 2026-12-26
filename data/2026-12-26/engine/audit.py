from mine import *
import pandas as pd,sqlite3,shutil,numpy as np
o=P('notes');o.mkdir(exist_ok=True)
def csvout(x,n):x.to_csv(o/(n+'.csv'),index=False,encoding='utf-8-sig')
def japan():
 v=[]
 for i,a in enumerate(obj('R2_jpcat')['result']['results']):
  k='R2_JP%02d_'%i
  if i in (13,14,15):continue
  b=raw(k+'1')
  if not b:continue
  if b[:2]==b'PK':
   zz=z(k+'1');items=[next(n for n in zz.namelist() if s in n.lower()) for s in ('link.geojson','node.geojson')];q,g=[json.loads(zz.read(n).decode('utf-8-sig')) for n in items]
  else:q=obj(k+'1');g=obj(k+'3')
  df=pd.DataFrame([s['properties'] for s in q['features']]);df.columns=df.columns.str.lower()
  nd=pd.DataFrame([s['properties'] for s in g['features']]);nd.columns=nd.columns.str.lower()
  h=set(nd.node_id.astype(str));fields=['width','vtcl_slope','lev_diff']
  v.append(dict(id=k[:7],调查范围=a['title'],类型='地下铁站' if i<12 else '地面及复合片区',路段数=len(df),节点数=len(nd),两端可查=int((df.start_id.astype(str).isin(h)&df.end_id.astype(str).isin(h)).sum()),独立ID数=df.link_id.nunique(),宽度编码=df.width.notna().sum(),纵坡编码=df.vtcl_slope.notna().sum(),高差编码=df.lev_diff.notna().sum(),等级编码分布=str(df['rank'].value_counts().to_dict())[:460],维护字段=str(df.maint_date.dropna().unique().tolist()[:5]) if 'maint_date'in df else '',说明=(a.get('notes') or '')[:300],url=src(k+'1')))
 put(o/'JP_网络逐区核对.csv',v)
 print('JP',pd.DataFrame(v).groupby('类型')[['路段数','节点数','两端可查']].sum().to_dict(),flush=True)
 pks=[]
 for i in [13,14,15]:
  zz=z('R2_JP%d_0'%i)
  def data(f):return pd.read_csv(zz.open(next(n for n in zz.namelist() if n.endswith('/'+f+'.csv'))),dtype=str)
  f=data('facility');f=f[f.name.str.contains('公園|緑地|庭園',na=False)]
  if not any(n.endswith('/entrance.csv') for n in zz.namelist()):print('jp toilet candidates',len(f));continue
  e=data('entrance');m=f.merge(e,how='left',on='facilId',suffixes=('_site','_entrance'));m['id']='R2_JP%d_0'%i;pks.append(m)
  print('JPGATE',i,len(f),len(m),m.equipId.count(),m.latitude_entrance.count(),m.e_width.count(),m.e_step.count(),f.name.tolist()[:5],flush=True)
 csvout(pd.concat(pks),'JP_按名称含公园绿地筛查的设施')
def brazil():
 zz=z('R2_ibge31');d=pd.read_csv(zz.open(zz.namelist()[0]),sep=';',dtype=str,usecols=[0,1]+list(range(22,31)))
 s=d.iloc[:,0];v=d.iloc[:,1:].apply(pd.to_numeric,errors='coerce');v['市代码']=s.str[:7];v['普查区数']=1
 g=v.groupby('市代码').sum(min_count=1).reset_index();csvout(g,'BR_沿街面按市代码汇总')
 print('BR',len(v),s.nunique(),len(g),v.V05427.notna().sum(),v.V05400.sum(),v.V05427.sum(),v.V05428.sum(),v.V05429.sum(),flush=True)
def fr():
 b=raw('R5_Access')
 if not b:return
 print('FR hash',hashlib.sha1(b).hexdigest()==obj('R5_AccApi')['resources'][1]['checksum']['value'])
 cols=lambda x:x in ['id','name','postal_code','commune','code_insee','activite','longitude','latitude'] or re.match('^entree_|^cheminement_ext_',x) is not None
 p=[];types=collections.Counter();n=0
 for d in pd.read_csv(io.BytesIO(b),dtype=str,chunksize=32000,usecols=cols):
  types.update(d.activite.dropna());n+=len(d)
  q=d[d.activite.str.contains('jardin|parc|square|espace vert|promenade',na=False,case=False)];p.append(q)
 v=pd.concat(p);print('FR',n,len(v),v.activite.value_counts().head(18).to_dict(),flush=True);csvout(v,'FR_场所类别含公园花园等_待排除非公园')
def uk():
 import tempfile
 zz=z('R6_gb')
 print('GB md5',hashlib.md5(raw('R6_gb')).hexdigest()==next(x['md5'] for x in obj('R6_os') if x['fileName']=='opgrsp_gpkg_gb.zip'))
 with tempfile.TemporaryDirectory() as t:
  fn=zz.extract('Data/opgrsp_gb.gpkg',t)
  with sqlite3.connect('file:'+fn+'?mode=ro',uri=True) as conn:
   for t, in conn.execute('select table_name from gpkg_contents'):
    print(t,conn.execute('select count(*) from '+t).fetchone(),[a[1] for a in conn.execute('pragma table_info('+t+')')],flush=True)
if __name__=='__main__':
 for fn in [japan,brazil,fr,uk]:
  try:fn()
  except:import traceback;traceback.print_exc()
