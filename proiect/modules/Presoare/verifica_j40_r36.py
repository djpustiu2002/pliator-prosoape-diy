"""R36. F2 alternatives on the measured Y/Z sections, in mm. No cloth law."""
from simuleaza_ciclu_F2_R31 import (HERE, assignment, curves, top, top_route, last_tangent)
from shapely import Point, LineString, Polygon
from shapely.affinity import translate
from shapely.ops import substring
import json
import math
from pathlib import Path

OUT=HERE.parent.parent/'docs'
def path(floor,y,end,t):
    # Buffer once. Sample the full upper branch at <=1 mm in Y.
    roof=floor.buffer(t/2,quad_segs=40)
    n=math.ceil(abs(end-y))
    return LineString([(v,top(roof,v)) for v in (y+(end-y)*i/n for i in range(n+1))])
def assess(line,t,profile):
    gaps=[(h,line.distance(p)-t/2) for h,p in profile]
    use=next((h for h,g in gaps if g>=.15),None)
    return dict(repaus_mm=round(gaps[0][1],3),cursa_min_mm=use,
                limita_mm=round(gaps[-1][1],3),trece=use is not None)
def draw(floor,txt,bs,a,b,landing,jet,t,tend):
    def points(r):
        return " ".join(f"{x:.2f},{-y:.2f}" for x,y in r)
    def poly(roofs,col):
        return ''.join(f'<polygon points="{points(r.exterior.coords)}" fill="{col}" />' for r in roofs)
    def trace(route,width,col):
        return f'<polyline points="{points(route.coords)}" fill="none" stroke="{col}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/>'
    def surface(items,h):
        return next(v for k,v in items if k==h) if h is not None else items[-1][1]
    result=''
    for i,(r,h,left,right,name) in enumerate([(a,t,0,bs[0][1]['cursa_min_mm'],'Predare din F1'),(b,tend,bs[0][0]['cursa_min_mm'],0,'Ieșire la 50')]):
        result+=f'<g transform="translate(-1960 {740+410*i})">'
        result+=poly([floor[i]],'#466379')+poly([surface(bs[1],left),surface(bs[2],right)],'#a5c1ca')
        if i==0: result+=trace(landing,t,'#c64924')
        result+=trace(r,h,'#c64924' if not i else '#009488')
        if jet:
            y,z,target=jet
            result+=f'<circle cx="{y}" cy="{-z}" r="9" fill="#573e85"/>'
            if i:result+=f'<path d="M {y} {-z} L {target[0]} {-target[1]}" stroke="#573e85" stroke-width="3" stroke-dasharray="6 3"/>'
        result+=f'<text x="2020" y="-638">{name}</text></g>'
    return '<svg xmlns="http://www.w3.org/2000/svg" width="1670" height="854" viewBox="0 0 1670 854"><style>text{font:22px sans-serif;fill:#162f46}</style><rect width="100%" height="100%" fill="white"/><text x="60" y="34">'+txt+'</text>'+result+'<text x="60" y="823">Anvelope succesive în secțiunea Y/Z · traseu 47 → 49 la duble, 49 la simplu · ipoteze de grosime · fără validarea capturii dinamice</text></svg>'

def main():
    data=json.loads((HERE.parent/'F1/Audit_ciclu_R29.json').read_text(encoding="utf-8"))['formate']
    recs={r[0]:r for r in assignment(HERE.parent/'Transport34/R31_Date_traseu34.scad','trasee')}
    prof=curves(HERE/'R35_Traseu.scad',0)
    tube_y,tube_z=assignment(HERE/'F2_Jeturi.scad','f2_jet_axes')[1]
    od=assignment(HERE/'F2_Jeturi.scad','f2_jet_od')[1]
    out=[]
    runs=[]
    sweep=sorted((r for r in recs.values() if 2.58<=r[4]<=76.94),key=lambda r:-r[4])
    for f in data:
        B=f["B_initial_mm"]
        t=f["grosime_semipliu_ipoteza_mm"]*2
        y,z=f["canal"][-1]
        l=f['L_mm']/4
        single=f["id"]=="maini"
        t2=t if single else 2*t
        p31=prof[0]
        p32=[(h,translate(o,xoff=B)) for h,o in prof[1]]
        initial=None
        for k in ([49] if single else [47,48,49]):
            r=recs[k]
            floor=Polygon(r[2])
            right=last_tangent(r[1])[0]
            a=path(floor,y,2052.08 if single else right,t)
            advance=a.length if single else l
            a1=substring(a,0,advance)
            b=path(floor,y,2052.08,t2)
            drop=LineString(((y,z),a1.coords[0]))
            j=Point(tube_y+B,tube_z)
            g31=assess(b,t2,p31)
            g32=assess(a1,t,p32)
            item=dict(format=f['id'],B_mm=B,pozitie=k,unghi35_grade=round(r[4],3),
                      direct_SC50=k in (47,49),Z_34=round(top(floor,y),2),predare_YZ=[y,z],
                      cadere_pana_la_fibra_mm=round(drop.length,2),t6=t,t_final=t2,
                      p31=g31,p32=None if single else g32,distanta_iesire=round(b.length,2))
            jet=None
            if not single:
                target=(y,a.coords[0][1])
                angle=math.degrees(math.atan2(j.y-target[1],j.x-y))
                old_z=j.y-(j.x-y)*math.tan(math.radians(assignment(HERE/'F2_Jeturi.scad','f2_jet_down_degrees')[1]))
                item.update(avans=l,rezerva_pista=round(a.length-advance,2),
                            joc_J40_cadere=round(drop.distance(j)-od/2-t/2,3),
                            joc_J40_avans=round(a1.distance(j)-od/2-t/2,3),
                            joc_J40_iesire=round(b.distance(j)-od/2-t2/2,3),
                            unghi_la_mediana=round(angle,2),eroare_jet43_Z=round(old_z-target[1],2),
                            Z_tinta=round(target[1],3),ecranat=LineString((j,target)).intersects(floor))
                jet=(j.x,j.y,target)
            out.append(item)
            if k==47 or single:
                initial=(floor,a1,drop,g32)
            if k==49:
                ff,inc,fall,ir=initial
                sweep_rows=[]
                if not single:
                    for case in sweep:
                        strip=Polygon(case[2])
                        start=top(strip,y)+t/2
                        # Sample the six-layer envelope at every 2 mm on the upper branch.
                        env=strip.buffer(t/2,quad_segs=32)
                        line=LineString((u,top(env,u)) for u in (y+2*d for d in range(int(l/2)+1)))
                        row=dict(p=case[0],Z=round(start,3),J40=round(line.distance(j)-od/2-t/2,3),
                                 P32=round(line.distance(p32[-1][1])-t/2,3),P32_repos=round(line.distance(p32[0][1])-t/2,3))
                        sweep_rows.append(row)
                    jet=(j.x,j.y,(y,old_z))
                    assert all(v["J40"]>0 and v["P32"]>0 for v in sweep_rows)
                runs.append(dict(format=f["id"],poses=sweep_rows,pression_32=ir if not single else None,
                                 variation_Z=round(top(ff,y)-top(floor,y),2),press31=g31,
                                 jet_a_hauteur=top(floor,y)<old_z<top(floor,y)+t if not single else None,
                                 decalage_jet_Z=round(old_z-target[1],2) if not single else None))
                label=f"{f['id'].replace('_',' ').upper()}   •   " + ("34 spre −Y, fără jet" if single else f"34 spre +Y, inversare la {l:g} mm, J40 spre −Y, ieșire prin 31")
                (OUT/f"R36_F2_{f['id']}.svg").write_text(draw([ff,floor],label,((g31,ir),p31,p32),inc,b,fall,jet,t,t2),'utf8')
    assert len(out)==10
    assert all(r['p31']['trece'] for r in out if r['pozitie']==49)
    assert all(r['p32']['repaus_mm']>0 for r in out if r['pozitie']==49 and r['p32'])
    (OUT/'R36_J40.json').write_text(json.dumps(dict(candidats=out,cycle=runs),ensure_ascii=False,indent=2)+'\n','utf8')
    print([(r['format'],r['pozitie'],r['p31']['limita_mm'],r.get('unghi_la_mediana')) for r in out])
if __name__=="__main__":main()
