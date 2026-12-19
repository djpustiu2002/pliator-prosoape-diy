"""Secțiune de proces, SVG A3; sursă unică pentru contururi și capetele cotelor."""
from math import hypot
from html import escape
import shapely as sh
from shapely.affinity import translate, rotate
from sectiune import blade, PIVOT, REG

INK, MID, RULE = '#102f42','#416073','#adbfca'
BELT, BLADE, LIP = '#087367','#244560','#9c5d15'
RED, BLUE = '#be3020','#174e94'


def n(val):
    return f'{val:.2f}'.replace('.',',').replace('-','−')


def drawing(p,grid):
    rows=['<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 2100 1485">',
          '<title>C380-I1 • F1 — Secțiuni Y–Z prin X677, mm</title>']
    def add(s): rows.append(s)
    def text(x,y,s,size=23,color=INK,weight=400,anchor='start'):
        add(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" font-family="DejaVu Sans, sans-serif" text-anchor="{anchor}" font-weight="{weight}" fill="{color}">{escape(s)}</text>')
    def rect(x,y,w,h,fill='none',line=RULE,sw=1.4):
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{line}" stroke-width="{sw}"/>')
    def draw(points,col=INK,sw=2,dash='none',fill='none'):
        data=' '.join(f'{x:.2f},{y:.2f}' for x,y in points)
        add(f'<polyline points="{data}" fill="{fill}" stroke="{col}" stroke-width="{sw}" stroke-dasharray="{dash}" stroke-linejoin="round"/>')
    def tip(a,b,col=BLUE,sz=12):
        x,y=a; dx,dy=b[0]-x,b[1]-y; u=sz/hypot(dx,dy); dx*=u;dy*=u
        draw([a,(x+dx-.25*dy,y+dy+.25*dx),(x+dx+.25*dy,y+dy-.25*dx),a],col,1,fill=col)
    def dimension(a,b,col=BLUE):
        draw([a,b],col,2.2)
        tip(a,b,col);tip(b,a,col)
    def geometry(shape,fn,fill,stroke,sw=1.6):
        if shape.is_empty: return
        if hasattr(shape,'geoms'):
            for item in sorted(shape.geoms,key=lambda k:k.bounds):
                geometry(item,fn,fill,stroke,sw)
        elif shape.geom_type=='Polygon':
            rings=[shape.exterior,*shape.interiors]
            d=' '.join('M'+' '.join(f'{x:.2f},{y:.2f}' for x,y in map(fn,ring.coords))+' Z' for ring in rings)
            add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" fill-rule="evenodd"/>')
    rect(0,0,2100,1485,'#ffffff','none');rect(30,30,2040,1425,line=INK,sw=2.3)
    text(65,94,'F1  •  Jocul de inserție și preluarea pliului',46,weight=700)
    text(2030,84,'C380-M    /    I1–P01    /    01',26,MID,700,'end')
    text(67,140,'Secțiuni Y–Z la X = 677 mm   •   poziția joasă, θ = −10°   •   sensul de alimentare: +Y spre dreapta, +Z în sus',25,MID)
    draw([(30,171),(2070,171)],INK,2)
    draw([(1050,171),(1050,1104)],RULE,1.7)
    for i,w in enumerate((500,700)):
        x=65+i*1015
        length,b,h21,h22,t=REG[w]
        g=next(k for k in grid if k['B']==b)
        text(x,222,f'W{w}   /   {w} × {length}',31,weight=700)
        text(x+945,222,f'B = {str(b).replace("-","−")}    •    t₃ = {n(t)} pe fiecare parte',23,INK,400,'end')
        mid=2458+b/2
        y0=mid-63
        scale=7.5
        def xy(q): return x+(q[0]-y0)*scale,250+(970-q[1])*scale
        area=sh.box(y0,870,y0+126,970)
        a=p['a']; c=translate(p['b'],b); la=p['la']; lb=translate(p['lb'],b)
        tool=blade(p,b,-10)
        beam=translate(rotate(p['beam'],20,origin=PIVOT),b/2)
        sides=tool.buffer(t,quad_segs=32).difference(tool).intersection(sh.box(y0,870,y0+126,934))
        rect(x,250,945,750,'#fbfdfe','none')
        for z in (880,900,920,940,960):
            yy=xy((mid,z))[1]
            draw([(x,yy),(x+945,yy)],'#dbe3e9',1,'4 7')
        geometry(sides,xy,'#ffedcc','#bf791d',1.35)
        for part,fc,ec in [(a,'#c0e6de',BELT),(c,'#c0e6de',BELT),
                           (la,'#f3c789',LIP),(lb,'#f3c789',LIP),
                           (beam,'#e2eaf0',MID),(tool,BLADE,INK)]:
            geometry(part.intersection(area),xy,fc,ec,2.1)
        for part in a,c,la,lb:
            geometry(sides.intersection(part),xy,RED,RED,2.5)
        # Cota orizontală reală între limitele verticale ale buzelor.
        x1,y1=xy((la.bounds[2],922.5)); x2,y2=xy((lb.bounds[0],909))
        for xdim,ydim in [(x1,y1),(x2,y2)]:
            draw([(xdim,ydim-6),(xdim,308)],BLUE,1.45,'9 4')
        dimension((x1,323),(x2,323))
        text((x1+x2)/2-54,302,n(x2/scale-x1/scale),23,BLUE,700,'middle')
        # Cotele normale sunt pe geometria efectivă, nu pe o deschidere centrată fictiv.
        for num,shape in enumerate((la,c)):
            ray=sh.shortest_line(tool,shape)
            a0,a1=map(xy,ray.coords)
            pt=xy(ray.interpolate(.5,normalized=True).coords[0])
            col=RED if ray.length<t else BLUE
            dimension(a0,a1,col)
            if num==0:
                draw([pt,(x+297,416),(x+95,416)],col,1.8)
                text(x+95,399,'A   '+n(ray.length),28,col,700)
            else:
                draw([pt,(x+666,956),(x+871,956)],col,1.8)
                text(x+870,939,'B   '+n(ray.length),28,col,700,'end')
        text(x+65,625,'19  /  A',26,BELT,700)
        text(x+879,740,'20  /  B',26,BELT,700,'end')
        text(x+62,821,'Buza A',23,LIP,700)
        marker=xy((2438.8,916))
        draw([(x+61,837),(x+198,837),marker],LIP,1.6)
        tip(marker,(x+198,837),LIP)
        marker=xy((2481+b,913))
        draw([(x+882,500),(x+731,500),marker],LIP,1.6)
        tip(marker,(x+731,500),LIP)
        text(x+882,484,'Buza B',23,LIP,700,'end')
        rect(x,250,945,750)
        text(x+2,1042,f'Y₀ = {n(g["Y0"])}     •     Z vârf = {n(tool.bounds[1])}     •     minim 19–20 = {n(g["g_min"])}',22)
        margin=g['j_banda_20']-t
        mark='−' if margin<0 else '+'
        text(x+2,1082,'Marjă brută pe B: '+mark+n(abs(margin))+' mm',24,RED if margin<0 else BLUE,700)
        text(x+943,1082,'t₃ admis pe B în calcul: '+n(g['t3_B_max']),21,MID,400,'end')
    draw([(30,1104),(2070,1104)],INK,1.9)
    text(65,1151,'Cum se citește secțiunea',27,weight=700)
    text(65,1194,'Pana bleumarin este lama de 3 mm. Ocru deschis: grosimea t₃',22)
    text(65,1227,'în jurul lamei sub Z934, nu forma reală a frotirului. Suprapunerea',22)
    text(65,1260,'roșie cere comprimare locală. Contururile verzi sunt benzile.',22)
    text(65,1293,'Cotele A și B măsoară distanța cea mai scurtă la poziția indicată.',22)
    text(1080,1151,'După retragerea lamei',27,weight=700)
    text(1080,1194,'La 15 / 20 mm, pachetul este mai subțire decât canalul.',22)
    text(1080,1227,'Trecerea geometrică nu demonstrează tracțiunea. Verificați',22)
    text(1080,1260,'revenirea la șase straturi și prinderea până la 31A. Limita t₃',22)
    text(1080,1293,'deduce rezerva de 0,50 mm și eroarea de eșantionare.',22)
    draw([(30,1330),(2070,1330)],INK,2)
    text(65,1381,'Sursa: mese/Mese_C380.glb   •   W500 translatat din W700, fără cedarea casetei',22,INK,700)
    text(65,1422,'A3   /   mm   /   3:2 la 100%   /   referință Y₀ la θ = 0°   /   secțiune locală, fără tamburi, prinderi sau protecții',21,MID)
    draw([(1520,1330),(1520,1455)],INK,1.8)
    text(1790,1381,'STUDIU DE PROCES',25,INK,700,'middle')
    text(1790,1422,'NU PENTRU EXECUȚIE',23,RED,700,'middle')
    return '\n'.join(rows+['</svg>'])+'\n'
