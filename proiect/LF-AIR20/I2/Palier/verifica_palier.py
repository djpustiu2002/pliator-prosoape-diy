"""Control reproductibil al înlocuirii X875 față de STEP I1. Python fără -O."""
import sys, math, json
from tempfile import TemporaryDirectory
from itertools import combinations,product
from pathlib import Path
import numpy as np
import build123d as b
from OCP.BRepAdaptor import BRepAdaptor_Surface
sys.dont_write_bytecode=True
from palier import (D,X,T,G,RM,RG,DG,WIRE,REMOVE,MOUNT_GAP,P,make,idler,v1)


def bbox(q):
    v=q.bounding_box();return np.array([tuple(v.min),tuple(v.max)])
def eq(x,y,e=1e-5):assert np.allclose(x,y,atol=e,rtol=0),(x,y)
def read(file,prefix):
    a=b.import_step(file); parts={q.label.removeprefix(prefix):q.moved(v1.MUT.inverse()) for q in a.children}
    assert len(a.solids())==len(parts)
    return parts

def gauge(parts):
    housing,shaft,top,btm,spacer,washer,clip,*_=parts.values()
    eq(bbox(housing),[[855,26,80],[895,94,116]])
    eq(bbox(shaft),[[867.5,52.5,80.8],[882.5,67.5,149]])
    assert any(f.geom_type==b.GeomType.TORUS and abs(BRepAdaptor_Surface(f.wrapped).Torus().MajorRadius()-RG-DG/2)<1e-5 and abs(BRepAdaptor_Surface(f.wrapped).Torus().MinorRadius()-RG)<1e-5 for f in shaft.faces())
    wire=[f for f in clip.faces() if f.geom_type==b.GeomType.TORUS];assert wire
    eq([BRepAdaptor_Surface(wire[0].wrapped).Torus().MajorRadius(),BRepAdaptor_Surface(wire[0].wrapped).Torus().MinorRadius()],[RM,WIRE/2]);eq(bbox(clip)[:,2],[81.9,82.9])
    eq(shaft.distance_to(clip),0);eq(spacer.distance_to(housing),.5)
    # Cotele de reazem pe fețe normale la H, nu pe gabarite înclinate.
    def plane(q,z,r):
        for f in q.faces():
            if f.geom_type==b.GeomType.PLANE and np.allclose(bbox(f)[:,2],z,atol=1e-5,rtol=0):
                if any(e.geom_type==b.GeomType.CIRCLE and abs(e.radius-r)<1e-5 for e in f.edges()):return f
        raise ValueError((q.label,z,r))
    support=plane(shaft,112.5,7.5);eq(bbox(spacer)[:,2],[92,104.5]);eq(bbox(washer)[:,2],[82.96,84])
    for i,z in enumerate([84,104.5]):
        k=f'P875_NSK_6001DDUCM_{i}_';inside=parts[k+'Interior'];outside=parts[k+'Exterior']
        eq(bbox(outside),[[X-14,T-14,z],[X+14,T+14,z+8]])
        eq(bbox(inside)[:,2],[z,z+8]);eq(inside.distance_to(shaft),0);eq(outside.distance_to(housing),0)
        for p,r in [(inside,6),(outside,14)]:
            assert any(f.geom_type==b.GeomType.CYLINDER and abs(f.radius-r)<1e-5 for f in p.faces())
            assert any(f.geom_type==b.GeomType.TORUS and abs(BRepAdaptor_Surface(f.wrapped).Torus().MinorRadius()-.30)<1e-5 for f in p.faces())
        for j in range(1,9):
            ball=parts[k+f'Bila_{j}'];eq(ball.volume,math.pi*4.762**3/6,1.e-4)
            eq(ball.distance_to(inside),0);eq(ball.distance_to(outside),0)
        if i==0:
            eq(plane(housing,92.4,12.85).distance_to(outside),.4);eq(btm.distance_to(outside),.4)
            eq(washer.distance_to(inside),0)
        else:
            eq(plane(housing,104.5,12.85).distance_to(outside),0);eq(top.distance_to(outside),0)
            eq(support.distance_to(inside),0)
        eq(spacer.distance_to(inside),0)
    # Suprafața șaibei: H+0,2·r=84,31. Wire neîncărcat; fără elasticitate de contact.
    factor=math.hypot(1,.2);nominal=84.31-(G+.2*RM+.5*factor)
    eq(clip.distance_to(washer),nominal/factor)
    # Calibru de trecere: Ø12,2 interior la avans pe fusul Ø12; cerc de sârmă extins, înaintea destinderii.
    expanded=P(X,T,G)*b.Solid.make_torus(6.6,.5)
    eq(expanded.distance_to(washer),(84.31-G-.2*6.6)/factor-.5)
    eq(shaft.distance_to(btm),6.85);eq(top.distance_to(shaft),5.35)
    return {'joc_flotant_jos_sus_mm':[.40,.40],'joc_con_normal_mm':round(nominal/factor,6),
        'joc_con_axial_mm':round(nominal,6),'joc_pana_la_flanc_ideal_mm':round(nominal+.1*(factor-.2),6),
        'trecere_inel_deschis_calibru_mm':round(expanded.distance_to(washer),6),'fanta_montata_calcul_mm':round(MOUNT_GAP,6)}


def sweep(p,rest):
    full={**p,**rest};bb={n:bbox(q) for n,q in full.items()};contacts=[];n=solves=0
    for a,c in [*combinations(p,2),*product(p,rest)]:
        n+=1
        if np.maximum(bb[a][0]-bb[c][1],bb[c][0]-bb[a][1]).max()>.0001:continue
        solves+=1
        common=full[a].intersect(full[c]);v=sum(abs(q.volume) for q in common.solids()) if common else 0
        assert v<.0001,(a,c,v)
        if full[a].distance_to(full[c])<.0001:contacts.append([a,c])
    pairs=[(a,c) for a,c in contacts if c not in rest]
    assert {k for pair in pairs for k in pair}==set(p)
    ext=[pair for pair in contacts if pair[1] in rest]
    assert {k for _,k in ext}=={'Traversa','Saiba_blocare_0','Saiba_blocare_1','Intinzator','Roata_875','Fix_875_0','Fix_875_1'},ext
    return dict(perechi=n,interne=len(p)*(len(p)-1)//2,candidate_BRep=solves,contacte_interne=len(pairs),contacte_externe=ext,interferente=0,izolate=0)


def test(w):
    src={n:q for n,q,_ in make(w)}
    if w==700:p=read(D/'Palier_700.step','LFM_I2_')
    else:
        with TemporaryDirectory(dir=D) as td:
            tmp=Path(td)/'W500.step';items=[]
            for n,q in src.items():
                moved=q.moved(v1.MUT);moved.label='LFM_I2_'+n;items.append(moved)
            assert b.export_step(b.Compound(children=items),tmp);p=read(tmp,'LFM_I2_')
    assert list(src)==list(p) and len(p)==35
    for n,q in p.items():
        assert q.is_valid and q.volume>0,n
        eq(bbox(q),bbox(src[n]),.0003);eq(q.volume,src[n].volume,.001)
    info=gauge(p)
    old=read(v1.D/f'LFM_{w}.step','LFM_I1_'); assert len(old)==141
    for k in REMOVE:del old[k]
    # Levierul de integrare: mecanism I1 → apel idler() cu găurire neschimbată.
    rows={};blank=v1.B(700,-11.5,68,870,223,12)
    same=idler(blank,lambda n,q,c:rows.update({n:q}),w)
    eq(same.volume,v1.idler(blank,lambda *args:None,w).volume)
    for k,q in rows.items():eq(q.volume,(p if k in p else old)[k].volume,.001)
    print('W',w,'solide OK, test perechi',flush=True)
    info.update(sweep(p,old));housing=p['Palier_tensionare'];shaft=p['Ax_liber'];pulley=old['Roata_875']
    eq(shaft.distance_to(old['Traversa']),.8);eq(bbox(pulley)[0,2]-bbox(housing)[1,2],2);eq(housing.distance_to(pulley),math.hypot(4.5,2))
    eq(bbox(old['Curea_160'])[:,2],[132,147]);eq(bbox(pulley)[:,2],[118,149]);eq(pulley.distance_to(old['Curea_160']),0)
    for dt in [-25,25]:
        tool=v1.H(X,T+dt,120,10,50);eq(tool.distance_to(pulley),2)
    for dx in [-8,-2,0,2]:
        h=P(dx,0,0)*housing
        for i in [0,1]:
            eq(h.distance_to(old[f'Blocare_{i}']),.3);eq(h.distance_to(old[f'Saiba_blocare_{i}']),0)
        eq(h.distance_to(old['Ancora']),11-dx);eq(h.distance_to(old['Sina_1']),15+dx)
        if dx>=-2:
            tie=old['Intinzator'];eq(tie.distance_to(P(dx,0,0)*p['P875_Distantier']),3.5-dx)
    info.update(retragere_fara_tirant_mm=8,ghidaj_la_retragere_mm=7,cheie_D10_la_roata_mm=2,
                joc_radial_blocare_mm=.30,angajare_tirant_la_dx_minus2_0_plus2_mm=[7,9,11])
    return info

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Fără -O')
    report={'unitati':'mm','baza':'I1/LFM, comparație numai perechi care implică palierul X875',
        'elimina_I1':['LFM_I1_'+n for n in REMOVE], 'introdu_I2':['LFM_I2_'+n for n,q,c in make()],
        'cazuri':{str(w):test(w) for w in (700,500)}}
    (D/'Verificari.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('OK')
