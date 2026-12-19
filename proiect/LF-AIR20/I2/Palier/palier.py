"""C380-I2 | palier X875. Import direct în model_i2.make(w,idler=palier.idler).
make(w) -> [(nume fără prefix, solid în X/t/H, culoare fără #), ...].
Proiect de montaj, nu interne de fabricație. Convenții și date producători: README.md.
"""
import math, sys
from pathlib import Path
from functools import lru_cache
from copy import deepcopy
import build123d as b

sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]/'I1'/'LFM'))
import lfm as v1

NSK='https://www.nsk.com/engineering/products/bearings/ball-bearings/deep-groove-ball-bearings/single-row-deep-groove-ball-bearings/6001dducm-apn.html'
ROTOR='https://www.rotorclip.com/product/crs-12/'
X,T=875,60
REMOVE=('Rulment_liber_0','Rulment_liber_1','Ax_liber','Inel_ax','Palier_tensionare')
ID,OD,WIDTH,EDGE,NB,DW=12,28,8,.30,8,4.762
B0,B1=84.,104.5                     # baze ale celor doi rulmenți
G,WIRE,DF,GAP,DG,RG=82.4,1.,10.6,3.,11.,.60
RF=(DF+WIRE)/2; RM=(DG+WIRE)/2
# Capete paralele: lungimea fibrei neutre păstrată la trecerea Ø10,6 -> Ø11.
ARC=RF*(2*math.pi-2*math.asin(GAP/(2*RF)))
MOUNT_GAP=2*RM*math.sin((2*math.pi-ARC/RM)/2)
P=b.Pos

def disc(d,z0,z1):return P(0,0,z0)*b.Solid.make_cylinder(d/2,z1-z0)

def section(*pts):
    """Profil axial în (rază,H), rotit complet."""
    return b.Solid.revolve(b.Face(b.Wire.make_polygon([(x,0,z) for x,z in pts],close=True)),360,b.Axis.Z)

def ring(d1,d2,z0,z1):return disc(d1,z0,z1)-disc(d2,z0-1,z1+1)

def round_edge(a,r,h,rr):
    e=[v for v in a.edges() if v.geom_type==b.GeomType.CIRCLE and abs(v.radius-r)<1.e-6 and min(abs(v.center().Z-z) for z in h)<1.e-6]
    assert len(e)==len(h),(len(e),r,h)
    return b.fillet(e,rr)

def ball(r):
    # Trei fețe pe aceeași sferă analitică: poli în afara peticelor pentru plase GLB valide.
    belt=b.Solid.make_sphere(r).intersect(b.Box(6,6,3))[0]
    cap=(b.Rot(Y=90)*b.Solid.make_sphere(r)).intersect(P(0,0,3)*b.Box(6,6,3))[0]
    faces=[f for q in (belt,cap,cap.mirror(b.Plane.XY)) for f in q.faces() if f.geom_type==b.GeomType.SPHERE]
    return b.Solid(b.Shell(faces))

@lru_cache(None)
def bearing():
    """NSK 6001DDUCM, plan median H0. Interne illustrative cf. secțiunii DDU.
    Cote de contact d/D/B, r min., tip, Z și Dw conform paginii NSK. Fără joc intern desenat.
    """
    R=DW/2; PCD=(ID+OD)/2; race=2.50
    inn=section((6,-4),(8.18,-4),(8.18,-3.7),(7.91,-3.55),(7.91,-3.01),(8.5,-2.86),
                (8.5,2.86),(7.91,3.01),(7.91,3.55),(8.18,3.7),(8.18,4),(6,4))
    outer=section((14,-4),(12.38,-4),(12.38,-3.65),(12.82,-3.53),(12.82,-2.9),(11.63,-2.81),
                  (11.63,2.81),(12.82,2.9),(12.82,3.53),(12.38,3.65),(12.38,4),(14,4))
    inn=round_edge(inn,ID/2,[-4,4],EDGE)-b.Solid.make_torus(PCD/2+race-R,race)
    outer=round_edge(outer,OD/2,[-4,4],EDGE)-b.Solid.make_torus(PCD/2-race+R,race)
    seal=section((7.91,3.21),(8.34,3.02),(8.64,3.24),(8.90,3.24),(8.90,3.47),
                 (12.18,3.47),(12.52,2.98),(12.82,3.04),(12.82,3.47),(12.29,3.57),(12.29,3.76),
                 (8.46,3.76),(8.26,3.49),(7.91,3.36))
    result=[('Interior',inn,'9eacb5'),('Exterior',outer,'abbec6'),
            ('DDU_sus',seal,'31414a'),('DDU_jos',seal.mirror(b.Plane.XY),'31414a')]
    locs=[b.Rot(Z=360*k/NB)*P(PCD/2,0,0) for k in range(NB)]
    sphere=ball(R)
    for k,loc in enumerate(locs):result.append((f'Bila_{k+1}',loc*deepcopy(sphere),'dfe6e9'))
    # Colivie ambutisată, redată prin două coroane cu 8 locașuri, fără nituri.
    cage=ring(22.2,17.8,0,.22).fuse(*(loc*b.Rot(Y=90)*b.Solid.make_sphere(2.65) for loc in locs))
    cage=cage.intersect(ring(22.2,17.8,0,2.8))[0]
    cage=cage.cut(*(loc*P(0,0,-.049)*b.Rot(Y=90)*b.Solid.make_sphere(R+.049) for loc in locs))
    result.extend([('Colivie_sus',cage,'ad8a5b'),('Colivie_jos',cage.mirror(b.Plane.XY),'ad8a5b')])
    return result


def clip():
    """Rotor Clip CRS-12ST OIL, formă montată, secțiune Ø1; G liber de 3, nu montat."""
    return P(0,0,G)*(b.Solid.make_torus(RM,WIRE/2)-P(6,0,0)*b.Box(12,MOUNT_GAP,3))


def shaft():
    a=section((0,80.8),(5.8,80.8),(6,81),(6,B0+WIDTH),(5.9,B0+WIDTH+.2),
              (5.9,B1-.2),(6,B1),(6,B1+WIDTH),(7.5,B1+WIDTH),(7.5,118),
              (6,118),(6,148.7),(5.7,149),(0,149))
    a=round_edge(a,6,[B1+WIDTH],.15)
    # Rază de canal 0,60; diametrul minim este 2*(6,10−0,60)=11.
    a-=P(0,0,G)*b.Solid.make_torus(DG/2+RG,RG)
    a-=P(7,0,124)*b.Box(3,12,8)  # plan la 5,5; aceeași orientare ca Fix_875_0
    return a


def housing():
    # Al doilea inel exterior poate culisa între opritoarele din H83,6 și 92,4.
    a=P(0,0,98)*b.Box(40,68,36)
    for y in [-25,25]:a-=b.extrude(P(0,y,79)*b.SlotOverall(24.6,6.6),amount=38)
    for d,z,h in [(16,79,117),(25.7,79,94.25),(25.7,103.8,117),
                  (28,79,92.4),(28,B1,117),(30,79,82.8),(30,113.3,117),
                  (30.4,82.8,83.3),(30.4,112.8,113.3)]:a-=disc(d,z,h)
    a=round_edge(a,14,[92.4,B1],.15)
    # M6 străpuns în alezajul central; Ø nominal din I1, ca la M30×0,75.
    a-=P(0,0,100)*b.Rot(Y=90)*disc(6,0,22)
    return a


def collar(up):
    z0=112.5 if up else 83.6; s=1 if up else -1
    a=section((12.85,z0),(13.7,z0),(13.7,z0+s*.8),(15,z0+s*.8),
              (15,z0+s*3.4),(12.85,z0+s*3.4))
    # Două crestături axiale pentru cheie tubulară cu dinți opuși.
    for x in [-14,14]:a-=P(x,0,z0+s*3.5)*b.Box(5,3,2.6)
    return a

@lru_cache(None)
def components():
    parts=[('Palier_tensionare',housing(),'39576c'),('Ax_liber',shaft(),'bac5ca'),
           ('P875_Capac_sus',collar(True),'58858b'),('P875_Capac_jos',collar(False),'58858b'),
           ('P875_Distantier',ring(15,12.2,B0+WIDTH,B1),'b69c6b'),
           ('P875_Saiba_conica',section((6.05,83.10),(6.75,82.96),(7.5,82.96),(7.5,B0),(6.05,B0)),'b69c6b'),
           ('P875_RotorClip_CRS_12ST_OIL',clip(),'b85a31')]
    for i,h in enumerate([B0,B1]):
        for n,p,c in bearing():parts.append((f'P875_NSK_6001DDUCM_{i}_{n}',P(0,0,h+4)*p,c))
    for n,p,_ in parts:assert len(p.solids())==1 and p.is_valid and p.volume>0,n
    return parts


def make(w=700):
    v1.positions(w)
    data=[]
    for n,p,c in components():
        rot=b.Rot(Z=(w-700)*.6) if n in ['Ax_liber','P875_RotorClip_CRS_12ST_OIL'] else b.Location()
        data.append((n,P(X,T,0)*rot*deepcopy(p.solids()[0]),c))
    return data


def idler(beam,add,w):
    """Înlocuitor direct pentru I1/LFM/lfm.idler: păstrează găurirea, ancora și tirantul I1."""
    old=[]
    def relay(n,p,c):
        if n in REMOVE:old.append(n)
        else:add(n,p,c)
    beam=v1.idler(beam,relay,w)
    assert set(old)==set(REMOVE) and len(old)==len(REMOVE)
    for n,p,c in make(w):add(n,p,c)
    return beam


def export(w=700):
    parts=[]
    for n,p,c in make(w):
        q=p.moved(v1.MUT);q.label='LFM_I2_'+n;q.color=b.Color('#'+c);parts.append(q)
    part=b.Compound(label=f'Palier_X875_I2_W{w}',children=parts)
    assert b.export_step(part,D/f'Palier_{w}.step')
    return part

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Rulați fără -O')
    print(len(export().children),'solide')
