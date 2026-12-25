"""Render the Chinese public report from the frozen register. Run with Python 3.11+."""
from pathlib import Path
import os,sys,csv,json,math,re,tempfile
from collections import Counter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from fonts import makefont
BASE=Path(__file__).resolve().parent.parent
date='2026-12-25';D=BASE/'data'/date
GH='https://github.com/bitpt00/NC-wheelchair'
TREE=GH+'/tree/main/data/'+date
BLOB=GH+'/blob/main/data/'+date+'/'
def rows(f):return list(csv.DictReader(open(D/(f+'.csv'),encoding='utf-8-sig')))
S=rows('sources');M=rows('downloads');R=rows('cities_15');C=rows('china_71')
V=json.loads((D/'evidence.json').read_text());G=json.loads((D/'bayonne_figure.json').read_text())
assert len(S)==81 and len(M)==188 and sum(r['研究进度'].startswith('已') for r in S)==33
assert len(R)==15 and len(C)==71
fonts=Path(tempfile.gettempdir())/'nc-report-fonts';fonts.mkdir(exist_ok=True)
letters=Path(__file__).read_text()+(D/'cities_15.csv').read_text()+(D/'china_71.csv').read_text()+(D/'evidence.json').read_text()
letters+=''.join(chr(i) for i in range(32,127))+'→●≥≤％·、。“”×～'
for label,b in [('Z',False),('B',True)]:
 fm.registerFont(TTFont(label,makefont(fonts,letters,b)))
for key,b in [('N','Regular'),('D','Bold')]:
 fm.registerFont(TTFont(key,'/usr/share/fonts/truetype/noto/NotoSans-'+b+'.ttf'))
W,H=595.28,841.89
L=39;E=W-L;Q=E-L
outfile=BASE/'docs'/('park-access-data-'+date+'.pdf');outfile.parent.mkdir(exist_ok=True)
c=canvas.Canvas(str(outfile),pagesize=(W,H),pageCompression=1,invariant=1)
c.setDateFormatter(lambda *args: "D:20261225000000Z");c.setCreator('NC-wheelchair data inventory');c.setTitle('多城公园无障碍可达性研究 | 数据发现与下载核验');c.setAuthor('NC-wheelchair');c.setSubject('2026年12月25日数据快照')
ink='#112F41';teal='#006D66';green='#128477';mint='#D3F1E8';light='#EFF7F4'
sand='#FDF2DF';burn='#AC511C';gold='#E39842';brown='#874116';slate='#486271'
aqua='#7ED7BD';mid='#87A3AD';sky='#DDEAF1';blue='#316787';thin='#DBE6E7';paper='#F5F8F8';white='#FFFFFF'
def fill(v):c.setFillColor(HexColor(v))
def box(x,y,w,h,v,rad=0):
 fill(v)
 if rad:c.roundRect(x,H-y-h,w,h,rad,stroke=0,fill=1)
 else:c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def line(x,y,x1,y1,col=thin,t=.7):
 c.setLineWidth(t);c.setStrokeColor(HexColor(col));c.line(x,H-y,x1,H-y1)
def circ(x,y,r,col):fill(col);c.circle(x,H-y,r,stroke=0,fill=1)
def link(x,y,w,h,uri):
 a=(x,H-y-h,x+w,H-y)
 if type(uri)==int:c.linkRect('',f'pg{uri}',a,relative=0,thickness=0)
 else:c.linkURL(uri,a,relative=0,thickness=0)
def sw(s,z=10,f='Z'):return fm.stringWidth(str(s),f,z)
def t(x,y,s,z=10,f='Z',col=ink,align='l',maxw=None,uri=None):
 s=str(s);w=sw(s,z,f)
 if maxw and w>maxw:
  z*=maxw/w;w=maxw
  if z<7.9:print('Small',round(z,1),s)
 if align=='r':x-=w
 if align=='c':x-=w/2
 if x<-1 or x+w>W+1:print('Bounds',x,y,s)
 fill(col);c.setFont(f,z);c.drawString(x,H-y,s)
 if uri:link(x,y-z-2,w,z+6,uri)
 return w
def txt(x,y,s,w=Q,z=10.6,lead=18,col=slate,f='Z'):
 # Keep number groups intact and avoid punctuation at the start of the next line.
 for par in s.split('\n'):
  buf=''
  for tok in re.findall(r'[0-9a-zA-Z]+(?:[.,][0-9]+)*[%]?|.',par):
   if buf and sw(buf+tok,z,f)>w and tok not in '”，。）、：！？”％':
    t(x,y,buf,z,f,col);y+=lead;buf=''
   buf+=tok
  if buf:t(x,y,buf,z,f,col);y+=lead
 return y
def tab(x,y,txt0,bg=light,color=teal,w=93):
 box(x,y,w,21,bg,4);t(x+w/2,y+14,txt0,9.2,'B',color,'c',w-5)
def start(n,kicker,title,sub):
 global pn
 pn=n
 c.bookmarkPage('pg'+str(n));c.addOutlineEntry(title,'pg'+str(n))
 box(0,0,W,5,teal);t(L,31,'NC   /   城市公园与轮椅通行',9.1,'B',teal,uri=GH)
 t(E,31,'2026.12.25     /     '+kicker,9.1,'B',slate,'r');line(L,43,E,43)
 t(L,82,title,22.8,'B',ink,maxw=Q)
 txt(L,107,sub,Q,10.5,16,slate)
def finish(cite):
 line(L,793,E,793);t(L,811,cite,8.1,'Z',slate,maxw=Q-53)
 t(E,812,f'{pn:02d}  /  08',9,'D',teal,'r')
 c.showPage()
def sec(y,s,note=''):
 box(L,y-11,3.2,13,green);t(L+10,y,s,13.2,'B')
 if note:t(E,y,note,8.6,'Z',slate,'r')
def src(y,pairs):
 x=L
 for label,key in pairs:
  uri=S[key-1]['公开链接']if type(key)==int else (key if key.startswith('http')else BLOB+key)
  w=sw(label,8.6,'B')
  t(x,y,label,8.6,'B',teal,uri=uri);line(x,y+3,x+w,y+3,'#95BEB5',.55);x+=w+16
 assert x<E+22,(pn,x)
def stack(x,y,w,h,vals,colors):
 for a,b in zip(vals,colors):
  ww=a/sum(vals)*w
  box(x,y,ww,h,b);x+=ww
def val(x,y,v,label,dark=False,size=26):
 t(x,y,v,size,'D',white if dark else teal)
 t(x,y+20,label,9.6,'Z',mint if dark else slate)
def band(y,height,head,msg,w=Q):
 box(L,y,w,height,light,6);t(L+14,y+21,head,11.7,'B',teal)
 txt(L+14,y+42,msg,w-30,10.3,16,ink)
def flow(rows0,y,step=45):
 for key,txt0,n in rows0:
  t(L,y,key,10.3,'B',teal,maxw=106)
  txt(L+116,y,txt0,Q-158,10,15.4,ink)
  if n:t(E,y,'P. '+str(n).zfill(2),9.4,'D',blue,'r',uri=n)
  line(L,y+step-17,E,y+step-17);y+=step
# 01
pn=1;c.bookmarkPage('pg1');c.addOutlineEntry('当前能做什么', 'pg1')
box(0,0,W,254,ink);box(L,32,28,3,aqua)
t(L+38,37,'NC  /  多城公园无障碍可达性研究',9.6,'B',aqua,uri=GH);t(E,37,'2026.12.25',10,'D',white,'r')
t(L,91,'多城公园无障碍数据核验',28,'B',white)
t(L,124,'哪些地方能开始试算，哪些还缺关键数据？',14.7,'Z',mint)
line(L,150,E,150,'#385465')
for i,(v,k) in enumerate([('81','项精选来源'),('33','项已取得数据'),('15','个优先核验地点'),('4','个首批试算地点')]):
 x=L+134*i;val(x,201,v,k,True,30)
 if i:line(x-16,177,x-16,226,'#446271')
sec(294,'首批四地要验证什么？')
txt(L,320,'公园供给相近的社区，通向不同公园的路线是否共用关键过街点？一旦那里受阻，哪些社区还能改走其他入口，哪些社区会失去最后一座可达公园？',Q,11.6,19,ink)
for j,(name,task,ex,ref)in enumerate([('西雅图','居民起点','已有街区组与路线试算，检验居民会失去多少公园选择。',44),('香港','立体路网','按方向和高程核对通路，再把路点换成住宅起点。',42),('台北','公园入口','已有带坐标的无障碍入口，核对两侧人行道和坡道。',43),('巴约讷','道路连接','已按编号关联步道、过街和障碍，下一步核实真实园门。',53)]):
 y=374+38*j
 line(L,y-16,E,y-16)
 t(L,y,name,11.7,'B',ink,uri=S[ref-1]['公开链接']);tab(L+68,y-14,task,light,teal,66)
 t(L+146,y,ex,10.4,'Z',slate,maxw=Q-146)
sec(541,'81 项来源走到了哪一步','同一地点可以对应多项来源')
cats=['已试算或配对','已读数据','目录或接口','其他线索']
counts=Counter(v['研究进度']for v in S)
nums=[counts[k]for k in cats];assert nums==[11,22,20,28]
cols=[teal,'#6FC8AF','#7198B2','#DBE5E9']
stack(L,565,Q,28,nums,cols)
x=L
for i,n in enumerate(nums):
 width=Q*n/81;t(x+width/2,584,n,12,'D',white if i in [0,2] else ink,'c')
 t(x+width/2,610,cats[i],9.2,'B',slate,'c');x+=width
txt(L,635,'按每项来源目前最深入的用途归类。前两组共33项拿到了可读取的数据，其余48项包括目录、接口说明、论文和项目线索。接网成功仍需核实园门、居民和年份。',Q,10.2,17)
box(L,687,Q,78,paper,5)
for j,(lab,n) in enumerate([('下载与留存',2),('15地对照',3),('中国大陆',4),('杭州与北上深',5),('法国路网',6),('跨城试验',7),('为何仍有新增',8),('GitHub 台账',TREE)]):
 x=L+13+(j%4)*128;y=713+(j//4)*29
 t(x,y,(f'{n:02d}' if type(n)==int else '↗').replace('↗','GH'),9,'D',green)
 t(x+19,y,lab,10.2,'B',ink);link(x,y-14,112,21,n)
finish('核验范围为项目已有资料。城市、来源、文件和图层各有计数单位，不能相加。')
# 02
start(2,'下载核验','资料在哪里，能否复算？','已逐项核验两份工作包。依据扩展包的下载记录找回145份同版文件，另存为补充包。')
sec(152,'两份工作包的文件校验','SHA-256 逐项比对')
for j,(ttl,v,body)in enumerate([('A    多城数据与复算包','77 / 77','38份分析输入，以及分城代码、结果表和说明。'),('B    中国与海外核验包','64 / 64','来源清单、明细、脚本和14份原始输入。')]):
 x=L+j*(Q/2+6);box(x,171,Q/2-6,110,paper,5)
 t(x+13,193,ttl,10.6,'B',ink);t(x+13,224,v,21,'D',teal);t(x+119,223,'通过',9.2,'B',teal)
 txt(x+13,246,body,Q/2-33,9.6,15)
sec(317,'扩展包的 188 条下载记录','下图两类分别按本组总量计算')
for j,(name0,total,nums2,labels2,color)in enumerate([
 ('数据文件及分批下载的记录',99,[14,82,3],['原包保留 14','补存同版 82','仅核验 3'],[blue,green,gold]),
 ('网页、目录和接口响应',89,[63,25,1],['补存同版 63','内容不同 25','请求失败 1'],[green,'#A6B9C2',burn])]):
 y=350+91*j
 t(L,y,name0,11.6,'B');t(E,y,f'{total} 条',11.8,'B',teal,'r')
 stack(L,y+11,Q,16,nums2,color)
 for i,key in enumerate(labels2):
  x=L+177*i;circ(x+4,y+46,3.6,color[i]);t(x+14,y+49,key,10,'Z',slate)
txt(L,523,'已保留159份同版文件，其中96份是数据文件或分页，63份是网页和查询结果。清迈时间采样、杭州拱墅区事件表和文体场所表仅核对文件指纹，未纳入补充包。',Q,10.3,17,ink)
txt(L,567,'北京平台25次查询返回内容有变化，未覆盖历史记录。上海 GreenMove 的元数据请求这次未成功。上述差异不能证明数据集已经撤下。',Q,10.1,17)
band(613,87,'四组复算通过，16份输出与原归档逐字节一致','复算覆盖中国街区统计、杭州与上海的表格整理、美国过街匹配、法国步行网络。文件一致说明能复现当时的计算，实际通行情况仍要独立核实。')
txt(L,723,'公开仓库提供台账、来源、校验值和制图代码。原始文件按授权范围在项目内保存。',Q,10.1,16)
src(763,[('工作包校验','packages.csv'),('逐项下载记录','downloads.csv'),('16份复算结果','replayed_16.csv'),('来源与归档位置','sources.csv')])
finish('每条记录对应一个下载请求或分页。相同内容可能来自不同请求。原包清单文件本身不计入校验数。')
# 03
start(3,'样区选择','15 个地点各能承担什么任务？','分开审视路网、园门、社区和人口。只要能验证一个环节，就保留该地点，并明确其余缺口。')
for j,(col,s) in enumerate([(green,'已有数据或处理结果'),(gold,'线索、候选或待核实'),(mid,'这批资料尚未补齐')]):
 x=L+176*j;circ(x+4,148,3.7,col);t(x+14,151,s,9.3,'Z',slate)
# evidence with use-specific categories, not a city score
pos=[0,97,194,276,354,432,517]
heads=['研究地点','无障碍证据','路网进度','公园及门','社区空间','人口资料']
box(L,169,Q,27,ink)
for j,q in enumerate(heads):t(L+pos[j]+6,187,q,9.6,'B',white)
styles=['22122','22102','22202','22101','20220','10120','10120','10120','10010','11000','22001','22001','22000','22200','22000']
for i,row in enumerate(R):
 y=196+i*28.3
 if i<4:box(L,y,Q,28.3,light)
 elif i%2==0:box(L,y,Q,28.3,paper)
 nm=row['地点'];nm='特内里费圣克鲁斯' if i==14 else nm
 t(L+6,y+18,nm,10,'B',ink,maxw=87)
 for j,key in enumerate(['通行证据','网络处理','公园与入口','社区空间','人口'],1):
  v=row[key];co=[mid,gold,green][int(styles[i][j-1])]
  circ(L+pos[j]+8,y+14.5,2.8,co);t(L+pos[j]+16,y+18,v,9.3,'Z',ink,maxw=pos[j+1]-pos[j]-18)
 line(L,y+28.3,E,y+28.3,thin,.4)
txt(L,646,'浅绿色标出首批四地。表中“有街区”指已取得2017年城市街区表。“待配”指尚未把相应资料分配到研究片区或住宅起点。完整字段与下一项任务见下方台账。',Q,10.1,16)
band(693,66,'跨城比较的最低要求','固定同一片区内的起点、园门和时间阈值，比较普通与受限路线。仅有总人口时，只评估居民的通行机会。')
src(779,[('15地逐项任务','cities_15.csv'),('上轮359个地点','screening_359.csv'),('81项来源','sources.csv')])
finish('颜色表示本轮证据进度。具备部分数据不能证明全市覆盖，也不能推断当地轮椅使用者的实际人数。')
# 04
start(4,'中国大陆','大陆有多少城市值得先查？','将轮椅导航名单与街区形态表逐城匹配。重合的城市可优先核实路线能否批量获取。')
sec(152,'两份名单合计 71 个不同城市','2017年街区表  ×  2024年12月导航名单')
cn=Counter(x['数据组合']for x in C)
assert [cn[k]for k in ['仅街区表','两项都有','仅导航名单']]==[11,52,8]
stack(L,177,Q,47,[11,52,8],[sky,teal,sand])
for a,b,s,colr in [(0,11,'11',blue),(11,52,'52',white),(63,8,'8',brown)]:
 t(L+(a+b/2)*Q/71,208,s,19,'D',colr,'c')
for x,s in [(L+40,'仅街区表'),(L+Q*.52,'两项同时有记录'),(E-30,'仅导航名单')]:
 t(x,244,s,10.2,'B',slate,'c')
txt(L,273,'两项都有的52城包含125,392条街区记录。项目方后来公布导航已覆盖69城，但缺少同版逐城名单，故未将新增数量归到具体城市。',Q,10.5,17)
sec(339,'八座重点城市已有多少街区记录？','单位为街区表行数')
ch={v['城市']:int(v['街区记录数']or 0) for v in C}
for j,(nm,desc)in enumerate([('北京','市残联有场所目录，需取全表'),('上海','新增公园三份附件已读'),('广州','有天桥无障碍改造资料'),('深圳','有成对路线论文和公园目录'),('南京','江宁东山有片区采集项目'),('苏州','有高校无障碍地图项目'),('杭州','已取场所、设施和电梯原表'),('无锡','有无障碍设施采集线索')]):
 y=371+j*31
 t(L,y,nm,10.6,'B');x=L+39
 box(x,y-9,202,9,paper,2);box(x,y-9,ch[nm]/ch['北京']*202,9,teal if nm in ['北京','杭州','上海','深圳'] else '#96BEB9',2)
 t(L+296,y,f'{ch[nm]:,}',10.7,'D',ink,'r');t(L+320,y,desc,9.7,'Z',slate,maxw=193)
line(L,609,E,609)
txt(L,632,'原始形态表共有141,375行。637行城市名称为空，未用于城市匹配。北京19,860行对应19,856个不同街区编号，合并前需核对重复编号的几何。',Q,10.1,16)
band(677,69,'选片区时先排除明显的时间错位','2017年街区数据可提供容积率、建筑密度、楼层和混合度。对近年成片更新地区，需补当前底图或回到同一历史年份。街区也不能直接代替行政社区。')
src(773,[('S01  街区形态',1),('S02  60城名单',2),('S03  服务范围',3),('71城逐条对照','china_71.csv')])
finish('数据来源为北京城市实验室、轮椅导航城市名单及地方公开平台。不同来源的时间和空间单元分别记录。')
# 05
start(5,'大陆重点数据','杭州能查到哪些公园的门名？','杭州的两张公开表记录了部分园门的方位。核对同一公园的不同入口后，才能统计公园数量。')
sec(152,'杭州两表怎样合并？','每个对象先在同表内匹配')
for i,(name0,rows0,k,x) in enumerate([('无障碍场所表','939','111',L),('贴心城管设施表','2,556','110',L+Q/2+5)]):
 box(x,172,Q/2-5,63,paper,4)
 t(x+12,193,name0,10.6,'B')
 t(x+12,219,rows0+' 行',13,'B',teal)
 t(x+Q/2-18,218,'其中公园类 '+k+' 行',10,'Z',slate,'r')
for x in [L+Q/4,E-Q/4]:line(x,235,x,250,mid,1.1)
line(L+Q/4,250,E-Q/4,250,mid,1.1);line(W/2,250,W/2,262,mid,1.1)
box(L,262,Q,59,light,4)
t(L+13,286,'138 组',15.4,'B',ink);t(L+13,306,'原区名和全名一致',9.2,'Z',slate)
t(L+138,292,'统一两组区名写法',10.7,'Z',teal);line(L+137,302,L+272,302,green,1.3)
t(L+306,286,'111 个候选名称',15.1,'B',teal);t(L+306,306,'其中110个名称两张表都有',9.1,'Z',slate)
txt(L,345,'同名时将西湖景区与西湖风景名胜区、钱塘新区与钱塘区分别归并。该规则用于整理核查名单，尚未核实同名实体的边界。',Q,10,16)
sec(400,'18 处公园类场所能对应 23 条门名','按区统计门名记录')
for j,(a0,b0) in enumerate(sorted(V['hz']['district'].items(),key=lambda x:-x[1])):
 x=L+5+j*(Q/7)
 for i in range(7):circ(x+4+i*8.5,427,3.3,green if i<b0 else thin)
 t(x+29,450,a0+' '+str(b0),9.2,'Z',ink,'c')
txt(L,477,'其中19条门名直接含“公园”。如西溪公园北门和西南门，应视为同园的两个入口。门名只有文字，下一步要定位开口、核实轮椅能否独立通行，再接到正确一侧的人行道。',Q,10.3,17)
sec(550,'另外三座城市，各缺哪一步？')
for i,(city,num,what,s0) in enumerate([('北京','237,990','场所目录条数','市残联目录有经纬度和无障碍情况。下载跳转到登录页，未读到全表。'),('上海','87','新入册公园记录','21处城市公园、36处口袋公园和30处休闲森林公园。三份附件均已读取，只覆盖新增项目。'),('深圳','1,377','市公园名录条数','另有南山区2,337条设施目录。已有论文使用配对路线，未确认本研究具备相同的接口权限。')]):
 y=582+i*56;line(L,y-16,E,y-16)
 t(L,y+5,city,11.3,'B');t(L+56,y+3,num,14,'D',teal);t(L+56,y+20,what,8.7,'Z',slate)
 txt(L+174,y,s0,Q-174,10.1,16,ink)
src(763,[('杭州场所',9),('杭州设施',10),('北京原目录',17),('上海原公告',31),('深圳名录',24),('深圳论文',27)])
finish('杭州数据来源为杭州市数据开放平台，下载于2026年12月25日。统计与归并均由本项目完成。')
# 06
start(6,'法国实测','步道连通，轮椅就能通过吗？','巴约讷的数据可以检验路网能否连接。洛里昂的数据可以检验缺测记录对通行判断的影响。')
sec(150,'巴约讷  /  局部步行网络','原始几何按局部米制近似投影')
mx,my,mw,mh=L,168,Q,218
box(mx,my,mw,mh,'#F0F5F3',4)
c.saveState();clip=c.beginPath();clip.rect(mx,H-my-mh,mw,mh);c.clipPath(clip,stroke=0,fill=0)
zoom=mw/2230
def proj(p):return (mx+mw/2+(p[0]-105)*zoom,my+mh/2+(p[1]-52)*zoom)
c.setLineCap(1);c.setLineJoin(1)
for cls,clr,th in [(0,'#49878C',.93),(1,'#CF611F',1.60)]:
 c.setStrokeColor(HexColor(clr));c.setLineWidth(th);path=c.beginPath()
 for kind,pts in G['paths']:
  if kind!=cls:continue
  pp=[proj(pt) for pt in pts]
  if max(x for x,y in pp)<mx or min(x for x,y in pp)>E or max(y for x,y in pp)<my or min(y for x,y in pp)>my+mh:continue
  for i,(x,y) in enumerate(pp):
   (path.moveTo if not i else path.lineTo)(x,H-y)
 c.drawPath(path,fill=0,stroke=1)
for a1,dist in G['points']:
 x,y=proj(a1);circ(x,y,5.5,white);circ(x,y,4.1,teal if dist<=30 else '#778992')
c.restoreState()
box(L+8,my+mh-30,89,24,white,3);line(L+16,my+mh-14,L+16+zoom*200,my+mh-14,ink,1.4)
t(L+69,my+mh-11,'200 m',7.8,'D',ink)
box(E-29,my+8,21,23,white,3);t(E-18.5,my+24,'N',10,'D',ink,'c')
for j,(label,color) in enumerate([('步行连接','#49878C'),('过街线','#CF611F'),('园林点距节点不超过30米',teal),('超过30米','#778992')]):
 x=L+[0,108,208,431][j]
 if j<2:line(x,404,x+14,404,color,2)
 else:circ(x+7,404,3.6,color)
 t(x+20,407,label,9,'Z',slate)
for x,v,l in [(L,'1,947','路段均有首末节点'),(L+181,'337','过街路段关联到明细'),(L+359,'4 / 10','园林点靠近路网节点')]:val(x,453,v,l,size=21)
txt(L,500,'项目按路段编号关联了925条障碍记录，分布在514条路段上。10个园林点中，若把接网距离从10米放宽至30米，可匹配的点从1个增加到4个。园林点仍需核对实际入口。',Q,10.2,17)
sec(568,'洛里昂城市群  /  49,638 条连接','按轮椅原始标记统计')
nms=['true','partial','false','unknown'];wc=V['lorient']['wheelchair']
stack(L,589,Q,24,[wc[k]for k in nms],[teal,gold,burn,'#B6C6CB'])
for j,(key,clr)in enumerate(zip(['可通行','部分可用','不可通行','未知'],[teal,gold,burn,mid])):
 x=L+132*j;circ(x+3,632,3.2,clr);t(x+11,635,key+'  '+format(wc[nms[j]],','),9.6,'Z',ink)
band(662,78,'有8,781条连接同时标记为“无台阶”和“轮椅不可通行”','只保留明确可通行的连接时，最大无向连通片由26,408条缩至298条。27,415条未知记录也被移除了，因此不能把全部断裂都解释为真实障碍。')
src(766,[('S53  路段',53),('S54  节点',54),('S55  园林位置',55),('S57  洛里昂城市群',57)])
finish('图为巴约讷调查区局部，统计为全表。来源为 Ville de Bayonne 与 Lorient Agglomération，Licence Ouverte 2.0。')
# 07
start(7,'研究可用性','什么证据会改变研究结果？','西雅图能试算居民还剩几个公园可选。其他样区能检验，匹配距离和通行规则会怎样影响结果。')
sec(151,'西雅图  /  15分钟内原本能到几座公园？','537个街区组，共同接点')
sea=next(v for v in V['sea'] if v['接点']=='共同接点'and v['分钟']=='15')
base=[int(sea[k])for k in ['原无园','原一园','原多园']]
assert base==[219,201,117] and int(sea['多园有损失'])==32
stack(L,176,Q,43,base,['#DCE6EB','#8CC7BB',teal])
x=L
for j,(v,s)in enumerate(zip(base,['无园','一园','多园'])):
 w=Q*v/537;t(x+w/2,203,f'{s}  {v}',11.8,'B',ink if j<2 else white,'c');x+=w
txt(L,247,'同一起点和入口下，117个原可达多个公园的街区组中，32个在受限网络下减少了选择。其中2个失去全部公园，17个只剩一个，另13个仍有多个公园可选。',Q,10.7,17)
box(L,294,Q,96,light,5)
t(L+14,315,'恰好能到两个公园的79个街区组，按园间距离分组',10.6,'B',teal)
for x,name0,num in [(L+14,'园间较近，单点可同时切断两园',9),(L+269,'园间较远，单点可同时切断两园',7)]:
 t(x,344,'9 / 40' if num==9 else '7 / 39',13.4,'D',teal)
 t(x+51,343,name0,9.3,'Z',ink)
t(L+14,375,'按园间距离中位数分组。分子为模拟移除一个节点后两园均超时或断路的街区组数，仍需跨城检验。',9.3,'Z',slate,maxw=Q-28)
sec(428,'美国三个样区  /  过街线两端都能配到不同坡口吗？','按给定距离累计')
t(L,452,'同一条线在不同容差下重复检查，三列不能相加。雅典仅取原分类为 Crosswalk 的子集。',9.4,'Z',slate)
xs=[L,L+135,L+238,L+342,L+447]
for x,s in zip(xs,['样区','过街线总数','3 米','5 米','10 米']):t(x,480,s,9.5,'B',slate)
for i,idx in enumerate([0,2,3]):
 v=V['us'][idx];y=506+32*i;den=int(v['过街线']);line(L,y-16,E,y-16)
 t(L,y,['萨姆特县','雅典–克拉克县','夏延地区'][i],10.2,'B')
 t(xs[1],y,f'{den:,}',10.6,'D')
 for x,k in zip(xs[2:],['双端≤3m','双端≤5m','双端≤10m']):
  n=int(v[k]);box(x,y-7,37,6,thin,1.5);box(x,y-7,37*n/den,6,green,1.5)
  t(x+43,y,f'{n}',9.6,'D')
line(L,586,E,586)
flow([('香港  /  路点','15分钟下，45处场地中有16对具备共同覆盖路点。双方名中都含“公園”的有3对，不能把所有场地都当公园。',3),
('台北  /  容差','固定零补缝，过街容差从3米放宽至5米，配对两端坡道的候选园对由57变为150。须抽查高敏感路口。',3),
('波士顿  /  规则','15分钟内可到多园的路点从完整底网的1,295个，变为仅剔除明确缺口的1,260个，若只认双端合规则剩4个。',3)],613,50)
src(769,[('西雅图',44),('香港',42),('台北',43),('波士顿',45),('美国过街图层','layers_196.csv')])
finish('西雅图沿用项目试算速度0.50米/秒。美国三地为几何匹配测试，不能将配对成功率解释成轮椅通行率。')
# 08
start(8,'检索边界','为什么每次扩大搜索都有新发现？','前期遗漏了部分地方政府的专业图层。选城范围放宽到片区后，局部调查也能参与验证。')
sec(154,'四个数字对应四种对象','样本有交集，不构成逐级筛选')
for j,(v,unit,desc)in enumerate([('11,422','城市中心','用 OpenStreetMap 检查路口附近的缘石记录，不能据此确定轮椅能否通行。'),('359','地点','汇总22个国家或地区的城市、市镇和样区。按旧条件有65处可试算局部路网。'),('874','地图服务地址','直接查找地图服务。深入查看196个图层，191层返回数量，47层实际读入59,922条记录。'),('81','精选来源','综合政府平台、论文、大学和国际机构，将同一城市的不同来源分别登记。')]):
 y=195+56*j;t(L,y,v,17,'D',teal);t(L+78,y-1,unit,10.1,'B',ink)
 txt(L+176,y-5,desc,Q-176,9.95,15,slate);line(L,y+29,E,y+29)
sec(426,'巴约讷为什么从辅助样本变成接网试点？')
for j,(tag,name1,context) in enumerate([('原始线索','街景人工标注','只能定位部分人行道问题，连通关系不清楚。'),('新增来源','市政府步行网络','使用法语检索当地标准 CNIG，找到路段和节点表。'),('用途改变','可以局部接网','按路段编号合并后，能测网络结构，还需核实真实园门。')]):
 y=456+j*34;tab(L,y-14,tag,light,teal,64);t(L+80,y,name1,9.9,'B',ink)
 t(L+188,y,context,9.6,'Z',slate,maxw=Q-188)
sec(584,'下一轮用同一张清单衡量新增价值')
for j,(a2,b2)in enumerate([('01','记录平台、语种、查询词、版本和上次结果，用稳定的资源编号去重。'),('02','分开统计新线索、新取得的文件，以及能补齐园门、过街或人口缺口的片区。'),('03','建议对同一批候选连续复查两轮。若没有新增可试算片区，优先投入入口核查和路线验证。')]):
 y=616+30*j;t(L,y,a2,10.2,'D',green);t(L+27,y,b2,9.9,'Z',ink,maxw=Q-27)
box(L,702,Q,46,ink,5)
t(L+14,730,'github.com/bitpt00/NC-wheelchair',10.4,'B',white)
t(E-15,730,'打开 GitHub 数据目录  >',10.4,'B',aqua,'r',uri=TREE);link(L,702,Q,46,TREE)
src(774,[('OSM',V['global_screen']['osm']),('城市中心边界',V['global_screen']['cities']),('地图服务','services_874.csv'),('核验台账','sources.csv'),('项目主页',GH)])
finish('早期地图筛查使用 OpenStreetMap 贡献者数据与欧盟城市中心边界。项目检索仍有遗漏，不代表全球完整清单。')
c.save()
print('PDF',outfile.stat().st_size)
