from arc import *
v=[load(f) for f in P('private').glob('R*_a*')]
small=[x for x in v if x['计数'] and x['计数']<=68000 and x['完成']!='yes' and x['读取']>0]
def grow(x):
 f='private/'+x['id']+'.json'
 q=dict(轮次=x['轮次'],服务名称=x['服务'],图层=x['图层'],链接=x['url'],上限自定=69000)
 if x['基线计数']!='':q['服务端计数']=x['基线计数']
 if len(list(P('vault').glob(x['轮次']+'/meta/'+x['id']+'_*.gz')))==1:q['字段']='cached'
 y=run(q)
 if y['读取']<x['读取']:dump(f,x)
print(len(small),flush=True);par(grow,small,10)
