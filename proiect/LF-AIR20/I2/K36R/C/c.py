"""K36R C • atelier virtuel, millimètres XYZ, build123d 0.13. Aucun automate.
OPENBLAS_NUM_THREADS=1 python -B c.py ; lit seulement F2, écrit seulement ici.
"""
import sys,os
sys.dont_write_bytecode=True
os.environ['OPENBLAS_NUM_THREADS']='1'
import build123d as b
from math import atan2,asin,sin,cos,sqrt,hypot,pi,degrees
from pathlib import Path
import csv,json
D=Path(__file__).resolve().parent
P=D.parent.parent/'F2'
# Punctele de suport sunt în plan YZ. Paralelele au aceeași lungime L.
L=180.; H=56.; B=28.; F=sqrt(L*L-B*B); Q=31.; Z=571.8; ZP=Z+B
STA={'31':(2493.,1),'32':(3138.,-1)}
R=21.; N=7.; T=.8; YN=82.; ZN=610.4
RT=30*3/(2*pi); TW=1.8; RT0=RT-TW/2
AA=atan2(ZN-Z,YN)+asin((R-N)/hypot(YN,ZN-Z))
AL='Al 6082'; ST='C45'; BR='bronz sinterizat'; MT='S355'; PU='PU armat'; PLA='84a1b2'; MET='b5c5cb'; DR='465e70'; G='92672e'; OR='dc974b'; RUB='286b67'; TR='334855'

def pose(k,h):
    p,s=STA[k]; assert 0<=h<=H
    f=sqrt(L**2-(h-B)**2)
    return p+s*f,Z+h,s*(asin((h-B)/L)+asin(B/L))

def box(x,X,y,Y,z,u):return b.Solid.make_box(X-x,Y-y,u-z,b.Plane(origin=(x,y,z)))
def c(x,X,y,z,r):return b.Solid.make_cylinder(r,X-x,b.Plane(origin=(x,y,z),z_dir=(1,0,0)))
def ring(x,X,y,z,r,i):return c(x,X,y,z,r)-c(x-1,X+1,y,z,i)
def slab(x,X,poly):return b.Solid.extrude(b.Face(b.Wire.make_polygon([(x,y,z) for y,z in poly],close=True)),(X-x,0,0))
def bar(x,X,p,q,y,z,r):
    d=hypot(y-p,z-q); u=(q-z)*r/d; v=(y-p)*r/d
    return slab(x,X,[(p+u,q+v),(y+u,z+v),(y-u,z-v),(p-u,q-v)]).fuse(c(x,X,p,q,r),c(x,X,y,z,r)).clean()

def loop(x,X,p,q,y,z,r,t):return bar(x,X,p,q,y,z,r+t)-bar(x-1,X+1,p,q,y,z,r)

def profile(y,t=0):
    # contur CCW: tangentă comună exterioară calculată pentru raze inegale
    a=AA; l=[]
    for u,z,r,start,end in [(y,Z,R,-pi/2-a,-pi/2+a),(y+YN,ZN,N,-pi/2+a,pi/2),(y-YN,ZN,N,pi/2,3*pi/2-a)]:
        l.append([(u+(r+t)*cos(w),z+(r+t)*sin(w)) for w in (start,(start+end)/2,end)])
    return l

def tread(y):
    def wire(t):
        arcs=profile(y,t);e=[]
        for i,arc in enumerate(arcs):
            e.append(b.Edge.make_three_point_arc(*[(480,*p) for p in arc]))
            e.append(b.Edge.make_line((480,*arc[-1]),(480,*arcs[(i+1)%3][0])))
        return b.Wire(e)
    return b.Solid.extrude(b.Face(wire(T),[wire(0)]),(440,0,0))

def hexcut(x,X,y,z,af):return slab(x,X,[(y+af/sqrt(3)*cos(i*pi/3),z+af/sqrt(3)*sin(i*pi/3)) for i in range(6)])

def pulley(x,X,y,z,r=7):
    # Diametrul de rulare este RT*2; dinții nu se modelează; flanșe de ghidaj.
    return c(x-1,X+1,y,z,RT0).fuse(c(x-3,x-1,y,z,16),c(X+1,X+3,y,z,16))-c(x-4,X+4,y,z,r)

def stop(p,s):
    # Bolț R5 deasupra brațului superior R11, tangent la h=56
    return p+s*(.55*F-16*B/L),ZP+Q+.55*B+16*F/L

def create():
    A={}; rows=[]; ids={}
    old=b.import_step(P/'C.step'); oldcsv=list(csv.reader((P/'piese.csv').open(encoding='utf-8'),delimiter=';')); header=oldcsv.pop(0)
    assert len(old.children)==len(oldcsv)==226
    for part,row in zip(old.children,oldcsv):
        n=part.label;assert n==row[0]
        if n.startswith(('C_31_','C_32_')):continue
        a=b.Solid(part.solids()[0].wrapped);a.label=n;a.color=part.color;A[n]=a;rows.append(row)
    assert len(A)==184,len(A)
    def put(n,o,col,f,m,obs,typ='PROPRIU',code=None,status='prototip dimensional'):
        n='C_'+n;assert n not in A and n.isascii()
        sols=o.solids();assert len(sols)==1 and sols[0].is_valid and sols[0].volume>0,n
        o=sols[0];o.label=n;o.color=b.Color('#'+col);A[n]=o
        rows.append([n,f,typ,m,(code or n) if typ=='PROPRIU' else (code or ''),status,'',obs])
    def both(n,o,*d):
        put(n+'_S',o,*d); put(n+'_D',o.mirror(b.Plane.YZ.offset(700)),*d)
    def belt(n,o,t):put(n,o,TR,'Curea sincronă',PU,t,'COMERCIAL','','rezervare, dinți echivalați; fără OEM')
    for k,(p,s) in STA.items():
        y=pose(k,0)[0]; u=ZP+Q; w=Z+Q; py,pz=stop(p,s)
        t=k+'_'; a=t+'a_'; e=t+'b_'; m=t+'mob_';v=t+'fixrot_';r=m+'rot_'
        # lagăre pe montant; cele două puncte se deplasează la fel
        ped=box(384,408,p-22,p+22,540,u+17).cut(c(383,409,p,ZP,10),c(383,409,p,u,5))
        both(t+'Turn',ped,DR,'Piedestal',MT,'24×44; sudat pe muchia Z540 a obrazului. Bucșă Ø20 jos, M10 sus')
        both(t+'BucsaFix',ring(384,408,p,ZP,10,7),G,'Lagăr radial fix',BR,'Ø20/14×24, alezaj funcțional nominal; joc din ajustaj')
        both(t+'SuportStop',box(392,404,py-12,py+12,540,pz+9)-c(391,405,py,pz,4),DR,'Montant limită',MT,'Sudat pe muchie la Z540; M8')
        both(t+'Opritor',c(394,404,py,pz,4).fuse(c(404,423,py,pz,5))-hexcut(419,424,py,pz,4),MET,'Limitator',ST,'M8, umăr Ø10; atinge brațul superior la 56 mm')
        for i,(z0,z1,pr,rad) in enumerate(((ZP,Z,a,7),(u,w,e,6))):
            link=bar(410,420,p,z0,y,z1,11).cut(c(409,421,p,z0,9),c(409,421,y,z1,9))
            both(pr+'Brat',link,OR,'Bielă paralelogram',AL,'L180 între axe, T10, două locașuri Ø18; R11 la extremități')
            for pos,Y,W in [('P',p,z0),('M',y,z1)]:
                both(pr+'Bucsa'+pos,ring(410,420,Y,W,9,rad),G,'Bucșă braț',BR,f'Ø18/{rad*2}×10, montată fix în braț; toleranțe neaplicate')
        # stift superior fix: umăr, gât pentru bucșă, cap de reținere
        stud=c(392,408,p,u,5).fuse(c(408,409.9,p,u,9),c(409.9,420.15,p,u,6),c(420.15,426,p,u,9))-hexcut(421,427,p,u,5)
        both(t+'PivotSus',stud,MET,'Bolț superior',ST,'M10×16, Ø12 între umeri; 0,25 axial total')
        # ax inferior: la stânga sincron, dreapta fus staționar în bucșă cu inele fixate
        put(t+'PivotD',c(974,1022,p,ZP,7),MET,'Fus interior dreapta',ST,'Ø14×48 fixat în lagăr; coliere reținute')
        for j,(x,X) in enumerate(((974,979.85),(990.1,991.9),(1016.1,1022))):
            put(t+'ColierD'+str(j),ring(x,X,p,ZP,9.5,7),DR,'Inel de reținere',ST,'Ø19/14, solidarizat prin fretare/adeziv')
        put(v+'Fus',c(351 if k=='31' else 315,452,p,ZP,7),MET,'Arbore sincron',ST,'Ø14, curele calate prin ajustaj și adeziv; limite de cuplu de validat')
        for j,(x,X) in enumerate(((381,383.9),(408.1,409.9),(420.15,427))):
            put(v+'Inel'+str(j),ring(x,X,p,ZP,9.5,7),DR,'Inel de reținere',ST,'Ø19/14 calat; garda față de lagăr 0,1')
        for name,x,X,Y,W in [(v+'Comun',357,377,p,ZP),(v+'Plecare',431,447,p,Z),(r+'Sosire',431,447,y,Z)]:
            if name==v+'Plecare':W=ZP
            put(name,pulley(x,X,Y,W),PLA,'Fulie cu flanșe',AL,'30 dinți pas 3, interfață idealizată netedă; Ø14, flanșe Ø32, blocare prin fretare/adeziv')
        belt(a+'Curea',loop(431,447,p,ZP,y,Z,RT0,TW),'L450, 150 dinți, lățime 16; ramuri egale, axe coaxiale articulațiilor')
        # central: fus integrat cu dopul, tub ușor, două bucșe în portbandă
        put(r+'Tambur',ring(463,937,y,Z,R,19),MET,'Cilindru presor',AL,'Ø42/38 L474; suprafață aderentă inclusă în cotă; dopuri solidarizate')
        both(r+'Fus',c(404,463,y,Z,7).fuse(c(463,480,y,Z,19)),PLA,'Dop cu fus de presare',AL,'Ø38×17, fus Ø14×59; calare pe tub prin adeziv; tratament pe fus')
        for j,(x,X) in enumerate(((404,409.85),(420.15,426),(451,453.85),(462.15,463))):
            both(r+'Inel'+str(j),ring(x,X,y,Z,9.5,7),DR,'Inel limitator',ST,'Ø19/14, fixat axial pe fus; frecare laterală de controlat')
        both(m+'Palier',ring(454,462,y,Z,10,7),G,'Palier portbandă',BR,'Ø20/14×8; joc real de selectat după încărcare')
        # Nivel superior: tirant legat prin bolțuri la ambele plăci
        tie=c(462,938,y,w,7).cut(c(461,477,y,w,4),c(923,939,y,w,4))
        put(m+'Tirant',tie,MET,'Traversă de casetă',AL,'Ø14 × 476, M8 pe fiecare capăt; închide caseta')
        pin=c(404,409.85,y,w,9).fuse(c(409.85,454,y,w,6),c(454,475,y,w,4))-hexcut(403,409,y,w,6)
        both(m+'Pivot',pin,DR,'Bolț mobil',ST,'Ø12×44,15 + M8×21, 13 în tirant; reazem pe distanțier')
        both(m+'Distantier',ring(420.1,454,y,w,8,6.05),PLA,'Distanțier bolț',AL,'Ø16/12,1 L33,9 lipit pe portbandă; joc axial bielă 0,25')
        # placa profilată: obraji laterali care urmăresc rampa; cilindri de intrare cu flanșe
        fl=slab(454,462,[(y-YN,ZN-7.7),(y-11,Z-11),(y+11,Z-11),(y+YN,ZN-7.7),(y+YN,ZN+7.7),(y-YN,ZN+7.7)])
        fl=fl.fuse(c(454,462,y-YN,ZN,7.7),c(454,462,y+YN,ZN,7.7)).clean().cut(c(453,463,y,Z,10),c(453,463,y,w,4.3))
        for su,g in [('A',-1),('B',1)]:
            yn=y+g*YN
            fl=fl.cut(c(453,463,yn,ZN,5.5))
            both(m+'Ghid'+su,ring(454,462,yn,ZN,5.5,4),G,'Lagăr de atac',BR,'Ø11/8×8 în placă; joc radial prin ajustaj')
            # fusuri simetrice, două flanșe, tub lung pe dopuri
            put(m+su+'_rot_Tub',ring(463,937,yn,ZN,N,5),MET,'Rolă de intrare',ST,'Ø14/10 L474; 2 flanșe de ghidare, se controlează săgeata')
            both(m+su+'_rot_Dop',c(450,463,yn,ZN,4).fuse(c(463,475,yn,ZN,5)),PLA,'Dop rolă',ST,'Ø10×12 lipit în tub; fus Ø8×13')
            both(m+su+'_rot_Inel',ring(450,453.8,yn,ZN,5.6,4),DR,'Inel limitator',ST,'Ø11,2/8, fixat pe fus, 0,2 până la lagăr')
            flange=ring(475,478,yn,ZN,8.15,7)
            flange=b.fillet([e for e in flange.edges() if e.geom_type==b.GeomType.CIRCLE and e.radius>8],.4)
            both(m+su+'_rot_Flansa',flange,G,'Ghidaj rotativ',AL,'Ø16,3/14 L3 R0,4; 2 mm lateral până la bandă; pe ambele sensuri')
        both(m+'Portbanda',fl,OR,'Placă oscilantă',AL,'T8; 2×Ø11; Ø20; Ø8,6 pentru M8; închide caseta cu tirantul')
        put(m+'Banda',tread(y),RUB,'Bandă scurtă bidirecțională',PU,'440×0,8; elastică subțire; dos cu frecare mare; Ø14 minim de calificat','COMERCIAL','','specificație de selecție; fără OEM')
        ids[k]=dict(prefix_osc='C_'+a,prefix_osc_sus='C_'+e,prefix_translatie='C_'+m,prefix_rot_fix='C_'+v,prefix_rot_mobil='C_'+r,pivot_YZ=[p,ZP],pivot_sus_YZ=[p,u],centru_YZ=[y,Z],centru_sus_YZ=[y,w],semn_osc_X=s,R=R+T/2,R_ext=R+T,h_mm=[0,H],opritor_YZ=[py,pz],banda='C_'+m+'Banda',nasuri=[dict(prefix='C_'+m+nm+'_rot_',centru_YZ=[y+g*YN,ZN],R=N+T/2) for nm,g in [('A',-1),('B',1)]],arce_fibra_YZ=profile(y,T/2))
    p=STA['32'][0];z=ZP
    belt('MP_Curea',loop(357,377,STA['31'][0],z,p,z,RT0,TW),'L1380 la pas 3, 460 dinți, lățime 20, transmisie comună 1:1')
    # motor pancake: interfață de studiu + placă sudată printr-o consolă sub curea
    foot=box(343,351,p-51,p+51,z-51,z+51)-c(342,352,p,z,21.1)
    env=c(267,343,p,z,50).fuse(c(343,347,p,z,21))-c(311,348,p,z,12.5)
    for j in range(4):
        dy=40*cos(pi/4+j*pi/2);dz=40*sin(pi/4+j*pi/2)
        foot-=c(342,352,p+dy,z+dz,3.3);env-=c(331,344,p+dy,z+dz,3)
        screw=c(333,351,p+dy,z+dz,3).fuse(c(351,357,p+dy,z+dz,5))-hexcut(354,358,p+dy,z+dz,5)
        put('MP_Vis'+str(j),screw,DR,'Șurub CHC','8.8','T8 + 10 util; model nominal, filet omis','STANDARD','M6x18','interfață de studiu')
    put('MP_Rezerva',env,OR,'Rezervare MP','mixt','Ø100 L76, pilot Ø42, 4 M6 Ø80. Un servo comun sincronizat cu MC','COMERCIAL','','interfață propusă, NU OEM')
    put('MP_rot_Cuplaj',ring(313,347,p,z,12,7),G,'Ieșire tubulară MP',ST,'Ø24/14; solidarizare prin ajustaj adeziv; face parte din rezerva MP','COMERCIAL','','intern grup MP, nu achiziție în plus')
    put('MP_Placa',foot,PLA,'Placă adaptor',MT,'102×102×8; Ø42,2, 4 Ø6,6, sudată de consolă')
    put('MP_Consola',box(351,384,p-20,p+20,552,563),DR,'Consolă MP',MT,'L33×40×11; sudată de piedestal și placa MP; sub curea')
    I=json.loads((P/'interfata.json').read_text(encoding='utf8'))
    del I['rot_rola_absolut_rad_per_mm_Y'];I.update(ids)
    I.update(dict(lege_osc_X_rad='semn_osc_X * (asin((h-28)/180)+asin(28/180))',translatie_YZ=['semn_osc_X*(sqrt(180**2-(h-28)**2)-sqrt(180**2-28**2))','h'],grupe='a_ rotire pivot_YZ; b_ rotire pivot_sus_YZ; mob_ numai translație, apoi rotiri proprii la centrele translatate. A și B sunt nasuri spre -Y și +Y. Arcele sunt început/mijloc/final, în sens +X, unite tangent în ordine ciclică.',s='mm semnați ai covorului C spre +Y, h31 și h32 independente; radiani +X. Revenire numai prin gravitație, fără impact modelat.',MP=dict(pivot_YZ=[p,z],prefix='C_MP_rot_',rot_X_rad_per_mm_Y=1/(R+T/2),rot_fus_si_tambur='s/21.4, absolut; nasuri s/7.4; benzile de jos +s față de casetă, sus -s. Fără compensare ΔY la ridicare.',R_pitch=RT,banda='C_MP_Curea',curele_brat='C_31_a_Curea, C_32_a_Curea',drum_comun_mm='R_pitch*s/21.4',drum_pe_brat_mm='R_pitch*(s/21.4-osc_X_rad)')))
    return A,[header]+rows,I

if __name__=='__main__':
    assert __debug__
    A,rows,I=create(); print(len(A),'piese',flush=True)
    assert b.export_step(b.Compound(label='C_F2_K36R',children=list(A.values())),D/'C.step')
    with (D/'C.csv').open('w',newline='',encoding='utf8') as f:csv.writer(f,delimiter=';',lineterminator='\n').writerows(rows)
    (D/'miscare.json').write_text(json.dumps(I,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
