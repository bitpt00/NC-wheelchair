from arc import *
def extra(r,pat,layerpat):
 base={a['服务网址'].rstrip('/').lower() for a in rows('base/services_874.csv')}
 for previous in ['R4','R5','R6']:
  if previous>=r:break
  if P('base/'+previous+'layers.csv').exists():base.update(x['url'].rstrip('/').lower() for x in rows('base/'+previous+'layers.csv'))
 def one(x):
  u=x['url'].rstrip('/');a=re.sub('/[0-9]+$','',u)
  if a.lower() in base or not re.match(r'https://services[0-9]*\.arcgis\.com/[^/]+/arcgis/rest/services/',a,re.I):return []
  if not re.search(pat,x['服务名称']+' '+a.split('/')[-2],re.I):return []
  if re.search('complaint|resident|crash|citizen|private|survey123|safety concerns|fatal|incident|pedestrian death|police|collision|personal|crimes?|volunteer|contact|response|reports|application|requests|interview|students|evaluations|proposed|planning projects|example|training|test_|demo_|_test|_dev|survey form|test layer|template|photos',x['服务名称'],re.I):return []
  b=js(a+'/layers?f=json',r+'_meta'+short(a),'meta',25,24)
  v=[]
  for l in b.get('layers',[]):
   f='|'.join(t['name'] for t in l.get('fields',[]));title=l['name']
   if not l.get('geometryType'):continue
   m=re.search(layerpat,title,re.I) or (len(b['layers'])<3 and re.search(layerpat,x['服务名称'],re.I))
   flag=m and not re.search('comment|response|resident|individual|request|personal|contact|feedback|complain|reporting|crash|photos|incident|injur|collision|survey point|household|missing people|user_|test_|backup|accident|volunte|interview|applicant|address|crime|worker',title,re.I)
   if len(b['layers'])>40 and not re.search('ramp|crossing|kerb|wheelchair|pram|gate|entrance|ADA |vado|rebaje',title,re.I):flag=False
   v.append(dict(轮次=r,url=a,服务名称=x['服务名称'],图层=title,链接=a+'/'+str(l['id']),字段=f,上限自定=26000 if re.search('slope|pram|width|entrance|gate|ancho|kerb|curb|wheelchair|rebaje|rampa|tactile',f+' '+title,re.I) else 5000,入选='Y' if flag else 'N'))
  return v
 v=sum(par(one,rows('base/'+r+'portal.csv'),13),[]);v=list({a['链接'].lower():a for a in v}.values())
 if not v:return
 put('base/'+r+'layers.csv',v);q=[a for a in v if a['入选']=='Y'];print('layers',len(v),len(q),flush=True);par(run,q,10)
if __name__=='__main__':
 pa='pram|kerb|curb.?cut|tactile|pedestrian.?cross|curb.?reveal|footpath|footway|sidewalk.?cross|pedestrian.?access|crossing.?point|drop.?kerb|curb.?ramp|ramp.?inventory|footpath|accessib.*path|wheelability|through.?zone'
 extra('R4',pa,pa+'|ramp|sidewalk|cross.?walk|pedestrian route|pedestrian network')
