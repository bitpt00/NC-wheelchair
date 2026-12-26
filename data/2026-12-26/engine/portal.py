from mine import *
def search(r,terms):
 dump('base/'+r+'terms.json',terms)
 q={};out={}
 def task(t):
  i,term=t;n=1
  while n>0 and n<=300:
   u='https://www.arcgis.com/sharing/rest/search?f=json&q='+up.quote('('+term+') AND type:"Feature Service"')+'&num=100&start='+str(n)
   a=js(u,r+'_p'+str(i)+'_'+str(n),'index',42,22)
   if not a.get('results'):break
   for x in a.get('results',[]):
    link=x.get('url','')
    if not link or not link.startswith('https://'):continue
    with lock:
     if link.lower() not in out:out[link.lower()]=dict(id=x['id'],term=term,服务名称=x['title'],url=link,org=x.get('orgId'),snippet=(x.get('snippet') or '')[:150],scope=x.get('extent'),time=x.get('modified'),terms=re.sub('<[^>]*>',' ',x.get('licenseInfo') or '')[:130])
   n=a.get('nextStart',-1)
 par(task,list(enumerate(terms)),7)
 if out:put('base/'+r+'portal.csv',list(out.values()))
if __name__=='__main__':
 search('R4',['"pram ramp"','"pram crossings"','"kerb cut"','"dropped kerbs"','"pedestrian access way"','"pedestrian connectivity" AND "curb"','"active transportation" AND "curb ramp"','"walkability" AND "obstacles"','"wheelability"','"sidewalk cross slope"','"Stroller" AND "footpath"','"pedestrian level of service"','"footway condition"','"footpath condition"','"pedestrian through zone"','"curb reveal"','"tactile paving"','"curb cuts"','"footpath" AND "gradient"','"mobility audit"','"pedestrian clear path"','"dropped crossings"','"mobility network" AND "sidewalk"','"accessible paths of travel"','"pedestrian access route" AND "ADA"','"road crossing points"'])
