"""ATF-01 / C380-I2 K36 • A continuu, B translatabilă. Coordonate absolute în mm.
Rulare: OPENBLAS_NUM_THREADS=1 python -B ab.py. Vezi README.md pentru limite.
B_* -> transformare unică Y=-b (inclusiv tija); G_* rămân pe cadru.
"""
from pathlib import Path
import sys,os,math,csv
from copy import deepcopy
os.environ['OPENBLAS_NUM_THREADS']='1'
sys.dont_write_bytecode=True
import build123d as b
D=Path(__file__).resolve().parent
P=b.Pos; X=b.Axis.X; Y=b.Axis.Y; Z=b.Axis.Z
AL='Al'; ST='S235'; AX='C45'; BR='bronz'; BOLT='8.8'
C_AL='a8bac5'; C_ST='5d7286'; C_WALL='46667d'; C_TUBE='8ba1ac'; C_AX='c4c9cd'; C_SCREW='364353'; C_BR='bd9659'; C_MOT='286f78'; C_HI='cd813d'; C_BELT='548d87'
OWN='PROPRIU'; STD='STANDARD'; COM='COMERCIAL'
SPECS={'A':(95.,2761.5,15),'B':(2858.5,3595.,9)}
Z0=735.; Z1=918.5; RAD=30.; T=1.5; W=51.; PITCH=54.; TRAVEL=24.
FEET=(215,745,1410,2075,2470,2670); SADDLES=(3025,3475)
PARTS={}; ROWS=[]
def emit(name,s,fam,col,mat,code,price,info='',kind=OWN,state='PROIECT'):
    assert name.isascii() and name not in PARTS and name.startswith(('A_','B_','G_')),name
    ss=s.solids(); assert len(ss)==1 and ss[0].is_valid and ss[0].volume>0,name
    q=ss[0]; q.label=name; q.color=b.Color('#'+col)
    PARTS[name]=q; ROWS.append([name,fam,kind,mat,code,state,price,info]);return q

def box(a,c,d,e,f,g):return b.Solid.make_box(c-a,e-d,g-f,b.Plane(origin=(a,d,f)))
def cyl(x,y,z,v,l,r):return b.Solid.make_cylinder(r,l,b.Plane(origin=(x,y,z),z_dir=v))
def cx(a,c,y,z,r):return cyl(a,y,z,(1,0,0),c-a,r)
def cy(x,a,c,z,r):return cyl(x,a,z,(0,1,0),c-a,r)
def cz(x,y,a,c,r):return cyl(x,y,a,(0,0,1),c-a,r)
def rd(s,axis,r):return b.fillet(s.edges().filter_by(axis),r)
def rhs(a,c,y,dy,z,h,t):
    return rd(box(a,c,y-dy/2,y+dy/2,z,z+h),X,1.5*t)-rd(box(a-1,c+1,y-dy/2+t,y+dy/2-t,z+t,z+h-t),X,.5*t)
def slot(a,c,y,z,r,d):
    if not d:return cx(a,c,y,z,r)
    return (box(a,c,y-d,y+d,z-r,z+r)+cx(a,c,y-d,z,r)+cx(a,c,y+d,z,r)).clean()
def hexbar(p,v,L,flat):
    pl=b.Plane(origin=p,z_dir=v)
    return b.Solid.extrude((pl*b.RegularPolygon(flat/math.sqrt(3),6)).face(),b.Vector(v)*L)
def cap(p,v,d,L):
    h={6:10,8:13}[d]/2; k={6:5,8:6}[d]; a=b.Vector(p); v=b.Vector(v);o=a-v*d
    return (cyl(*a,v,L,d/2)+cyl(*o,v,d,h))-hexbar(o-v,v,d*.6+1,k)
def nutY(x,y,z,d,af,h):return hexbar((x,y,z),(0,1,0),h,af)-cy(x,y-1,y+h+1,z,d/2)
def addbolt(name,s,d,L,note=''):
    emit(name,s,'Șurub CHC',C_SCREW,BOLT,f'M{d}x{L}',.18,note,STD,'NOMINAL')
def reflect(q):return q.mirror(b.Plane((700,0,0),z_dir=(1,0,0)))
def sided(q,side):return reflect(q) if side=='D' else q
def axial_retainer(x,y,z):
    # Șurub M6 cu cap înecat la coordonata x, vârf spre +X
    return b.Solid.make_cone(6,3,3,b.Plane((x,y,z),z_dir=(1,0,0)))+cx(x+3,x+16,y,z,3)-hexbar((x-1,y,z),(1,0,0),3.6,4)

def belts(k,start,end,n):
    def loop(r):return rd(box(-W/2,W/2,start-r,end+r,Z0-r,Z1+r),X,r)
    q=loop(RAD+T)-loop(RAD)
    L=2*(end-start+Z1-Z0)+2*math.pi*(RAD+T/2)
    assert abs(q.volume-W*T*L)<1.e-4
    for j in range(n):
        x=700+PITCH*(j-n//2)
        emit(f'{k}_Banda_{j+1:02}',P(x,0,0)*deepcopy(q),'Bandă 51×1,5',C_BELT if j%2 else '5b9791','textil / PU',f'51x1.5 L{L:.2f}',round(L*.0055,2),'Fibră mediană montată. Furnizor, pretensionare, tracking și lipire la cald de confirmat.',COM,'REZERVARE')

def drum(k,h,y,z,drive):
    nm=f'{k}_T{h}_'
    emit(nm+'Tambur',cx(292,1108,y,z,RAD)-cx(290,1110,y,z,27),'Manta tambur',C_TUBE,AL,'60x3 L816',24,'Finisat Ø60 inclusiv suprafața de tracțiune. Alezare locală la capete.')
    for side in ('S','D'):
        name=nm+side+'_';motor=drive and side=='S'
        def put(q):return sided(q,side)
        # Cep în trepte dintr-un semifabricat; montaj prin lipire cilindrică în manta.
        q=cx(292,315,y,z,27)+cx(278,292,y,z,12.5)+cx(266,278,y,z,10)
        edges=[e for e in q.edges() if e.geom_type==b.GeomType.CIRCLE and abs(e.radius-10)<1.e-6 and abs(e.center().X-278)<1.e-6]
        q=b.fillet(edges,.3)
        if motor:
            q+=cx(147,266,y,z,9)
            q-=cx(145,165,y,z,3)
            q-=box(146,230,y-3,y+3,z+5.5,z+11)
            q-=cz(230,y,z+5.5,z+11,3)
            key=rd(box(168,228,y-3,y+3,z+5.5,z+11.5),Z,2.98)
            emit(name+'Pana',key,'Pană paralelă',C_HI,AX,'6x6x60',1.2,'Canal deschis, lățime nominală, retenție de validat.',STD,'NOMINAL')
        else:
            q-=cx(265,284,y,z,3)
        emit(name+'Fus',put(q),'Fus motor' if motor else 'Fus liber',C_AX,AX,'D54-25-20-18 L168' if motor else 'D54-25-20 L49',35 if motor else 14,'Suprafață de solidarizare Ø54×23, umăr Ø25 R0,3; asigurare electrochimică Al/oțel necesară.')
        washer=147 if motor else 266
        disc=cx(washer-4,washer,y,z,13 if motor else 12.5)-cx(washer-5,washer+1,y,z,3.3)
        disc-=b.Solid.make_cone(6.3,3.3,3,b.Plane((washer-4,y,z),z_dir=(1,0,0)))
        emit(name+'Opritor',put(disc),'Opritor axial',C_AX,AX,'D26x4' if motor else 'D25x4',2.5,'Înecare 90°; la motor reține capătul grupului, nu apasă pe carcasă.')
        emit(name+'Surub',put(axial_retainer(washer-3.7,y,z)),'Șurub înecat',C_SCREW,BOLT,'M6x16',.16,'12,3 mm angajați, înecare 0,3 mm la cap.',STD,'NOMINAL')
        bearing=cx(266,278,y,z,21)-cx(265,279,y,z,10)
        bearing=b.fillet(bearing.edges().filter_by(b.GeomType.CIRCLE),.6)
        # Marcarea etanșărilor prin degajările marginale (un volum / rulment).
        for aa,bb in ((265,266.4),(277.6,279)):
            bearing-=cx(aa,bb,y,z,18.5)-cx(aa-1,bb+1,y,z,13)
        emit(name+'Rulment',put(bearing),'Rulment radial','717c89','oțel / NBR','NSK 6004DDUCM',9.8,'20×42×12, r min. 0,6. Profil de contact conform catalogului; interior și etanșări convenționale.',COM,'INTERFATA_CATALOG')

def motor(k,y):
    # Volum destinat achiziției; intrarea electrică nu este desenată.
    z=Z0
    q=rd(box(147,245,y-50,y+50,z-50,z+50),X,12)
    q+=cz(195,y,785,799,45); q+=cz(195,y,799,928,43); q+=cz(195,y,928,943,40)
    q+=box(230,255,y-16,y+16,774,842)
    q-=cx(146,257,y,z,9); q-=box(146,257,y-3,y+3,z+6,z+11.8)
    q-=cx(222,257,y,824,6.2)
    emit(k+'_Motor_rezerva',q,'Motoreductor cu encoder',C_MOT,'ansamblu',f'MR-{k} D18 i8',375,'Rezervare proprie, inclusiv ureche de reacție. Nu indică motor selectat, preț confirmat sau interfețe de furnizor.',COM,'REZERVARE')
    pin=cx(241,261,y,824,6)+cx(261,262,y,824,8)+cx(262,275,y,824,5)
    emit(k+'_Bolt_reactie',pin,'Bolț anticuplu',C_HI,AX,'D12-M10 L34',7,'Filet 13 în sanie, braț 89; joc în ureche 0,2 radial. Deblocare după extragerea motorului.')

def bearing_unit(k,side,y,mobile):
    nm=k+('_Reglaj_' if mobile else '_Canal_')+side+'_'
    u=1 if k=='A' else -1
    def put(s):return sided(s,side)
    def along(s):return put(s if u==1 else s.mirror(b.Plane((0,y,0),z_dir=(0,1,0))))
    q=rd(box(262,278,y-30,y+30,707,946),X,5)
    for z in (Z0,Z1):
        q-=cx(261,279,y,z,18.5);q-=cx(265 if side=='S' else 266,279,y,z,21)
    for i,z in enumerate((771,883)):
        s=10 if mobile else 0
        q-=slot(261,279,y,z,4.5,s);q-=slot(261,271,y,z,8.25,s)
        addbolt(nm+f'Blocare_{i+1}',put(cap((271,y,z),(1,0,0),8,16)),8,16,'Strânge caseta de lagăre; lamaj 9, 7 mm în obraz.')
    if mobile:
        if side=='S':q-=cx(261,276,y,824,5)
        anchor=box(262,278,y+59,y+75,795,821)-cy(270,y+58,y+76,808,4)
        emit(nm+'Tachet',along(anchor),'Tachet reglaj',C_WALL,AL,'16x16x26 M8',4,'Sudat pe obraz. Împinge simultan ambele role de capăt.')
        addbolt(nm+'Impingere',along(cap((270,y+100,808),(0,-1,0),8,70)),8,70,'M8, cap exterior, împingere pe cant. Recalare prin contrapiuliță.')
        emit(nm+'Contra',along(nutY(270,y+75,808,8,13,6.5)),'Contrapiuliță',C_BR,'oțel','M8',.09,'Desfaceți înaintea detensionării.',STD,'NOMINAL')
    emit(nm+'Palier',put(q),'Portlagăre dublu',C_WALL if not mobile else '587d93',AL,'16x60x239 '+('R' if mobile else 'F')+side,26,'Ø42 pe interior; la S 1 mm rezervă axială. În alezaj se verifică retenția separat.')

def sidewall(k,side,m,f):
    def put(s):return sided(s,side)
    nm=k+'_'+side+'_'; isA=k=='A'
    lo,hi=(m-50,f+30) if isA else (f-30,m+50)
    q=box(278,288,lo,hi,692 if isA else 707,945)
    if not isA:q-=box(276,289,2910,3555,706,730)
    for y,s in ((m,10),(f,0)):
        # Deschise la capete: pachetul celor 2 tamburi poate culisa pe Y pentru montaj.
        for z in (Z0,Z1):
            q-=slot(277,289,y,z,16,s)
            q-=box(277,289,lo-1 if y<(lo+hi)/2 else y,y if y<(lo+hi)/2 else hi+1,z-16,z+16)
        for z in (771,883):q-=cx(277,289,y,z,4)
        bearing_unit(k,side,y,bool(s))
    # Ferestre de vizitare / curățare; montanții de lângă șuruburi rămân plini.
    windows=[(255,312),(388,640),(730,1020),(1060,1300),(1400,1660),(1700,1965),(2065,2390),(2510,2650)] if isA else [(2910,2985),(3120,3200),(3280,3410)]
    for a,c in windows:q-=rd(box(276,290,a,c,765,892),X,18)
    if isA:
        # Două suprafețe plane utile pentru LFM, x=265…285 și 1115…1135.
        emit(nm+'Umar_LFM',put(box(265,288,323,377,945,950)),'Reazem superior LFM',C_HI,AL,'23x54x5',3,'Sudat; finisați în pereche la Z950. Contact nominal pe 20×40.')
        for i,y in enumerate(FEET):
            p=box(261,289,y-26,y+26,680,692)+box(262,278,y-26,y+26,692,749)
            for j,dy in enumerate((-13,13)):
                p-=cx(260,279,y+dy,729,4.5);p-=cx(260,271,y+dy,729,8.25);q-=cx(277,289,y+dy,729,4)
                addbolt(nm+f'Picior_{i+1}_{j+1}',put(cap((271,y+dy,729),(1,0,0),8,16)),8,16,'Prindere obraz pe talpă, 7 mm angajați.')
            emit(nm+f'Talpa_{i+1}',put(p),'Talpă A',C_ST,ST,'L 28x52x69',8,'Prindere sudată pe banda de reazem Z680; găuri lamate pentru obrazul demontabil.')
    else:
        for i,y in enumerate(SADDLES):
            p=box(261,289,y-27,y+27,695,730)+box(262,278,y-27,y+27,730,762)
            # Perechea din dreapta admite compensare orizontală în bucșă; vezi guides().
            p-=cy(275,y-28,y+28,712,11)
            for j,dy in enumerate((-13,13)):
                p-=cx(260,279,y+dy,746,4.5);p-=cx(260,271,y+dy,746,8.25);q-=cx(277,289,y+dy,746,4)
                addbolt(nm+f'Patina_{i+1}_{j+1}',put(cap((271,y+dy,746),(1,0,0),8,16)),8,16,'Prindere patină pe obraz, 7 mm angajați.')
            emit(nm+f'Sanie_{i+1}',put(p),'Patină B',C_ST,AL,'28x54x67',16,'Finisare Ø22 în montaj; oprire pe fețele frontale.')
    emit(nm+'Obraz',put(q),'Obraz lateral',C_WALL,AL,f'10x{hi-lo:g}x{253 if isA else 238}',92 if isA else 34,'Decupaj apă / frezare. Tarodări M8 nominale. Alezați în pereche după asamblarea traverselor.')

def desk(k,start,end):
    a=start+(31 if k=='A' else 23); e=end-(23 if k=='A' else 31)
    deck=rd(box(289,1111,a,e,946,948.5),X,1.15)
    emit(k+'_Pat',deck,'Pat de alunecare','c7d3d8',AL,f'2.5x822x{e-a:g}',90 if k=='A' else 25,'Canturi de atac și ieșire R1,15 fără bavuri; finisaj dur. Fixare pe dedesubt, fără capete pe traseu.')
    n=14 if k=='A' else 5
    for i in range(n):
        y=a+26+(e-a-52)*i/(n-1)
        emit(f'{k}_Traversa_{i+1:02}',rhs(288,1112,y,25,916,30,2),'Traversă pat',C_AL,AL,'RHS 25x30x2 L824',5.5,'Capete sudate la obraze, cotă comună Z946. Pat lipit structural, grosime nominală a stratului nefigurată.')
    # Contrafețe plane pentru susținerea zonei de strângere, fără alt antrenor.
    f=end if k=='A' else start; u=1 if k=='A' else -1
    def tr(s):return s if u==1 else s.mirror(b.Plane((0,f,0),z_dir=(0,1,0)))
    emit(k+'_Contrapat',tr(rd(box(289,1111,f+26,f+30,757,896),X,1.95)),'Contrapat F1','c0cbd3',AL,'4x139x822',12,'Dur, neted, R1,95, rost zero pe dosul drept al benzii. Controlați frecarea sub sarcină.')
    for i,z in enumerate((774,849)):
        emit(f'{k}_Nervura_{i+1}',tr(rhs(288,1112,f+11,30,z,30,2)),'Nervură contrapat',C_AL,AL,'RHS 30x30x2 L824',6,'Sudată la obraze; contrapat solidarizat pe fețele de 30.')

def returns(k,n):
    # 3 limitatoare de săgeată la A; B are un singur pieptene, solidar cu caseta.
    ys=(685,1350,2015) if k=='A' else (3360,)
    for i,y in enumerate(ys):
        if k=='B':
            for side in ('S','D'):
                emit('B_'+side+'_Cota_retur',sided(box(288,301,y-18,y+18,687.5,765)-box(287,292,y-19,y+19,686,695),side),'Suport patină retur',C_ST,AL,'13x36x77.5',3,'Sudat pe obrazul B; coboară sub decupajul ghidajelor.')
        a=288 if k=='A' else 301
        # Doar un pieptene pe buclă. Celelalte două patine A sunt netede.
        nm=k+f'_Retur_{i+1}_'; comb=i==len(ys)-1
        emit(nm+'Traversa',rhs(a,1400-a,y,35,687.5,12,2),'Traversă retur',C_TUBE,AL,f'RHS 35x12x2 L{1400-2*a}',5,'Sudare la obraze / coborâtoare. Z699,5.')
        s=rd(box(700-n*27-2,700+n*27+2,y-17,y+17,699.5,703.5),X,1.9)
        if comb:
            for j in range(n+1):
                x=700-n*27+j*54
                s+=rd(box(x-.75,x+.75,y-10,y+10,703,709),X,2)
        emit(nm+('Pieptene' if comb else 'Patina'),s,'Pieptene retur' if comb else 'Patină retur','c7d8d6','POM',f'L{n*54+4}x34 '+('H9.5' if comb else 'H4'),18 if comb else 9,'Lipire după tratarea suprafeței. Muchii rotunjite pe retur; test de abraziune și fluaj.')

def guides():
    for side in ('S','D'):
        def put(s):return sided(s,side)
        name='G_'+side+'_'
        emit(name+'Baza',put(box(261,289,2930,3540,680,692)),'Soclu ghidaj',C_ST,ST,'28x12x610',12,'Sudat în dispozitiv pe banda portantă Z680, alezat după răcire.')
        for i,y in enumerate(SADDLES):
            stub=name+f'Ghidaj_{i+1}_'
            for j,d in enumerate((-69,27)):
                s=box(261,289,y+d,y+d+18,692,727)-cy(275,y+d-1,y+d+19,712,8)
                emit(stub+('Fata' if not j else 'Spate'),put(s),'Reazem bară',C_ST,ST,'28x18x35',5,'Sudat pe soclu. Opritoare plane la b24 și b0; dezaxarea perechilor se verifică simultan.')
            emit(stub+'Bara',put(cy(275,y-69,y+45,712,8)),'Ghidaj rectificat',C_AX,AX,'D16x114',9,'Prindere în reazeme 18+18; fixare numai după alinierea perechilor.')
            bush=cy(275,y-22,y+22,712,11)
            tool=cy(275,y-23,y+23,712,8)
            if side=='D':
                tool=cy(274.75,y-23,y+23,712,8)+cy(275.25,y-23,y+23,712,8)+box(274.75,275.25,y-23,y+23,704,720)
            emit('B_'+side+f'_Bucsa_{i+1}',put(bush-tool),'Bucșă de ghidare',C_BR,BR,'D22x16x44 '+side,11,'S: ghidaj conductor; D: alezaj eliberat transversal ±0,25. Joc de ajustaj nefigurat, ungere și protecție de scame de validat.')
        emit(name+'Punte',put(box(289,420,3190,3300,680,692)),'Talpă consolă',C_ST,ST,'12x110x131',6,'Sudată pe flancul soclului; în afara buclei B.')
        top=rd(box(350,390,3242,3282,692,869),Z,4.5)-rd(box(353,387,3245,3279,691,870),Z,1.5)
        emit(name+'Stalp',put(top),'Stâlp actuator',C_ST,ST,'RHS 40x40x3 L177',5,'Sudat pe talpă și traversa fixă; levier vertical 137.')

def cylinder(tg38=False):
    # Corp fix, tijă cu piston unic în mișcare -Y. Opritoarele de cadru au întâietate.
    z=829; q=rd(box(669,731,3140,3230,798,860),Y,6)
    q-=cy(700,3139,3160,z,6); q-=cy(700,3159,3213 if tg38 else 3215,z,20)
    for yy in (3160.5,3211.5 if tg38 else 3212.5):
        q-=cz(700,yy,844,861,1.2);q-=cz(700,yy,852,861,4.8)
    f=box(350,1050,3230,3242,789,869)
    d=19 if tg38 else 23
    for i,(dx,dz) in enumerate(((-d,-d),(d,-d),(d,d),(-d,d))):
        x=700+dx; h=z+dz
        f-=cy(x,3229,3243,h,3.3);q-=cy(x,3218,3231,h,3)
        addbolt(f'G_Surub_{i+1}',cap((x,3242,h),(0,-1,0),6,20),6,20,'Consolă cilindru 12 mm, 8 mm în corpul rezervat.')
    emit('G_Traversa_cilindru',f,'Traversă actuator',C_ST,ST,'80x12x700',12,'Sudată la cei doi montanți de pe soclurile fixe.')
    emit('G_Cilindru_rezerva',q,'Cilindru dublu efect',C_MOT,'ansamblu','D40-C30 TG38' if tg38 else 'D40-C32',98,'Rezervare funcțională, nu OEM. Ø40, cursă 30, util 24, 4 M6 TG38. Capace, adâncimi, porturi și lungime neconfirmate.' if tg38 else 'Rezervare funcțională, Ø40, piston 24, cursă utilă impusă 24. 4 M6 pe pătrat 46 și racorduri ipotetice.',COM,'REZERVARE')
    # Piston y3186…3210 la deschis, 3162…3186 la închis; 3 și 5 mm de gardă (3 și 3 în varianta TG38).
    t=cy(700,3186,3210,z,20)+cy(700,3110,3186,z,6)+cy(700,3110,3114,z,9)+cy(700,3091,3110,z,5)
    emit('B_Tija',t,'Tijă și piston',C_AX,AX,'D12 M10x1,25 D40' if tg38 else 'D12 M10 D40','', 'Inclusă în estimarea cilindrului G; fără etanșări. Mișcare b spre -Y.',COM,'REZERVARE')
    s=rhs(288,1112,3095,30,789,80,4)-cy(700,3105,3111,z,5.5)-cy(700,3079,3085,z,14)
    emit('B_Traversa_forta',s,'Traversă de forță',C_WALL,AL,'RHS 30x80x4 L824',11,'Sudată între obraze, acces tubular Ø28 dinspre F1. Alezaj Ø11, strângere pe umăr.')
    emit('B_Saiba_tija',cy(700,3104,3106,z,10)-cy(700,3103,3107,z,5.25),'Șaibă tijă',C_AX,'oțel','10.5x20x2',.12,'Pe fața interioară a traversei.',STD,'NOMINAL')
    emit('B_Piulita_tija',nutY(700,3096,z,10,17,8),'Piuliță tijă',C_HI,'oțel','M10x1,25' if tg38 else 'M10',.25,'Șaibă și blocare filet la montaj. Contra dezaxării se verifică un cap flotant real.',STD,'NOMINAL')

def build(tg38=False):
    PARTS.clear();ROWS.clear()
    for k,(start,end,n) in SPECS.items():
        m,f=(start,end) if k=='A' else (end,start)
        belts(k,start,end,n)
        for h,(y,z) in enumerate(((start,Z1),(end,Z1),(end,Z0),(start,Z0)),1):drum(k,h,y,z,y==m and z==Z0)
        motor(k,m)
        for side in ('S','D'):sidewall(k,side,m,f)
        desk(k,start,end);returns(k,n)
    guides(); cylinder(tg38)
    return b.Compound(children=list(PARTS.values()),label='K36_Transport_AB')

if __name__=='__main__':
    model=build()
    print(len(PARTS),'repere',model.bounding_box(),flush=True)
    tmp=D/'.control';tmp.mkdir(exist_ok=True)
    assert b.export_step(model,tmp/'AB.step',write_pcurves=False)
    with (tmp/'piese.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,delimiter=';',lineterminator='\n'); w.writerow('id;familie;tip;material;cod;statut;eur;observatii'.split(';')); w.writerows(ROWS)
    for file in ('AB.step','piese.csv'):(tmp/file).replace(D/file)
