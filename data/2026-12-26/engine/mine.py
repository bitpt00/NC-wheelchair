from core import *
from bs4 import BeautifulSoup as BS
import zipfile,io
def raw(k):
 fs=list(P('vault').glob(k[:2]+'/*/'+k+'_'+'?'*14+'.gz'));return gzip.open(fs[0],'rb').read() if fs else b''
def src(k):
 fs=list(P('receipts').glob(k+'_'+'?'*14+'.json'));return load(fs[0])['url'] if fs else ''
def soup(k):return BS(raw(k),'lxml')
def links(k,pattern='',tag='a',attr='href'):
 return [(' '.join(x.stripped_strings)[:130],up.urljoin(src(k),x.get(attr,''))) for x in soup(k).find_all(tag) if x.get(attr) and re.search(pattern,str(x.get(attr))+x.get_text(),re.I)]
def show(k,pattern='',n=12,tag='a',attr='href'):
 v=links(k,pattern,tag,attr);print(k,len(v));print('\n'.join(' '.join([m[:48],u]) for m,u in v[:n]))
def z(k):return zipfile.ZipFile(io.BytesIO(raw(k)))
def obj(k):return json.loads(raw(k).decode('utf-8-sig'))
def add(r,d,kind='index',cap=120,timeout=32,n=10):
 fn='base/'+r+'_'+short(str(d))+'.json';dump(fn,d)
 def job(a):
  k,u=a;b=grab(u,r+'_'+k,kind,timeout,cap)
  print(k,len(b),b[:24],flush=True)
 par(job,list(d.items()),n)
def web(r,batch,keys):
 d=load('base/'+batch+'.json');add(r,{k:d[k][1] for k in keys.split() if k in d})
