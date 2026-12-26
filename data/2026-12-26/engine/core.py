from pathlib import Path as P
import requests,time,os,sys,collections,concurrent.futures as fut,threading,json,gzip,hashlib,re,csv,urllib.parse as up
def rows(f):return list(csv.DictReader(open(f,encoding='utf-8-sig')))
def put(f,v):
 with open(f,'w',encoding='utf-8-sig',newline='') as w:
  d=csv.DictWriter(w,fieldnames=list(dict.fromkeys(k for a in v for k in a)));d.writeheader();d.writerows(v)
def dump(f,v):P(f).write_text(json.dumps(v,ensure_ascii=False,indent=1))
def load(f):return json.loads(P(f).read_text())
def par(fn,q,n=12):
 with fut.ThreadPoolExecutor(n) as t:return list(t.map(fn,q))
def sha(x):return hashlib.sha256(x).hexdigest()
def short(x):return sha(x.encode())[:14]
lock=threading.Lock()
hosts=collections.defaultdict(lambda:threading.Semaphore(5))
def grab(url,rid,kind='data',timeout=28,cap=120,save=True,refresh=False):
 if re.search(r"mdpi|nature.com/npj|10.3390|iopscience.iop.org/journal/1367-2630",url,re.I):return b""
 folder=P('vault')/rid.split('_')[0]/kind;folder.mkdir(parents=True,exist_ok=True)
 key=rid+'_'+short(url);fn=folder/(key+'.gz');rec=P('receipts')/(key+'.json')
 if rec.exists() and fn.exists() and not refresh:return gzip.open(fn,'rb').read()
 a=dict(id=rid,url=url,kind=kind,status='',nbytes=0,sha256='',file='',err='')
 try:
  with hosts[up.urlsplit(url).netloc],requests.get(url,headers={'User-Agent':'Mozilla/5.0 (compatible; public geodata research)'},stream=True,timeout=timeout) as resp:
   a['status']=resp.status_code;a['mime']=resp.headers.get('Content-Type','')[:80]
   if resp.status_code!=200:dump(rec,a);return b''
   b=bytearray()
   for chunk in resp.iter_content(1024*128):
    b.extend(chunk)
    if len(b)>cap*1024*1024:raise ValueError('over '+str(cap)+' MB')
   b=bytes(b);a.update(nbytes=len(b),sha256=sha(b))
   if save:
    with gzip.open(fn,'wb',compresslevel=3) as f:f.write(b)
    a['file']=str(fn)
   dump(rec,a);return b
 except Exception as e:
  a['err']=str(e)[:170];dump(rec,a);return b''
def js(*a,**k):
 try:return json.loads(grab(*a,**k).decode('utf-8-sig'))
 except:return {}
def inv():return [load(f) for f in P('receipts').glob('*.json') if f.stat().st_size]
