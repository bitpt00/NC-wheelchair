from mine import *
def heavy(a):
 k,url,size,md=a;k='R3_'+k
 path=P('vault/R3/heavy');path.mkdir(exist_ok=True)
 v=dict(id=k,url=url,status='',mime='',kind='heavy',nbytes=0,sha256='',file='',err='')
 try:
  with requests.get(url,stream=True,timeout=(45,135)) as r:
   v['status']=r.status_code;v['mime']=r.headers.get('content-type','');fn=path/(k+'.raw')
   if r.status_code==200:
    sh=hashlib.sha256();m=hashlib.md5()
    with open(fn,'wb') as f:
     for a in r.iter_content(1024*512):
      f.write(a);sh.update(a);m.update(a)
    v['nbytes']=fn.stat().st_size
    if fn.stat().st_size==size and md==m.hexdigest():v['sha256']=sh.hexdigest();v['file']=str(fn)
    else:v['err']='size or MD5 mismatch';fn.unlink()
 except Exception as e:v['err']=str(e)[:180]
 dump('receipts/'+k+'_'+short(url)+'.json',v);print(v,flush=True)
if __name__=='__main__':
 f=obj('R3_f178')['files'][0];t=[('chpark',f['download_url'],f['size'],f['computed_md5'])]
 for i,a in enumerate(obj('R3_seoul')['files']):
  if a['size']>1e8:t.append(('skpic'+str(i),a['links']['self'],a['size'],a['checksum'].split(':')[1]))
 par(heavy,t,2)
