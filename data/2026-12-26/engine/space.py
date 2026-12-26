from audit import *
import pyogrio as p,shapely as sh,pyproj as pr,tempfile
from scipy.spatial import cKDTree
def arcrows(rid):
 seen=set()
 for pp in sorted(P('vault/'+rid[:2]+'/arc').glob(rid+'_*.gz')):
  a=json.loads(gzip.open(pp).read().decode('utf-8-sig'))
  for x in a.get('features',[]):
   k=x.get('id') or (x.get('properties') or {}).get('OBJECTID') or (x.get('properties') or {}).get('FID') or str(x)
   if k in seen:continue
   seen.add(k);yield x
def geob(k,n=None):
 m,_,g,a=p.raw.read(raw(k),columns=n);return pd.DataFrame(dict(zip(m['fields'],a))),sh.from_wkb(g) if g is not None else None
def near(pts,roads):
 q=sh.STRtree(roads);ix,d=q.query_nearest(pts,return_distance=True,all_matches=False);v=np.zeros(len(pts))+np.nan;v[ix[0]]=d;return v
def ukmatch():
 zz=z('R6_gb')
 with tempfile.TemporaryDirectory() as t:
  fn=zz.extract('Data/opgrsp_gb.gpkg',t)
  with sqlite3.connect('file:'+fn+'?mode=ro',uri=True) as c:
   print('UK',c.execute("select a.access_type,count(*),count(distinct s.id) from access_point a join greenspace_site s on a.ref_to_greenspace_site=s.id where function='Public Park Or Garden' group by a.access_type").fetchall(),flush=True)
   st=pd.read_sql_query("select id,distinctive_name_1 from greenspace_site where function='Public Park Or Garden'",c)
  b=list(arcrows('R4_a860758a7b7e5a1'));m=pd.DataFrame(x['properties'] for x in b);print('UKfields',len(m),m[['incline','barrier','wheelchair','width','kerb','surface']].notna().sum().to_dict(),flush=True)
  proj=pr.Transformer.from_crs(4326,27700,always_xy=True)
  g=sh.transform(sh.from_geojson([json.dumps(x['geometry']) for x in b]),proj.transform,interleaved=False)
  rect=sh.total_bounds(g);bbox=tuple(rect)
  meta,_,wkb,f=p.raw.read(fn,layer='access_point',bbox=bbox);d=pd.DataFrame(dict(zip(meta['fields'],f)));d['dist']=near(sh.from_wkb(wkb),g);d=d[d.access_type!='Motor Vehicle'];d=d.merge(st,left_on='ref_to_greenspace_site',right_on='id',suffixes=('_point','_park'))
  print('MCR',rect,len(d),d.id_park.nunique(),[(l,int((d.dist<=l).sum()),d.loc[d.dist<=l,'id_park'].nunique()) for l in (3,5,10,15,25,50)],flush=True);csvout(d,'GB_曼城片区公园行人入口到步行线距离_米')
def uy():
 d,g=geob('R2_mv0',['ID_VEREDA','ITIN_ANCHO','EXIST_VER','TRANSITAB','EXC_PEND','DESNIVEL']);sites,polys=geob('R6_mvmonpar1_0',['NOMBRE_ESP','NOM_PARQUE','DESC_TIPO_'])
 v,_=geob('R6_monpar3_0',['Tipo','Título','Ubicación','Rampa','Escalones','Circulación accesible','Fecha de modificación','Accesibilidad del entorno'])
 v=v[v.Tipo=='Parques y plazas'].copy();c=v['Ubicación'].str.split(',',expand=True).apply(pd.to_numeric,errors='coerce')
 pts=sh.points(*pr.Transformer.from_crs(4326,32721,always_xy=True).transform(c[1].values,c[0].values));v['距最近人行记录米']=near(pts,g);v['距最近公共空间面米']=near(pts,polys)
 for dist in [50,100,250]:
  ix=sh.STRtree(g).query(pts,predicate='dwithin',distance=dist);v['周边%d米记录'%dist]=np.bincount(ix[0],minlength=len(v));j=~d.iloc[ix[1]].ITIN_ANCHO.isna()
  v['周边%d米有宽度等级'%dist]=np.bincount(ix[0][j],minlength=len(v))
 print('UY',len(v),d.ID_VEREDA.nunique(),v.Rampa.value_counts().to_dict(),v['Fecha de modificación'].astype(str).str[:10].head(3).tolist(),v.iloc[:,-8:].gt(0).sum().to_dict(),flush=True)
 print('UY road',d.ITIN_ANCHO.value_counts(dropna=False).to_dict(),d.TRANSITAB.isna().sum(),int((v['距最近公共空间面米']<=5).sum()),v['距最近人行记录米'].median(),flush=True);csvout(v,'UY_公园广场与人行道邻近检查')
def jp():
 tok=pd.read_csv(io.BytesIO(raw('R6_it0x5')))
 c=['施設名','調査_年月日','市区町村名','緯度','経度','施設出入口付近スロープの有無','施設出入口の間口有効寸法(cm)','施設出入口の段差の有無','段差の高さ(cm)']
 v=tok[c].copy();print('tok',len(v),v[c[1]].astype(str).str[:4].value_counts().to_dict(),v[c[5:]].notna().sum().to_dict(),v[c[7]].value_counts().head().to_dict())
 t=pr.Transformer.from_crs(4326,32654,always_xy=True)
 v['纬']=pd.to_numeric(v['緯度'],errors='coerce');v['经']=pd.to_numeric(v['経度'],errors='coerce')
 pts=np.column_stack(t.transform(v['经'].values,v['纬'].values));valid=np.isfinite(pts).all(axis=1)
 tree=[];ids=[]
 for x in rows('notes/JP_网络逐区核对.csv'):
  if x['类型']=='地下铁站':continue
  n=obj(x['id']+'_3')['features']
  for f in n:
   z=f.get('geometry')
   if z and z['type']=='Point':tree.append(z['coordinates'][:2]);ids.append(x['id'])
 a=np.array(tree);xy=np.column_stack(t.transform(a[:,0],a[:,1]));ii=np.isfinite(xy).all(axis=1);dist,ind=cKDTree(xy[ii]).query(pts[valid])
 v.loc[valid,'到节点米']=dist;v.loc[valid,'最近片区代码']=np.array(ids)[ii][ind]
 print('tokNs',valid.sum(),[(j,int((v['到节点米']<=j).sum())) for j in (10,25,50,100,250,500)],flush=True)
 print(v[v.施設名.str.contains('台場')][[c[0],c[1],*c[5:],'到节点米','最近片区代码']].to_dict('records'),flush=True)
 csvout(v,'JP_东京公园设施位置至步行节点')
def cr():
 base=None;meta=[]
 for i in range(45):
  if not raw('R6_CR%dx0'%i):continue
  d=pd.DataFrame([x['attributes'] for j in range(3) if raw('R6_CR%dx%d'%(i,j)) for x in obj('R6_CR%dx%d'%(i,j)).get('features',[])])
  if len(d)==0:continue
  v=[c for c in d if c not in ['ACERA','Shape__Length','CODIGO','FID']];meta.append(dict(id=i,字段=','.join(v),记录=len(d),独立码=d.CODIGO.nunique(),字段统计=str(d[v].value_counts(dropna=False).head(6).to_dict())[:200]))
  if d.CODIGO.nunique()==len(d):base=d if base is None else base.merge(d[['CODIGO']+v],how='outer',on='CODIGO',suffixes=('','_'+str(i)))
 put(o/'CR_人行道指标核对.csv',meta);print('CR',len(meta),meta[:2],flush=True)
 if base is not None:csvout(base,'CR_按编号合并的指标')
def more():
 for rid in ['R6_a8af1affc360cbf','R6_a5bfd924266c02f']:
  q=pd.DataFrame(x['properties'] for x in arcrows(rid));print('AU',len(q),q.DDA_COMPLIANT.value_counts(dropna=False).head(6).to_dict(),q.RAMP_LIP.notna().sum(),q.SAPOBJECTID.nunique())
 v=pd.read_csv(z('R3_file31_0').open('nova_curbramp_ramps.csv'),low_memory=False)
 print('nova',len(v),v.RAMP_NO.nunique(),v.compliance_class.value_counts(dropna=False).to_dict(),v.jurisdiction.nunique(),flush=True)
 print('vancouver',len(obj('R2_vancouver')['features']))
 v=pd.read_csv(io.BytesIO(raw('R3_Seoul1')));print('sk',v.notna().sum().to_dict(),v[['latitude','longitude']].drop_duplicates().shape)
 v=pd.read_csv(io.BytesIO(raw('R3_mobility')));print('thai',v['mode'].value_counts().to_dict())
 v=pd.read_csv(o/'FR_场所类别含公园花园等_待排除非公园.csv');v=v[v.activite.isin(['Espace vert et naturel','Parc'])];print('fr',len(v),v.entree_plain_pied.count(),v.cheminement_ext_presence.count(),v.longitude.count(),v.commune.nunique(),v.entree_plain_pied.value_counts().to_dict());csvout(v,'FR_公园及自然绿地两类')
if __name__=='__main__':
 for fn in [ukmatch,uy,jp,cr,more]:
  try:fn()
  except:import traceback;traceback.print_exc()
