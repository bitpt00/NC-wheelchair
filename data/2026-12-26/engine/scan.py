from core import *
def scan(x):
 u=x['服务网址'].rstrip('/');rid='R1_meta'+short(u)
 if not u.startswith('https://'):u='https://'+u.split('://')[-1]
 d=js(u+'/layers?f=json',rid,'meta',16,18)
 if not d.get('layers') and not d.get('error'):d=js(u+'?f=json',rid,'meta',16,18)
 if not d.get('layers'):return [dict(x,状态=str(d.get('error','unavailable'))[:85])]
 return [dict(x,状态='fields' if a.get('fields') else 'name',图层=a['name'],链接=u+'/'+str(a['id']),类型=a.get('geometryType'),上限=a.get('maxRecordCount'),字段='|'.join(b['name'] for b in a.get('fields',[])),描述=re.sub('<[^>]+>',' ',str(a.get('description','')))[:250]) for a in d['layers']]
if __name__=='__main__':
 allq=rows('base/services_874.csv');v=[]
 for i in range(0,len(allq),100):
  v.extend(sum(par(scan,allq[i:i+100],18),[]));put('base/scan.csv',v);print(i,len(v),collections.Counter(a['状态'] for a in v).most_common(3),flush=True)
