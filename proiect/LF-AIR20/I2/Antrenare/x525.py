"""I2 / X525: calibru şi montaj de probă, nu motor. X, t, H locale LFM-C, mm.
Referință: https://catalog.orientalmotor.com/Asset/dm-azm66mk-ps_.jpg (B1220).
Reutilizează funcțiile geometrice I1 numai în citire. Fără fişiere OEM sau I/O fizice.
"""
from pathlib import Path
from itertools import combinations, product
from math import hypot, sqrt
import sys, json
from tempfile import TemporaryDirectory
sys.dont_write_bytecode = True
import build123d as b

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parents[1] / 'I1' / 'LFM'))
import lfm as ref

X, T, FACE = 525, 60, 174
TIP, PILOT = FACE - 38, FACE - 10
PCD = 70
U = PCD / sqrt(8)
AXES = [(X+a, T+d) for a,d in product((-U,U),repeat=2)]
B, C, pos = ref.B, ref.H, b.Pos
GOLD, STEEL, ALU, BLUE, BLACK = 'c38b46','aebdc4','bdd0d6','42647a','2f404c'
STEP = D / 'X525_calibru.step'
assert (X,T)==(ref.S,ref.T) and ref.DREAPTA-X==350


def verify(v, target, tol=1e-5):
    assert abs(v-target) < tol,(v,target)
    return round(v,6)


def model(w):
    parts={}
    def add(label,shape,hexcolor):
        assert len(shape.solids())==1 and shape.is_valid and shape.volume>0,label
        p=shape.solids()[0]
        p.label, p.color = label, b.Color('#'+hexcolor)
        parts[label]=p

    # Aceleaşi găuri de bază, aceleaşi cote ale piedestalului. Limita studiului: H80.
    post=B(477,T,80,24,68,86)
    plate=B(511,T,166,92,68,8)
    plate=b.fillet(plate.edges().filter_by(b.Axis.Z), 4)
    plate-=C(X,T,165,37.02,10)
    for i,t in enumerate((38,82),1):
        post-=C(477,t,79,6,16); post-=C(477,t,150,6,17)
        plate-=C(477,t,165,6.6,10)
        add(f'Piedestal_M6x20_{i}',ref.screw(477,t,174,6,20),BLACK)
    add('Piedestal_I1',post,BLUE)

    # Calibru funcţional propriu: faţa B1220, cu un alezaj rotativ şi locaş de cap.
    # Înălţimea 14 și locaşul superior NU descriu motorul. Filete: diametru nominal.
    gauge=B(X,T,FACE,60,60,14)
    gauge=b.chamfer(gauge.edges().filter_by(b.Axis.Z), 3.5)
    gauge+=C(X,T,PILOT,37,10)
    gauge-=C(X,T,PILOT-1,12.01,26)
    gauge-=C(X,T,184,24,6)
    for i,(x,t) in enumerate(AXES,1):
        plate-=C(x,t,165,6,10)
        gauge-=C(x,t,173,5,11)
        add(f'Flansa_M5x16_{i}',pos(x,t,166)*b.Rot(X=180)*ref.screw(0,0,0,5,16),BLACK)
    add('Consola_X525',plate,ALU)
    add('Calibru_B1220_NU_motor',gauge,'278579')

    # Mandrină de control: doar segmentul H136...164 imită ieşirea reductorului.
    # Cheie rotunjită la un singur capăt (înspre reductor). Cap de reţinere propriu.
    rotor=pos(X,T,0)*b.Rot(Z=(w-700)*.6)
    shaft=C(0,0,TIP,12,184-TIP)+C(0,0,184,20,4)
    shaft-=b.extrude(pos(0,0,185)*b.RegularPolygon(3,6,major_radius=False),amount=4)
    def groove(x,width,start):
        z=TIP+25-2
        return B(x+width/2,0,start,width,4,z-start)+pos(x,0,z)*b.Rot(Y=90)*C(0,0,0,4,width)
    shaft-=groove(3.5,5,TIP-1)
    add('Arbore_calibru_D12',rotor*shaft,STEEL)
    add('Pana_4x4x25',rotor*groove(3.5,4,TIP),'b55a30')

    # Roată PROPRIE: dantura cinematică I1, nu o modificare a unei piese Gates.
    # Canal de pană, butuc Ø26 și un singur opritor pe pană, fără şurub pe cilindru.
    body=b.extrude(b.Face(ref.toothway(w,True,X)),amount=16.5,dir=(0,0,1))
    wheel=pos(0,0,131.25)*body + C(X,T,130,36,1.25)+C(X,T,147.75,36,1.25)+C(X,T,149,26,12)
    wheel-=C(X,T,129,12,33)
    wheel-=rotor*B(3.9,0,129,7.8,4,33)
    radial=rotor*pos(0,0,155)*b.Rot(Y=90)
    wheel-=radial*C(0,0,7.4,4,7)
    set_screw=C(0,0,7.5,4,5)-b.extrude(pos(0,0,10.8)*b.RegularPolygon(1,6,major_radius=False),amount=3)
    add('Roata_proba_20x5',wheel,GOLD)
    add('Opritor_proba_M4x5',radial*set_screw,BLACK)
    return parts


def vertical(p,r):
    f=[s for s in p.faces() if s.geom_type == b.GeomType.CYLINDER
       and s.radius is not None and abs(s.radius-r)<1e-6 and abs(s.axis_of_rotation.direction.Z)>.99999]
    assert f, (p.label,r)
    return f


def check(parts):
    hits={n:[] for n in parts}
    for (n,a),(m,d) in combinations(parts.items(),2):
        dist=a.distance_to(d)
        if dist>1e-6: continue
        v=0.
        overlap=a & d
        if overlap: v=sum(s.volume for s in overlap.solids())
        assert v<1e-5,(n,m,v)
        hits[n].append(m); hits[m].append(n)
    assert all(hits.values()),hits
    reached={'Piedestal_I1'}
    for _ in parts: reached.update(y for n in list(reached) for y in hits[n])
    assert set(parts)==reached
    lid,flange=parts['Consola_X525'],parts['Calibru_B1220_NU_motor']
    shaft,pulley,key=parts['Arbore_calibru_D12'],parts['Roata_proba_20x5'],parts['Pana_4x4x25']
    # Citire directă a cilindrilor și fundurilor de filet.
    def axes(p,r,expected):
        faces=vertical(p,r); assert len(faces)==len(expected)
        for x,y in expected:
            f=min(faces,key=lambda q:hypot(q.axis_of_rotation.position.X-x,q.axis_of_rotation.position.Y-y))
            ax=f.axis_of_rotation.position
            verify(hypot(ax.X-x,ax.Y-y),0)
        return faces
    fan=axes(flange,2.5,AXES)
    opening=axes(lid,3,AXES)
    axes(lid,3.3,[(477,38),(477,82)])
    for f in fan: verify(f.bounding_box().size.Z,10)
    for f in opening: verify(f.bounding_box().size.Z,8)
    pilot=axes(flange,18.5,[(X,T)])[0]
    seat=axes(lid,18.51,[(X,T)])[0]
    spindle=axes(shaft,6,[(X,T)])[0]
    shaft_bore=axes(flange,6.005,[(X,T)])[0]
    key_bore=vertical(pulley,6)[0]
    verify(hypot(key_bore.axis_of_rotation.position.X-X,key_bore.axis_of_rotation.position.Y-T),0)
    verify(lid.bounding_box().max.Z,FACE)
    verify(pilot.bounding_box().size.Z,10)
    verify(spindle.bounding_box().min.Z,136)
    verify(key.bounding_box().size.Z,25)
    verify(pulley.bounding_box().min.Z,130);verify(pulley.bounding_box().max.Z,161)
    for i in range(1,5):
        bolt=parts[f'Flansa_M5x16_{i}']
        verify(bolt.bounding_box().max.Z-FACE,8)
        verify(bolt.bounding_box().min.Z,161)
        verify(min(q.distance_to(vertical(bolt,2.5)[0]) for q in opening),.5)
    for i in range(1,3):
        bolt=parts[f'Piedestal_M6x20_{i}']
        verify(min(q.distance_to(vertical(bolt,3)[0]) for q in vertical(lid,3.3)),.3)
    # Față canal de pană, măsurată la R7,8 față de axă.
    walls=[f for f in pulley.faces() if f.geom_type==b.GeomType.PLANE and f.bounding_box().size.Z>20 and f.area>90]
    assert len(walls)==1
    verify(walls[0].distance_to(key),.3)
    # Mătura completă a roții (cilindru circumscris), inclusiv butuc şi opritor.
    sweep=C(X,T,130,36,31)
    fixed=[p for name,p in parts.items() if name.startswith(('Flansa','Piedestal','Consola','Calibru'))]
    verify(min(sweep.distance_to(p) for p in fixed),3)
    return dict(solide=len(parts),perechi=len(parts)*(len(parts)-1)//2,
                contacte=sum(map(len,hits.values()))//2,interferente=0,izolate=0,
                pas_patrat_M5=verify(abs(fan[0].axis_of_rotation.position.X-X)*2,70/sqrt(2)),
                joc_la_fund_canal=verify(walls[0].distance_to(key),.3),
                garda_cilindru_maturat=verify(min(sweep.distance_to(p) for p in fixed),3),
                joc_radial_centrare=verify(seat.distance_to(pilot),.01),
                joc_radial_arbore_in_calibru=verify(shaft_bore.distance_to(spindle),.005),
                joc_radial_arbore_in_roata_nominal=verify(key_bore.distance_to(spindle),0),
                pilot_butuc=verify(pulley.distance_to(flange),3),
                consola_butuc_3D=verify(pulley.distance_to(lid),hypot(18.51-13,5)),
                consola_butuc_axial=verify(lid.bounding_box().min.Z-pulley.bounding_box().max.Z,5),
                piedestal_roata=verify(pulley.distance_to(parts['Piedestal_I1']),18),
                fund_filet_M5=verify(fan[0].bounding_box().max.Z-parts['Flansa_M5x16_1'].bounding_box().max.Z,2),
                volum_total_mm3=round(sum(p.volume for p in parts.values()),3))


def beltcheck(parts,w):
    belt=ref.belt(w)
    pulley=parts['Roata_proba_20x5']
    assert belt.is_valid and len(belt.solids())==1
    verify(pulley.distance_to(belt),0)
    common=pulley & belt
    vol=sum(s.volume for s in common.solids()) if common else 0.
    verify(vol,0)
    shoulders=sorted(vertical(pulley,18),key=lambda f:f.bounding_box().min.Z)
    assert len(shoulders)==2
    return dict(comun_curea_roata_mm3=round(vol,6),
        joc_axial_jos=verify(belt.bounding_box().min.Z-shoulders[0].bounding_box().max.Z,.75),
        joc_axial_sus=verify(shoulders[1].bounding_box().min.Z-belt.bounding_box().max.Z,.75),
        centru_curea_de_la_varf=verify(belt.bounding_box().center().Z-parts['Arbore_calibru_D12'].bounding_box().min.Z,3.5))


def main():
    assert __debug__, 'Rulați fără -O'
    results={'cod':'AZM66MK-PS10','studiu':'calibru, nu motor; mm; axe X,t,H locale LFM-C',
             'acceptat_pentru_integrare':False}
    for w in (700,500):
        p=model(w)
        with TemporaryDirectory() as tmp:
            path=STEP if w==700 else Path(tmp)/'control.step'
            b.export_step(b.Compound(label='I2_X525_calibru_nu_motor',children=list(p.values())),path)
            readback=b.import_step(path)
            assert len(p)==len(readback.children)
            p={o.label:o for o in readback.children}
            for o in p.values(): assert o.is_valid and o.volume>0 and len(o.solids())==1
        mode='STEP recitit' if w==700 else 'STEP temporar recitit'
        print(w,mode,flush=True)
        results[str(w)]=dict(caz=mode,**check(p),**beltcheck(p,w))
        print(results[str(w)],flush=True)
    (D/'Control_X525.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__': main()
