"""LFM-C • ajustare cu curea dințată. X, t=s−CENTER, H; mm.
Învelișurile de montaj nu sunt modele de catalog și profilul nu e pentru frezare.
"""
from pathlib import Path
import sys,json,math,csv
from itertools import product
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'LF'))
import model as lf
from profil import ORIGIN,A,CENTER,GL,BASE,local
import numpy as np
import trimesh as tr
import build123d as b
from math import pi,sin,cos

W0=700
R=100/(2*pi)                 # rază primitivă
RO=1.208*25.4/2             # cap roată, sub umărul curelei
RB=RO+1.98                   # spate curea
T=60                         # axele ambelor roți, s=-348
S,DREAPTA=525,875
MUT=b.Pos(*ORIGIN)*b.Rot(X=math.degrees(A))*b.Pos(0,CENTER,0)
DARK,BASECOL,STEEL,ALU,BLUE,TEAL,GOLD,ORANGE='243945','4c6875','a3b5bc','c2cfd2','39576c','147e78','cd9143','d16c35'
B,H=lf.box,lf.hole


def positions(w):
    if not 500<=w<=700:raise ValueError('În afara intervalului 500…700')
    u=w/6-25
    return {'S':700-u,'D':700+u}


def screw(x,y,h,d,length):
    if d in (4,6):return lf.screw(x,y,h,d,length)
    p=H(x,y,h-length,d,length)+H(x,y,h,8.5,5)
    return p-b.extrude(b.Pos(x,y,h+2)*b.RegularPolygon(2,6,major_radius=False),amount=4)


def slot(x,y,h,dx,dy,dz):
    return b.extrude(b.Pos(x,y,h)*b.SlotOverall(dx,dy),amount=dz)


def ring(x,y,h,do,di,dz):return H(x,y,h,do,dz)-H(x,y,h-1,di,dz+2)


def tx(x,y,h):return b.Pos(x,y,h)


class Path2:
    def __init__(self,p): self.p=p; self.edges=[]
    def line(self,q):
        self.edges.append(b.Edge.make_line(self.p,q)); self.p=q
    def arc(self,m,q):
        self.edges.append(b.Edge.make_three_point_arc(self.p,m,q));self.p=q
    def wire(self):return b.Wire(self.edges)


def toothway(w,groove=False,wheel=None):
    # Coordonată q: de la tangenta S pe ramura +t, în sensul +X, apoi roata D.
    phase=positions(w)['S']-605
    phase%=5
    # La ambele repere dinții sunt integral pe drepte sau pe arce.
    if min(phase,5-phase)<1.45:raise ValueError('Numai pozițiile de capăt sunt exportate ca solide')
    a,d,z=(1.62,1.42,2.05) if groove else (1.27,.68,1.85)
    def straight(p,sign):
        x=S if sign==1 else DREAPTA
        def pt(s,u=0):return (x+sign*s,T+sign*(RO-u),0)
        for i in range(70):
            t=phase+i*5
            for ds,depth in [(-a,0),(-d,z),(d,z),(a,0)]:p.line(pt(t+ds,depth))
        p.line(pt(350))
    def wrap(p,x,start,count):
        def pt(s,u=0):
            t=start-s/R;return (x+(RO-u)*cos(t),T+(RO-u)*sin(t),0)
        prev=0
        # La roată, arcul se oprește la flancuri.
        for i in range(count):
            t=phase+i*5
            p.arc(pt((prev+t-a)/2),pt(t-a));p.line(pt(t-d,z));p.line(pt(t+d,z));p.line(pt(t+a))
            prev=t+a
        p.arc(pt((prev+count*5)/2),pt(count*5))
    if wheel:
        p=Path2((wheel,T+RO,0));wrap(p,wheel,pi/2,20)
        return p.wire()
    p=Path2((S,T+RO,0));straight(p,1);wrap(p,DREAPTA,pi/2,10)
    straight(p,-1);wrap(p,S,-pi/2,10)
    return p.wire()


def belt(w):
    u=Path2((S,T+RB,0));u.line((DREAPTA,T+RB,0));u.arc((DREAPTA+RB,T,0),(DREAPTA,T-RB,0))
    u.line((S,T-RB,0));u.arc((S-RB,T,0),(S,T+RB,0))
    return tx(0,0,132)*b.extrude(b.Face(u.wire(),[toothway(w)]),amount=15,dir=(0,0,1))


def pulley(w,x,add):
    # Față 16,50 mm pentru 5M-15 (Gates, tabelul 23). Flanșe de studiu, nu CAD Gates.
    core=tx(0,0,131.25)*b.extrude(b.Face(toothway(w,True,x)),amount=16.50,dir=(0,0,1))
    low=118 if x==DREAPTA else 149
    p=core+H(x,T,130,36,1.25)+H(x,T,147.75,36,1.25)+H(x,T,low,21,12)
    p-=H(x,T,110,12,60)
    # Șurub pe frezare plană și al doilea la 90°.
    for i,angle in enumerate([0,90]):
        ref=tx(x,T,low+6)*b.Rot(Z=angle+(w-700)*.6)*b.Rot(Y=90)
        p-=ref*H(0,0,4,4,8)
        pin=H(0,0,5.5 if i==0 else 6,4,5.0 if i==0 else 4.5)
        pin-=b.extrude(tx(0,0,9)*b.RegularPolygon(1,6,major_radius=False),amount=3)
        add(f'Fix_{x}_{i}',ref*pin,DARK)
    add('Roata_'+str(x),p,GOLD)


def flat_shaft(x,h,len_,flat,w):
    return H(x,T,h,12,len_)-(tx(x,T,0)*b.Rot(Z=(w-700)*.6)*B(7,0,flat-4,3,12,8))


def drive(beam,add,w):
    # Anvelopă de reductor cu ieșire susținută în doi rulmenți. Cuplare directă.
    x=S
    column=B(477,T,80,24,68,86)
    lid=B(511,T,166,92,68,8)-H(x,T,165,39,12)
    for i,dy in enumerate([-22,22]):
        y=T+dy
        column-=H(477,y,79,6,16);column-=H(477,y,150,6,17)
        lid-=H(477,y,165,6.6,10);beam-=H(477,y,67,6.6,15)
        add(f'Coloana_jos_{i}',tx(477,y,68)*b.Rot(X=180)*screw(0,0,0,6,25),DARK)
        add(f'Coloana_sus_{i}',screw(477,y,174,6,20),DARK)
    add('Piedestal',column,BLUE)
    gear=B(x,T,174,56,56,48)+H(x,T,171,38,3)
    gear-=H(x,T,170,16,40)
    for i,dz in enumerate([174,198]):
        gear-=H(x,T,dz,28,8)
        add(f'Rulment_motor_{i}',ring(x,T,dz,28,12,8),STEEL)
    for i,(a,d) in enumerate(product([-23.5,23.5],repeat=2)):
        lid-=H(x+a,T+d,165,5.5,10);gear-=H(x+a,T+d,173,5,12)
        add(f'Flansa_{i}',tx(x+a,T+d,166)*b.Rot(X=180)*screw(0,0,0,5,16),DARK)
    add('Consola',lid,ALU);add('Reductor_10',gear,BLUE)
    add('Iesire_D12',flat_shaft(x,130,80,155,w),STEEL)
    add('Motor',B(x,T,222,56,56,50),DARK)
    add('Frana_arc',H(x,T,272,53,25),BLUE)
    add('Encoder',H(x,T,297,42,15),ORANGE)
    add('Mufa',B(x-33,T,232,10,24,22),BASECOL)
    return beam


def idler(beam,add,w):
    x=DREAPTA
    p=B(x,T,80,40,68,36)-H(x,T,79,16,40)
    p-=H(x,T,79,28,13);p-=H(x,T,108,28,10)
    for i,z in enumerate([84,108]):add(f'Rulment_liber_{i}',ring(x,T,z,28,12,8),STEEL)
    ax=flat_shaft(x,81,68,124,w)+H(x,T,116,16,2)
    ax-=ring(x,T,82.4,14,11.4,1.6)
    add('Ax_liber',ax,ALU)
    add('Inel_ax',ring(x,T,82.4,16,11.4,1.6)-B(x+8,T,82,8,3,3),DARK)
    p-=tx(x+10,T,100)*b.Rot(Y=90)*H(0,0,0,6,12)
    for i,dy in enumerate([-25,25]):
        y=T+dy;p-=slot(x,y,79,24.6,6.6,40);beam-=H(x,y,69,6,12)
        add(f'Saiba_blocare_{i}',ring(x,y,116,16,6.6,2),STEEL)
        add(f'Blocare_{i}',screw(x,y,118,6,45),DARK)
    add('Palier_tensionare',p,BLUE)
    anchor=B(916,T,80,20,44,36)-tx(905,T,100)*b.Rot(Y=90)*H(0,0,0,6.6,23)
    for i,dy in enumerate([-14,14]):
        anchor-=H(916,T+dy,79,6.6,40);beam-=H(916,T+dy,69,6,12)
        add('Ancorare_'+str(i),screw(916,T+dy,116,6,45),DARK)
    add('Ancora',anchor,ALU)
    add('Intinzator',tx(926,T,100)*b.Rot(Y=90)*screw(0,0,0,6,40),ORANGE)
    return beam


def track(beam,add):
    for sign in [-1,1]:
        y=sign*57
        rail=B(700,y,80,280,15,13)-B(700,y-7,84,284,2,5)-B(700,y+7,84,284,2,5)
        for x in range(580,821,60):
            rail-=H(x,y,79,4.5,16);rail-=H(x,y,88,8,6)
            beam-=H(x,y,70,4,11)
            add(f'Fixare_sina_{sign}_{x}',screw(x,y,88,4,16),DARK)
        add(f'Sina_{sign}',rail,STEEL)
    for x in [561,689,711,839]:
        beam-=H(x,-89,69,6,13)
        add(f'Opritor_{x}',ring(x,-89,80,14,6.6,35),ORANGE)
        add(f'Tija_opritor_{x}',screw(x,-89,115,6,45),DARK)
    # Suport comun pentru riglă. Magneții și capetele de citire sunt anvelope adezive.
    add('Soclu_rigla',B(700,-113,80,300,16,18),BASECOL)
    add('Rigla',B(700,-113,98,294,12,1),TEAL)
    for x in [606.8,625,643.2,756.8,775,793.2]:
        add('Zero_'+str(x) if x in [625,775] else 'Limita_'+str(x).replace('.','_'),
            B(x,-86,80,7,12,19),TEAL if x in [625,775] else ORANGE)
    return beam


def clamp(x,sign,plate,add):
    # Fălci pe aceeași sanie, câte o pereche pe fiecare ramură distinctă.
    inn=B(0,(5+RO)/2,113,67,RO-5,49)
    outer=B(0,(RB+29)/2,113,67,29-RB,49)
    for j in range(-6,7):
        xx=j*5
        pts=[(xx-1.4,RO),(xx-.85,RO-2.05),(xx+.85,RO-2.05),(xx+1.4,RO),(xx+1.4,RO+1),(xx-1.4,RO+1)]
        inn-=b.extrude(tx(0,0,131)*b.Polygon(*pts,align=None),amount=17,dir=(0,0,1))
    loc=tx(x,T,0)*b.Rot(Z=0 if sign==1 else 180)
    for i,(dx,z) in enumerate(product([-14,14],[124,155])):
        along=tx(dx,29,z)*b.Rot(X=-90)
        outer-=along*H(0,0,-16,4.5,17);inn-=along*H(0,0,-22,4,10)
        add('Strangere_'+str(i),loc*along*screw(0,0,0,4,20),DARK)
    for i,(dx,dy) in enumerate(product([-27,27],[9.7,23.5])):
        y=T+sign*dy
        cut=slot(dx,dy,112,10.5,4.5,52)
        if dy<15:inn-=cut
        else:outer-=cut
        plate-=H(x+sign*dx,y,103.5,4,11)
        add('Saiba_faza_'+str(i),loc*ring(dx,dy,162,9,4.5,2),STEEL)
        add('Faza_'+str(i),loc*screw(dx,dy,164,4,60),DARK)
    add('Falca_dintata',loc*inn,TEAL)
    add('Falca_spate',loc*outer,BLUE)
    return plate


def carriage(x,side,add):
    # Tălpile, patinele de 2186, blocurile H68 și M4 nu se modifică.
    for n,(p,c) in lf.cartridge().items():
        if n.startswith('M6'):continue
        add(n,tx(x,-CENTER,0)*p,c)
    spacer=B(x,0,68,40,60,35)
    plate=B(x,-4,103,74,192,10)
    for i,y in enumerate([-21,21]):
        spacer-=H(x,y,67,6.6,37);plate-=H(x,y,102,6.6,12)
        spacer-=H(x+11,y,67,5.02,37);plate-=H(x+11,y,102,5.02,12)
        add(f'M6_{i}',screw(x,y,113,6,60),DARK)
    add('Distanta',spacer,ALU)
    for j,y in enumerate([-57,57]):
        p=B(x,y,83,62,34,20)-B(x,y,82,64,15,11)
        for dy in [-7,7]:p+=B(x,y+dy,84,62,2,5)
        for k,(a,d) in enumerate(product([-13,13],repeat=2)):
            p-=H(x+a,y+d,95,4,9)
            plate-=H(x+a,y+d,102,4.5,12);plate-=H(x+a,y+d,108,8,6)
            add(f'Ghidare_{j}_{k}',screw(x+a,y+d,108,4,12),DARK)
        add(f'Patinaj_{j}',p,TEAL)
    add('Tinta',B(x,-86,100,2,10,3),ORANGE)
    add('Cititor',B(x,-110,100,22,20,13),TEAL)
    plate=clamp(x,1 if side=='S' else -1,plate,add)
    add('Sanie',plate,STEEL)


def make(w):
    data=[]
    def add(n,p,c):
        assert len(p.solids())==1 and p.is_valid and p.volume>0,n
        data.append((n,p.solids()[0],c))
    beam=B(700,-11.5,68,870,223,12)
    opening=B(700,0,67,270,68,14)
    beam-=b.fillet(opening.edges().filter_by(b.Axis.Z),6)
    beam=drive(beam,add,w);beam=idler(beam,add,w);beam=track(beam,add)
    add('Traversa',beam,BASECOL)
    # Butucul se rotește 1/3 de tură între configurații. Faza dinților: modulo 5.
    for x in (S,DREAPTA):pulley(w,x,add)
    add('Curea_160',belt(w),DARK)
    for side,x in positions(w).items():
        carriage(x,side,lambda n,p,c:add(side+'_'+n,p,c))
    return data


def save(w):
    items=make(w);print('W',w,'solide',len(items),flush=True)
    asm=[];scene=tr.Scene()
    for n,p,c in items:
        q=p.moved(MUT);q.label='LFM_I1_'+n;q.color=b.Color('#'+c);asm.append(q)
        if w==700:
            pts,faces=q.tessellate(.025,.12)
            m=tr.Trimesh(np.array([list(v) for v in pts])@GL.T/1000,faces,process=True)
            assert m.is_volume,(q.label,m.is_watertight)
            m.visual.vertex_colors=[*bytes.fromhex(c),255]
            scene.add_geometry(m,node_name=q.label,geom_name=q.label)
    a=b.Compound(label=f'LFM_C_W{w}',children=asm)
    assert len(asm)==len(set(v.label for v in asm))==len(a.solids())
    assert b.export_step(a,D/f'LFM_{w}.step')
    if w==700:
        scene.export(str(D/'overlay.glb'))
        src=json.loads((D.parent/'LF'/'overlay.json').read_text(encoding='utf-8'))
        meta=dict(remove_nodes=src['remove_nodes'],add_nodes=[v.label for v in asm],notes=[
            'W700. Reglaj simetric motorizat cu curea HTD, nu cu șurub. Patine în formă liberă; fără ridicător.',
            'X, Z, −Y în metri. Aceiași doi stâlpi și aceleași tuburi DUO ca în Mese_C380.',
            'Față utilă propusă 16,50 mm. Alezaj Ø12 prin realezare, flanșe proprii și butuc simplificat. Dantură de control cinematic, nu profil de fabricație. Ghidaje, senzoristică, frână, reductor și motor ca anvelope de interfață.',
            'Nu sunt incluse cablurile, carcasele de protecție, sculele și sudurile. Niciun aviz de funcționare.'])
        (D/'overlay.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        with (D/'Repere.csv').open('w',encoding='utf-8-sig',newline='') as f:
            o=csv.writer(f,delimiter=';');o.writerow(['Nod_W700','Volum_mm3','X_min','t_min','H_min','X_max','t_max','H_max'])
            for n,p,c in items:
                bb=p.bounding_box();o.writerow(['LFM_I1_'+n,*[round(z,4) for z in [p.volume,*bb.min,*bb.max]]])
    print(a.bounding_box(),flush=True)

if __name__=='__main__':
    for w in ([int(v) for v in sys.argv[1:]] or [700,500]): save(w)
