"""Run in the extracted audit folder. Pass the directory containing the zip files.
For instance python engine/recover.py ../downloads --recover
"""
from pathlib import Path as P
import csv,sys,hashlib,gzip,zipfile,collections
def rows(n):
 with open('notes/'+n,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def checked(s,a):
 if hashlib.sha256(s).hexdigest()!=a['SHA256']:raise ValueError(a['包内路径'])
def restore(path,b):
 f=P(path)
 if f.parts[0]!='vault' or '..' in f.parts:raise ValueError(path)
 f.parent.mkdir(parents=True,exist_ok=True)
 if not f.exists():
  with gzip.open(f,'wb',compresslevel=2) as out:out.write(b)
if __name__=='__main__':
 root=P(sys.argv[1]) if len(sys.argv)>1 else P('.')
 rec='--recover' in sys.argv
 data=collections.defaultdict(list)
 for a in rows('四个原始包_逐文件.csv'):data[a['包名']].append(a)
 for n,v in data.items():
  if not (root/n).is_file():print('skip',n);continue
  with zipfile.ZipFile(root/n) as f:
   for a in v:
    b=f.read(a['包内路径']);checked(b,a)
    if rec:restore(a['缓存路径'],b)
   print('verified',n,len(v),flush=True)
 imgs=collections.defaultdict(list)
 for a in rows('Seoul_影像清单.csv'):imgs[a['压缩包']].append(a)
 for n,v in imgs.items():
  if not (root/n).is_file():continue
  with zipfile.ZipFile(root/n) as f:
   for a in v:
    b=f.read(a['影像'])
    if hashlib.sha256(b).hexdigest()!=a['sha256']:raise ValueError(a['影像'])
   print('verified',n,len(v),flush=True)
 n=root/'中国城市公园可达性栅格_2014-2025.zip'
 if n.is_file():
  with zipfile.ZipFile(n) as f, f.open('national_accessibility_2014_2025.tif') as t:
   m=hashlib.md5()
   for b in iter(lambda:t.read(1024*1024),b''):m.update(b)
   if m.hexdigest()!='3f6656c1dd6b7aac7dc9d874a4117061':raise ValueError(n.name)
   print('verified',n.name,flush=True)
 n=root/'街景无障碍聚合标注_多地.zip'
 if n.is_file():
  with zipfile.ZipFile(n) as f:
   total=0
   for a in rows('PS_核验与来源.csv'):
    if int(a['读取'])==0:continue
    fn=next(x for x in f.namelist() if x.startswith(a['代码']+'/') and x.endswith('.csv'))
    z=list(csv.DictReader(f.read(fn).decode('utf-8-sig').splitlines()))
    if len(z)!=int(a['读取']) or len({x['label_cluster_id'] for x in z})!=len(z):raise ValueError(fn)
    total+=len(z)
   print('verified',n.name,total,flush=True)
