import pandas as pd,pyproj,shapely as s,sys,zipfile,json,numpy as np
z=zipfile.ZipFile(sys.argv[1])
p=pyproj.Transformer.from_crs(4326,2154,always_xy=True)
g=s.from_geojson([json.dumps(x['geometry']) for x in json.loads(z.read('Bayonne/R6_fr_8.geojson'))['features']])
g=s.transform(g,p.transform,interleaved=False)
d=pd.read_csv(z.open(next(n for n in z.namelist() if n.startswith('R6_W44/') and n.endswith('.csv'))))
q=s.points(*p.transform(d.longitude.values,d.latitude.values))
ix,dist=s.STRtree(g).query_nearest(q,all_matches=False,return_distance=True)
print(len(g),len(d),np.median(dist),[(j,int(sum(dist<=j))) for j in [5,10,25,50,100,200,500]])
