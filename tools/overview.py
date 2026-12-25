"""Make the Chinese overview for the project home page."""
import csv,html
from collections import Counter
from pathlib import Path
R=Path(__file__).resolve().parent.parent
D=R/'data/2026-12-25'
def read(n):
 with open(D/(n+'.csv'),encoding='utf-8-sig')as f:return list(csv.DictReader(f))
s=Counter(r['研究进度']for r in read('sources'))
d=Counter(r['本次状态']for r in read('downloads'))
out=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="336" viewBox="0 0 1000 336" font-family="Noto Sans CJK SC, Microsoft YaHei, sans-serif"><title>多城公园无障碍数据核验</title><rect width="1000" height="336" fill="#f3f8f7" rx="15"/>']
def text(x,y,s,size=18,col='#112F41',wt=400):out.append(f'<text x="{x}" y="{y}" fill="{col}" font-size="{size}" font-weight="{wt}">{html.escape(s)}</text>')
def viz(y,title,labels,ns,cols):
 text(36,y,title,23,wt=700)
 x=36
 for j,(lab,n,c) in enumerate(zip(labels,ns,cols)):
  w=928*n/sum(ns);out.append(f'<rect x="{x:.3f}" y="{y+20}" width="{w:.3f}" height="24" fill="{c}"/>')
  xx=36+j*235;out.append(f'<circle cx="{xx+6}" cy="{y+74}" r="6" fill="{c}"/>')
  text(xx+20,y+80,lab+'  '+str(n),18);x+=w
keys=['已试算或配对','已读数据','目录或接口','其他线索']
viz(44,'81 项精选来源  /  已对其中 33 项读取数据或试算',keys,[s[k]for k in keys],['#006d66','#6cb5a3','#4b7b9a','#a8bbc4'])
viz(183,'188 条下载记录  /  保留 159 份同版文件',['原包留存','本次补存','仅核验','内容不同或请求失败'],[d['已随包'],d['补存同版'],d['同版仅核验'],d['返回内容不同']+d['请求未成功']],['#316787','#128477','#df932e','#a8bbc4'])
text(36,309,'下载记录含数据分页、目录和接口响应。来源数与文件数不能直接相加。',16,'#486271')
out.append('</svg>')
path=R/'docs/figures/data-2026-12-25.svg';path.parent.mkdir(exist_ok=True);path.write_text('\n'.join(out)+'\n')
