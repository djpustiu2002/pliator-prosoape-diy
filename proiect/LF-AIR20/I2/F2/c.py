"""K36 | transportorul inferior și plierea F2. Coordonate de ansamblu în mm.
OPENBLAS_NUM_THREADS=1 python -B c.py. Nu are interfață hardware.
Geometriile proprii sunt editabile. Pentru statutul de catalog, vedeți piese.csv și README.
"""
import build123d as b
from math import sqrt, sin, cos, radians, degrees, atan2, asin, hypot, pi
from pathlib import Path
import csv, json, sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
I=json.loads((D/'interfata.json').read_text())
X0=700.
Z=I['C']['axe_YZ'][0][1]; F=I['C']['axe_YZ'][0][0]; M=I['C']['axe_YZ'][1][0]
R=I['C']['D']/2; T=I['C']['t']; U,V=I['C']['X']
YX=(300,1100,1900,2600,3300)
J,K=I['J40']['axa_YZ']; J1,K1=I['J40']['tinta_YZ']; JB=hypot(J1-J,K1-K)
JD=(0,(J1-J)/JB,(K1-K)/JB)
A='S235JR'; B='C45'; IN='1.4301'; L='Al 6082'; BLACK='2e414b'; BLUE='456781'; S='adbdc3'; LIGHT='d3dce0'; OCHRE='cf924b'; TEAL='318688'; PALE='79b4ac'; BRONZE='b9985e'; DARK='687e8c'
FIX='PROPRIU'; CAT='COMERCIAL'; ISO='STANDARD'; DRAW='studiu'; NOM='interfață nominală'; FIT='racorduri și filete simplificate'

def box(x,X,y,Y,z,Z1):
    return b.Solid.make_box(X-x,Y-y,Z1-z,b.Plane(origin=(x,y,z)))

def cyl(p,axis,r,l): return b.Solid.make_cylinder(r,l,b.Plane(origin=p,z_dir=axis))
def cx(x,X,y,z,r):return cyl((x,y,z),(1,0,0),r,X-x)
def cy(y,Y,x,z,r):return cyl((x,y,z),(0,1,0),r,Y-y)
def cz(z,Z1,x,y,r):return cyl((x,y,z),(0,0,1),r,Z1-z)
def ring(x,X,y,z,r,i):return cx(x,X,y,z,r)-cx(x-1,X+1,y,z,i)
def slab(x,X,pts):
    return b.Solid.extrude(b.Face(b.Wire.make_polygon([(x,y,z) for y,z in pts],close=True)),(X-x,0,0))

def slot(x,X,y,z,r,d):
    return box(x,X,y-d,y+d,z-r,z+r).fuse(cx(x,X,y-d,z,r),cx(x,X,y+d,z,r)).clean()

def hexbar(p,axis,af,l):
    f=b.Face(b.Wire.make_polygon([(af/sqrt(3)*cos(i*pi/3),af/sqrt(3)*sin(i*pi/3),0) for i in range(6)],close=True))
    return b.Plane(origin=p,z_dir=axis)*b.Solid.extrude(f,(0,0,l))

def screw(p,axis,d,ll):
    """Axa de la baza capului spre filet. Filet desenat la diametrul nominal."""
    af,dk={3:(2.5,5.5),5:(4,8.5),6:(5,10),8:(6,13)}[d]
    q=tuple(p[k]-axis[k]*d for k in range(3))
    return cyl(p,axis,d/2,ll).fuse(cyl(q,axis,dk/2,d))-hexbar(q,axis,af,d*.54)

def bearing(x,y,z,small=False):
    """Anvelopă funcțională unitară. Nu se scindează piesa cumpărată în bile/interne."""
    d,D,l,r=(12,28,8,.3) if small else (20,47,14,1)
    q=ring(x,x+l,y,z,D/2,d/2)
    q=b.fillet([e for e in q.edges() if e.geom_type==b.GeomType.CIRCLE],r)
    # Delimitarea garniturilor, fără a pretinde profilul intern.
    ri,ro=(8.1,12.35) if small else (13.8,19.7)
    return q.cut(ring(x-.1,x+.35,y,z,ro,ri),ring(x+l-.35,x+l+.1,y,z,ro,ri))

def belt(y=F):
    """Un singur solid închis, inclusiv semicercurile, nu două fețe simulate."""
    return slot(U,V,(y+M)/2,Z,R+T,(M-y)/2)-slot(U-1,V+1,(y+M)/2,Z,R,(M-y)/2)

def k(code,h):
    a=I[str(code)]; yy,zz=a['centru_YZ']; yp,zp=a['pivot_YZ']; s=a['semn_osc_X']
    l=abs(yy-yp); dz=zz-zp; d=hypot(l,dz)
    return yp+s*sqrt(d*d-(dz+h)**2),zz+h,s*degrees(asin((dz+h)/d)-atan2(dz,l))

def stopper(code):
    # Opritor R6 tangent la brațul de R14 la h=56; decalaj pe normală de 20.
    y,z,_=k(code,I[str(code)]['h_mm'][1]); p,q=I[str(code)]['pivot_YZ']; d=hypot(y-p,z-q)
    return p+.6*(y-p)-20*(z-q)/d*I[str(code)]['semn_osc_X'], q+.6*(z-q)+20*abs(y-p)/d

def create():
    SLD={}; rows=[]
    def put(id,q,c,f,mat,cost,txt='',cat=FIX,cod='',stat=DRAW):
        a='C_'+id; assert a not in SLD and a.isascii()
        solids=q.solids(); assert len(solids)==1 and solids[0].is_valid and q.volume>0,a
        o=solids[0];o.label=a;o.color=b.Color('#'+c);SLD[a]=o
        rows.append((a,f,cat,mat,cod or a,stat,cost,txt))
    def both(id,q,*data):
        for side,shape in [('S',q),('D',q.mirror(b.Plane.YZ.offset(X0)))]:
            put(id+'_'+side,shape,*data)
    def bolt(id,p,axis,d,ll,txt,fn=both):
        fn(id,screw(p,axis,d,ll),DARK,'Șurub CHC','8.8',.16 if d<=6 else .29,txt,ISO,f'ISO 4762 M{d}x{ll}',NOM)
    def brg(id,x,y,z,small):
        both(id,bearing(x,y,z,small),DARK,'Rulment liber' if small else 'Rulment tambur','oțel / elastomer',5.9 if small else 7.2,
            'Ø12×28×8' if small else 'Ø20×47×14',CAT,'NSK 6001DDUCM' if small else 'SKF 6204-2RSH',NOM)
    # Montanți scurți: pe cadrul existent se sudează numai cele zece plăci inferioare.
    wall=box(398,404,25,3470,428,540)
    for Y in YX:
        base=box(366,436,Y-18,Y+18,400,420);shoe=box(366,436,Y-18,Y+18,420,428)
        for x in (377,425):
            base-=cz(406,421,x,Y,4);shoe-=cz(419,429,x,Y,4.5)
            bolt(f'Picior_M8_{Y}_{x}',(x,Y,428),(0,0,-1),8,20,'talpă 8 + 12 în ancoră, 2 la fund')
        both('Ancora_'+str(Y),base,BLUE,'Placă pe traversă',A,3.5,'70×36×20, 2 M8, sudură de proiectat la Z400')
        both('Talpa_'+str(Y),shoe,BLUE,'Talpă demontabilă',A,2.2,'70×36×8 sudată pe cantul obrazului, 2 Ø9')
    # Pat superior pe două lonjeroane în interiorul buclei, pe cinci traverse.
    bed=box(466,934,147,3348,546,548.5)
    bed=b.fillet([e for e in bed.edges() if abs(e.length-468)<.001],1)
    put('Pat',bed,LIGHT,'Pat de glisare',IN,102,'468×3201×2,5; muchii de intrare R1; puncte de sudură pe dos, fără șuruburi în cale')
    both('Nervura',box(551,581,147,3348,526,546)-box(553,579,146,3349,528,544),S,'Rigidizare pat',IN,39,'30×20×2 L3201, sudată')
    for Y in YX:
        # Dopuri sudate terminale integrate prin piesă plină tarodată, nu prin tub găurit în gol.
        tube=box(414,986,Y-17,Y+17,501,526)-box(413,987,Y-15,Y+15,503,524)
        put(f'Grinda_{Y}',tube,S,'Grindă internă pat',IN,13,'34×25×2 L572; sudată de flanșe și de nervuri')
        cap=box(404,414,Y-20,Y+20,499,528)
        for y in (Y-10,Y+10):
            cap-=cx(403,415,y,513.5,3);wall-=cx(397,405,y,513.5,3.3)
            bolt(f'Grinda_M6_{y}',(398,y,513.5),(1,0,0),6,16,'obraz 6 + flanșă M6 străpunsă 10')
        both(f'Flansa_{Y}',cap,S,'Flanșă grindă',IN,2.5,'10×40×29, 2 M6; sudată de grindă')
    put('Covor_440',belt(),TEAL,'Bandă C continuă','PU / țesătură',195,'440×1,5, lungime montată la fibra medie 6803,21; îmbinare netedă pe mașină',CAT,'C440-1.5','de selectat și probat')
    # Tamburi cu arbore și capace sudate în dispozitiv. Nas culisant, motor fix.
    for name,y,move in (('Nas',F,True),('Motor',M,False)):
        rot=name+'_rot_'; put(rot+'Manta',ring(470,930,y,Z,30,27),S,'Tambur Ø60',A,28,'Ø60/54 L460, cilindric; echilibrare după sudare')
        both(rot+'Butuc',ring(470,486,y,Z,27,13),LIGHT,'Butuc tambur',B,5.5,'Ø54/26 L16; sudat la arbore și manta')
        shaft=cx(394,1006,y,Z,13).fuse(cx(372,394,y,Z,10),cx(1006,1028,y,Z,10))
        if not move:
            def key(x,X,H):
                return box(x,X,y-3,y+3,Z+5.5,Z+H).fuse(cz(Z+5.5,Z+H,x,y,3),cz(Z+5.5,Z+H,X,y,3)).clean()
            shaft=shaft.fuse(cx(1028,1090,y,Z,9))-key(1049,1069,11)
            put(rot+'Pana',key(1050,1068,11.5),BRONZE,'Pană paralelă',B,1.1,'canal închis 26, 0,30 la fundul butucului',ISO,'6×6×24 formă A',NOM)
        shaft=b.fillet([e for e in shaft.edges() if e.geom_type==b.GeomType.CIRCLE and abs(e.radius-10)<1e-6 and round(e.center().X,1) in (394,1006)],.6)
        put(rot+'Arbore',shaft,LIGHT,'Arbore '+name,B,55 if move else 73,'Ø26 central; fusuri Ø20, R0,6; M20×1 la exterior'+('' if move else '; ieșire Ø18×62'))
        nut=ring(373,380,y,Z,13,10)
        for s in (-1,1):nut-=box(372,381,y+11.7 if s>0 else y-15,y+15 if s>0 else y-11.7,Z-1.7,Z+1.7)
        both(rot+'Piulita',nut,BRONZE,'Inel filetat fus',B,3.8,'M20×1, Ø26×7, fixare de asigurat fără prestrângerea bilelor')
        brg(name+'_6204',380,y,Z,False)
        wall-=slot(397,405,y+6,Z,16,13) if move else cx(397,405,y,Z,16)
        wing=66 if move else 52
        h=box(374,398,y-wing,y+wing,Z-31,Z+31)-cx(373,399,y,Z,20)
        h=b.fillet([e for e in h.edges() if abs(e.length-24)<.001 and abs(e.center().Y-y)>40],4)
        for i,dy in enumerate((-39,51) if move else (-39,39)):
            for j,dz in enumerate((-19,19)):
                h-=slot(373,399,y+dy-6,Z+dz,3.3,13) if move else cx(373,399,y+dy,Z+dz,3.3)
                wall-=cx(397,405,y+dy,Z+dz,3)
                bolt(f'{name}_M6_{i}_{j}',(374,y+dy,Z+dz),(1,0,0),6,30,'placă de lagăr 24 + M6 prin obraz 6')
        for side,delta in [('S',0),('D',.5)]:
            a=h.cut(cx(373,394+delta,y,Z,23.5),cx(373,380-delta,y,Z,24.5))
            cap=ring(374,380-delta,y,Z,24.5,20)
            for s in [-1,1]:cap-=box(373,376,y-2,y+2,Z+19 if s==1 else Z-26,Z+26 if s==1 else Z-19)
            if side=='D':a=a.mirror(b.Plane.YZ.offset(X0));cap=cap.mirror(b.Plane.YZ.offset(X0))
            put(name+'_Lagar_'+side,a,BLUE,'Palier '+name,A,26,f'24×{2*wing}×62; alezaj Ø47, guler Ø40; '+('4 fante 32,6×6,6' if move else '4 găuri Ø6,6')+('; flotant ±0,5' if delta else '; reper fix'))
            put(name+'_Capac_'+side,cap,DARK,'Capac palier',B,8,'M49×1, două locașuri de cheie; alezaj Ø40')
    block=box(374,398,196,214,Z-14,Z+14)-cy(195,215,386,Z,4)
    both('Intinzator_Baza',block,BLUE,'Reazem reglaj',A,4,'sudat pe obraz, M8 în Y')
    both('Intinzator_Impinge',screw((386,241,Z),(0,-1,0),8,80),S,'Împingător','8.8',.52,'spre -Y, 80 până la sanie',ISO,'ISO 4762 M8x80',NOM)
    both('Intinzator_Blocare',hexbar((386,214,Z),(0,1,0),13,6.5)-cy(213,221,386,Z,4),BRONZE,'Blocare','oțel',.18,'pe M8 după reglaj',ISO,'M8 AF13',NOM)
    # Rezervare explicită de grup reversibil, interfață axială funcțională Ø18 + pană.
    mount=box(1038,1046,M-73,M+73,Z-60,Z+60)-cx(1037,1047,M,Z,30.05)
    env=cx(1046,1250,M,Z,56).fuse(cx(1042,1046,M,Z,30))
    # Butucul cu pană se rotește; carcasa rămâne fixă. Internele motorului nu se modelează.
    env=env-cx(1041,1099,M,Z,18.5)
    hub=ring(1042,1096,M,Z,18,9)-box(1041,1097,M-3,M+3,Z+5,Z+11.8)
    put('Motor_rot_Iesire',hub,BRONZE,'Ieșire rezervată MC','oțel',0,'parte din rezerva MC, d18/D36×54 cu degajare canal de pană; fără interne',CAT,'MC-ieșire','inclusă în rezervare')
    for i,s in enumerate((-1,1)):
        support=box(1002,1038,M+s*63-6,M+s*63+6,460,540)
        for j,t in enumerate((-1,1)):
            y= M+s*63; z=500+t*23
            support-=cx(1023,1039,y,z,3);mount-=cx(1037,1047,y,z,3.3)
            bolt(f'Motor_Talpa_M6_{i}_{j}',(1046,y,z),(-1,0,0),6,20,'placă 8 + 12 în montant, adâncime 15',put)
            y= M+s*37.5/sqrt(2); z=Z+t*37.5/sqrt(2)
            mount-=cx(1037,1047,y,z,3.3);env-=cx(1045,1057,y,z,3)
            bolt(f'Motor_Pilot_M6_{i}_{j}',(1038,y,z),(1,0,0),6,16,'placă 8 + 8 în grup, adâncime 11; se premontează',put)
        put(f'Motor_Suport_{i}',support,BLUE,'Montant reductor',A,5,'36×12×80 sudat pe obraz, două M6')
    put('Motor_Placa',mount,BLUE,'Adaptor demontabil',A,13,'8×146×120, pilot Ø60,10 + 4 Ø6,6 PCD75; 4 Ø6,6 spre suport')
    put('Motor_REZERVA',env,OCHRE,'Rezervare motor C','mixt',290,'spațiu nominal Ø112 L204; 4 M6 Ø75, arbore tubular Ø18, pană 6; nu este motor OEM',CAT,'MC-reversibil','rezervare nevalidată')
    # Același fus Ø12 și aceleași locașuri la 31/32 și la rolele anti-săgeată.
    for code,y,z,press in [('31',2718,581,True),('32',2920,581,True),('Retur1',1100,467,False),('Retur2',2600,467,False)]:
        tag=code+'_'; n=tag+('mob_' if press else '');rot=n+'rot_'
        if press:
            y,z=I[code]['centru_YZ']; p,q=I[code]['pivot_YZ'];sign=I[code]['semn_osc_X']
            a=404.25; e=412.25
            # Braț cu capete semicirculare, secțiune constantă 28 × 8.
            d=hypot(y-p,z-q); dz=(y-p)/d*14;dy=-(z-q)/d*14
            arm=slab(a,e,[(p+dy,q+dz),(y+dy,z+dz),(y-dy,z-dz),(p-dy,q-dz)])
            arm=arm.fuse(cx(a,e,y,z,14),cx(a,e,p,q,14)).cut(cx(a-1,e+1,y,z,3.3),cx(a-1,e+1,p,q,7))
            both(n+'Brat',arm,OCHRE,'Balansier laser',A,6.9,'T8, R14, Ø14 și Ø6,6, alezare în perechi')
            both(n+'Bucsa',ring(a,e,p,q,7,6.05),BRONZE,'Bucșă oscilantă','bronz',2.8,'Ø14/12,1 L8, joc radial 0,05; ungere de stabilit')
            # Montant din platbandă, cu muchia inferioară profilată deasupra obrazului.
            py,pz=stopper(code)
            up=box(392,404,min(p,py)-16,max(p,py)+16,540,634)
            up=up.cut(cx(391,405,p,q,4),cx(391,405,py,pz,4))
            both(tag+'Piedestal',up,BLUE,'Montant pivot',A,8,'T12, două M8, sudat la obraz; axele la același X')
            for typ,Y,H,axlen in [('Pivot',p,q,8.5),('Limita',py,pz,10.)]:
                pin=cx(394,404,Y,H,4).fuse(cx(404,404+axlen,Y,H,6),cx(404+axlen,410+axlen,Y,H,10 if typ=='Pivot' else 6))
                pin-=hexbar((411+axlen,Y,H),(-1,0,0),5,5)
                both(tag+typ,pin,DARK,'Bolț '+typ,B,5,'M8×10 în montant, Ø12 umăr '+str(axlen)+', locaș cheie 5')
            put(rot+'Invelis',ring(482,918,y,z,31,29),BLACK,'Strat presor','PU elastic',26,'Ø62/58 L436, aderență și duritate de probat')
            r=29; i=27
        else:
            a=398; e=404; r=20;i=18;wall-=cx(397,405,y,z,3.3)
        put(rot+'Tub',ring(482,918,y,z,r,i),LIGHT,'Tub presor' if press else 'Rolă pe retur',L,19 if press else 12,f'Ø{2*r}/{2*i} L436')
        # Butuci presați/colați la capete. Alezajul Ø25 permite degajarea inelului interior.
        cap=ring(482,496,y,z,i,12.5)-cx(481,490,y,z,14)
        both(rot+'Dop',cap,S,'Dop presor' if press else 'Dop rolă retur',L,5.6,f'Ø{2*i} L14, locaș Ø28×8, umăr Ø25; retenție de calificat')
        brg(n+'6001',482,y,z,True)
        # Inel interior S prins între distanțier și umăr; D poate glisa ±0,5 pe fus.
        sh=cx(e,1400-e,y,z,6).fuse(cx(490,909.5,y,z,7.5))
        sh=sh.cut(cx(e-1,e+16,y,z,3),cx(1400-e-16,1400-e+1,y,z,3))
        sh=b.fillet([ed for ed in sh.edges() if ed.geom_type==b.GeomType.CIRCLE and abs(ed.radius-6)<1e-6 and round(ed.center().X,1) in (490,909.5)],.2)
        put(n+'Ax',sh,DARK,'Ax liber de presor' if press else 'Ax retur',B,23,'ax nerotativ Ø15, Ø12 la capete, capete M6, racord R0,2')
        put(n+'Dist_S',ring(e,482,y,z,7.5,6.05),S,'Distanțier fix',B,2.4,'Ø15/12,1; reazem pe inelul interior')
        # Bucșa D montată pe fus se oprește cu 0,5 înainte de inelul flotant.
        dist=ring(918.5,1400-e,y,z,7.5,6)
        put(n+'Dist_D',dist,S,'Distanțier limitator',B,2.4,'Ø15/12, montaj solidar pe fus; 0,5 până la rulment')
        bolt(n+'Ax_M6',(a,y,z),(1,0,0),6,20,'strângere ax nerotativ M6, 12 în ax la presor / 14 la retur')
    # Jet posterior, orientat -Y,-Z. O singură perforare radială pe fiecare X.
    pipe=ring(368,1032,J,K,9,7)
    holes=[cyl((x,J,K),JD,.6,12) for x in range(568,833,12)];assert len(holes)==I['J40']['duze']
    pipe=pipe.cut(*holes)
    put('J40_Tub',pipe,S,'Distribuitor aer',IN,39,'Ø18×2 L664; 23×Ø1,2, pas 12, între X568 și 832')
    stop=cx(1023,1032,J,K,7).fuse(cx(1032,1036,J,K,10))
    put('J40_Capat',stop,LIGHT,'Dop jet',IN,3.2,'dop demontabil M14×1 nominal, etanșeitate necalificată')
    inlet=(cx(368,378,J,K,7).fuse(hexbar((347,J,K),(1,0,0),20,21))-cx(346,379,J,K,5))-cx(346,360,J,K,6.6)
    put('J40_Admisie',inlet,BRONZE,'Adaptor admisie',IN,7.4,'G1/4 femelă nominal, AF20×21; sudat, furtun necuprins')
    upright=box(396,404,J-25,J+25,540,674)-cx(395,405,J,K,9)
    upright-=cy(J+8,J+26,400,K,2.5)
    both('J40_Suport',upright,BLUE,'Montant jet',A,6.5,'8×50×134 sudat, gaură Ø18 aliniată și M5 lateral')
    both('J40_Blocare',cy(J+9,J+25,400,K,2.5)-hexbar((400,J+25,K),(0,-1,0),2.5,3),DARK,'Blocare orientare','oțel',.21,'M5 lungime 16, radial pe țeavă',ISO,'M5×16 vârf plat',NOM)
    # E3Z la ieșire; axa lungă pe Y, lentile pe X, șuruburile vin de jos.
    for name,(y,z) in I['optic_YZ'].items():
        a='PE_'+name+'_'; h=z-5.4
        seat=box(404,458,y-19,y+19,h-4,h).fuse(box(404,409,y-15,y+15,510,h-4))
        seat-=box(451,459,y-8,y+8,h-5,h+1)
        sensor=box(433,453,y-15.5,y+15.5,h,h+10.8)
        # Pană aproximată la ieșirea cablului / indicatorul superior (rotație de 90°).
        corner=b.Solid.extrude(b.Face(b.Wire.make_polygon([(432,y-16,h-1),(440,y-16,h-1),(432,y-8,h-1)],close=True)),(0,0,13))
        sensor=sensor.cut(corner).fuse(cy(y+15.5,y+17.6,441,z,1.9))
        for j,t in enumerate([-12.7,12.7]):
            sensor-=cz(h-1,h+12,450,y+t,1.5);seat-=cz(h-5,h+1,450,y+t,1.7)
            bolt(a+'M3_'+str(j),(450,y+t,h-4),(0,0,1),3,10,'consolă 4 + 6 în filet M3 nominal')
        both(a+'Console',seat,BLUE,'Consolă optică',A,4.2,'T4, 2 Ø3,4 pas 25,4; suport sudat pe obraz')
        for side,obj,role in [('S',sensor,'L'),('D',sensor.mirror(b.Plane.YZ.offset(X0)),'D')]:
            put(a+role,obj,DARK if side=='S' else '365366','Emițător' if side=='S' else 'Receptor','PBT',35,'10,8×20×31, 2 M3; axă optică la 12,7 de găuri; fără cablu',CAT,'Omron E3Z-T81-'+role+' 2M',NOM)
    both('Obraz',wall,BLUE,'Obraz portant',A,68,'T6, 3445×112, picioare sudate; M6 și treceri de ax')
    return SLD,rows

if __name__=='__main__':
    if not __debug__:raise SystemExit('Nu folosiți -O.')
    shapes,rows=create()
    asm=b.Compound(label='C_F2_K36',children=list(shapes.values()))
    print(len(rows),asm.bounding_box(),flush=True)
    assert b.export_step(asm,D/'C.step')
    with open(D/'piese.csv','w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,delimiter=';',lineterminator='\n'); w.writerow('id;familie;tip;material;cod;statut;eur;observatii'.split(';'));w.writerows(rows)
