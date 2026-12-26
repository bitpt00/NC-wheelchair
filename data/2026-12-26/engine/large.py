from core import *
a=next(load(x) for x in P('private').glob('R1_a*') if 'Cross Slopes' in load(x)['图层'])
rid=a['id'];unit=2000
url=next(x['url'] for x in inv() if x['id']==rid and 'resultOffset=0' in x['url'])
def page(i):
 u=re.sub('resultOffset=[0-9]+','resultOffset='+str(i),url)
 d=js(u,rid,'arc',60);fs=d.get('features') or [];return len(fs)
v=par(page,range(150000,a['计数'],2000),4)
print(len(v),sum(v))
