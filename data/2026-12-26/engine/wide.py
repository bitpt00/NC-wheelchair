from arc import *
orig={x['图层链接'].lower() for x in rows('base/layers_196.csv')}
def select():
 v=rows('base/scan.csv');c=[]
 for x in v:
  if not x['链接'] or x['链接'].lower() in orig:continue
  if not re.search('cross|sidewalk|ramp|barrier|step|footpath|curb|kerb|ada_|^ada|pedestrian|barrie|vado|calçada|walkway|footway|wheelchair|pram|vereda|trottoir|rampa|acera|障碍|人行道|bordstein|障礙|gehweg|kerb|caminho|peatona|rebaje|travessia|rollstuhl|treppe|obstacle|rampe',x['图层'],re.I):continue
  features=len(set(re.findall('xslope|slope|compli|width|traver|pente|incline|tact|detect|height|warn|condition|grade|kerb|ramp|accessib|curb|breite|reit|altezza|pendien|nivea|steigu|barrier|wheelchair|obstac|passab|surface|adastatus|^ada_|rebaix|bordill',x['字段'].lower())))
  if features<1 or re.search('respondent|complaint|resident|application|report a|private|student|owner|request|fatal|incident|collision|crash|feedback|deceased|bike rack|freeway|highway ramp|interchange|police|vehicl|personal|accident|feedback',x['图层']+' '+x['服务名称'],re.I):continue
  x['分数']=features;x['上限自定']=65000 if features>=3 else (16000 if features>=2 else 4000)
  c.append(x)
 return sorted(c,key=lambda x:-x['分数'])
if __name__=='__main__':
 v=select();put('base/wide.csv',v)
 if len(sys.argv)>1:v=[x for x in v if not P('private/R1_a'+short(x['链接'])+'.json').exists()]
 par(run,v,15)
