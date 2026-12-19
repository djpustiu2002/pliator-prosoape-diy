"""Plan funcțional LFM-C din cotele comune ale generatorului. SVG independent de fonturi externe."""
from lfm import D,R,RO,RB,positions,T
import json,html
io=json.loads((D/'interfata.json').read_text(encoding='utf-8'))
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1740" height="1290" viewBox="0 0 1740 1290">',
   '<rect width="1740" height="1290" fill="white"/>']
ink,teal,amber,pale,steel,blue,red='#1a344a','#00796b','#95551f','#edf2f3','#b9cbd0','#3c6278','#b54826'
def line(x,y,a,b,c=ink,w=2,d='none'):
    s.append(f'<line x1="{x}" y1="{y}" x2="{a}" y2="{b}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{d}"/>')
def box(x,y,w,h,c,o='none',r=0):
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" stroke="{o}" stroke-width="1.4" fill="{c}"/>')
def circ(x,y,r,c,o=ink):
    s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{o}" stroke-width="1.6"/>')
def txt(x,y,t,z=20,c=ink,a='start',b=400):
    s.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans, Arial, sans-serif" fill="{c}" font-size="{z}" text-anchor="{a}" font-weight="{b}">{html.escape(str(t))}</text>')
def dim(a,b,y,t,c=blue):
    line(a,y,b,y,c,1.6)
    for x in [a,b]:line(x-6,y+7,x+6,y-7,c,2)
    txt((a+b)/2,y-9,t,19,c,'middle',700)

def tag(x,y,num):
    circ(x,y,17,ink,'white');txt(x,y+6,num,16,'white','middle',700)

def fmt(v):return f'{v:.2f}'.replace('.',',')

k=2.37
X=lambda x:650+k*(x-700)
Y=lambda t:458-k*t
def ob(x,y,w,h,c,o='none',r=0):box(X(x-w/2),Y(y+h/2),w*k,h*k,c,o,r)
def ax(x,y,r,c,o=ink):circ(X(x),Y(y),k*r,c,o)
txt(48,45,'ATF-01   /   C380-I1     •     LFM-C    /    01',19,teal,b=700)
txt(48,102,'Reglaj simetric cu o singură curea dințată',42,ink,b=700)
txt(1687,46,'W700   /   PLAN DE PRINCIPIU',21,ink,'end',700)
txt(1687,94,'Cote în mm   •   fără scară de imprimare',19,blue,'end')
line(48,124,1691,124,ink,3)
for x in [525,875]:line(X(x),184,X(x),Y(T)+55,blue,1.5,'7 4')
dim(X(525),X(875),184,'350 între axe  •  fără pretensionare')
ob(700,-11.5,498,223,pale,steel);ob(700,0,270,68,'white',blue,15)
for t in [-57,57]:
    ob(700,t,280,15,steel,blue)
    for x in range(580,821,60):ax(x,t,3.5,'white',blue)
for x in [561,689,711,839]:ax(x,-89,7,'#e08052',red)
ob(700,-113,300,16,blue);ob(700,-113,294,8,'#9ccebf')
for x in [606.8,625,643.2,756.8,775,793.2]:ob(x,-86,7,12,teal if x in [625,775] else red)
for x in [625,775]:line(X(x),Y(31),X(x),Y(-113),teal,1.5,'4 5')
for side,x in positions(700).items():
    for y in [-57,57]:ob(x,y,62,34,'#80b4ad',teal)
    ob(x,-4,74,192,'#cad9df',blue,3)
    ob(x,0,40,60,'#efc78c',amber,3)
    for t in [-21,21]:ax(x,t,5,ink);ax(x+11,t,2.5,'white')
    for t in [-70,-44,44,70]:
        for u in [-13,13]:ax(x+u,t,3,'white',blue)
    ob(x,-110,22,20,teal,ink);ob(x,-86,2,10,red)
    txt(X(x-10),Y(-3),side,22,ink,'middle',700)
    line(X(x-20),Y(-30),X(x-20),Y(-95),amber,1.5,'5 4');line(X(x+20),Y(-30),X(x+20),Y(-95),amber,1.5,'5 4')
ob(477,60,24,68,blue);ob(875,60,40,68,blue);ob(916,60,20,44,steel,blue);ob(908,60,48,6,red)
for y in [35,85]:ob(875,y,24.6,6.6,'white',blue,8);ax(875,y,4,amber)
for x in [525,875]:
    ax(x,60,18,'#f1c481',amber);ax(x,60,6,'white',ink)
    line(X(x-13),Y(60),X(x+13),Y(60),ink,1.2);line(X(x),Y(77),X(x),Y(43),ink,1.2)
# Reprezentarea simbolică a pasului și a ramurilor, nu profilul de frezare.
box(X(525-RB),Y(T+RB),(350+2*RB)*k,2*RB*k,'none',ink,RB*k)
box(X(525-RO),Y(T+RO),(350+2*RO)*k,2*RO*k,'none',ink,RO*k)
for i in range(70):
    for d in [-1,1]:ob(527.5+5*i,T+d*(RO-.8),2.2,1.6,ink)
for side,x in positions(700).items():
    d=1 if side=='S' else -1
    ob(x,T+d*(5+RO)/2,67,RO-5,teal,ink);ob(x,T+d*(29+RB)/2,67,29-RB,blue,ink)
    for t in [9.7,23.5]:
        for dx in [-27,27]:ob(x+dx,T+d*t,10.5,4.5,'white',ink,4);ax(x+dx,T+d*t,1.7,ink)
    a=X(x+18*d);z=Y(101 if d==1 else 9);line(a,z,a-86*d,z,teal,4)
    for j in [-1,1]:line(a-86*d,z,a-73*d,z+8*j,teal,4)
for x,y,i in [(478,60,1),(608,77,2),(792,44,3),(934,40,4),(735,-57,5),(670,-113,6),(543,-89,7)]:tag(X(x),Y(y),i)
line(X(700),Y(100),X(700),Y(-122),blue,1.4,'8 4');txt(X(700),Y(-19),'X700',17,blue,'middle',700)
txt(89,515,'+t ↑',21,blue,b=700);txt(88,550,'X →',21,blue,b=700)
txt(86,680,'s = −408 + t',18,ink);txt(86,713,'H normal pe A',18,ink)
for x in [588.333,811.667]:line(X(x),Y(-122),X(x),806,blue,1.2)
dim(X(588.333),X(811.667),801,'g = 223,33 între muchiile exterioare')
txt(1290,183,'VEDERE DE SUS',20,teal,b=700)
for i,(a,c) in enumerate([('Motor și frână cu arc','Ieșire Ø12, reductor 10:1'),('Clema stângă • +t','La deschidere: spre −X'),('Clema dreaptă • −t','La deschidere: spre +X'),('Palier mobil • 2 blocări','Fante 24,6 × 6,6 și tirant M6'),('Două șine la 114','Câte două blocuri pe sanie'),('Riglă și doi cititori','Citire directă, joc nominal 1'),('Opritoare independente','4 buc. Ø14, în afara cursei')]):
    y=230+75*i;tag(1307,y-1,i+1);txt(1340,y,a,19,ink,b=700);txt(1340,y+28,c,17,blue)
txt(1290,762,'Traversă 870 × 223 × 12,',18,ink);txt(1290,790,'capete și consolă omise în plan.',18,ink)
line(48,827,1690,827,ink,2)
txt(48,868,'SECȚIUNE PRIN SANIA STÂNGĂ',21,teal,b=700)
# Secțiune t / H. Patina este arătată numai în vecinătatea prinderii.
q=1.8
u=lambda t:341+q*t
v=lambda h:1197-q*h
def band(t1,t2,h1,h2,c,o=ink):box(u(t1),v(h2),(t2-t1)*q,(h2-h1)*q,c,o)
for a,d in [(-123,-34),(34,100)]:band(a,d,68,80,blue)
for y in [-57,57]:band(y-7.5,y+7.5,80,93,steel);band(y-17,y+17,93,103,teal)
band(-100,92,103,113,steel);band(-30,30,68,103,'#9cb9c4');band(-30,30,30.5,68,blue)
band(-50,82,28,30.5,'#e4b066',amber);band(-30,30,20,28,steel)
band(65,75.34,113,162,teal);band(77.32,89,113,162,blue)
for y in [44.085,75.915]:band(y-1,y+1,132,147,ink)
line(72,v(0),560,v(0),ink,2);txt(82,v(0)-8,'H0',16,ink)
for h,label in [(147,'H132…147 • curea'),(108,'H103…113 • sanie'),(74,'H68…80 • traversă'),(38,'H30,5…68 • bloc'),(20,'H20 • sub talpă')]:
    x=82 if h>60 else 28;line(u(x),v(h),558,v(h),blue,1.3,'4 3');txt(573,v(h)+6,label,18,ink,b=700)
line(892,859,892,1209,steel,2);txt(935,868,'POZIȚII ÎN GOL',21,teal,b=700)
for j,t in enumerate(['W','X stg.','X dr.','g ext.','Utilizare']):txt([940,1064,1193,1320,1460][j],925,t,19,blue,b=700)
for i,a in enumerate(io['repere']):
    y=969+i*44;line(935,y-30,1689,y-30,steel,1)
    for j,t in enumerate([a['W'],fmt(a['Xs']),fmt(a['Xd']),fmt(a['g']),['500 × 900','Numai control','700 × 1400'][i]]):txt([940,1064,1193,1320,1460][j],y,str(t),19,ink if i!=1 else amber,b=700 if not j else 400)
txt(938,1095,'Fața roților: 16,50 între flanșe. Ø12 numai prin realezare.',19,ink)
txt(938,1132,'Cursă utilă 33,33 pe parte. Faza se reglează ±3 pe cleme.',19,ink)
txt(938,1169,'Fără ridicător. Mișcarea peste rosturi cere probă separată.',19,red,b=700)
line(48,1223,1690,1223,ink,2);txt(48,1261,'STUDIU DE INTEGRARE   /   Nu este desen de execuție. Dantura, senzorii și secțiunea sunt simplificate.',20,red,b=700)
s.append('</svg>');(D/'Plan.svg').write_text('\n'.join(s)+'\n',encoding='utf-8')
