"""Plan și secțiuni explicative LF, fără extrapolare din planșe OEM."""
from geometrie import *
from html import escape
import xml.etree.ElementTree as ET
from control.secventa import IESIRE_Y,Timpi
def draw(w,duo=False):
    tracks=BELTS+([(-160,26),(160,26)] if duo else [])
    pipes=(700,) if duo else tuple(L)
    active=700 if duo else w
    g=recipe(w,5); f=g/2; vel=Timpi()
    white='#ffffff';ink='#142c40';mute='#4b6276';bg='#eff4f7';line='#d9e3ea'
    on='#cc510d';off='#41877e';belt='#294e67';towel='#963471';guide='#e5b547';duct='#67748f'
    c=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="1140" viewBox="0 0 1440 1140"><title>LF-AIR20 / {w} × {L[w]} mm</title><style>text{{font-family:Arial,sans-serif}}</style>']
    def r(x,y,a,b,col,rad=0):
        c.append(f'<rect x="{x}" y="{y}" width="{a}" height="{b}" rx="{rad}" fill="{col}"/>')
    def t(x,y,txt,sz=16,col=ink,bold=0,anchor='start'):
        c.append(f'<text x="{x}" y="{y}" font-size="{sz}" fill="{col}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{escape(str(txt))}</text>')
    def path(pts,col,width=1,dash='none'):
        c.append(f'<polyline points="{" ".join("%.2f,%.2f"%p for p in pts)}" fill="none" stroke="{col}" stroke-width="{width}" stroke-dasharray="{dash}" stroke-linejoin="round" stroke-linecap="round"/>')
    def circle(x,y,a,col):
        c.append(f'<circle cx="{x}" cy="{y}" r="{a}" fill="{col}"/>')
    def frame(x,y,a,b,lab):
        r(x,y,a,b,white,14);t(x+24,y+31,lab,17,ink,1)
    r(0,0,1440,1140,bg);r(0,0,1440,102,ink)
    t(40,42,('DUO   /   O singură pereche de țevi' if duo else 'LF-AIR20   /   Pliere longitudinală pneumatică'),28,white,1)
    t(40,78,f'{w} × {L[w]} mm    ·    h = 5 mm    ·    șabloane la ±{f:.2f} mm    ·    cote de studiu',19,'#bdd6e6')
    t(1395,44,'STUDIU DIGITAL',18,'#ffcb7a',1,'end')
    t(1395,77,'Fără aprobare pentru execuție',16,white,0,'end')
    frame(30,124,469,916,'01    Planul mesei   /   sens Y în sus')
    a=.248;px=lambda x:251+a*x;py=lambda y:831-a*y
    r(px(-421),py(Y2),842*a,(Y2-Y1)*a,bg)
    for x,b in tracks:r(px(x-b/2),py(Y2),b*a,(Y2-Y1)*a,belt)
    for s in (-1,1):
        for u in pipes:
            col=on if active==u else off;x=px(s*X[u])
            y0,y1=py(yc-half(u)),py(yc+half(u))
            r(x-2.5,y1,5,y0-y1,col)
            path([(x,y1-125*a),(x,y1),(x,y0),(x,y0+125*a)],col,2)
            for y in jets(u):circle(x,py(y),1.2,white)
            circle(x,py(yc),3.7,duct)
        r(px(s*(f-20)-20),py(1798),40*a,a*2265,guide)
    for y,lab in [(IESIRE_Y,'ieșire'),(1798,'liber'),(yc+L[w]/2,'C'),(770,'B'),(yc-L[w]/2,'A'),(0,'start')]:
        path([(px(-430),py(y)),(px(435),py(y))],mute,1,'5 4')
        t(368,py(y)+5,f'{lab}  {int(y)}',14,ink,1)
    for y in (Y1,Y2):r(px(-430),py(y)-5,860*a,10,'#819bac',2)
    q=px(-w/2);p=py(yc+L[w]/2)
    path([(q,p),(q+w*a,p),(q+w*a,p+L[w]*a),(q,p+L[w]*a),(q,p)],towel,2.4,'6 4')
    for u,lab in [(500,'±160'),(700,'±202')]:
        if u not in pipes:continue
        y=py(yc+half(u))-7
        t(55,y-5,lab,16,on if active==u else off,1)
        path([(56,y),(px(-X[u]),y)],on if active==u else off,1.3)
    path([(85,941),(85,835)],ink,2);path([(77,847),(85,835),(93,847)],ink,2)
    t(55,967,'+Y',16,ink,1)
    t(54,1015,'Contur punctat = articol centrat la oprire',16,mute)
    frame(517,124,893,371,'02    B   /   secțiune X–Z la Y 770, privită în sensul avansului')
    for k,(lab,col) in enumerate([('pereche activă',on),('oprită',off),('șabloane',guide),('benzi',belt),('prosop',towel)]):
        x=[545,740,875,1040,1170][k];r(x,177,20,7,col,3);t(x+29,186,lab,15,mute)
    def xz(xo,zo,a,st,detail):
        xx=lambda x:xo+a*x;zz=lambda z:zo-a*z
        path([(xx(-378),zo),(xx(378),zo)],line)
        for x,b in tracks:
            r(xx(x-b/2),zo,a*b,max(2,1.4*a),belt)
            if detail:r(xx(x-b/2),zz(-59.4),a*b,2,belt)
        for s in (-1,1):
            r(xx(s*(f-20)-20),zz(12),40*a,4*a,guide)
            for u in pipes:
                if abs(st-yc)>half(u):continue
                k=s*X[u];col=on if active==u else off
                if detail:
                    r(xx(k-10),zz(-8),20*a,127*a,duct)
                    r(xx(k-6.5),zz(-7),13*a,128*a,bg)
                circle(xx(k),zz(2),10*a,col);circle(xx(k),zz(2),8.5*a,white)
                if u==active and detail:
                    x2=xx(k-s*88);z2=zz(2+88*tan(radians(ANGLE)))
                    path([(xx(k),zz(2)),(x2,z2)],on,2.2,'6 4')
                    path([(x2+6*s,z2+8),(x2,z2),(x2+10*s,z2-1)],on,2)
            start=X[500] if not duo and abs(st-yc)<=half(500) else X[700]
            pts=[(0,2.5),(173 if duo else 141,2.5),(start-8,12),(start,14.5),(202,14.5),(210,12),(227,2.5),(w/2-7,2.5)]
            path([(xx(s*x),zz(z)) for x,z in pts],towel,5*a)
        if detail:
            path([(xx(-f),zz(15)),(xx(f),zz(15)),(xx(f),zz(20)),(xx(-f),zz(20))],towel,2,'4 4')
            path([(xx(-f),zz(30)),(xx(f),zz(30))],ink,1.1)
            for s in (-1,1):path([(xx(s*f),zz(26)),(xx(s*f),zz(34))],ink)
            t(xo,zz(39),f'g = {g:.2f}',15,ink,1,'middle')
    xz(962,272,1.075,yc,True)
    t(548,310,'Z 0  •  avans',15,belt,1);t(548,366,'−60,8  •  retur',15,belt,1)
    t(965,366,'Racorduri mediane',15,duct,1,'middle')
    t(965,387,'ID 13 ipotetic',14,duct,0,'middle')
    t(1381,310,'Z +12  •  coroane',15,mute,1,'end')
    t(1381,367,'Jet radial 23°',15,on,1,'end')
    t(541,449,'Săgețile indică direcții succesive. Linia punctată mov arată ținta după ambele impulsuri.',16,ink)
    t(541,475,'Conturul frotirului este schematic. Presiunea de contact, tivul și zborul aripii necesită măsurare.',15,mute)
    for i,st in enumerate((yc-L[w]/2,yc+L[w]/2)):
        x=517+455*i
        frame(x,512,438,158,('03    A   /   Coada' if not i else '04    C   /   Frontul')+f' la Y {int(st)}')
        xz(x+219,590,.5,st,False)
        t(x+24,630,'Ambele perechi sub material.' if w==500 and not duo else 'Doar țevile exterioare la această cotă.',15,mute)
        t(x+24,651,'Trecerea tivului rămâne de verificat.',14,mute)
    frame(517,689,893,201,'05    Y–Z   /   profilul țevii active, cu șablonul proiectat separat')
    yy=lambda y:545+.304*(y+545)
    for n in (0,-60.8):path([(yy(-545),791-n*.82),(yy(2190),791-n*.82)],belt,2)
    path([(yy(-467),758),(yy(-350),758),(yy(-100),771),(yy(1798),771)],guide,5)
    y1=yc-half(active);y2=yc+half(active)
    path([(yy(y1-125),791),(yy(y1-25),781),(yy(y2+25),781),(yy(y2+125),791)],on,3)
    path([(yy(770),783),(yy(770),851)],duct,5,'5 4')
    t(545,815,'Gură 22  →  joc 8',15,ink)
    t(yy(770)+12,818,'Y 770',14,duct)
    t(1378,752,'Capăt liber 1798',14,mute,1,'end')
    t(542,873,'Racorduri 125 mm la fiecare capăt. Returul este proiectat, racordul trece prin spațiul dintre benzi.',15,mute)
    frame(517,906,893,134,'06    Comenzi simulate   /   intervale în milisecunde')
    for u,lbl,q in [(0,'Stânga',3),(1,'Dreapta',4)]:
        t(542,969+u*26,lbl,15,ink,1)
        for i in range(q):r(650+(u*(vel.total_s+vel.pauza)+i*(vel.on+vel.off)),955+u*26,vel.on,16,on,2)
    t(1218,970,'ON 40   /   OFF 20',15,ink,1);t(1218,995,'Pauză 150',15,mute)
    t(542,1025,'Suflare cu masa oprită. Confirmare după fiecare aripă. Relansare numai cu pachet liber.',15,mute)
    t(32,1081,'ATF-01     /     LF-AIR20     •     Schițe explicative la scări diferite. Toate cotele sunt în mm.',18,ink,1)
    t(32,1112,'De stabilit pe primul exemplar   •   debit real, unghi, distanță, tracțiune, grosime la tiv, gabarit final și sincronizare aval.',16,mute)
    c.append('</svg>');svg='\n'.join(c)
    ET.fromstring(svg)
    ((D/'duo' if duo else D)/('Sectiuni_%d_h5.svg'%w)).write_text(svg,encoding='utf-8')
if __name__=='__main__':
    (D/'duo').mkdir(exist_ok=True)
    for w in L:draw(w);draw(w,True)
