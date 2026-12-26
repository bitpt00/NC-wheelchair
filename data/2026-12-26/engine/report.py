from mine import *
import html
H=html.escape
m=rows('notes/重点数据查找表.csv')
def ref(i,t):
 u=m[i]['地址'] if type(i)==int else i
 return '<a href="'+H(u)+'">'+t+' ↗</a>'
def table(head,v,widths):
 return '<table><colgroup>'+''.join(f'<col style="width:{k}%">' for k in widths)+'</colgroup><thead><tr>'+''.join(f'<th>{x}</th>'for x in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{x}</td>' for x in r)+'</tr>'for r in v)+'</tbody></table>'
def box(t,s):return f'<div class="box"><b>{t}</b><p>{s}</p></div>'
def metrics(items):return '<div class="met">' + ''.join(f'<div><strong>{x}</strong>{y}</div>' for x,y in items)+'</div>'
def bar(label,n,N,note,color='#0c8779'):
 return f'<div class="row"><span>{label}</span><div class="bar"><i style="width:{n/N*100}%;background:{color}"></i></div><b>{note}</b></div>'
def pic(n):return P('notes/'+n+'.svg').read_text()
p=[]
def page(section,title,summary,body,refs):
 n=len(p)+1
 p.append(f'<section><header><span>NC &nbsp; / &nbsp; 城市公园与轮椅通行</span><span>{section}　 ·　 {n:02d}</span></header><h1>{title}</h1><div class="intro">{summary}</div><div class="body">{body}</div><footer><div>{refs}</div><div class="line"><b>全球数据搜寻　 /　 2026.12.26</b><span>多城比较　　{n:02d} / 07</span></div></footer></section>')
base='https://github.com/bitpt00/NC-wheelchair/tree/948b767fb189f85f08899895df714b0452f2af8c/data/2026-12-25'
page('总览','全球无障碍数据，能支撑哪些研究？','六轮搜寻后，建议先用少数城市检验完整路线。最值得新增试算的是美国夏洛特。英国和日本的资料可以帮助检验公园入口处理方法。',metrics([('655','图层的记录数量吻合'),('37','取得聚合标注的站点'),('9','上述站点涉及的国家')])+'''
<h2>按网址去重后，744 个地址的读取结果</h2>
<div class="stack"><i style="width:88.04%"></i><i style="width:4.70%"></i><i style="width:4.57%"></i><i style="width:2.69%"></i></div>
<div class="legend"><span>● 655 数量吻合</span><span>● 35 部分读取</span><span>● 34 空层</span><span>● 20 未取得</span></div>
<p>有记录的 690 层共读取 4,997,746 个层内不同标识，来自 408 个服务。相同道路可能出现在多个图层、年份或指标中，不能据此计算独立道路或设施总数。</p>
<h2>研究判断</h2>'''+table(['证据','这次能确定什么','还要验证什么'],[
['道路调查','夏洛特取到 40,758 个坡口记录和约 137 万条横坡记录。','道路方向、过街连接、开放园门和调查年份。'],
['公园入口','大不列颠 22,176 个公共公园或花园中，筛得 109,646 个行人入口或人车共用入口。','门宽、台阶、开放时间和两侧人行道连接。'],
['跨城标注','37 站共 209,943 个聚合点。其中 21,695 个只有机器标签。','已调查街段分母、影像日期和低覆盖社区。'],
['社区背景','巴西普查有 344,841 个普查区的街面设施统计。','空间边界联接与调查口径。汇总数不能定位坡口。']],[19,43,38])+box('本轮新增、已通过社区到园门全程验证的城市为 0 个','这个数字只统计本轮完成验证的新增城市。西雅图等上期基准仍保留。实际选城应看多个社区到公园入口的路线能否复算。'),ref(base,'上期基线')+'　'+ref(0,'夏洛特横坡')+'　'+ref(9,'OS 绿地数据')+'　'+ref('https://sidewalk-sao-paulo.cs.washington.edu/v3/api/cities','项目站点'))
page('搜索记录','从旧目录追到新数据','六轮采用不同检索入口。大图层的后台下载与下一轮检索有重叠。按线索最早进入的轮次归档，跨轮复查保留记录。',table(['轮次与渠道','核查结果','顺着线索做了什么'],[
['01　原地图服务','874 个服务中 841 个返回图层，列出 5,632 层。上期未读 149 层中，135 层数量吻合，9 空，5 报错。','又筛出 460 层。合计检验 609 层，其中 531 层数量吻合。对最大横坡层分 685 页读取并核对标识。'],
['02　政府和标准','日本 43 项目录、191 项资源，取到 187 项，另 4 组图片未取到。巴西按普查区核对指标字典。','日本 40 处网络范围与 3 项设施资料分开，巴西按沿街面、住户、人口分表。'],
['03　论文和高校','DataCite 检索结果去重后有 224 个 DOI 线索，逐项核查重点条目的文件。','取得首尔影像、弗吉尼亚北部坡口资料和中国公园可达性栅格，区分测量与模型输出。'],
['04　相邻领域','用婴儿车坡口、触觉铺装、道路养护等词检索。地图目录返回 833 个候选服务。','筛检 73 层，64 层数量吻合。另核查蒙特利尔道路资产、曼彻斯特步行线。'],
['05　机构与活动','追查国际机构、公益项目、采购与残奥会资料。地图目录另得 114 个候选服务。','筛检 5 层，4 层数量吻合。独立下载巴黎优先走廊、绿地、法国场所无障碍资料。'],
['06　回查新线索','公园入口、街区面和本地词检索带回 540 个候选服务。换站点取得项目公共目录。','筛检 60 层，含 3 个跨轮复查地址。核对英国、东京、蒙得维的亚、巴约讷等地的空间重合。']],[22,39,39])+box('哪些数字能相加','第 4 至 6 轮的地图目录合并并剔除原有网址后，增加 1,110 个候选服务地址。它们尚未逐个审查。图层按 URL 去重，门户里的不同视图和同源调查仍可能重复。')+'''<p class="small">数量吻合表示图层内不同标识数等于服务端计数。地图图层仅提取研究需要的字段。1 层使用上期计数复核。机器筛查不能覆盖全部语种和站内隐藏目录，尚无搜索饱和的依据。</p>''',ref('https://www.hokonavi.go.jp/opendata/','日本国土交通省')+'　'+ref('https://www.data.gouv.fr/datasets/parcours-prioritaire-des-quartiers-daccessibilite-augmentee','巴黎优先走廊')+'　'+ref('https://zenodo.org/records/22699523','首尔数据'))
page('道路条件','道路资料最值得先试哪一组？','夏洛特同时提供坡口、横坡和信号设施。先用这些数据试建历史路网，分清哪些位置存在障碍，哪些位置缺乏观测。',metrics([('40,758','坡口记录'),('1,369,317','横坡位置记录'),('2,773','信号设施记录')])+'''<h2>夏洛特横坡记录的采集年份</h2>'''+''.join(bar(str(y),n,900000,f'{n:,}')for y,n in [(2017,16062),(2018,488064),(2019,842324),(2020,22867)])+'''<p>横坡位置涉及普通人行道和车道开口。应先读编码表确认量纲。坡口记录中，27,809 条能把主坡度字段解析为数字，其他记录要结合坡口类型和左右侧字段复核。县级公园位置中有 275 条城市字段为 Charlotte，不能直接当作 275 个开放园门。</p>
<h2>其他可用的道路材料</h2>'''+table(['地区','实际取得','分析边界'],[
['美国弗吉尼亚北部','9 个辖区、70,159 条调查行，其中 4,003 条标记需要坡口但现场没有。','区分设施缺失与缺少记录。原等级侧重警示面，不可直接解读成轮椅可通过。'],
['澳大利亚黄金海岸','18,765 个坡口。合规标志中 4,473 个为 Y，7,322 个为 N。','另 6,970 个为空或待定。两个视图不重复加总。'],
['加拿大蒙特利尔','89,362 个人行道资产面。加拿大温哥华另有 15,580 条状况记录。','可用于人行空间底图，仍需路口的坡口方向、接边关系。'],
['哥斯达黎加候选片区','17 组道路指标，每组 5,005 行，编号各有 4,879 个不同值。','避免多对多合并。行政边界、发布者与评分定义仍需核验。']],[22,38,40]),ref(1,'坡口')+'　'+ref(2,'信号设施')+'　'+ref(3,'县级公园')+'　'+ref('https://zenodo.org/records/22172394','弗吉尼亚北部')+'　'+ref(11,'黄金海岸'))
page('空间核验','同一座城市，两张图能接上吗？','把实测线和候选点放到相同的米制投影下，再计算最短几何距离。以下只检验空间重合，不把近邻自动视为通行连接。','''<h2>法国巴约讷　<span>84 个街景聚合点与市政调查范围分离</span></h2><div class="map">'''+pic('Bayonne')+'''</div><div class="keys"><b>━ 1,947 条市政路段</b>　<em>● 84 个街景标注聚类</em>　<strong>● 10 个园林位置</strong></div>
<p>街景点到市政路段的距离中位数约 279 米。100 米内没有匹配，200 米内有 25 个。市政表还列出 16 个场所入口，需要核实是否属于园林。不能直接拿两个样本互相验证。</p>
<h2>英国曼彻斯特　<span>入口接近步行线，路段属性仍稀疏</span></h2>
<div class="cols"><div style="width:45%">'''+pic('Manchester')+'''<div class="keys"><strong>● ≤ 5 m</strong>　　 <em>● &gt; 5 m</em>　　步行线</div></div><div style="width:51%"><p>取项目步行线的外接矩形，限定公共公园或花园类别，排除仅限机动车的入口。样区内有 373 个入口，关联 72 个场地。</p>'''+''.join(bar(str(k)+' m',v,373,str(v)+' 个') for k,v in [(3,176),(5,206),(10,242)])+'''<p>12,285 条线只有 76 条填了轮椅属性，46 条填了宽度。该图层仅适合检验接边参数。</p></div></div>
<p class="small">两图均依原始坐标绘制，北向上。上图采用法国 Lambert-93，下图采用英国国家格网。底图留白代表所选图层没有记录。距离均为点至线的平面最短距离。</p>''',ref(30,'巴约讷市政')+'　'+ref(31,'街景聚类')+'　'+ref(9,'OS Open Greenspace')+'　'+ref(10,'曼彻斯特项目步行线'))
page('公园与入口','能拿到入口坐标，也要核对入口属性','发现公园资料后，分别核对场所、实际开口、可供轮椅使用的开口和开口外接路段。四者能否对应决定路线终点。','''<h2>日本　<span>40 处步行网络调查范围，不能折算成 40 座城市</span></h2>'''+table(['已取数据','本次核验','可用范围'],[
['日本步行网络','28 个地面及复合片区共 52,169 条路段。12 处地铁站另有 3,041 条。各自起终点编号均能在配套表查到。','可检验拓扑和宽度、纵坡、高差编码。未核实网络全连通，范围可能相互重叠。'],
['东京公园表','133 条园级记录，128 条有可解析坐标。入口高差为无 115 条、有 1 条、未填 17 条。','有坐标的记录中，10 条在上述地面网络节点 100 米内。园级点没有逐门定位功能。'],
['大阪府池田市','按场所编号联接到 6 个公园、21 条带坐标的入口。台阶字段有值 19 条，宽度有值 6 条。','适合做入口规则核验。需补同片区的道路调查。']],[22,41,37])+'''<h2>乌拉圭　<span>蒙得维的亚的时间差不能略过</span></h2>
<p>2021 年调查取得 16,485 条人行道线。12,299 条有宽度等级，4,186 条没有该数值。另有 29 条公园和广场记录，其中 27 条标记有坡道。该表的修改年份均为 2015，不能据此确定设施实测日期。</p>'''+''.join(bar(str(r)+' m',n,29,str(n)+' / 29') for r,n in [(50,19),(100,23),(250,26)])+'''<p class="small">上图表示相应半径内至少有一条人行道记录的场所数。距离从场所坐标起算，不能拿来判定园门畅通。</p>'''+box('英国的全国性入口资料适合做独立检验','OS 文件共有 166,448 个绿地场地和 356,527 个出入口。只保留公共公园或花园类别后，98,706 个行人入口与 10,940 个人车共用入口进入候选集。'),ref(15,'东京公园原表')+'　'+ref(18,'池田设施与入口')+'　'+ref(5,'人行道调查')+'　'+ref(8,'蒙得维的亚场所')+'　'+ref(9,'OS'))
page('数据可靠性','跨城市比较，首先要分清观测来源','Project Sidewalk 的公开目录列出 49 个站点。本次取得 37 站聚类记录，涉及 9 国。其余 12 站未成功取回。已取站点均与上期清单中的站点域名重合。',metrics([('209,943','聚合点，按站内 ID 核对'),('188,248','至少含一条人工标注'),('21,695','只有机器标注')])+'''<h2>机器标注集中在少数站点</h2>'''+''.join(bar(k,n,N,f'{100*n/N:.1f}%','#d96940')for k,n,N in [('温哥华（美）',17645,17837),('里士满（美）',2882,3292),('朱诺（美）',800,842),('劳伦斯（美）',368,3277)])+'''<p>以上是仅机器标注所占比例。美国华盛顿州温哥华剔除该类记录后仅余 192 个含人工的点。含人工也可能有机器参与，仍要核查验证次数、街景日期和已调查道路的范围。</p>
<h2>几类大数据的用法</h2>'''+table(['材料','证据强度与建议用途'],[
['首尔影像','514 张原图与测量及专家标注表按文件名主干一一匹配，对应 513 组坐标。适合检查坡度、宽度等定义，不能证明城市道路覆盖。'],
['巴西 2022 年人口普查','按 5,570 个市代码汇总得到 344,841 个普查区。11,412,323 个沿街面中，3,596,798 个在轮椅坡道字段为未说明。保留第三类，另算上下界。'],
['中国大陆公园可达性','全国栅格 24 个波段，2014—2025 年，5 和 10 公里两组阈值。可作普通公园可达性背景。不能与街区短距离轮椅结果直接相减。'],
['法国 AccèsLibre','685,939 条场所记录，筛得 217 条公园或自然绿地，158 条记录入口是否平进。地点坐标需要再次确定是否为门点。']],[27,73]),ref('https://sidewalk-sao-paulo.cs.washington.edu/v3/api-docs/labelClusters','Project Sidewalk')+'　'+ref('https://zenodo.org/records/22699523','首尔')+'　'+ref(12,'IBGE')+'　'+ref('https://doi.org/10.6084/m9.figshare.33202635','中国栅格')+'　'+ref(27,'法国 ERP'))
page('总体评估','建议按研究任务选城','科学问题可以保持全球视野。先检验公园分布、入口布局和步行网络在什么条件下共同放大或缓解轮椅出行损失，再决定可以纳入多少城市。',table(['建议顺序','地区和分工','进入下一步的证据'],[
['基准复算','西雅图，沿用上期样区、推断入口及原路线。','固定社区起点与园门，复算普通和轮椅路径。单列推断入口带来的不确定性。'],
['第一批核验','夏洛特优先查园门和历史路网。台北优先查 745 条入口与街道的连接。香港复查三维网络与场所。','每地抽取不同公园密度和障碍密度的社区。核查路口两侧坡口、跨层连接、园门开放状态。'],
['第二批核验','蒙得维的亚、东京局部片区、黄金海岸。','补同年同区的设施状态、过街连接及有效门点。局部数据只能支持局部结论。'],
['独立验证','池田、首尔、曼彻斯特、巴约讷。巴西用作社区条件背景。','分别检验入口、测量、接边误差和覆盖偏差。未核实同区重叠前不合并。']],[20,38,42])+'''<h2>开始正式比较前的三项检查</h2>
<p><b>1　路线是否可追溯。</b> 从社区起点经人行道、过街、坡口到开放园门，保留每个断点的证据。把“观测到障碍”和“没有记录”分开。</p>
<p><b>2　结论是否依赖缺失值。</b> 对未知路段分别计算允许、限制两种情景。若城市差异或社区排序反转，保留估计区间并缩小结论范围。</p>
<p><b>3　公平性分母是否匹配。</b> 优先核对同年社区人口、居住点、公园开放状态与样区覆盖率。普通人口加权只能说明空间服务差异，不能替代轮椅使用者分布。</p>'''+box('中国大陆、非洲与其他缺口','北京人行道目录有接口凭证要求。上海、深圳、杭州等地未形成可复算的完整链条。非洲此次主要取得目录和项目线索。没有下载到公开全网，不能推断当地没有数据或没有设施。'),ref(base,'上期数据依据')+'　'+ref('https://data.beijing.gov.cn/zyml/wnkfsj/e8e0d6c981ef476fbd648f39d7580f9f.htm','北京目录')+'　详细来源、范围、失败项与处理脚本见核验包')
style='''@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;background:white;color:#193749;font:15.6px/1.63 "Noto Sans CJK SC",sans-serif}section{width:210mm;height:297mm;padding:13mm 15mm 12mm;position:relative;break-after:page;overflow:hidden}section:last-child{break-after:auto}header,.line{display:flex;justify-content:space-between;align-items:center}header{border-top:5px solid #0c8479;padding:12px 0 13px;color:#12786f;font-size:13px;font-weight:bold;letter-spacing:1px}h1{font-size:30px;line-height:1.38;margin:5px 0 9px;letter-spacing:-.5px}h2{font-size:20px;margin:22px 0 10px;line-height:1.45}h2 span{color:#476475;font-size:16px;font-weight:normal}.intro{font-size:16px;line-height:1.7;color:#445e6e;border-bottom:1px solid #b7cece;padding:2px 0 17px;margin-bottom:18px}p{margin:10px 0}table{width:100%;border-collapse:collapse;table-layout:fixed;font-size:14.5px;line-height:1.61}th,td{padding:10px 11px;text-align:left;vertical-align:top;border-bottom:1px solid #d4e0e2}th{background:#183a4e;color:white;font-size:14px}td:first-child{font-weight:700;color:#125d5b}tr:nth-child(even) td{background:#f2f6f5}.met{display:flex;background:#e9f3f0;padding:13px 0;margin:15px 0 20px}.met div{flex:1;border-right:1px solid #bdd7d2;padding:0 15px;color:#425c63;font-size:13px}.met strong{color:#067365;font:bold 30px/1.5 "Liberation Sans",sans-serif;display:block}.met div:last-child{border:0}.stack,.bar{display:flex;overflow:hidden;background:#d9e4e5;border-radius:2px}.stack{height:23px;margin:16px 0 8px}.stack i,.bar i{display:block;height:100%;background:#0c8779}.stack i:nth-child(2){background:#c78c24}.stack i:nth-child(3){background:#91a2ac}.stack i:nth-child(4){background:#ba4f2b}.legend{font-size:14px;display:flex;gap:20px;color:#0b7365}.legend span:nth-child(2){color:#93620e}.legend span:nth-child(3){color:#657b86}.legend span:nth-child(4){color:#ba4f2b}.row{display:grid;grid-template-columns:20% 63% 17%;align-items:center;line-height:2.05;font-size:14px}.bar{height:12px}.row b{text-align:right;font-variant-numeric:tabular-nums}.box{border-left:4px solid #148676;padding:11px 17px;margin:17px 0;background:#eef5f3;font-size:14.7px}.box b{color:#085e59}.box p{margin:3px 0}.small,.keys{font-size:13.3px;color:#506a78}.keys{margin-top:4px;text-align:center}.keys strong{color:#058169}.keys em{color:#c65534;font-style:normal;font-weight:bold}.cols{display:flex;justify-content:space-between;align-items:center;font-size:14px}.cols .row{grid-template-columns:18% 58% 24%}svg{width:100%;display:block}.map svg{height:265px}footer{position:absolute;bottom:11mm;left:15mm;right:15mm;font-size:12.4px;color:#6a818c}.line{border-top:1px solid #cbdada;margin-top:10px;padding-top:7px;color:#395362}a{color:#166660;text-decoration:none}'''
style+='''section:nth-child(-n+2) td{padding:8px 10px}section:nth-child(4) h2{margin:12px 0 6px;font-size:19px}section:nth-child(4) p{margin:6px 0;line-height:1.53}section:nth-child(4) .map svg{height:224px}section:nth-child(4) .intro{margin-bottom:8px}section:nth-child(4) .cols svg{height:254px}section:nth-child(4) .cols{align-items:center}'''
P('brief.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>全球公园无障碍数据六轮核验</title><style>'+style+'</style><body>'+''.join(p)+'</body></html>')
