"""Regresie E50. Se citesc exporturile reale și vecinii nemodificați, nu starea din generator.
Cu --check nu se scriu fișiere. Valorile geometrice din raport sunt rotunjite la 0,001 mm.
"""
from functools import lru_cache
import csv
import io
import json
import math
import sys
from pathlib import Path

import build123d as b
import manifold3d as mf
import numpy as np
import trimesh as tr
from shapely.ops import polygonize
from shapely.geometry import LineString, MultiLineString, Polygon
from e50 import D, P, M, N, T, R, Z, X, W, SENS, B, REMOVE, PREFIX, slot

REF = D.parents[1]
BASE = REF/'mese'/'Mese_C380.glb'
SCAD = REF.parent/'modules'/'Transport34'/'R31_Date_traseu34.scad'
BANDA = '34 · banda 01'
ROLA = '34 · role 01'

def out(file, data):
    if file.endswith('.csv'):
        s=io.StringIO(newline='')
        w=csv.DictWriter(s,fieldnames=list(data[0]),delimiter=';',lineterminator='\n')
        w.writeheader(); w.writerows(data); text=s.getvalue()
    else: text=json.dumps(data,ensure_ascii=False,indent=2)+'\n'
    f=D/file
    if '--check' in sys.argv:
        if f.read_text(encoding='utf-8-sig') != text: raise ValueError('Regenerare necesară: '+file)
    else: f.write_text(text,encoding='utf-8-sig' if file.endswith('.csv') else 'utf-8')

def r(x): return round(float(x),3)
def fam(name): return int(name[len(PREFIX):len(PREFIX)+2])
def mm(path):
    scene=tr.load(str(path),force='scene',process=False)
    result={}
    for n in scene.graph.nodes_geometry:
        mat,key=scene.graph[n]
        m=scene.geometry[key].copy().apply_transform(mat)
        m.vertices=m.vertices[:,[0,2,1]]*[1000,-1000,1000]
        result[n]=m
    return result

def read():
    manifest=json.loads((D/'overlay.json').read_text(encoding='utf-8'))
    base,new=mm(BASE),mm(D/'overlay.glb')
    assert len(base)==1165 and manifest['remove_nodes']==REMOVE
    for n in REMOVE: del base[n]
    step=b.import_step(D/'E50.step')
    shapes={s.label:s for s in step.children}
    assert len(shapes)==len(step.solids())==len(new)==len(manifest['add_nodes'])==86
    assert set(new)==set(shapes)==set(manifest['add_nodes']) and set(new).isdisjoint(base)
    with (D/'BOM.csv').open(encoding='utf-8-sig') as f:
        rows=[p for p in csv.DictReader(f,delimiter=';') if p['Cod']!='R']
        assert sum(int(p['Buc']) for p in rows)==len(new)
        assert all(set(p['Noduri'].split(', '))=={n for n in new if fam(n)==int(p['Cod'])} for p in rows)
    with (D/'Piese.csv').open(encoding='utf-8-sig') as f:
        tbl={p['Nod']:p for p in csv.DictReader(f,delimiter=';')}
    assert set(tbl)==set(shapes)
    delta=[]
    for n,s in shapes.items():
        assert n.startswith(PREFIX) and s.is_valid and s.volume>0 and len(s.solids())==1,n
        bb=s.bounding_box(); bounds=np.array([tuple(bb.min),tuple(bb.max)])
        assert abs(s.volume-float(tbl[n]['V_mm3_anvelopa']))<.001
        assert np.max(abs(bounds.flatten()-[float(tbl[n][k]) for k in ('Xmin','Ymin','Zmin','Xmax','Ymax','Zmax')]))<.001
        m=new[n]; assert m.is_volume and (m.area_faces>0).all() and abs(m.volume/s.volume-1)<.003,n
        delta.append(abs(bounds-m.bounds).max())
    assert max(delta)<.015
    a=step.bounding_box(); assert np.allclose([tuple(a.min),tuple(a.max)],[[359,1000,0],[1121,1644,650]],atol=.001)
    return shapes,base,new,r(max(delta))


def pair(s,t):
    overlap=s&t
    return sum(x.volume for x in overlap.solids()) if overlap else 0.

def adjust(shapes,d):
    cur=shapes.copy()
    for key,s in shapes.items():
        if fam(key)==1 and d:
            def wrap(rad,extra): return slot(X-W/2-extra,X+W/2+extra,(M+d+N)/2,Z,(N-M-d)/2,rad)
            cur[key]=wrap(R+T,0)-wrap(R,1)
        if fam(key) in (8,10,12,13) or 'Motor' in key:
            cur[key]=s.moved(b.Pos(0,d,0))
    bbs=[]; contacts=[]; tested=0
    for key,s in cur.items():
        bb=s.bounding_box(); lo,hi=np.array(tuple(bb.min)),np.array(tuple(bb.max))
        for k,t,l,h in bbs:
            dep=np.minimum(hi,h)-np.maximum(lo,l)
            if min(dep)<-1e-5: continue
            gap=s.distance_to(t)
            if gap<1e-5:
                contacts.append((key,k))
                if min(dep)>1e-5:
                    tested+=1; assert pair(s,t)<.001,(d,key,k)
        bbs.append((key,s,lo,hi))
    reached={next(iter(cur))}
    for _ in range(len(cur)):
        for i,j in contacts:
            if i in reached or j in reached: reached.update([i,j])
    assert reached==set(cur) and len(contacts)==142,(d,len(contacts),set(cur)-reached)
    def dist(code,other):
        return r(min(s.distance_to(t) for i,s in cur.items() for j,t in cur.items() if fam(i)==code and fam(j)==other))
    checks={'deplasare_Y':d,'perechi':len(cur)*(len(cur)-1)//2,'booleene':tested,'contacte':len(contacts),
            'intersectii_peste_0_001_mm3':0,'nelegate':0,'dist_axe':N-M-d,'L_neutra':r(2*(N-M-d)+math.pi*(2*R+T)),
            'banda_punte':dist(1,14),'banda_pat':dist(1,16),'arbore_obraz':dist(4,7),'pat_senzor':dist(16,19),
            'motor_senzor':dist(12,19),'sanie_senzor':dist(8,19),'banda_obraz':dist(1,7),'nervura_banda':dist(17,1)}
    assert 3.9<checks['banda_punte']<4 and checks['banda_pat']==0 and checks['arbore_obraz']==2
    assert checks['sanie_senzor']>1.5 and checks['motor_senzor']>1.5 and checks['pat_senzor']>=1.2
    # Câmp liber între fețele active; fascicul de probă Ø2, axă X.
    for y in SENS:
        beam=b.Solid.make_cylinder(1,407.8,b.Plane(origin=(496.1,y,B),z_dir=(1,0,0)))
        assert min(beam.distance_to(s) for k,s in cur.items() if fam(k)!=19)>4.9
    # Volum de control pentru un nas aval ipotetic. NU face parte din CAD.
    # Poziția receptorului urmărește reglajul de montaj (nu se comandă în ciclu).
    yc=M+d-37
    reserve=(b.Solid.make_cylinder(12.2,410,b.Plane(origin=(495,yc,576.8),z_dir=(1,0,0)))
             + b.Solid.make_box(410,yc-900,69,b.Plane(origin=(495,900,520))))
    checks['Y_nas_receptor_propusa']=yc
    checks['garda_receptor_repozitionat']=r(min(reserve.distance_to(t) for t in cur.values()))
    assert abs(checks['garda_receptor_repozitionat']-4.455)<.005
    checks['joc_semnat_receptor_fix_Y1012']=r(math.hypot(M+d-1012,8)-33.4)
    return checks


@lru_cache(maxsize=512)
def solid(m):
    raw=mf.Mesh(np.array(m.vertices,dtype=np.float32,order='C'),np.array(m.faces,dtype=np.uint32,order='C'))
    raw.merge(); h=mf.Manifold(raw)
    assert h.status()==mf.Error.NoError and not h.is_empty()
    return h

def cm(m):
    c=tr.collision.CollisionManager(); c.add_object('m',m); return c

def gap(a,b):
    """Limită inferioară: distanța euclidiană între cutiile aliniate la axe (mm)."""
    return np.linalg.norm(np.maximum(0,np.maximum(a[0]-b[...,1,:],b[...,0,:]-a[1])),axis=-1)

def external(base,new):
    # Toată mașina C380-M. Sunt admise numai contactele prevăzute la tălpi.
    ext=list(base); bb=np.array([base[k].bounds for k in ext]); near=[]; meets=[]; tested=0
    matrix=np.array([gap(m.bounds,bb) for m in new.values()]); cache={}
    for i,(n,m) in enumerate(new.items()):
        manager=cm(m)
        for j in np.where(matrix[i]<6)[0]:
            k=ext[j]; obs=base[k]; distance=manager.min_distance_single(obs)
            cache[n,k]=distance
            if distance<6: near.append([n,k,r(distance)])
            if matrix[i,j]<.001:
                clash=solid(m)^solid(obs); tested+=1
                assert clash.status()==mf.Error.NoError and clash.volume()<.001,(n,k,clash.volume())
            if distance<.001:
                assert fam(n)==21 and (k.endswith('_M8') or k=='Lonjeroane fixe și suporturi 34 01'),(n,k)
                meets.append((n,k))
    assert len(meets)==6
    assert set(k for n,k in meets if k.endswith('_M8'))=={f'Evac_{x}_{y}_M8' for x in (395,1005) for y in (1524,1595)}
    for n,k in meets:
        if k.endswith('_M8'):
            q=base[k].bounds; x,y=map(int,k.split('_')[1:3])
            assert np.allclose(q.mean(axis=0)[:2],[x,y],atol=.001) and abs(q[1,2]-121)<.001
    def closest(label,ids,names):
        keys=list(new);best=(float('inf'),'','')
        candidates=sorted((matrix[i,j],keys[i],ext[j]) for i in range(len(keys)) if fam(keys[i]) in ids for j in names)
        for bound,n,k in candidates:
            if bound>=best[0]: break
            if (n,k) not in cache: cache[n,k]=cm(new[n]).min_distance_single(base[k])
            best=min(best,(cache[n,k],n,k))
        assert best[0]>0
        return [label,r(best[0]),best[1],best[2]]
    scope=list(range(1,21))
    rows=[]
    for label,families,starts in [
        ('Bandă E50 / benzi 34',[1],(BANDA,)),('Punte / benzi 34',[14],(BANDA,)),('Punte / tambur 34',[14],(ROLA,)),
        ('Casetă / transportor 34',scope,('34 ·',)),('E50 / pereți 34',range(1,30),('34 · pereti',)),
        ('E50 / acționare 34',range(1,30),('T34_', 'M34 ·','Capac34_')),('E50 / 31B',scope,('P31B_','Banda_P31B_')),
        ('E50 / 31A',scope,('P31A_','Banda_P31A_')),('E50 / 19',scope,('Comuna_19_',)),
        ('E50 / structură LF',scope,('LF_',)),('E50 / cadru',scope,('Cadru și racorduri',)),
        ('Acționare E50 / ansamblu',[12],('',))]:
        rows.append(closest(label,families,[j for j,k in enumerate(ext) if k.startswith(starts)]))
    assert min(z[1] for z in rows)>3
    return dict(perechi=int(matrix.size),teste_booleene=tested,contacte=len(meets),intersectii_peste_0_001_mm3=0,
                jocuri_minime_mm=rows,sub_6_mm=sorted(near))


def service(base,new):
    # Corpul fiecărei piese în mișcare este inclus în înfășurătoarea convexă a capetelor.
    # Extinderea se face pe rând; nu se apropie drumul prin câteva posturi izolate.
    moving={k:m for k,m in new.items() if fam(k)<=20}
    fixed={**base,**{k:m for k,m in new.items() if fam(k)>20 and fam(k)!=24}}
    keys=list(fixed); bounds=np.array([o.bounds for o in fixed.values()]); p=np.zeros(3); record=[]
    for rank,inc in enumerate(([0,0,12],[0,-250,0],[1200,0,0])):
        q=p+inc; count=0; dmin=12.
        for n,m in moving.items():
            lo=np.minimum(m.bounds[0]+p,m.bounds[0]+q);hi=np.maximum(m.bounds[1]+p,m.bounds[1]+q)
            js=np.where(gap(np.array([lo,hi]),bounds)<12)[0]
            if not len(js):continue
            hull=tr.convex.convex_hull(np.vstack((m.vertices+p,m.vertices+q)))
            assert hull.is_volume
            manager=cm(hull)
            for j in js:
                k=keys[j]; other=fixed[k]
                # Decolare +Z: toate reazemele fixe se termină la Z504, baza corpului este la Z504.
                if rank==0 and k in new:
                    assert other.bounds[1,2]<504.001 and lo[2]>503.999
                    continue
                count+=1; dist=manager.min_distance_single(other)
                assert dist>1,(rank,n,k,dist)
                if gap(hull.bounds,other.bounds)<.01:
                    test=solid(hull)^solid(other)
                    assert test.status()==mf.Error.NoError and test.volume()<.001,(rank,n,k)
                dmin=min(dmin,dist)
        p=q; record.append(dict(pas_XYZ=inc,solide_mobile=len(moving),perechi_apropiate=count,
                                  limita_inferioara_plafonata_la_12=r(dmin)))
    # Acces drept la cele opt capete M8 ale casetei: sculă cilindrică, fără mâna operatorului.
    fixed={**base,**{k:m for k,m in new.items() if fam(k)!=24}}
    bb=np.array([o.bounds for o in fixed.values()]); names=list(fixed); dt=[]
    for k,m in new.items():
        if fam(k)!=24: continue
        x,y=m.bounds.mean(axis=0)[:2]
        tool=tr.creation.cylinder(radius=9,height=160,sections=96).apply_translation([x,y,404])
        man=cm(tool); d=min([15]+[man.min_distance_single(fixed[names[j]]) for j in np.where(gap(tool.bounds,bb)<15)[0]])
        assert d>1.9,(k,d); dt.append(d)
    assert len(dt)==8
    return dict(cursa=record,acces_scula_18x160_min=r(min(dt)))


def section(m):
    return MultiLineString(list(tr.intersections.mesh_plane(m,(1,0,0),(X,0,0))[:,:,1:]))


def transfer(base,new):
    a=section(base[BANDA]); b0=section(new[PREFIX+'01_Covor']); c=section(new[PREFIX+'14_Punte'])
    y=P['Y_tangenta_34']
    def z(yy): return a.intersection(LineString([(yy,410),(yy,640)])).bounds[3]
    z0=z(y); slope=(z(y+50)-z0)/50
    assert abs(z0-590.664)<.01 and abs(slope+.2768)<.001
    yL,zL,yR,zR=c.bounds
    assert np.allclose(c.bounds,[1624,582.5,1644,590.5],atol=.001,rtol=0)
    assert a.distance(c)>3 and b0.distance(c)>3 and b0.distance(a)>3
    raw=next(line for line in SCAD.read_text(encoding='utf-8').splitlines() if line.startswith('trasee='))
    rows=[]
    for pose,axes,outline,*_ in json.loads(raw.split('=',1)[1].rstrip(';')):
        band=Polygon([(u-380,v) for u,v in outline]); assert band.is_valid
        yc,zc,rad=axes[0]; yc-=380
        assert abs(yc-1663.975)<.001 and abs(zc-561.353)<.001
        assert abs(band.distance(c)-a.distance(c))<.03 and abs(band.distance(b0)-a.distance(b0))<.03
        rows.append(dict(pozitie=pose,Y_34_1=r(yc),Z_34_1=r(zc),R_tambur=r(rad),
                         punte_benzi_34=r(c.distance(band)),banda_E50_benzi_34=r(b0.distance(band))))
    assert len(rows)==9
    out('Pozitii34.csv',rows)
    # I în jurul axei orizontale prin centrul secțiunii reale a punții.
    prof,=polygonize(c); u,v=np.asarray(prof.exterior.coords).T.copy()
    u-=prof.centroid.x;v-=prof.centroid.y
    I=abs(((u[:-1]*v[1:]-u[1:]*v[:-1])*(v[1:]**2+v[1:]*v[:-1]+v[:-1]**2)).sum()/12)
    q=prof.area*7900e-9*9.81; L=438; E=190000
    return dict(A_punte=r(prof.area),I_punte_mm4=r(I),sageata_proprie=r(5*q*L**4/(384*E*I)),
                sageata_10N=r(10*L**3/(48*E*I)),Y_tangenta=y,Z_tangenta=r(z0),panta=r(slope),Z_crestet_34=r(a.bounds[3]),
                Z_punte=r(zR),Z_banda_E50=r(b0.bounds[3]),Y_liber_la_punte=r(y-yR),
                Y_punte=r(yR-yL),Y_liber_la_E50=r(yL-N),Y_tangente=r(y-N),
                rezerva_sub_tangenta=r(z0+(yR-y)*slope-zR),rost_34_punte=r(a.distance(c)),
                rost_E50_punte=r(b0.distance(c)),rost_benzi=r(a.distance(b0)))


def proces():
    v=P['v_nominal']; acc=P['a_nominal']; lag=P['latenta_studiu_s']; Lpitch=math.pi*(2*R+T)
    with (REF/'aval/Acoperire.csv').open(encoding='utf-8-sig') as f:
        p31={int(p['W']):float(p['dist_31B_50']) for p in csv.DictReader(f,delimiter=';')}
    rows=[]
    for w,l,fold in [(500,900,2),(700,1400,4)]:
        for gram in (500,600):
            length=l/fold; mass=w*l*gram/1e9
            for vel in (v,200,500):
                err=P['Y_tangenta_34']-N; dist=P['Y_tangenta_34']-P['Y_confirmare_aval_propusa']
                rows.append(dict(W=w,L=l,g_m2=gram,v_mm_s=vel,m_kg=r(mass),L_pliat=length,rezerva_X=r((W-w/3)/2),
                                 rezerva_31B_la_punte=r(length-p31[w]-(P['Y_tangenta_34']-1644)),
                                 rezerva_31B_la_E50=r(length-p31[w]-err),contact_simultan_Y=r(length-err),
                                 deriva_1pct=r(.01*(length-err)),n_rpm=r(60*vel/Lpitch),oprire=r(vel*lag+vel**2/(2*acc)),
                                 t_intre_senzori_s=r((SENS[0]-SENS[1])/vel),t_ocupare_s=r(length/vel),
                                 t_front_tangenta_coada_aval_s=r((dist+length)/vel),
                                 F_acc_textil_N=r(mass*acc/1000)))
    out('Scenarii.csv',rows)


def run():
    if not __debug__: raise ValueError('Nu folosi opțiunea -O: sunt necesare aserțiunile.')
    shapes,base,new,delta=read()
    report=dict(baza=len(base)+len(REMOVE),scoase=REMOVE,pastrate=len(base),adaugate=len(new),
                abatere_max_contur_AABB_STEP_GLB=delta,reglaje=[adjust(shapes,d) for d in (0,*P['reglaj_Y_motor'])],
                montaj=external(base,new),sectiune_X700=transfer(base,new),service=service(base,new))
    proces(); out('Verificari.json',report)
    print('E50: verificări trecute,',len(new),'solide,',len(base),'noduri de referință,',report['sectiune_X700'])

if __name__=='__main__': run()
