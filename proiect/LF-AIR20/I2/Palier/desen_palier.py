"""Secțiuni reale din STEP W700, fără proiecția muchiilor posterioare. Unitate model: mm."""
import sys,math
from html import escape
sys.dont_write_bytecode=True
from verifica_palier import read,D,b,X,T
from palier import NSK,ROTOR

def paths():
    plane=b.Plane(origin=(X,T,0),x_dir=(1,0,0),z_dir=(0,-1,0))
    for n,q in read(D/'Palier_700.step','LFM_I2_').items():
        sec=q.intersect(plane)
        if sec is None:continue
        color=('#c3d5e1' if n=='Palier_tensionare' else '#edf2f4' if n=='Ax_liber' else '#85bab4' if 'Capac' in n else
               '#e7b565' if 'Saiba' in n or 'Distantier' in n else '#ce552d' if 'Rotor' in n else '#465863' if 'DDU_' in n else
               '#ccd6d9' if 'Bila' in n else '#738792' if 'Colivie' in n else '#f4f8f9')
        for face in sec.faces():
            d=''
            for wire in face.wires():
                pts=[]
                for e in wire.order_edges():
                    k=1 if e.geom_type==b.GeomType.LINE else max(10,math.ceil(e.length/.09))
                    v=[e.position_at(j/k) for j in range(k+1)]
                    if pts and (v[-1]-pts[-1]).length<(v[0]-pts[-1]).length:v.reverse()
                    pts.extend(v)
                d+='M'+' L'.join(f'{u.X-X:.5f},{u.Z:.5f}' for u in pts)+'Z '
            yield d,color

ink='#183345';teal='#146762';red='#ae421c';dim='#425e70'
A=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1640" height="1110" viewBox="0 0 1640 1110">',
   '<rect width="1640" height="1110" fill="#ffffff"/>',
   '<defs><clipPath id="main"><rect x="140" y="202" width="730" height="662"/></clipPath><clipPath id="detail"><rect x="1030" y="220" width="535" height="388"/></clipPath></defs>']
put=A.append

def text(x,y,s,sz=21,fill=ink,bold=0,anchor='start',url=None):
    t=f'<text font-family="DejaVu Sans,sans-serif" x="{x}" y="{y}" font-size="{sz}" fill="{fill}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{escape(s)}</text>'
    put(t if not url else f'<a xlink:href="{url}">{t}</a>')
def line(x,y,xx,yy,color=dim,th=1.3,dash=''):
    put(f'<line x1="{x}" y1="{y}" x2="{xx}" y2="{yy}" stroke="{color}" stroke-width="{th}" stroke-dasharray="{dash or "none"}"/>')
def rectangle(x,y,w,h,fill='none',stroke='none',sw=1):put(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
def view(clip,cx,cy,scale,width):
    put(f'<g clip-path="url(#{clip})"><g transform="translate({cx} {cy}) scale({scale} {-scale})">')
    for d,color in data:put(f'<path fill="{color}" stroke="{ink}" stroke-width="{width/scale:.5f}" stroke-linejoin="round" fill-rule="evenodd" d="{d}"/>')
    put('</g></g>')

data=list(paths())
rectangle(0,0,1640,112,ink)
text(48,53,'Palierul de întindere X875',36,'#ffffff',1)
text(49,88,'LFM-C   /   I2     •     secțiune X–H la t = 60     •     W700     •     cote în mm',20,'#c5dbe3')
text(1584,51,'P875    /    MONTAJ',24,'#ffffff',1,'end')
text(1584,84,'Studiu de integrare · nu pentru execuție',19,'#c5dbe3',0,'end')
text(48,156,'A    Reazem superior fix, inferior flotant',25,teal,1)
text(48,187,'Secțiunea arborelui este întreruptă deasupra umărului. Capăt H149.',18,dim)
line(975,140,975,940,'#bbcfd6',1.8)
view('main',480,2078,15.5,1.6)
def h(v):return 838-15.5*(v-80)
# Formula de afișare este y=838−15,5(H−80); în SVG folosim H absolut.
line(480,291,480,862,dim,1.2,'18 4 4 4')
put(f'<path d="M378 206h60l10 -5l10 10l10 -5h114" fill="none" stroke="{ink}" stroke-width="2"/>')
for v,x,y,label in [(118,595,241,'H118 · butuc'),(116,791,277,'H116'),(112.5,690,333,'H112,5'),(104.5,685,456,'H104,5'),(100,645,527,'H100 · M6'),(92.4,687,645,'H92,4'),(84,677,776,'H84'),(80,791,838,'H80')]:
    line(x,h(v),816,y,dim,1.2,'5 3');text(825,y+6,label,18,dim)
for v,x,label,color in [(114.1,262,'Capac sus',teal),(108.5,264,'Fix',ink),(98.6,373,'Distanțier',ink),(88,264,'Flotant',ink),(81.5,262,'Capac jos',teal)]:
    line(146,h(v),x,h(v),color,1.3);text(138,h(v)+6,label,18,color,1,'end')
rectangle(357,765,48,69,'none',red,2.6);text(335,794,'B',21,red,1)
text(480,238,'Ø12',17,ink,1,'middle');text(480,278,'Ø15',17,ink,1,'middle')
line(170,848,170,899);line(790,848,790,899);line(170,887,790,887)
for xx in (170,790):line(xx-6,893,xx+6,881,dim,1.6)
rectangle(395,868,170,35,'#ffffff');text(480,894,'40 × 68 × 36',20,ink,1,'middle')
text(480,931,'2 fante 24,6 × 6,6 la t35 / t85   •   tirant M6 pe +X',18,dim,0,'middle')
text(1010,156,'B    Reținerea arborelui',25,teal,1)
text(1010,187,'Detaliu mărit la capătul de jos, pe partea −X.',18,dim)
# r=−6, H82,4 în centrul cercului de sârmă.
view('detail',1816,7633.6,88,2.1)
rectangle(1030,220,535,388,'none','#9fb8c4',1.3)
line(1030,382.4,1565,382.4,dim,1.2,'12 4 3 4')
text(1054,374,'H82,4',19,red,1);text(1071,517,'H80,8',18,dim)
line(1170,523.2,1320,523.2,dim,1.2,'5 3');text(1528,435,'Ax Ø12',20,ink,1,'end')
text(1528,473,'R0,60',18,red,1,'end');line(1452,467,1328,402,red,1.6)
text(1065,287,'Șaibă',18,ink,1);line(1135,280,1187,280,dim)
text(1290,573,'0,80 față de traversă',18,dim,0,'middle');line(1040,593.6,1555,593.6,dim,2)
text(1010,650,'Rotor Clip CRS-12ST OIL',22,red,1,url=ROTOR)
text(1010,685,'Sârmă Ø1   /   fund Ø11 ±0,05   /   canal R0,60',19)
text(1010,716,'Joc inițial pe ax: 0,200. Verifică stiva reală.',19)
text(1010,769,'2 × NSK 6001DDUCM',22,teal,1,url=NSK)
for k,s in enumerate(['12 × 28 × 8   /   umăr Ø15   /   reazem Ø25,7', 'Baze la H84 și H104,5. Distanțier L12,5.', 'Flotare jos: 0,40 pe fiecare parte, nominal.', '2 capace M30 × 0,75, reprezentare nominală.']):text(1010,804+31*k,s,19)
line(48,968,1592,968,teal,2)
text(48,1010,'Montaj pe banc',21,teal,1)
text(268,1010,'Montează siguranța de jos înainte de fixarea pe traversă. Verifică blocarea capacelor și jocul la cald.',19)
text(48,1053,'Secțiune extrasă din Palier_700.step. Reconstrucții după desenele de produs; căi de rulare, colivii și buze de etanșare indicative.',18,dim)
text(48,1083,'Cotele H sunt locale. Verificări, limite de probă și fișe de produs: README.md. Nu măsura după scară.',17,dim)
put('</svg>');(D/'Sectiune.svg').write_text('\n'.join(A),encoding='utf-8')
