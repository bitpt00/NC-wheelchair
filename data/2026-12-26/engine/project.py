from mine import *
v=[a for a in obj('R6_ps0')['cities'] if a['visibility']=='public' and a['url'].startswith('https://sidewalk-') and a['url'].endswith('.cs.washington.edu')]
put('base/pslist.csv',v)
def g(a):
 i,x=a;u=x['url']+'/v3/api/';k='R6_W%02d'%i
 if x['city_id']=='sao-paulo-brazil':return
 js(u+'dataset',k+'m','index',33,4)
 grab(u+'labelClusters?filetype=geojson',k+'c','data',62,140)
def audit():
 out=[]
 for i,x in enumerate(v):
  k='R6_W%02d'%i;m,c=(k+'m',k+'c') if x['city_id']!='sao-paulo-brazil' else ('R6_ps1','R6_ps3')
  a=dict(元数据=m,数据=c,地点=x['city_name_formatted'],国家代码=x['country_id'],url=x['url'],目录条数='',实际读取=0,唯一ID=0,有几何=0,类型='',影像时间='',接口时间='',状态='无有效返回')
  try:
   b=obj(m);a.update(目录条数=b['record_counts'].get('label_clusters',''),影像时间=str(b.get('temporal_coverage')),接口时间=b.get('data_as_of'),许可=str(b.get('license')))
  except:pass
  try:
   h=obj(c)['features'];ids={z['properties']['label_cluster_id'] for z in h};tt=collections.Counter(z['properties'].get('label_type') for z in h);a.update(实际读取=len(h),唯一ID=len(ids),有几何=sum(bool(z['geometry']) for z in h),类型=str(dict(tt)),状态='与目录条数一致' if a['目录条数']==len(ids) else '已读待核')
  except:pass
  out.append(a)
 put('notes/PS_项目逐站核验.csv',out)
if __name__=='__main__':
 if len(sys.argv)==1:par(g,list(enumerate(v)),12)
 audit()
