from psfinal import *
def coords(a):
 a=sh.get_parts(a)
 return [sh.get_coordinates(v) for v in a if v is not None and not v.is_empty]
def canvas(fn,layers,size=(850,460)):
 w,h=size;vs=[sh.get_coordinates(l[1]) for l in layers];allv=np.vstack(vs)
 lo=np.nanmin(allv,axis=0);hi=np.nanmax(allv,axis=0);sc=min((w-36)/(hi[0]-lo[0]),(h-34)/(hi[1]-lo[1]));cen=(hi+lo)/2
 def ct(g):return (g-cen)*[sc,-sc]+[w/2,h/2]
 v=[f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg"><rect width="{w}" height="{h}" fill="#f2f6f5" rx="10"/>']
 for k,geo,color,s,alpha in layers:
  if k=='line':
   v.append(f'<g fill="none" stroke="{color}" stroke-width="{s}" stroke-opacity="{alpha}" stroke-linecap="round">')
   for line in coords(geo):
    v.append('<path d="M'+' '.join('%.1f,%.1f'%(x,y) for x,y in ct(line))+'"/>')
  else:
   v.append(f'<g fill="{color}" fill-opacity="{alpha}" stroke="#ffffff" stroke-width=".7">')
   for x,y in ct(sh.get_coordinates(geo)):
    v.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{s}"/>')
  v.append('</g>')
 v.append(f'<rect x="12" y="{h-38}" width="{sc*500+20:.1f}" height="33" fill="#f2f6f5"/><path d="M20 {h-13} h{sc*500:.1f}" stroke="#132f43" stroke-width="2.2"/><text x="20" y="{h-20}" fill="#132f43" font-family="sans-serif" font-size="13">500 m</text></svg>')
 P(fn+'.svg').write_text(''.join(v))
q,g,pa,en=bay();canvas('notes/Bayonne',[('line',g,'#35647a',1.5,.89),('p',pa,'#058169',5.6,1),('p',q,'#dc603b',4,.9)],(940,410))
d=rows('notes/GB_曼城片区公园行人入口到步行线距离_米.csv')
idx={x['id_point']:float(x['dist']) for x in d}
with tempfile.TemporaryDirectory() as t:
 fn=z('R6_gb').extract('Data/opgrsp_gb.gpkg',t)
 b=list(arcrows('R4_a860758a7b7e5a1'));prj=pr.Transformer.from_crs(4326,27700,always_xy=True);g=sh.transform(sh.from_geojson([json.dumps(x['geometry']) for x in b]),prj.transform,interleaved=False)
 meta,_,a,f=p.raw.read(fn,layer='access_point',bbox=tuple(sh.total_bounds(g)),columns=['id']);pts=sh.from_wkb(a);f=np.array([idx.get(i,-1) for i in f[0]])
 canvas('notes/Manchester',[('line',g,'#597485',.78,.67),('pts',pts[f>5],'#d55836',3.2,.96),('pts',pts[(f<=5)&(f>=0)],'#06846a',3.1,1)],(570,555))
 print('MCR',sum(f>5),sum(f>=0))
