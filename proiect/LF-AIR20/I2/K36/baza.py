"""K36 • geometrie autoritară. Modelele de probă din directoarele sursă nu sunt de montat în paralel.
python -B baza.py [Cadru AB DUO LF500 LF700] • mm, Python 3, build123d 0.13.
"""
from pathlib import Path
import sys,math,csv,os
os.environ['OPENBLAS_NUM_THREADS']='1';sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent; R=D.parent
for sub in ['Transport','LFM','Palier']:sys.path.insert(0,str(R/sub))
import ab as a,model_i2 as m,palier
from ab import b,box,cx,cy,cz,rd,X,Y,Z,cap,rhs,P
from copy import deepcopy
from math import pi,sin,cos
COL='3b596a';AL='afc2cc';INOX='d0dcdd';JET='cf8134';DARK='283b4a'
PART={};BOM={}
def put(n,q,fam,mat,code,cost,desc,col=COL,typ='PROPRIU',stat='Studiu; toleranțe deschise'):
    assert n not in PART,n
    s,=q.solids(); assert s.is_valid and s.volume>0,n
    s.label=n;s.color=b.Color('#'+col);PART[n]=s
    BOM[n]=[n,fam,typ,mat,code,stat,cost,desc]
def write(mod):
    assert len(PART)==len(BOM)>0
    data=b.Compound(label=mod,children=list(PART.values()))
    assert b.export_step(data,D/(mod+'.step'),write_pcurves=False)
    with (D/(mod+'.csv')).open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f,delimiter=';',lineterminator='\n');w.writerow('id;familie;tip;material;cod;statut;eur;observatii'.split(';'));w.writerows(BOM.values())
    print(mod,len(PART),data.bounding_box(),flush=True);PART.clear();BOM.clear()

def tube(n,x,y,z,L,k):
    lo=[x,y,z];size=[40]*3;size[k]=L
    def make(d):
        limits=[]
        for i in range(3):
            t=d if i!=k else -d
            limits.extend([lo[i]+t,lo[i]+size[i]-t])
        return rd(box(*limits),[X,Y,Z][k],6-d)
    put('R_'+n,make(0)-make(3),'Profil șasiu','S235JR',f'RHS 40×40×3 L{L}',round(L*.008,2),'Sudat în dispozitiv; capete drepte; controlează răsucirea după răcire.')

def cadru():
    for side,x in [('S',220),('D',1140)]:
        tube(side+'_Lonjeron',x,20,640,3650,1)
        x0=260 if side=='S' else 1110
        put('R_Reazem_'+side,box(x0,x0+30,120,3560,670,680),'Platbandă de montaj','S235JR','30×10 L3440',27,'Fața finită la 680; îmbinare laterală cu lonjeronul. Planeitate după sudare.',AL)
        for y in (300,1100,1900,2600,3300):
            tube(f'{side}_Stalp_{y}',x,y-20,10,630,2)
            put(f'R_Talpa_{side}_{y}',box(x-20,x+60,y-20,y+20,0,10),'Placă sol','S235JR','80×40×10',2,'Calare și ancorare la sol de proiectat.',DARK)
    for y in (300,1100,1900,2600,3300):tube(f'Traversa_{y}',260,y-20,360,880,0)
    write('Cadru')

def longitudinal(w):
    # Conservăm atacul, refacem tranziția de la H28 la H5 pe 190 mm și coada liberă.
    m.lf.END=2020-350+m.CENTER; m.lf.FLAT=590-350+m.CENTER
    rows={}
    for sub in ['LFM','Palier']:
        with (R/sub/'piese.csv').open(encoding='utf-8-sig') as f:
            for row in list(csv.reader(f,delimiter=';'))[1:]:rows[row[0]]=row
    for name,q,c in m.make(w,idler=palier.idler):
        n=m.PREFIX+name;_,fam,typ,mat,code,stat,cost,note=rows[n];s=P(0,350,950)*q
        if name=='Traversa':
            for x in (275,1125):
                for y in (338,362):s-=cz(x,y,1017,1031,3.3)
            note+=' K36: 4 găuri Ø6,6 pe X275/1125 Y338/362.'
        if name.endswith('_Patina'):
            code='K36-LF-31';mat='Al, stare elastică de probat';note='40×2,5; Y250…2020 proiecție 1770; profil liber, contact calculat separat.'
        put(n,s,fam,mat,code,cost,note,c,typ,stat)
    for x in [275,1125]:
        st=box(x-10,x+10,330,370,950,1018)
        for y in (338,362):
            st-=cz(x,y,1001,1020,3)
            put(f'LF_Fix_{x}_{y}',cap((x,y,1030),(0,0,-1),6,25),'Șurub CHC','8.8','ISO 4762 M6×25',.24,'Priză 13; jos rămân 4. Reazem 20×40.',DARK,'STANDARD','Nominal')
        put('LF_Stalp_'+str(x),st,'Stâlp punte','Al','20×40 L68',7,'2 M6; solidarizat cu umărul de la Z950, nu cu banda.',AL)
    write('LF'+str(w))
LANES=[350,404,458,*range(538,863,54),942,996,1050]
XS=(498,902)
YB=[152+2560.5*i/13 for i in range(14)]

def upper():
    a.build(tg38=True)
    for n,fam,typ,mat,code,stat,cost,note in a.ROWS:
        q=a.PARTS[n]
        orig=q.color
        if n.startswith('A_Banda_'):
            i=int(n[-2:])-1
            if i>=len(LANES):continue
            q=P(LANES[i]-(700+54*(i-7)),0,0)*q
            note+=f' K36: centrul X{LANES[i]}.'
        # P09: numai caseta A, +18 mm în service. Lăsăm 0,5 mm peste cursa declarată.
        if n in ('A_Reglaj_S_Palier','A_Reglaj_D_Palier'):
            for z in (771,883):
                for start,end,r in [(261,279,4.5),(261,271,8.25)]:
                    cut=a.slot(start,end,82,z,r,5.5)
                    q=q.cut(cut if '_S_' in n else a.reflect(cut)).clean()
            note+=' K36: fante asimetrice Y76,5…105 între centre; service +18, reglaj ±10. Rest la lamaj 3,25.'
        if n in ('A_S_Obraz','A_D_Obraz'):
            for z in (735,918.5):
                cut=a.slot(277,289,108,z,16,5.5)
                q=q.cut(cut if '_S_' in n else a.reflect(cut)).clean()
            note+=' Degajări fus R16 extinse până la Y113,5 (centre).'

            # Fereastră 1060…1300 extinsă direct la 1340 pentru trecerea Y1305 Ø17.
            lo=277 if n=='A_S_Obraz' else 1111
            q=q.cut(rd(box(lo,lo+12,1240,1340,765,892),X,18)).clean()
            note+=' Fereastră 1060…1340 R18. Trecere racord DUO fără contact.'
        if n=='A_Pat':
            q=rd(box(289,1111,135,2738.5,946,948.5),X,1.15)
            code='2.5x822x2603.5';note+=' Atac la Y135, nemodificat la F1.'
            for x in XS:q-=rd(box(x-12,x+12,513,2097,944,951),Z,3)
            edges=[e for e in q.edges() if e.length>1500 and abs(e.center().Z-948.5)<.01 and abs(e.center().X-700)<300]
            assert len(edges)==4
            q=q.solids()[0].fillet(1.,edges)
            note+=' Două canale 24×1584 pentru DUO; muchie superioară R1.'
        if n.startswith('A_Traversa_'):
            i=int(n[-2:])-1
            q=P(0,13 if i==0 else 0,-30)*q;note='Coborâtă cu 30 sub nervuri, top 916. Acces sub șei prin talpa inferioară.'
            if i==0:note+=" P09: prima axă Y165."
            if i in (2,5,9):
                for x in XS:q=q.cut(cz(x,YB[i],912,918,3.3),cz(x,YB[i],885,890,7))
        if n=='A_Retur_3_Pieptene':
            q=rd(box(321,1079,1998,2032,699.5,703.5),X,1.9)
            for x in sorted({x+d for x in LANES for d in (-27,27)}):q+=rd(box(x-.75,x+.75,2005,2025,703,709),X,2)
            code='L758×34 H9,5';note='Trei grupe 3/7/3. Joc nominal 0,75 pe cant. Monitorizați deriva.'
        put(n,q,fam,mat,code,cost,note,COL,typ,stat);PART[n].color=orig
    for x in (340,453,542,700,858,947,1060):
        q=box(x-15,x+15,152,2726,916,946)-box(x-13,x+13,151,2727,918,944)
        put(f'A_NervPat_{x}',q,'Nervură longitudinală','Al','RHS 30×30×2 L2574',17,'Între 14 traverse și fața de alunecare, lipire structurală de calificat.',AL)
    write('AB')

def duo():
    for x,d in [(498,1),(902,-1)]:
        raw=cy(x,515,2095,939,10)
        raw=b.fillet(raw.edges().filter_by(b.GeomType.CIRCLE),2.)
        # Tub inox etanșat prin capace, gât median sudat; jos comunică cu ramura orizontală.
        raw=raw.fuse(cz(x,1305,854,939,8.5))
        raw=raw.cut(cy(x,518,2092,939,8.5),cz(x,1305,850,939,6.5))
        ang=math.radians(55);v=(d*cos(ang),0,sin(ang))
        tools=[a.cyl(x,565+1480*i/31,939,v,12,.75) for i in range(32)]
        raw=raw.cut(*tools)
        put(f'D_Bara_{x}',raw,'Țeavă perforată cu derivație','Inox 304','Ø20×1,5 L1580',57,'Capace sudate incluse; 32 ieșiri virtuale Ø1,5 la 55° spre centru. Fără omologare pneumatică.',JET)
        # Cot în gabarit propriu și ieșire laterală liberă, accesibilă prin fereastra obrazului.
        lo,hi=(205,x) if d==1 else (x,1195)
        stub=box(x-12,x+12,1293,1317,830,854)+cx(lo,hi,1305,842,8.5)
        lo,hi=(lo-1,x+6.5) if d==1 else (x-6.5,hi+1)
        stub=stub.cut(cx(lo,hi,1305,842,6.5),cz(x,1305,842,855,6.5))
        put('D_Cot_'+str(x),stub,'Racord de alimentare','Inox','ID13 OD17 bloc 24',20,'Gabarit cu canal în L, necesită uniune demontabilă reală și racord exterior.',AL,'COMERCIAL','REZERVARE')
        for i in (2,5,9):
            y=YB[i]
            s=box(x-11,x+11,y-10,y+10,916,938)-cy(x,y-11,y+11,939,10)-cz(x,y,915,927,3)
            put(f'D_Seaua_{x}_{i}',s,'Șa de tub','Inox','22×20×22 R10',6,'Solidarizată sub tub, M6 orb 11. Probă de dilatare și aliniere.',AL)
            put(f'D_CHC_{x}_{i}',cap((x,y,914),(0,0,1),6,12),'Șurub CHC','A2','ISO 4762 M6×12',.3,'În traversă, acces Ø14 dedesubt, angajare 10.',DARK,'STANDARD','Nominal')
    write('DUO')

if __name__=='__main__':
    jobs={'Cadru':cadru,'DUO':duo,'AB':upper,'LF700':lambda:longitudinal(700),'LF500':lambda:longitudinal(500)}
    for k in sys.argv[1:] or jobs:jobs[k]()
