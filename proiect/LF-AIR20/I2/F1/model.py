#!/usr/bin/env python3
"""K36 F1 — poziția de referință, mm, sistemul I2. Python cu build123d; fără comenzi utilaj.
Reazeme și orificii nominale, fără suduri/filete elicoidale. Limitele modelelor comerciale: README.md.
"""
import os,sys
os.environ['OPENBLAS_NUM_THREADS']='1'
sys.dont_write_bytecode=True
from pathlib import Path
import json,csv,math
import build123d as b

D=Path(__file__).resolve().parent
I=json.loads((D/'interfata.json').read_text(encoding='utf-8'))
P=b.Pos
Y0=2810.
C='https://ca01.smcworld.com/catalog/en/actuator/MGP-Z-E/6-2-2-p0423-0494-mgp_en/data/6-2-2-p0423-0494-mgp_en.pdf'
NSK='https://www.nsk.com/engineering/products/bearings/ball-bearings/deep-groove-ball-bearings/single-row-deep-groove-ball-bearings/6001dducm-apn.html'
STEEL='S235JR'; AL='EN AW-6082'; INOX='Inox'; BR='POM-C'; PUR='PU non-marcant'; FIX='Oțel 8.8'; AX='C45'
RHO={STEEL:7.85,AL:2.70,INOX:7.90,BR:1.42,PUR:1.20,FIX:7.85,AX:7.85}
FRAME='365867'; ARMS='317D85'; LIGHT='CEDAE1'; POLISH='A8BBC5'; DARK='445566'; TEAL='19796F'; SIGNAL='E29034'; FRICTION='354852'

def one(s):
    so,=s.solids();return so

def cub(x,y,z,a,d,h):
    return P(x,y,z)*b.Solid.make_box(a,d,h)

def bar(x,y,z,a,d,h,t,dr):
    e=[t,t,t];e[dr]=-1
    return one(cub(x,y,z,a,d,h)-cub(x+e[0],y+e[1],z+e[2],a-2*e[0],d-2*e[1],h-2*e[2]))

def cyl(d,l,p,n):
    return b.Solid.make_cylinder(d/2,l,b.Plane(origin=p,z_dir=n))

def X(x,y,z,d,l,s=1):return cyl(d,l,(x,y,z),(s,0,0))
def Y(x,y,z,d,l,s=1):return cyl(d,l,(x,y,z),(0,s,0))
def Z(x,y,z,d,l,s=1):return cyl(d,l,(x,y,z),(0,0,s))

def tube(x,y,z,d,r,l):return one(X(x,y,z,d,l)-X(x-1,y,z,r,l+2))

def angle_pos(x,y,z,ax,s):
    """Leagă axa locală +Z de sensul de ÎNȘURUBARE."""
    return P(x,y,z)*([b.Rot(Y=90*s),b.Rot(X=-90*s),b.Rot(X=180 if s<0 else 0)][ax])

def cap(x,y,z,m,L,ax,s):
    dia,hexw,dep={5:(8.5,4,2.5),6:(10,5,3),8:(13,6,4),10:(16,8,5)}[m]
    head=Z(0,0,-m,dia,m)
    def H(k):return (hexw/math.sqrt(3)*math.cos(k*math.pi/3),hexw/math.sqrt(3)*math.sin(k*math.pi/3),-m-.2)
    tool=b.Solid.extrude(b.Face(b.Wire.make_polygon([H(k) for k in range(6)],close=True)),(0,0,dep+.2))
    return angle_pos(x,y,z,ax,s)*one((head-tool)+Z(0,0,0,m,L))

class Grup:
    def __init__(self):self.p={};self.bom=[];self.m={}
    def add(self,n,o,f,mat,code,eur,obs,c=LIGHT,kind='PROPRIU',state='Proiect; de probat',kg=None):
        k='F1_'+n
        assert k.isascii() and k not in self.p,k
        so=one(o);assert so.is_valid and so.volume>0,k
        so.label=k;so.color=b.Color('#'+c)
        self.p[k]=so
        self.m[k]=kg if kg is not None else RHO[mat]*so.volume*1e-6
        self.bom.append((k,f,kind,mat,code,state,f'{eur:.2f}' if eur is not None else '',obs))
    def bolt(self,n,x,y,z,m,L,ax,s,usage):
        self.add(n,cap(x,y,z,m,L,ax,s),'Șurub CHC',FIX,f'ISO 4762 M{m}×{L}',.35,usage,DARK,'STANDARD','Cote nominale, fără elice')
    def portal(self):
        # Cadru secundar sudat, capetele verticale pe lonjeroanele principale Z680.
        for sd,x in [('S',225),('D',1145)]:
            sidebeam=bar(x,2544,995,30,532,40,3,1)
            for z21 in ('21','22'):
                y=I[z21]['pivot_YZ'][0]
                self.add('Picior_'+sd+'_'+z21,bar(x,y-20,680,30,40,305,3,2),'Picior',STEEL,'P01',4.9,'30×40×3 L305; sudat pe lonjeronul Z680 și la P08',FRAME)
                boss=cub(x,y-20,985,30,40,10)-Z(x+15,y,984,8,12)
                self.add('Talpa_'+sd+'_'+z21,boss,'Reazem filetat',STEEL,'P08',1.8,'30×40×10; M8 străpuns; sudat la P01',FRAME)
                sidebeam=sidebeam.cut(Z(x+15,y,994,9,8),Z(x+15,y,1030,18,6))
                self.bolt('Portal_'+sd+'_'+z21,x+15,y,998,8,12,2,-1,'În interiorul P02, prin peretele inferior; prindere 9 în P08')
            self.add('Grinda_'+sd,sidebeam,'Grindă laterală',STEEL,'P02',7.5,'30×40×3 L532; sprijin P03, P04',FRAME)
            self.add('Stalp_'+sd,bar(x,2843,1035,30,40,220,3,2),'Stâlp',STEEL,'P03',3.9,'30×40×3 L220; sudat la P02 și P05',FRAME)
        self.add('Traversa',bar(220,2843,1255,960,40,80,3,0),'Traversă portal',STEEL,'P05',18,'80×40×3 L960',FRAME)
        for a in ['21','22']:
            yp,zp=I[a]['pivot_YZ'];s=I[a]['semn_osc_X']
            beam=bar(220,yp-40-6*s,1035,960,80,40,3,0)
            for x in (240,1160):beam=beam-Z(x,yp,1034,18,42)
            self.add('Punte_'+a,beam,'Traversă pivot',STEEL,'P04',18,'80×40×3 L960; intradosul limitează coborârea brațelor',FRAME)
            for sd,x in [('S',490),('D',898)]:
                lug=cub(x,yp-18,zp-18,12,36,42)-X(x-1,yp,zp,10,14)
                self.add('Ureche_'+a+'_'+sd,lug,'Ureche pivot',STEEL,'P06',2.5,'12×36×42; M10 pe 12; sudură la P04, alezare coaxială după fixare',FRAME)
    def presor(self,a):
        # Aceleași repere, montate în oglindă. 21 pe A; 22 pe B, ambele în reperul fix.
        d=I[a];y,z=d['centru_YZ'];yp,zp=d['pivot_YZ'];s=d['semn_osc_X'];m=a+'_mob_';r=m+'rot_'
        dist=math.hypot(y-yp,z-zp);ext=31.5*dist/140
        for side,x,i in [('S',504,1),('D',896,-1)]:
            # Un singur contur laser oblong prelungit în spatele pivotului; bucșă cu guler extern.
            arm=one(cub(0,-ext,-16,6,dist+ext,32).fuse(X(0,-ext,0,32,6),X(0,dist,0,32,6))).clean()
            arm=arm.cut(X(-1,0,0,16,8),X(-1,dist,0,6.6,8))
            arm=P(x if i>0 else x-6,yp,zp)*b.Rot(X=math.degrees(math.atan2(z-zp,y-yp)))*arm
            self.add(m+'Brat_'+side,arm,'Braț oscilant',STEEL,'R01',5.8,'Laser 6, pas %.3f, alezaj Ø16 + trecere Ø6,6; talon limitator'%dist,ARMS)
            sleeve=(X(x,yp,zp,16,6,i)+X(x,yp,zp,21,1.75,-i))-X(x-2*i,yp,zp,12.1,9,i)
            self.add(m+'Bucsa_'+side,sleeve,'Bucșă pivot',BR,'R02',2.3,'Guler 21×1,75; presat OD16, alezat Ø12,1 după montaj',SIGNAL)
            # Șurub special. Capul apasă exclusiv prin umăr pe ureche, nu pe braț.
            screw=cap(x+6*i,yp,zp,10,20,0,-i)+X(x+6*i,yp,zp,12,8,-i)
            self.add(a+'_Pivot_'+side,screw,'Pivot demontabil',AX,'R03',6.5,'M10×12; umăr Ø12×8; cap Ø16×10 cu hexagon 8. Asigurare filetată necesară',POLISH)
            self.bolt(m+'Surub_'+side,x,y,z,6,18,0,i,'Traversează brațul 6 și intră 11,8 în axul R04')
            start=510 if i==1 else 875
            self.add(m+'Distantier_'+side,tube(start,y,z,15,12.2,15),'Distanțier',AX,'R05',1.95,'Ø15/12,2 L15; împinge numai inelul interior',POLISH)
            bx=525 if i==1 else 867
            # Rulmentul se contabilizează ca piesă indivizibilă; fețele inelelor și degajare etanșări.
            br=tube(bx,y,z,28,12,8)
            br=br.fillet(.3,[e for e in br.edges() if e.geom_type==b.GeomType.CIRCLE])
            for u in [bx-.1,bx+7.74]:br=br-tube(u,y,z,24.6,16.4,.36)
            self.add(m+'NSK_'+side,br,'Rulment de rolă','Oțel + elastomer','NSK 6001DDUCM',5.6,'Ø12/28×8. Intern omis; adâncirea fețelor este ilustrativă. '+NSK,POLISH,'COMERCIAL','Reconstituit: interfețe nominale, nu STEP OEM',.022)
            # Pe D, alezaj mai adânc cu 0,5: fără închidere axială rigidă simultană pe două reazeme.
            sx=525 if i==1 else 857
            capr=tube(sx,y,z,56,24,18)-X((524 if i==1 else 866.5),y,z,28,(9 if i==1 else 9.5))
            self.add(r+'Butuc_'+side,capr,'Butuc de rolă',AL,'R06'+side,7.4,'Ø56 L18; alezaj Ø28×'+('8, fixat' if i==1 else '8,5, flotant axial')+'; asamblare lipită în R07',LIGHT)
        shaft=X(510.2,y,z,12,379.6)+X(533,y,z,15,334)
        shaft=shaft.cut(X(510,y,z,6,15.2),X(890,y,z,6,15.2,-1))
        self.add(m+'Ax',shaft,'Ax mort',AX,'R04',14,'L379,6. Ø15 L334 între umerii de reazem; 2×Ø12 L22,8 cu M6×15. R racord≤0,3',POLISH)
        self.add(r+'Tub',tube(525,y,z,60,56,350),'Corp rolă',AL,'R07',9,'Tub Ø60×2 L350; verificați ovalitatea înainte de lipire',LIGHT)
        skin=tube(525,y,z,62,60,350)
        skin=skin.fillet(.65,[e for e in skin.edges() if e.geom_type==b.GeomType.CIRCLE and abs(e.radius-31)<1e-5])
        self.add(r+'Mantaua',skin,'Înveliș rolă',PUR,'R08',13,'Strat 1 legat de R07, Ø62 finit, L350, muchii R0,65; duritate după încercări',FRICTION)
    def vertical(self):
        # SMC MGPM25-140Z, cod cursă intermediară cu distanțier. FA 9, FB 7, G 42, H 93, S 38, T 91.
        # Montaj orizontal al celor patru M5 pe fața opusă racordurilor, tijele spre -Z.
        pad=cub(640,2831,1216,120,12,180)
        body=one(cub(653.5,2789,1216,93,42,187.5))
        body=body.fillet(1.5,body.edges().filter_by(b.Axis.Z))
        self.add('Z_Tija',Z(700,Y0,1209,10,160),'Tijă actuator','Oțel','SMC MGPM25-140Z',None,'1/5 ansamblu unic, preț la corp. Capăt intern schematic.',POLISH,'COMERCIAL','Tijă Ø10 după catalog',.0)
        body=body-Z(700,Y0,1215,10.2,160)
        for j,x in enumerate([668,732]):
            body=body-Z(x,Y0,1215,16,190)
            self.add('Z_Ghidaj_'+str(j),Z(x,Y0,1209,16,218.5),'Tijă ghidaj','Oțel','SMC MGPM25-140Z',None,'1/5 ansamblu unic, preț la corp. Ø16, interax 64, depășire spate 24.',POLISH,'COMERCIAL','Reconstituit după desen p.449',.0)
        for j,(x,z) in enumerate([(x,z) for z in (1233,1353) for x in (683,717)]):
            # OA 5.4, OB 9.5, OL 5.5; YY M6×12 nominal în spate. Folosim șurubul străpuns M5.
            body=body.cut(Y(x,2788,z,5.4,44),Y(x,2788,z,9.5,6.5),Y(x,2832,z,6,13,-1))
            pad=pad-Y(x,2830,z,5,14)
            self.bolt('Vertical_M5_'+str(j),x,2794.5,z,5,45,1,1,'Corp la P07: lamaj Ø9,5×5,5, pătrundere 8,5 în M5')
        self.add('Suport_SMC',pad,'Placă de bază actuator',STEEL,'P07',8.5,'120×180×12; 4×M5 pas 34×120; sudată la P05, rectificare după sudare',FRAME)
        for x in [659,741]:
            for y in [2795,2825]:body=body-Z(x,y,1404.5,6,16,-1)
        for z in [1227.5,1393.5]:body=body-Y(670,2788,z,9.728,11)
        # Trei grupe de cote de montare din fig. 449; cuplaj intern și porturi secundare nefuncționale în STEP.
        self.add('SMC_Corp',body,'Cilindru ghidat','Al + oțel','SMC MGPM25-140Z',186,'1 ansamblu = 5 solide, preț estimat doar aici. Distanțier 10 pe baza de 150, Rc 1/8, fără senzori. '+C,LIGHT,'COMERCIAL','Reconstrucție dimensională de montaj p.432–434,449; nu OEM',2.25)
        front=cub(654.5,2791,1200,91,38,9)
        barres=cub(540,2800,1170,320,20,30).fuse(cub(640,2791,1170,120,38,30)).clean()
        barres=barres-cub(539,2808,1169,322,4,21)
        for j,(x,y) in enumerate([(x,y) for x in (661,739) for y in (2797,2823)]):
            front=front-Z(x,y,1199,6,11)
            barres=barres-Z(x,y,1169,6.6,32)
            self.bolt('Z_M6_'+str(j),x,y,1170,6,40,2,1,'Mâner 30 + M6 traversant 9; ieșire 1 în spațiul de 7')
        self.add('Z_Placa',front,'Placă mobilă','Oțel','SMC MGPM25-140Z',None,'1/5 ansamblu unic. NN M6 străpuns 78×26. Preț la corp.',POLISH,'COMERCIAL','Reconstituit după desen p.449',.0)
        # Limbă integrală, racord transversal + muchii R1,95 (rămâne 0,10 plan la vârf).
        blade=cub(540,2808,1010,320,4,180)
        blade=blade.fillet(8,[e for e in blade.edges().filter_by(b.Axis.Y) if e.center().Z<1011])
        blade=blade.fillet(1.95,[e for e in blade.edges().filter_by(b.Axis.X) if e.center().Z<1011])
        for j,x in enumerate([560,615,785,840]):
            blade=blade-Y(x,2807,1180,5.5,6)
            barres=barres.cut(Y(x,2799,1180,5.5,10),Y(x,2811,1180,5,10))
            self.bolt('Z_Fix_limba_'+str(j),x,2800,1180,5,20,1,1,'8+4+8; al doilea obraz este filetat M5')
        self.add('Z_Suport',barres,'Bară de antrenare',AL,'L01',19,'320×38/20×30, canal de prindere 4×20; ajustaj la limba măsurată, M5 pe o singură falcă',ARMS)
        self.add('Z_Limba',blade,'Limbă de pliere',AL,'L02',14,'320×180×4, colțuri R8, nas R1,95 pe ambele fețe, finisare neagresivă; test la agățare',SIGNAL)
    def build(self):
        self.portal()
        for n in ('21','22'):self.presor(n)
        self.vertical()
        return self
    def save(self):
        ass=b.Compound(children=list(self.p.values()),label='K36_F1')
        assert b.export_step(ass,D/'F1.step')
        with (D/'piese.csv').open('w',encoding='utf-8',newline='') as f:
            c=csv.writer(f,delimiter=';');c.writerow('id;familie;tip;material;cod;statut;eur;observatii'.split(';'));c.writerows(self.bom)
        print(ass.bounding_box(),len(self.p),'solide; buget EUR',round(sum(float(i[6]) for i in self.bom if i[6]),2))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Nu dezactivați verificările.')
    Grup().build().save()
