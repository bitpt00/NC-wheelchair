from space import *
a=[x['properties'] for x in arcrows('R1_a1e4e0b060f9ef4')];df=pd.DataFrame(a)
df['复核年份']=df.RP_SurveyDate.astype(str).str.extract(r'(20[0-2][0-9])')
df['有数值坡度']=pd.to_numeric(df.RP_Slope,errors='coerce').notna()
print(len(df),df.复核年份.value_counts(dropna=False).to_dict(),df.RP_ComplianceStatus.value_counts(dropna=False).head(7).to_dict(),df.有数值坡度.sum(),flush=True)
pts=pd.DataFrame([x['properties'] for x in obj('R6_charparks')['features']])
print('parks',pts.city.value_counts().head(4).to_dict(),pts.prkstatus.value_counts().head(5).to_dict(),flush=True)
df['坡口记录']=1
csvout(df.groupby(['复核年份','RP_ComplianceStatus'],dropna=False)[['坡口记录','有数值坡度']].sum().reset_index(),'US_夏洛特坡口年份与原始状态')
years=collections.Counter();kind=collections.Counter();period=collections.Counter()
for f in P('vault/R1/arc').glob('R1_a0a25f14797c87f_*.gz'):
 t=json.loads(gzip.open(f).read())
 for x in t.get('features',[]):
  q=x['properties'];yr=str(q.get('RunDate'))[:4];years[yr]+=1;kind[str(q['SlopeLocation'])]+=1;period[(yr,str(q['SlopeLocation']))]+=1
print(years.most_common(9),kind.most_common(10),flush=True)
put('notes/US_夏洛特横坡年代.csv',[dict(采集日期前四位=x[0],位置=x[1],行数=n) for x,n in sorted(period.items())])
