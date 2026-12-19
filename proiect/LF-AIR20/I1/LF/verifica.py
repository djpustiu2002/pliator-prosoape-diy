"""Verificări independente la reimportul STEP și GLB; rulați fără -O."""
from itertools import combinations
import json, sys
import build123d as b
import numpy as np
import trimesh as tr
from profil import *


def scene(path):
    s=tr.load_scene(str(path))
    out={}
    for n in s.graph.nodes_geometry:
        t,g=s.graph[n]
        m=s.geometry[g].copy().apply_transform(t)
        m.vertices=local(m.vertices@GL*1000)
        out[n]=m
    return out


def box(v): return np.array([v.min(axis=0),v.max(axis=0)])


def delta(a,b):
    # Pozitiv = există o separare pe cel puțin o axă; negativ = AABB se întrepătrund.
    return float(np.max(np.maximum(a[0]-b[1],b[0]-a[1])))


def near(a,b,tol=.001):
    assert np.allclose(a,b,atol=tol,rtol=0),(a,b)


def holes(p,diameter,xy):
    values=[list(f.axis_of_rotation.position)[:2] for f in p.faces()
            if f.geom_type==b.GeomType.CYLINDER and abs(2*f.radius-diameter)<1e-5
            and abs(f.axis_of_rotation.direction.Z)>.9999]
    assert len(values)==len(xy)
    for pair in xy: assert min(np.linalg.norm(np.subtract(v,pair)) for v in values)<.001


def verify():
    old=scene(BASE)
    glb=scene(OUT/'overlay.glb')
    meta=json.loads((OUT/'overlay.json').read_text(encoding='utf-8'))
    assert len(old)==1165 and len(glb)==len(meta['add_nodes'])==19
    assert len(meta['remove_nodes'])==13 and set(glb)==set(meta['add_nodes'])
    assert not set(old).intersection(glb)
    for n in meta['remove_nodes']: del old[n]
    assert not any(k.startswith(('LF_Sablon','LF_Bloc','LF_Punte')) for k in old)
    assert all(n.startswith('LF_I1_') and m.is_volume for n,m in glb.items())
    obs={k:m.bounds for k,m in old.items()}
    for name,x in [('LF_S700',498),('LF_D700',902)]:
        near(obs[name][:,[0,2]],[[x-10,-8],[x+10,12]])
    belts=[obs[n] for n in old if n.startswith('Comuna_19_')]
    assert len(belts)==8
    for a in belts: near(a[1,2],0.)
    report={'baza':len(old)+len(meta['remove_nodes']),'ramase':len(old),'adaugate':len(glb),
            'panta_grade':round(float(np.degrees(A)),8),'cazuri':{}}
    for w in FORMATS:
        asm=b.import_step(OUT/f'LF_{w}.step')
        parts={p.label:p for p in asm.children}
        assert len(asm.solids())==len(parts)==len(glb) and set(parts)==set(glb)
        assert all(p.is_valid and p.volume>0. for p in parts.values())
        loc={n:p.moved((b.Pos(*ORIGIN)*b.Rot(X=np.degrees(A))).inverse()) for n,p in parts.items()}
        bounds={n:np.array([list(p.bounding_box().min),list(p.bounding_box().max)]) for n,p in loc.items()}
        if w==700:
            for n,p in parts.items():
                near(bounds[n],glb[n].bounds,.02)
                near(p.volume,glb[n].volume,p.volume*.003)
        beam='LF_I1_Punte'
        near(bounds[beam],[[265.,-445.,68.],[1135.,-371.,78.]])
        row=[(x,CENTER+s) for size in FORMATS for x in centers(size).values() for s in M6]
        holes(loc[beam],6.6,row)
        holes(loc[beam],5.02,[(x+PIN,y) for x,y in row])
        # Filtrare prin limite, apoi verificarea contactelor interne pe solide.
        contacts=[]
        for i,j in combinations(parts,2):
            if delta(bounds[i],bounds[j])>.001: continue
            p,q=loc[i],loc[j]
            common=p.intersect(q)
            vol=0. if common is None else sum(abs(s.volume) for s in common.solids())
            assert vol<.0001,(i,j,vol)
            if p.distance_to(q)<1e-5: contacts.append((i,j))
        assert len(contacts)==30 and {v for c in contacts for v in c}==set(parts)
        # Comparație cu toate obiectele păstrate din C380-M în reperul benzii.
        joins=[]
        for i,a in bounds.items():
            for j,ob in obs.items():
                gap=delta(a,ob)
                if gap>.001: continue
                assert gap>=-.001 and i==beam and j.startswith('LF_Stalp_'),(i,j,gap)
                joins.append(j)
        assert sorted(joins)==['LF_Stalp_-1','LF_Stalp_1']
        for side,x in centers(w).items():
            suf='LF_I1_'+side+'_'
            p=suf+'Patina'
            near(bounds[p],[[x-B/2,START,RUN],[x+B/2,END,MOUTH+T]],.015)
            radii=[f.radius for f in loc[p].faces() if f.geom_type==b.GeomType.CYLINDER]
            for r in [radius(NECK-START,MOUTH-FIX),radius(FLAT-BEND,FIX-RUN)]:
                for dr in (-T/2,T/2): assert sum(abs(v-r-dr)<1e-5 for v in radii)==2
            assert sum(abs(v-TIP)<1e-5 for v in radii)==4
            assert any(abs(v-EDGE)<1e-5 for v in radii)
            pattern=[(x+dx,CENTER+ds) for dx in M4 for ds in M4]
            holes(loc[p],4.5,pattern)
            holes(loc[suf+'Talpa'],4.,pattern)
            holes(loc[suf+'Bloc'],4.5,pattern)
            holes(loc[suf+'Bloc'],8.5,pattern)
            holes(loc[suf+'Bloc'],6.,[(x,CENTER+s) for s in M6])
            holes(loc[suf+'Bloc'],5.02,[(x+PIN,CENTER+s) for s in (-21,20.5,21.5)])
            near(bounds[suf+'Talpa'][0,2],20.)
            for idx in range(1,5): near(loc[p].distance_to(loc[suf+'M4_'+str(idx)]),.25)
            near(loc[suf+'Bloc'].distance_to(loc[suf+'Talpa']),T)
            # Distanță între corpul liber și fața superioară continuă comună a benzilor.
            coverage=sum(max(0,min(x+B/2,a[1,0])-max(x-B/2,a[0,0])) for a in belts)
            near(coverage,B-6)
        gap=loc['LF_I1_S_Patina'].distance_to(loc['LF_I1_D_Patina'])
        near(gap,w/3-10-2*B)
        opening=gap+2*B
        sep=centers(w)['S']-B/2-obs['LF_S700'][1,0]
        near(sep,obs['LF_D700'][0,0]-centers(w)['D']-B/2)
        report['cazuri'][str(w)]=dict(solide=len(parts),contacte_STEP=len(contacts),
            perechi_interne=len(parts)*(len(parts)-1)//2,perechi_cu_baza=len(old)*len(parts),
            contacte_baza=sorted(joins),suprapuneri_nedorite=0,
            g_mm=round(opening,5),intre_patine_mm=round(gap,5),lateral_DUO_mm=round(float(sep),3),
            acoperire_benzi_mm=round(float(coverage),3),h_liber_mm=round(float(bounds[p][0,2]),3),
            volum_patina_mm3=round(loc[p].volume,2))
    # Învelopă conservatoare: sculele și deformarea reală nu sunt incluse.
    # Întâi se extrag M6; cartuș rigid susținut, coborâre h−1. Translație s+150, ridicare h+110.
    # Include și schimbarea W, atât timp cât patina e susținută în forma liberă.
    ext=np.array([[centers(700)['S']-B/2,START,RUN-1],
                  [centers(700)['D']+B/2,END+150,180]])
    assert START+150>bounds[beam][1,1]+10 and RUN>1
    assert min(delta(ext,bb) for bb in obs.values())>3.99
    assert bounds['LF_I1_S_Bloc'][1,2]-1<bounds[beam][0,2]-.99
    report['service']=dict(volum_limita_X_s_h_mm=ext.tolist(),
        separare_minima_fata_de_baza_mm=round(min(delta(ext,bb) for bb in obs.values()),3),
        rezerva_dupa_translatie_mm=round(float(START+150-bounds[beam][1,1]),3))
    return report


if __name__=='__main__':
    r=verify(); print(json.dumps(r,indent=2,ensure_ascii=False))
    path=OUT/'verificari.json'
    if '--check' in sys.argv: assert json.loads(path.read_text(encoding='utf-8'))==r
    else: path.write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
