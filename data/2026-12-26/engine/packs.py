from mine import *
def gzipbytes(x):return gzip.open(x['file']).read()
def ext(x,b):
 a=up.unquote(x['url'].split('?')[0].split('/')[-1]);k=x['id']
 if b.startswith(b'PK'):return 'zip'
 if b.startswith(b'%PDF'):return 'pdf'
 if b[:2] in (b'II',b'MM'):return 'tif'
 if b[:8]==b'\x89PNG\r\n\x1a\n':return 'png'
 if b[:2]==b'\xff\xd8':return 'jpg'
 if b.startswith(b'SQLite'):return 'gpkg'
 t=b[:250].lstrip(b'\xef\xbb\xbf\r\n\t ')
 if t[:1] in (b'{',b'['):return 'geojson' if b'FeatureCollection' in b[:400] else 'json'
 if t[:1]==b'<':return 'html'
 if a.lower().endswith(('txt','md','jsonl','xml')):return a.split('.')[-1]
 if k=='R3_file21_1':return 'md'
 if b'\x00' in t:return 'bin'
 return 'csv'
def package(group,v,arc=False):
 name=group+'.zip';out=[];seen={}
 with zipfile.ZipFile(P('outputs')/name,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as zz:
  for x in v:
   fp=x['file'];b=gzipbytes(x)
   if not b:continue
   t=ext(x,b);k=x['id']
   if t=='html':continue
   if arc and b'FeatureCollection' not in b[:460]:continue
   if arc:
    off=re.search('resultOffset=(\\d+)',x['url'])
    tmp=str(int(off[1]) if off else 0).zfill(7)
    path=k[:2]+'/'+k+'/'+tmp+'_'+x['sha256'][:6]+'.geojson'
   else:
    tag=up.unquote(x['url'].split('?')[0].strip('/').split('/')[-1])
    tag=re.sub('[^A-Za-z0-9_.-]','_',tag)[:78];tag='' if tag in ('content','download','query','file_downloaded','geojson','datasets') else tag
    path=k[:2]+'/'+k+('_'+tag if tag else '')
    if not path.lower().endswith('.'+t):path+='.'+t
   if x['sha256'] not in seen:
    zz.writestr(path,b,compress_type=zipfile.ZIP_STORED if t=='zip' else zipfile.ZIP_DEFLATED);seen[x['sha256']]=path
   else:path=seen[x['sha256']]
   out.append(dict(轮次=k[:2],编号=k,包名=name,包内路径=path,源字节=len(b),SHA256=x['sha256'],源地址=x['url'],缓存路径=fp))
  put('notes/'+group+'_文件清单.csv',out)
  zz.write('notes/'+group+'_文件清单.csv','inventory.csv')
  zz.writestr('说明.txt','数据采集日 2026-12-26。inventory.csv 按下载地址记录原始字节和 SHA256。与同批次总台账中的编号结合使用。多种格式、不同视图、同一调查的多个指标和重叠地区不应重复累计。请依照原发布机构的许可使用、引用数据。公开访问本身不能作为再分发依据。记录状态需查逐层表或数据说明。')
 size=P('outputs/'+name).stat().st_size;print(name,len(out),len(seen),size,flush=True)
 assert size<=536870912
def runarc():
 v=sorted([x for x in inv() if x['kind']=='arc' and x['file']],key=lambda x:x['id'])
 c=collections.defaultdict(list)
 for x in v:c[x['id']].append(x)
 groups=[[],[]];sizes=[0,0]
 for k,g in sorted(c.items(),key=lambda z:-sum(P(x['file']).stat().st_size for x in z[1])):
  j=sizes.index(min(sizes));groups[j].extend(g);sizes[j]+=sum(P(x['file']).stat().st_size for x in g)
 print(sizes,flush=True);par(lambda i:package('道路与入口图层_'+str(i+1),groups[i],True),range(2),2)
def rungeo():
 v=sorted([x for x in inv() if x['kind']=='data' and x['file'] and not re.search('^R6_(W|ps)|R4_ldn$|R4_stroll$',x['id'])],key=lambda x:x['id'])
 v.extend(x for x in inv() if x['id']=='R2_tycg' and x['file'])
 for i in [0,1]:package(['政府与论文数据_日韩巴西等','市政与公园数据_英法乌拉圭等'][i],[x for x in v if (x['id'][:2] in ('R4','R5','R6'))==bool(i)])
if __name__=='__main__':
 if 'arc' in sys.argv:runarc()
 if 'geo' in sys.argv:rungeo()
