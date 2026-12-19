"""Plan de interfață LF-I1. SVG autonom; proiecții în sistemul local X,s,H."""
from html import escape
from math import hypot
from profil import *
from contact import Contact

INK='#173248'; MUT='#405f72'; GRID='#acc1c8'; WHT='#ffffff'; GRAY='#d7e5ea'
BROWN='#8d460f'; BRASS='#fac577'; TEAL='#016964'; RED='#a12832'; LITE='#f3f7f8'
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1380" viewBox="0 0 1800 1380">',
     '<title>C380-I1 LF | Ghidaje preformate, poziții de indexare și apăsare</title>']

def text(x,y,s,size=20,color=INK,w=400,anc='start'):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" font-family="DejaVu Sans, sans-serif" fill="{color}" text-anchor="{anc}">{escape(str(s))}</text>')

def rect(x,y,w,h,fill,stroke='none',r=0):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" stroke="{stroke}" stroke-width="1.6" fill="{fill}"/>')

def circle(x,y,r,c,fill=WHT):
    svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" stroke="{c}" stroke-width="2" fill="{fill}"/>')

def pl(points,c=INK,t=1.7,dash='none',fill='none'):
    seq=' '.join(f'{x:.2f},{y:.2f}' for x,y in points)
    svg.append(f'<polyline points="{seq}" stroke="{c}" stroke-width="{t}" stroke-dasharray="{dash}" stroke-linejoin="round" fill="{fill}"/>')

def line(x1,y1,x2,y2,*args): pl([(x1,y1),(x2,y2)],*args)

def arrow(x1,y1,x2,y2,c=INK):
    a,b=x2-x1,y2-y1;r=hypot(a,b);a,b=a/r,b/r
    pl([(x2-10*a-3*b,y2-10*b+3*a),(x2,y2),(x2-10*a+3*b,y2-10*b-3*a)],c,1,fill=c)

def dim(x1,y1,x2,y2,s,c=INK,tx=0,ty=0):
    line(x1,y1,x2,y2,c,1.5);arrow(x1,y1,x2,y2,c);arrow(x2,y2,x1,y1,c)
    text((x1+x2)/2+tx,(y1+y2)/2+ty-8,s,19,c,700,'middle')

def over(x1,x2,y,y1,y2,label,c=INK):
    line(x1,y1,x1,y-6,GRID);line(x2,y2,x2,y-6,GRID);dim(x1,y,x2,y,label,c)

def heading(x,y,n,txt):
    text(x,y,n,20,TEAL,700); text(x+50,y,txt,25,INK,700)

def fmt(v): return f'{v:.2f}'.replace('.',',')

rect(0,0,1800,1380,WHT)
rect(0,0,1800,116,INK)
text(52,47,'C380-I1    /    LF     •     01',22,'#94e0d4',700)
text(52,89,'Patine preformate cu ieșire liberă',36,WHT,700)
text(1740,48,'ATF-01     /     Integrare pe C380-M     /     mm',21,WHT,600,'end')
text(1740,86,'Studiu de montaj  ·  fără cote de execuție validate',20,'#ffe4b9',500,'end')

heading(52,164,'01','Secțiune transversală • s = 650')
text(52,201,'Poziții alternative la h5, nu două seturi montate simultan. Patinele apar în forma liberă.',20,MUT)
X=lambda u:645+(u-X0)*2.58
Z=lambda h:369-2.58*h
for i in (-1,1):
    for d,width in [(24,42),(72,42),(120,42),(160,26)]:
        rect(X(X0+i*d-width/2),Z(0),width*2.58,1.4*2.58,INK)
    cx=X(X0+i*202); cy=Z(2)
    circle(cx,cy,25.8,MUT,GRAY);circle(cx,cy,8.5*2.58,MUT,WHT)
    line(cx-35,cy,cx+35,cy,MUT,1.1,'6 4');line(cx,cy-35,cx,cy+47,MUT,1.1,'6 4')
    text(cx,438,'X'+str(700+i*202),19,INK,700,'middle')
rect(X(520),Z(-1.4),360*2.58,4.2,GRID)
line(X(700),228,X(700),409,GRID,1.5,'8 6');text(X(700),437,'X700',19,INK,700,'middle')
for w,t,c,f in [(700,257,BROWN,BRASS),(500,312,TEAL,'#71cec3')]:
    cts=centers(w)
    for x in cts.values(): rect(X(x-20),Z(RUN+T),2.58*40,2.58*T,f,c,2.5)
    over(X(cts['S']-20),X(cts['D']+20),t,Z(RUN+T)-5,Z(RUN+T)-5,f'W{w}    g = {fmt(w/3-10)}',c)
over(X(498),X(902),479,450,450,'DUO    404    •    2 × Ø20')
line(1255,157,1255,496,GRID)
text(1290,176,'Indexuri de lot',24,INK,700)
for x,l in ((1290,'Lot'),(1448,'X stânga'),(1610,'X dreapta')): text(x,225,l,19,MUT,600)
for i,w in enumerate((700,500)):
    y=274+i*46;line(1290,y-33,1744,y-33,GRID,1)
    for x,l in ((1290,f'W{w}'),(1448,fmt(centers(w)['S'])),(1610,fmt(centers(w)['D']))):text(x,y,l,21,BROWN if w==700 else TEAL,700)
text(1290,365,'Centre de patină, lățime 40.',20)
text(1290,399,'Cursă pe parte: 33,33.',20)
text(1290,436,'g = distanța între muchiile',20)
text(1290,465,'exterioare. Axă comună X700.',20)
line(52,516,1748,516,GRID)

# Secțiune s,H prin axa M6; vedere ortogonală, aceleași scări pe ambele axe.
heading(52,561,'02','Intrare • secțiune prin M6')
text(52,596,'Talpă netedă sub cartuș. Cele 4 șuruburi M4 sunt în afara secțiunii.',19,MUT)
K=4.25; U=lambda s:157+(s-START)*K; V=lambda z:992-z*K
rect(57,V(0),810,7,INK);text(58,1026,'H0  •  bandă A',18)
rect(U(-445),V(78),74*K,10*K,'#adc9d6',INK)
rect(U(-438),V(68),60*K,(68-FIX-T)*K,'#dfedf1',INK)
rect(U(-438),V(FIX),60*K,8*K,'#9bbccc',INK,12)
for u in M6:
    x=U(CENTER+u)
    rect(x-3.3*K,V(78),6.6*K,10*K,WHT,INK)
    rect(x-3*K,V(78),6*K,25*K,MUT,INK)
    rect(x-5*K,V(84),10*K,6*K,MUT,INK)
    rect(x-2.5*K,V(84),5*K,3*K,WHT,INK)
s=np.linspace(START,-343.,200)
pts=[(U(a),V(underside(a))) for a in s]+[(U(a),V(underside(a)+T)) for a in reversed(s)]
pl(pts+[pts[0]],BROWN,1.9,fill=BRASS)
line(105,V(MOUTH),U(START)-5,V(MOUTH),GRID);dim(108,V(0),108,V(MOUTH),'40',INK,-25,12)
line(U(-438),V(20),U(-438),V(0),GRID);dim(U(-408),V(20),U(-408),V(0),'20',INK,25,12)
pl([(U(-391),V(74)),(710,V(74)),(749,664)],MUT);text(754,665,'M6 × 25',18,INK,700)
pl([(U(-391),V(41)),(725,V(41)),(753,765)],MUT);text(758,766,'Bloc',18)
pl([(U(-395),V(24)),(711,V(24)),(745,928)],MUT);text(750,934,'Talpa',18)
text(166,716,'R88,33',19,BROWN,700);text(166,742,'2 arce',18,BROWN);line(244,757,U(-484),V(39),BROWN)
line(208,V(8),350,V(8),TEAL,3);arrow(208,V(8),350,V(8),TEAL);text(262,V(8)-12,'+s',18,TEAL,700)
text(447,1026,'H28 sub patină la prindere  •  t = 2,5',18)
line(908,550,908,1030,GRID)

heading(946,561,'03','Punte • plan de sus, partea stângă')
text(946,596,'Pe dreapta se repetă modelul la Xc dreapta, tot cu index la Xc + 11.',19,MUT)
px=lambda x:1050+(x-591)*6.25
py=lambda s:818-(s-CENTER)*3.25
# Desen de amplasare comprimat pe s, cu limitele plăcii reprezentate întrerupt.
rect(1031,py(-371),540,74*3.25,LITE)
for k in [-371,-445]:line(1031,py(k),1571,py(k),INK)
for k in [1031,1571]:line(k,py(-371),k,py(-445),GRID,1.7,'7 6')
for w,c,f in [(700,BROWN,BRASS),(500,TEAL,'#86ddd1')]:
    x=centers(w)['S'];xx=px(x)
    line(xx,py(-371)-22,xx,py(-445)+19,c,1.3,'8 4')
    for ds in M6:
        y=py(CENTER+ds)
        line(xx-43,y,xx+111,y,MUT,1,'6 5')
        circle(xx,y,15,c,f);circle(px(x+PIN),y,11,c,WHT)
        line(px(x+PIN),y-18,px(x+PIN),y+18,c,1)
    text(xx+26,983,'W'+str(w),18,c,700,'middle')
    text(xx+26,1009,'Xc '+fmt(x),18,c,500,'middle')
over(px(centers(700)['S']),px(centers(500)['S']),654,690,690,'33,33')
for ds in M6:
    y=py(CENTER+ds);line(1470,y,1630,y,GRID);text(1647,y+7,'s '+str(int(CENTER+ds)).replace('-','−'),18)
dim(1604,py(-387),1604,py(-429),'42',INK,31,10)
line(989,866,989,755,TEAL,3);arrow(989,866,989,755,TEAL);text(977,737,'+s',18,TEAL,700)
text(1475,979,'●  Ø6,6 • șurub M6',18)
text(1475,1008,'○  Ø5,02 • index',18)
line(52,1053,1748,1053,GRID)

heading(52,1094,'04','Profil sub patină • distanța față de bandă')
line(891,1086,948,1086,BROWN,4);text(960,1093,'Formă liberă',19,BROWN,700)
line(1130,1086,1192,1086,TEAL,4,'9 5');text(1203,1093,'Sub greutate, fără prosop',19,TEAL,700)
text(1744,1093,'H mărit',18,MUT,500,'end')
P=lambda s:103+(s-START)*.735
Q=lambda h:1275-h*3.04
line(65,Q(0),1742,Q(0),INK,2)
for x,label in ((START,'−508'),(BEND,'−358'),(FLAT,'110'),(454,'454'),(END,'1678')):
    line(P(x),1142,P(x),1284,GRID,1.3,'5 5');text(P(x),1306,label,18,INK,600,'middle')
a=np.linspace(START,END,800)
pl([(P(x),Q(underside(x))) for x in a],BROWN,3.7)
m=Contact(step=4);d,z,*_=m.run()
pl([(P(x),Q(h)) for x,h in zip(m.s,z)],TEAL,3.2,'9 5')
circle(P(d['prim_s_mm']),Q(0),5,TEAL,TEAL)
text(304,1159,'2 × R2386,45',19,BROWN,600);line(353,1170,P(-126),Q(17),BROWN)
text(628,1193,'Primul contact estimat',18,TEAL,600);line(P(454),1202,P(454),Q(0)-10,TEAL)
over(P(ROOT),P(END),1130,1173,1160,'2056 liber • de la s −378 până la s 1678')
text(1096,1202,'H5 în modelul fără greutate',19,BROWN,600);line(1250,1212,1250,Q(RUN)-8,BROWN)
text(1667,1204,'Ieșire liberă',19,INK,600,'end')
text(1546,1307,'s (mm)',18,MUT,500)
rect(0,1325,1800,55,INK)
text(50,1360,'Cote în mm  •  s pe banda A, H normal pe bandă  •  Vederi schematice la scări diferite. Nu măsurați pe desen.',19,WHT)
text(1740,1360,'LF-I1   /   01',19,WHT,700,'end')
svg.append('</svg>')
(OUT/'Patine.svg').write_text('\n'.join(svg)+'\n',encoding='utf-8')
