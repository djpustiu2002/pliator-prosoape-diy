"""ATF-01 K36R/E · Masă independentă. Coordonate absolute, mm. OPENBLAS_NUM_THREADS=1 python -B E.py"""
import sys,os
sys.dont_write_bytecode=True
os.environ['OPENBLAS_NUM_THREADS']='1'
from repere import *
import json
parts={}; rows=[]
xs=[350,404,458,*range(538,863,54),942,996,1050]
y0=-1585; y1=28; z=918.5; L=2*(y1-y0)+61.5*math.pi
blue='426177'; dark='354857'; pale='abbec8'; amber='d88735'; bright='c6d6d8'; teal='398983'
def add(n,q,fam,code,info,mat='S235JR',col=blue,typ=OWN):
    n='E_'+n
    s,=q.solids();assert s.is_valid and s.volume>0 and n.isascii() and n not in parts,n
    s.label=n;s.color=b.Color('#'+col);parts[n]=s
    rows.append([n,fam,typ,mat,code,{OWN:'PROIECT',STD:'NOMINAL',COM:'REZERVARE'}[typ],'',info]);return s
def bolt(n,q,d,l,info):add(n,q,'Șurub CHC',f'M{d}x{l}',info,'8.8',dark,STD)
def dump(f,t): (D/f).write_text(json.dumps(t,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def belt(r):return (box(-25.5,25.5,y0,y1,z-r,z+r)+cx(-25.5,25.5,y0,z,r)+cx(-25.5,25.5,y1,z,r)).clean()
def moving():
    q=belt(31.5)-belt(30)
    assert abs(q.volume-L*51*1.5)<.001
    for i,x in enumerate(xs,1):add(f'Banda_{i:02}',P(x,0,0)*deepcopy(q),'Bandă fără sfârșit',f'51x1.5 L{L:.3f}',f'X{x}, lungime montată pe fibra mediană, nu de debitare.','textil / PU',('438d87','529b92')[i%2],COM)
    drum('A',1,y0,z,True)
    for n,fam,typ,mat,code,state,eur,note in ROWS:
        if typ==COM:code='20x42x12';note='Interfață nominală 6004. Etanșări și structură interioară convenționale.'
        add(n[2:],PARTS[n],fam,code,note,mat,pale if typ==OWN else dark,typ)
    add('T2_Tambur',cx(292,1108,y1,z,30)-cx(291,1109,y1,z,27),'Manta tambur','60x3 L816','Cepuri lipite Ø54×23 în ambele capete.','Al',pale)
    for side in 'SD':
        n='T2_'+side+'_'; m=lambda q:sided(q,side)
        q=cx(292,315,y1,z,27)+cx(280,292,y1,z,9)+cx(273,280,y1,z,7.5)
        add(n+'Fus',m(q-cx(272,291,y1,z,3)),'Fus liber','54-18-15 L42','Alezaj filetat M6, racord sub degajarea rulmentului.','C45',pale)
        q=cx(269,273,y1,z,9.5)-cx(268,274,y1,z,3.3)-b.Solid.make_cone(6.3,3.3,3,b.Plane((269,y1,z),z_dir=(1,0,0)))
        add(n+'Opritor',m(q),'Opritor axial','19x4','Cap înecat cu 0,3.','C45',pale)
        add(n+'Surub',m(axial_retainer(269.3,y1,z)),'Șurub înecat','M6x16','Angajare 12,3.','8.8',dark,STD)
        q=cx(273,280,y1,z,14)-cx(272,281,y1,z,7.5)
        add(n+'Rulment',m(q),'Rulment radial compact','15x28x7','Interfață nominală 6902; alegere, sarcină și etanșări de confirmat.','oțel',dark,COM)
    q=rd(box(147,243,y0-47,y0+47,873,964),X,11)+cz(195,y0,756,885,42)+box(224,255,y0-15,y0+15,817,861)
    q=q-cx(145,245,y0,z,9)-box(146,245,y0-3,y0+3,z+6,z+12)-cx(223,256,y0,837,6.25)
    add('Motor_rezerva',q,'Motoreductor cu encoder','E-MR D18','Strict rezervare, alezaj Ø18 cu pană 6. Braț de reacție 81,5. Fără OEM.','ansamblu','256e77',COM)
    add('T1_S_Distantier',cx(243,266,y0,z,12.5)-cx(242,267,y0,z,9.2),'Bucșă axială','25x18.4 L23','Între butucul rotitor și inelul interior.','C45',pale)
    add('Bolt_reactie',cx(241,260,y0,837,6)+cx(260,262,y0,837,8)+cx(262,275,y0,837,5),'Bolț reacție','12-M10 L34','M10 în sania motoare, joc radial ureche 0,25.','C45',amber)
def sides():
    for side in 'SD':
        n=side+'_';m=lambda q:sided(q,side)
        wall=box(278,290,-1645,19,780,945)+box(280,290,19,42,866,945)
        wall-=box(277,280,-53,43,860,946)
        wall-=slot(277,291,y0,z,14,12)+box(277,291,-1646,y0,z-14,z+14)
        wall-=cx(277,291,y1,z,10.5)+box(277,291,y1,43,z-10.5,z+10.5)
        for a,c in [(-1400,-1100),(-995,-840),(-725,-450),(-355,-125)]:wall-=rd(box(277,291,a,c,811,891),X,14)
        q=rd(box(262,278,-1619,-1551,793,946),X,5)-cx(261,279,y0,z,18.5)-cx(265 if side=='S' else 266,279,y0,z,21)
        if side=='S':q-=cx(261,276,y0,837,5)
        for h in (805,880):
            q=q-slot(261,279,y0,h,4.5,11)-slot(261,271,y0,h,8,11)
            wall-=cx(277,291,y0,h,4)
            bolt(n+'Blocaj_'+str(h),m(cap((271,y0,h),(1,0,0),8,18)),8,18,'Lamaj alungit. Priză 11 în obraz.')
        add(n+'Sanie',m(q),'Sanie de tensionare','16x68x153','Două fante ±11. Umăr D fix, S cu rezervă 1.','S355','5c8292')
        add(n+'Tachet',m(box(262,278,-1519,-1503,840,866)-cy(270,-1521,-1501,853,4)),'Opritor filetat','M8 16x16x26','Sudat pe exteriorul obrazului.')
        bolt(n+'Tensionare',m(cap((270,-1471,853),(0,-1,0),8,80)),8,80,'Reglaj prin împingere simetrică în −Y.')
        add(n+'Contra',m(nutY(270,-1503,853,8,13,6.5)),'Contrapiuliță','M8','Blocare după tensionare.','oțel',amber,STD)
        q=box(262,280,-46,44.5,870,943)-cx(261,281,y1,z,11.5)-cx(272.5 if side=='S' else 273,281,y1,z,14)
        for h in (884,923):
            q=q-cx(261,281,-19,h,4.5)-cx(261,271,-19,h,7.5)
            wall-=cx(279,291,-19,h,4)
            bolt(n+'Fix_'+str(h),m(cap((271,-19,h),(1,0,0),8,18)),8,18,'Priză 9 pe obraz. Cap în lamaj.')
        add(n+'Palier',m(q),'Lagăr terminal','18x90.5x73','Ø28 dinspre interior. Umăr fix D, joc de dilatare S 0,5.','S355',pale)
        for j in (-1057,-1043,-407,-393):
            wall-=cx(277,291,j,898,3.3)
            bolt(n+'Ghid_'+str(-j),m(cap((278,j,898),(1,0,0),6,25)),6,25,'13 în traversa superioară a pieptenelui.')
        add(n+'Obraz',m(wall),'Obraz frezat','12x1687x165','Sudat de lonjeron, buzunar frontal și patru ferestre. Axele se extrag prin capete.')
        add(n+'Lonjeron',m(box(250,290,-1645,15,740,780)-box(253,287,-1646,16,743,777)),'Lonjeron','RHS40x40x3 L1660','Sudat de stâlpi și obraz.')
        for i,j in enumerate((-1475,-125),1):
            add(n+'Picior_'+str(i),m(box(250,290,j-20,j+20,10,740)-box(253,287,j-17,j+17,9,741)),'Stâlp','RHS40x40x3 L730','Sudat de lonjeron și talpă.')
            a=box(210,330,j-35,j+35,0,10)
            for x in (228,312):a-=cz(x,j,-1,11,6.5)
            add(n+'Talpa_'+str(i),m(a),'Talpă ancorabilă','120x70x10','2×Ø13, ancore M12 și cale după verificarea pardoselii.',ST,dark)
        for j,role in [(-105,'Prezenta'),(-38,'Garda')]:
            a=box(253,290,j-8,j+8,945,960)-cx(252,291,j,952,4)
            add(n+role+'_Suport',m(a),'Soclu optic','M8x1 37x16x15','Sudat pe muchia superioară. Filet nominal.')
            add('PE_'+role+'_'+side,m(cx(238,290,j,952,4)),'Barieră optică proces','M8x1 L52','Emițător S, receptor D. Fascicul X, Z952. Prag, rază și cablaj de confirmat.','ansamblu',amber,COM)
            add(n+role+'_Piulita',m(hexbar((248,j,952),(1,0,0),5,13)-cx(247,254,j,952,4)),'Piuliță blocare','M8x1','Blocare corp optic.','inox',dark,STD)
    for i,j in enumerate((-1444,-168,-68,-790),1):add('Traversa_'+str(i),rhs(290,1110,j,40,835 if i==3 else 803,40,3),'Traversă structură','RHS40x40x3 L820','Sudată la ambele capete pe obraji.')
    add('Pat',rd(box(290,1110,-1535,-14,945.5,948.5),X,1.4),'Pat plan inox','820x1521x3','R1,4 la atac și ieșire. Suduri laser discontinue dedesubt.','inox 304',bright)
    for i,j in enumerate(range(-1510,-49,146),1):add(f'Pat_RHS_{i}',rhs(290,1110,j,35,910.5,35,2),'Rigla pat','RHS35x35x2 L820','Sudată de obraji și pat.','inox 304',pale)
def comb(d=0):
    key='Pieptene_' if not d else 'Pieptene2_'
    a=rd(box(290,1110,-415,-385,890,906),X,2)
    for y in (-407,-393):a=a-cx(289,306,y,898,3)-cx(1094,1111,y,898,3)
    q=rd(box(293,1107,-415,-385,871,885),X,2)
    teeth=[]
    for x in sorted({x+d for x in xs for d in (-27,27)}):
        tooth=rd(box(x-.8,x+.8,-411,-389,884,890),Z,.75)
        teeth.append(tooth)
    q=q.fuse(*teeth)
    for x in (306,498,902,1094):
        q+=box(x-6,x+6,-410,-390,884,890)
        q-=cz(x,-400,870,891,3.3);a-=cz(x,-400,889,904,3)
        bolt(key+'M6_'+str(x),cap((x,-400+d,871),(0,0,1),6,30),6,30,'Priză 11. Eliberează talpa spre −Z.')
    add(key+'Sus',P(0,d,0)*a,'Închidere superioară','820x30x16','Față Z890, R2 la ambele intrări.','inox 304',pale)
    add(key+'Jos',P(0,d,0)*q,'Ghid demontabil','814x30x19','13 locașuri 52,4×5, R2 buze, R0,75 pe capetele dinților.','Al anodizat dur',amber)
def bridge():
    # 3 console de sub retur, pe traversa 3; muchie aval Y62.25 < 63.5
    for x in (330,700,1070):
        q=box(x-17,x+17,-48,22.25,835,875)-box(x-14,x+14,-49,23,838,872)
        add('Punte_Brat_'+str(x),q,'Consolă de punte','34x40x3 L70.25','Sudată cap la cap între E_Traversa_3 și rigla punții.','inox 304',blue)
    add('Punte_Rigla',box(300,1100,22.25,62.25,835,875)-box(299,1101,25.25,59.25,838,872),'Rigla punții','40x40x3 L800','Sudată pe cele trei console, fără sprijin pe A.','inox 304',pale)
    add('Punte_Inima',box(300,1100,60.75,62.25,875,947.1),'Inimă portantă','800x72.1x1.5','Sudată laser între riglă și taler. Fără cordon ieșit între role.','inox 304',pale)
    q=box(300,1100,44,79,947.1,949.6)
    q=b.fillet([e for e in q.edges().filter_by(X) if e.center().Z>949],1.85)
    q=b.fillet([e for e in q.edges().filter_by(X) if e.center().Z<947.2],.55)
    add('Punte_Buza',q,'Taler continuu lustruit','800x35x2.5','R1,85 sus și R0,55 dedesubt. Muchii lustruite. Solidarizare axială pe toată lățimea.','inox 304',amber)
if __name__=='__main__':
    for fn in (moving,sides,comb,bridge):fn();print(fn.__name__,len(parts),flush=True)
    comb(-650)
    data=b.Compound(label='E',children=list(parts.values()))
    print(data.bounding_box(),flush=True)
    assert b.export_step(data,D/'E.step',write_pcurves=False)
    with (D/'E.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,delimiter=';',lineterminator='\n');w.writerow('id;familie;tip;material;cod;statut;eur;observatii'.split(';'));w.writerows(rows)
    dump('miscare.json',dict(unitati='mm, s, rad',benzi=[k for k in parts if k.startswith('E_Banda_')],x=xs,z=z,axe_y=[y0,y1],R=30,R_neutru=30.75,R_exterior=31.5,L=L,rotire={f'E_T{i}':[k for k in parts if k.startswith(f'E_T{i}_') and not k.endswith('Rulment')] for i in [1,2]},axa=[1,0,0],lege='s = integrare vE; viteza liniară pe fibra neutră, ramura de sus +Y; unghi în jurul +X = -s/30.75; benzi fixe geometric, faza UV = s/L modulo 1.',senzori_y=dict(prezenta=-105,garda=-38),z_fascicul=952,pregatire='Front la Y-105; gardă liberă; vE=0',transfer='Permisiune LF, interblocări și E prezent. vE=vA de la lansarea comună până la ieșirea cozii de pe E. Format nou numai după golire.'))
