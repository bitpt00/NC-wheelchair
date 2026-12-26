from space import *
from project import v
def status():
 keep=[];old={up.urlsplit(x['来源']).netloc.lower() for x in rows('base/screening_359.csv')};long=[]
 with zipfile.ZipFile('outputs/街景无障碍聚合标注_多地.zip','w',zipfile.ZIP_DEFLATED,compresslevel=5) as zf:
  for i,x in enumerate(v):
   k='R6_W%02d'%i;m,c=(k+'m',k+'c') if x['city_id']!='sao-paulo-brazil' else ('R6_ps1','R6_ps3')
   if not raw(m) and raw(k+'n'):m=k+'n'
   if not raw(c) and raw(k+'b'):c=k+'b'
   a=dict(代码=k,城市=x['city_name_formatted'],国家代码=x['country_id'],基线同站='是' if up.urlsplit(x['url']).netloc.lower() in old else '否',目录聚类数='',读取=0,唯一ID=0,坐标=0,含人工=0,仅机器=0,标签来源未知=0,影像起='',影像止='',状态='未取得记录',数据地址=src(c),元数据地址=src(m),站点=x['url'])
   try:
    mm=obj(m);a.update(目录聚类数=mm['record_counts']['label_clusters'],快照时间=mm.get('data_as_of'),许可=str(mm.get('license')))
    zf.writestr(k+'/metadata.json',raw(m))
   except:pass
   try:
    if c.endswith('b'):d=pd.read_csv(io.BytesIO(raw(c)),low_memory=False)
    else:
     q=obj(c)['features'];d=pd.DataFrame([t['properties'] for t in q]);d['avg_longitude']=[t['geometry']['coordinates'][0] for t in q];d['avg_latitude']=[t['geometry']['coordinates'][1] for t in q]
    d=d.drop(columns=['users','label_ids'],errors='ignore');d=d.rename(columns={'avg_longitude':'longitude','avg_latitude':'latitude'})
    zf.writestr(k+'/'+x['city_id']+'.csv',d.to_csv(index=False).encode('utf-8-sig'));date=d.avg_image_capture_date.dropna().astype(str).str[:7]
    valid=d[['latitude','longitude']].notna().all(axis=1);n=d.label_cluster_id.nunique();h=(d.human_label_count>0).sum();ai=((d.ai_label_count>0)&(d.human_label_count==0)).sum()
    a.update(读取=len(d),唯一ID=n,坐标=int(valid.sum()),含人工=h,仅机器=ai,标签来源未知=len(d)-h-ai,影像起=date.min(),影像止=date.max(),状态='层内数量吻合' if a['目录聚类数']==n==len(d) else '另核数量',**{str(k):v for k,v in d.label_type.value_counts().to_dict().items()})
    long.append((x['city_name_formatted'],len(d)))
   except Exception as e:
    if raw(c):print('PS fail',c,str(e)[:99])
   keep.append(a)
  put('notes/PS_核验与来源.csv',keep);a=pd.DataFrame(keep);print('PS',a.状态.value_counts().to_dict(),a[['读取','唯一ID','坐标','含人工','仅机器','标签来源未知']].sum().to_dict(),a.loc[a.读取>0,'国家代码'].value_counts().to_dict(),a.loc[(a.读取>0)&(a.基线同站=='否'),'城市'].to_list(),flush=True)
  zf.write('notes/PS_核验与来源.csv','inventory.csv')
  zf.writestr('说明.txt','Project Sidewalk v3 / 2026-12-26。每行是一组同类标注聚类，非一次独立实地调查。同一地点可有多类聚类。去除用户标识和逐条标注编号，保留人工和机器计数。经纬度按发布的聚类位置记录。原始许可、署名和引用要求见逐站 metadata.json。未覆盖路段不推断为畅通。')
  for x in inv():
   if x['kind']=='bridge' and x['id'].startswith(('R6_fr_','R6_baygeo')) and x['file']:zf.writestr('Bayonne/'+x['id']+'.geojson',raw(x['id']))
def bay():
 t=pr.Transformer.from_crs(4326,2154,always_xy=True)
 def gs(k):
  z=obj(k)['features'];return sh.transform(sh.from_geojson([json.dumps(s['geometry']) for s in z]),t.transform,interleaved=False)
 q=gs('R6_W44c');g=gs('R6_fr_8');pa=gs('R6_baygeo');en=gs('R6_fr_3')
 d=near(q,g);print('bay',len(q),np.median(d),[(i,int((d<=i).sum())) for i in [5,10,25,50,100,200,500]],'p',np.round(near(pa,g),1),'en',np.round(near(pa,en),1))
 p=pd.DataFrame([s['properties'] for s in obj('R6_baygeo')['features']]);p['距路网米']=near(pa,g);p['距最近场所门米']=near(pa,en);p['距PS米']=near(pa,q);csvout(p,'FR_巴约讷园林点_邻近检验')
 return q,g,pa,en
if __name__=='__main__':status();bay()
