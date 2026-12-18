"""Projection conservative of moving KFL bodies within belt footprint, 57 states."""
import csv
from pathlib import Path
from shapely.geometry import MultiPoint,Point
from shapely.affinity import translate,rotate
from simplificare import FLOOR,band,output,m,Polygon
import trimesh
D=Path(__file__).resolve().parent
def run():
    source=D.parents[1]/'build/catalog_asahi/KFL004-corp.stl'
    flange=MultiPoint(trimesh.load(source).vertices[:,:2]).convex_hull
    for i in (-1,1):
        flange=flange.union(Point(i*35.5,0).buffer(8.02))
    flange=flange.convex_hull
    values=[]
    for r in csv.DictReader((D/'Brate.csv').open(encoding='utf-8-sig'),delimiter=';'):
        c=r['presor']; b=int(r['B']);p=int(r['pozitie'])
        a=m.degrees(m.atan2(float(r['Z_mobil'])-float(r['Z_pivot']),float(r['Y_mobil'])-float(r['Y_pivot'])))
        f=Polygon(band('20' if c=='32' else '19',b if c=='32' else 0).exterior)
        for j,key in enumerate(('pivot','mobil')):
            off={'31A':(-80,-34),'31B':(0,-37),'32':(0,25)}[c][j]
            x,y=float(r['Y_'+key])+380,float(r['Z_'+key])
            g=translate(rotate(flange,a+off,origin=(0,0)),x,y)
            values.append(dict(P=c,ax=key,B=b,p=p,t=r['grosime'],faza=off,
                      joc_F1=g.distance(f),joc_34=g.distance(FLOOR[p]),joc_J40=g.distance(Point(2955+b,547))-6))
    output('Lagare_mobile',values)
    for k in ['joc_F1','joc_34','joc_J40']:
        print(k,min(v[k] for v in values))
    assert len(values)==114 and all(min(v[k] for k in ('joc_F1','joc_34','joc_J40'))>0 for v in values)
if __name__=='__main__':run()
