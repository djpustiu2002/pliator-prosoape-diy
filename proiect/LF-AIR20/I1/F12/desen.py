"""Planșa F12-P1, A3 orizontal. 5 unități vectoriale / mm pe hârtie."""
from baza import *
from calcule import file
from html import escape
DARK='#102f42';MID='#486476';GRID='#ccdae1';B='#154f91';O='#a54d0a';TEAL='#087367';LIGHT='#d4ebe4';GREY='#e4ecf0';AMBER='#ffd5a2'

def fmt(q,d=2):return f'{q:.{d}f}'.replace('.',',').replace('-','−')

def drawing():
    src,_=read_machine();q=pair(src,24);d=pair(src,20)
    floors=contours();flat=floors[49];alpha,yp=pregrip(flat,40)
    center,rod,length,_=lever(alpha);park=lever(PARK)[0]
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 2100 1485">',
         '<title>F12-P1 • Secțiuni de inserție și preluare, C380-M</title>']
    put=out.append
    def txt(x,y,t,s=22,c=DARK,w=400,align='start',angle=0):
        put(f'<text font-family="DejaVu Sans, sans-serif" x="{x}" y="{y}" font-size="{s}" fill="{c}" stroke-width="0" font-weight="{w}" text-anchor="{align}" transform="rotate({angle} {x} {y})">{escape(t)}</text>')
    def rect(x,y,w,h,fill='white',edge='none',sw=1.5):put(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{edge}" stroke-width="{sw}"/>')
    def line(points,c=DARK,sw=1.6,dash='none',fill='none'):
        pts=' '.join(f'{x:.2f},{y:.2f}' for x,y in points)
        put(f'<polyline fill="{fill}" points="{pts}" stroke="{c}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{dash}"/>')
    def arrow(p,p2,c=B):
        p=np.array(p);u=np.array(p2)-p;u=u/np.linalg.norm(u)*13;n=np.array([u[1],-u[0]])*.24
        line([p,p+u+n,p+u-n,p],c,1,fill=c)
    def dim(p,q,c=B):line([p,q],c,2);arrow(p,q,c);arrow(q,p,c)
    def body(f,ob,fill,edge,sw=1.7,dash='none'):
        if ob.is_empty:return
        if hasattr(ob,'geoms'):
            for ib in ob.geoms:body(f,ib,fill,edge,sw,dash)
        elif ob.geom_type=='Polygon':
            path=' '.join('M'+' '.join(f'{x:.2f},{y:.2f}' for x,y in map(f,r.coords))+' Z' for r in [ob.exterior,*ob.interiors])
            put(f'<path d="{path}" fill="{fill}" stroke="{edge}" stroke-width="{sw}" stroke-dasharray="{dash}" fill-rule="evenodd"/>')
    def dot(f,p,r,sc,fill,edge,sw=1.8,dash='none',cross=True):
        x,y=f(p);put(f'<circle cx="{x}" cy="{y}" r="{sc*r}" stroke-width="{sw}" stroke="{edge}" fill="{fill}" stroke-dasharray="{dash}"/>')
        if cross:
            for a,b in ((12,0),(0,12)):line([(x-a,y-b),(x+a,y+b)],DARK,1.5)
    def lead(p,q,s,c=DARK,side=1):
        r=(q[0]+(len(s)*13.4+8)*side,q[1]);line([p,q,r],c,1.65);arrow(p,q,c)
        txt(q[0]+side*4,q[1]-10,s,22,c,700,('start' if side==1 else 'end'))
    rect(0,0,2100,1485);rect(30,30,2040,1425,'white',DARK,2.5)
    txt(63,90,'F12   /   Prinderea pliului și predarea la 34',44,DARK,700)
    txt(2033,84,'C380-M     /     P1     /     01',25,MID,700,'end')
    txt(65,133,'Secțiuni Y–Z     •     X677 prin benzi, braț proiectat din X495     •     +Y spre dreapta, +Z în sus     •     mm',24,MID)
    line([(30,159),(2070,159)],DARK,2);line([(949,159),(949,1236)],GRID,2)
    txt(66,204,'A    Inserție liniară, B = 0',29,DARK,700);txt(910,204,'1:2',25,MID,700,'end')
    txt(983,204,'B    Preluare 31P, la 49 blocat',29,DARK,700);txt(2034,204,'1:1',25,MID,700,'end')
    # A: 1:2
    def f(pt):return 65+2.5*(pt[0]-2300),240+2.5*(970-pt[1])
    box=sh.box(2300,582,2638,970);rect(65,240,845,970,'#fafcfd')
    for z in [600,650,700,750,819,900,960]:
        yy=f((0,z))[1];line([(65,yy),(910,yy)],GRID,1.1,'5 7')
    for ax in (A0,A1,B0,B1):
        body(f,sh.Point(ax).buffer(29,quad_segs=80).intersection(box),GREY,MID)
        x,y=f(ax);line([(x-11,y),(x+11,y)]);line([(x,y-11),(x,y+11)])
    for k in ('a','b'):
        body(f,q[k].intersection(box),LIGHT,TEAL,1.6)
        body(f,src[k].intersection(sh.box(2390,640,2538,838)),'none','#8aa0af',1.1,'5 6')
    for k in ('la','lb'):body(f,src[k].intersection(box),'#c1cfd9',MID)
    for s in (-1,1):
        for pt in rollers(24,s):
            dot(f,pt,21,2.5,LIGHT,TEAL);dot(f,pt,16,2.5,'white',TEAL,1.2,cross=False);dot(f,pt,7.5,2.5,GREY,MID,1.2)
    region=sh.box(2415,810,2500,932)
    ribbon=tongue(DIP).buffer(10,quad_segs=16).intersection(region)
    body(f,ribbon,'#ffe6bf','#cc873c',1.3)
    body(f,tongue(DIP).intersection(box),'#27465b',DARK,1.5)
    line([f(med(896)),f(med(588))],MID,1.3,'13 5 2 5')
    # Linii de cotă în coordonate reale
    l,r=rollers(24,-1)
    for x,y in map(f,(l,r)):
        line([(x-8,y),(138,y)],B,1.4,'7 4')
    dim((153,f(l)[1]),(153,f(r)[1]));txt(137,(f(l)[1]+f(r)[1])/2,'ΔZ  '+fmt(l[1]-r[1]),23,B,700,'middle',-90)
    pt=med(742);p1,p2=f(pt-12*n),f(pt+12*n);dim(p1,p2)
    lead(p2,(665,739),'g = 24,00',B)
    lead(f(rollers(24,1)[0]+np.array([15,14])),(716,543),'4 × Ø42',TEAL)
    lead(f(med(810)),(644,691),'Vârf Z810',O)
    lead(f(med(944)),(327,283),'Limbă 3,00',DARK,-1)
    txt(97,402,'19',25,TEAL,700);txt(826,427,'20',25,TEAL,700)
    lead(f(med(650)),(559,960),'Z650',B)
    txt(194,1141,'A',21,MID,700);txt(718,1141,'B',21,MID,700)
    # B: suprapuneri de faze. Poziția 47 este de referință, nu coexistă cu 31P coborât.
    def h(pt):return 990+5*(pt[0]-2310),240+5*(610-pt[1])
    box=sh.box(2310,416,2519,610);rect(990,240,1045,970,'#fafcfd')
    for z in [450,500,550,600]:line([h((2310,z)),h((2519,z))],GRID,1,'6 7')
    body(h,sh.Point(A1).buffer(29,quad_segs=96).intersection(box),GREY,MID)
    body(h,d['a'].intersection(box),LIGHT,TEAL,1.8)
    body(h,d['b'].intersection(box),LIGHT,TEAL,1.8)
    body(h,flat.intersection(box),'#e2edea',TEAL,2)
    y0=channel(d)[3][-1]
    cloth=flat.buffer(40,quad_segs=64).difference(flat).intersection(sh.box(2310,416,y0,520))
    body(h,cloth,'#ffe9c9','#cf8b44',1.8)
    line([h(pt) for pt in floors[47].exterior.intersection(box).coords],'#758899',2.1,'12 9')
    # Rolă fixă și anvelopa benzii 31A cu 40 mm.
    z1,_=arm(flat,'31A',0,40);lower=(PIV[0]-sqrt(112**2-(PIV[1]-z1)**2),z1)
    body(h,sh.LineString([PIV,lower]).buffer(R,quad_segs=72).intersection(box),GREY,MID,1.7)
    dot(h,PIV,31.5,5,'none',MID,1.5)
    line([h((y0,606)),h((y0,444))],MID,1.6,'14 5 3 5')
    top=h((y0,589));bot=h((y0,541));line([top,bot],B,3);arrow(bot,top,B)
    dot(h,park,RP,5,'none','#9d6442',2.3,'11 5')
    line([h(PIV),h(park)],O,1.6,'11 5')
    line([h(lever(a)[0]) for a in np.linspace(PARK,alpha,65)],O,1.6,'7 6')
    body(h,sh.LineString([rod,center]).buffer(9,quad_segs=64).intersection(box),'#eeaf71',O,2)
    dot(h,rod,3,5,'white',O,1.3);dot(h,PIV,16,5,AMBER,O,2.2);dot(h,PIV,10,5,'white',DARK);dot(h,center,RP,5,AMBER,O,2.4);dot(h,center,6,5,'white',DARK)
    # Cota paralelă balansierului, deplasată pe normala de cotare.
    q0,q1=np.array(h(PIV)),np.array(h(center));d1=q1-q0;off=np.array([-d1[1],d1[0]])/np.linalg.norm(d1)*128
    for j in [q0,q1]:line([j+off*.48,j+off*1.1],B,1.4,'7 4')
    dim(q0+off,q1+off);cx,cy=(q0+q1)/2+off*1.12
    txt(cx-5,cy+10,fmt(L),24,B,700,'middle',-alpha)
    # Cota normală a grosimii de studiu.
    q0,q1=nearest_points(sh.Point(center),flat);q0=np.array(q0.coords[0]);q1=np.array(q1.coords[0]);touch=q0+(q1-q0)*RP/(RP+40)
    dim(h(touch),h(q1));x,y=h((touch+q1)/2);txt(x+24,y+10,'40,00',23,B,700)
    lead(h(center+np.array([12,2])),(1692,756),'31P  Ø26',O)
    txt(1016,546,'31A',23,MID,700);txt(1615,349,'19',24,TEAL,700,'middle')
    txt(1788,453,'−15°',22,O,700,'middle');lead(h(max(floors[47].exterior.intersection(sh.LineString([(2503,440),(2503,550)])).coords,key=lambda p:p[1])),(1908,693),'47',MID)
    txt(1020,1136,'34   /   49',22,TEAL,700)
    txt(1020,980,'Sens retur',22,DARK,700);line([(1030,999),(1243,999)],DARK,2.4);arrow((1030,999),(1243,999),DARK)
    txt(2018,1152,'Y '+fmt(y0),21,MID,700,'end')
    line([(30,1236),(2070,1236)],DARK,2);line([(949,1236),(949,1389)],GRID,1.5)
    txt(66,1280,'A    Cursa '+fmt(RUN)+'  •  axă la '+fmt(degrees(atan2(v[0],-v[1])))+'° față de verticală',23,DARK,700)
    txt(66,1321,'Trei straturi de 10 mm pe parte. Canal 12…28 mm.',22,MID)
    txt(66,1363,'Traseul inițial al benzilor apare punctat. Axă la X700.',22,MID)
    txt(984,1280,'B    31P la '+fmt(alpha)+'°  •  31A și 31P au pivot comun Ø20',23,DARK,700)
    txt(984,1321,'Contururi întrerupte: 34 la 47 și 31P parcat. Nu sunt simultane',22,MID)
    txt(984,1363,'cu 31P coborât. Ocru deschis: grosime ideală, fără simulare textilă.',22,MID)
    line([(30,1389),(2070,1389)],DARK,1.8)
    txt(66,1432,'I1  /  F12-P1     •     Alternativă separată, nu desen de execuție',22,O,700)
    txt(2031,1432,'19.12.2026    /    A3    /    Scări la 100%',22,DARK,700,'end')
    out.append('</svg>');file('F12.svg','\n'.join(out)+'\n')

if __name__=='__main__':drawing()
