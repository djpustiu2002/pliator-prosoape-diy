"""Plan de montaj cotat și secțiune din cele două GLB-uri. Reproducere în mm."""
import json
import sys
from html import escape
from xml.etree import ElementTree as ET
from shapely.geometry import box as clip, LineString
from shapely.ops import polygonize, nearest_points
from verifica import BASE, BANDA, ROLA, D, mm, tr, np, X, P, PREFIX, M, N, Z, SENS, W

NAVY, SLATE, TEAL, AMBER = '#132f43','#39566b','#00675f','#a5480f'
LINE,GREY,SEA,GOLD,OFF = '#b4c6d0','#dfe8ef','#d0eee8','#f6c986','#f5f9fa'
REPORT=json.loads((D/'Verificari.json').read_text(encoding='utf-8'))
SEC=REPORT['sectiune_X700']

def line(x,y,u,v,col=SLATE,w=1.5,dash=''):
    A.append(f'<path d="M{x:.2f},{y:.2f} L{u:.2f},{v:.2f}" stroke="{col}" stroke-width="{w}" fill="none" stroke-dasharray="{dash or "none"}"/>')
def rect(x,y,w,h,fill='none',col='none',sw=1.5):
    A.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{fill}" stroke="{col}" stroke-width="{sw}"/>')
def circ(x,y,r,fill='none',col=NAVY,w=1.5):
    A.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{fill}" stroke="{col}" stroke-width="{w}"/>')
def text(x,y,s,size=21,col=NAVY,bold=False,align='start',rot=0):
    A.append(f'<text x="{x:.2f}" y="{y:.2f}" fill="{col}" text-anchor="{align}" font-size="{size}" font-weight="{700 if bold else 400}" transform="rotate({rot} {x} {y})">{escape(str(s))}</text>')
def tick(x,y): line(x-5,y+5,x+5,y-5,NAVY,2)
def dh(x1,x2,y,s,ext=None):
    if ext is not None:
        for x in [x1,x2]: line(x,ext,x,y,SLATE,1,'5 4')
    line(x1-6,y,x2+6,y); tick(x1,y); tick(x2,y); text((x1+x2)/2,y-10,s,20,NAVY,True,'middle')
def dv(x,y1,y2,s,ext=None):
    if ext is not None:
        for y in (y1,y2):line(ext,y,x,y,SLATE,1,'5 4')
    line(x,y1-6,x,y2+6);tick(x,y1);tick(x,y2);text(x-10,(y1+y2)/2,s,20,NAVY,True,'middle',-90)
def start(num,title,sub):
    A.clear(); A.append('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1120" width="1600" height="1120" font-family="DejaVu Sans, sans-serif">')
    A.append(f'<title>{escape(title)}</title>'); rect(0,0,1600,1120,'white');rect(0,0,1600,10,TEAL)
    text(48,54,'C380-I1    /    E50    •    '+sub,20,TEAL,True)
    text(46,110,title,42,NAVY,True); text(1550,70,'E50–0'+num,28,NAVY,True,'end'); text(1550,105,'mm   /   '+num+' din 2',20,SLATE,False,'end')
    line(48,134,1552,134,LINE,2);line(48,1055,1552,1055,LINE,2)
    text(48,1090,'ATF-01    /    LF-AIR20    •    Integrare C380-M    /    19.12.2026',19,SLATE)
    text(1552,1090,'STUDIU  •  NU SE EXECUTĂ DUPĂ ACEASTĂ PLANȘĂ',19,AMBER,True,'end')
def save(name):
    A.append('</svg>'); result='\n'.join(A)+'\n'; ET.fromstring(result)
    if '--check' in sys.argv: assert (D/name).read_text(encoding='utf-8')==result,name
    else: (D/name).write_text(result,encoding='utf-8')


def plan(new,base):
    start('1','Caseta de evacuare activă','PLAN DE MONTAJ  /  VEDERE DE SUS')
    # Proiecție de ansamblu simplificată. X spre dreapta, transport −Y în jos.
    fx=lambda x:x-242; fy=lambda y:1880-y
    def xy(x1,x2,y1,y2,col,stroke=SLATE,sw=1.5): rect(fx(x1),fy(y2),x2-x1,y2-y1,col,stroke,sw)
    rect(46,157,865,869,OFF);line(930,157,930,1020,LINE)
    for x in (395,1005):
        xy(x-23,x+23,1497,1680,GREY,LINE)
        circ(fx(x),fy(1160),36,'#bbcdd7',SLATE)
        for y in (1524,1595):
            circ(fx(x),fy(y),7,'white',NAVY,2)
            line(fx(x)-12,fy(y),fx(x)+12,fy(y),NAVY,1);line(fx(x),fy(y)-12,fx(x),fy(y)+12,NAVY,1)
        # Axele de prindere amonte sunt vizibile și sub șeile de sprijin.
        for ys in [1160,1534]:
            u=375 if x==395 else 906
            xy(u,u+119,ys-58,ys+58,'none',SLATE,1.8)
    for m in base[BANDA].split(only_watertight=False):
        lo,hi=m.bounds; xy(lo[0],hi[0],lo[1],1690,GREY,LINE)
    text(fx(X),214,'34   •   5 × 80',19,SLATE,True,'middle')
    for key,col in [('07_S_Obraz','#6485a1'),('07_D_Obraz','#6485a1'),('16_Pat','#cddce6'),
                    ('04_Nas',SLATE),('04_Motor',SLATE),('02_Nas','#86a4b4'),('02_Motor','#86a4b4'),
                    ('01_Covor',SEA),('08_D_Sanie','#81a0b2'),('08_S_Sanie','#81a0b2')]:
        lo,hi=new[PREFIX+key].bounds
        if key.startswith('07'):lo=lo.copy();hi=hi.copy();lo[0]=max(lo[0],470);hi[0]=min(hi[0],930)
        xy(lo[0],hi[0],lo[1],hi[1],col)
    xy(469,931,1624,1644,GOLD,AMBER)
    for x in (481,919):
        xy(x-7,x+7,1618,1630,GOLD,AMBER);circ(fx(x),fy(1626),4,'white',AMBER)
    xy(956,1121,M-42,M+42,GOLD,AMBER,2); xy(1070,1110,M-16,M+16,'#ffdeac',AMBER)
    for i,x in enumerate([462,938]):
        xy(x-5,x+5,1091,1138,'#96aebc');xy(x-8,x+8,1100,1116,SLATE)
    for y in SENS:
        for x in (440,904):xy(x,x+56,y-9,y+9,GOLD,AMBER)
        line(fx(496),fy(y),fx(904),fy(y),AMBER,2.6,'12 7')
        text(fx(X)+14,fy(y)-14,'Y '+str(y),19,AMBER,True)
    for y in (N,M):line(fx(435),fy(y),fx(950),fy(y),SLATE,1.4,'15 6 3 6')
    line(fx(X),fy(1615),fx(X),fy(990),SLATE,1,'18 8 4 8')
    dh(fx(395),fx(1005),183,'610  •  prinderi amonte',fy(1595))
    dv(80,fy(N),fy(M),'560  •  nominal',fx(440))
    dv(863,fy(SENS[0]),fy(SENS[1]),'420  •  între bariere',fx(960))
    dh(fx(515),fx(885),fy(1420),'370  •  bandă')
    dh(fx(505),fx(895),929,'390  •  tamburi',fy(M)-3)
    text(472,fy(1338),'−Y',26,TEAL,True);line(458,fy(1360),458,fy(1240),TEAL,6)
    for d in (-18,18):line(458,fy(1240),458+d,fy(1266),TEAL,6)
    text(748,fy(M)+7,'M',21,AMBER,True,'middle');text(474,fy(N)+28,'Y 1609',17,SLATE,True)
    text(474,fy(M)-14,'Y 1049',17,SLATE,True)
    text(132,989,'X spre dreapta   •   axă X700   •   reper 34 parțial   •   LF ascuns',19,SLATE)
    text(961,187,'Repere funcționale',27,NAVY,True)
    for x,t in [(961,'Stație'),(1362,'Y'),(1543,'Z')]:text(x,233,t,19,SLATE,True,'end' if x>961 else 'start')
    rows=[('Tangentă 34.1','1672,08','590,66'),('Punte centrală','1644…1624','590,5'),('Rolă de intrare','1609','568,8'),
          ('Barieră de intrare','1520','596'),('Barieră de ieșire','1100','596'),('Rolă motor','1049 ± 6','568,8'),('Confirmare aval¹','950','de definit')]
    for i,row in enumerate(rows):
        y=272+i*41; line(961,y-28,1549,y-28,LINE,1)
        for k,(x,t) in enumerate(zip([961,1362,1543],row)):text(x,y,t,20,TEAL if i in (3,4) else NAVY,k==0,'end' if k else 'start')
    text(961,558,'¹ Receptor separat, nemodelat. Coada trebuie',19,SLATE)
    text(961,585,'confirmată dincolo de rolă, nu numai la Y1100.',19,SLATE)
    line(961,615,1548,615,LINE,2);text(961,658,'Tălpi pe lonjeroanele existente',24,NAVY,True)
    # Detaliu S. X373…416, Y1508…1628, găurile în poziția moștenită.
    xx=lambda x:1015+2.1*(x-373);yy=lambda y:970-2.1*(y-1508)
    rect(xx(373),yy(1628),43*2.1,120*2.1,GREY,SLATE,2)
    rect(xx(380),yy(1580),30*2.1,40*2.1,'#9dbac9',SLATE)
    for y in [1524,1595]:
        circ(xx(395),yy(y),9.45,'white',SLATE,2);line(xx(395)-17,yy(y),xx(395)+17,yy(y),SLATE,1)
    line(xx(395),yy(1630),xx(395),yy(1505),SLATE,1,'10 4 2 4')
    dh(xx(373),xx(416),1013,'43'); dv(978,yy(1628),yy(1508),'120');dv(1158,yy(1595),yy(1524),'71',xx(406))
    for i,t in enumerate(['4 × Ø9   /   M8 recuperate','X 395 și 1005','Y 1524 și 1595','Reazem Z105, grosime 8','Stânga în detaliu; dreapta','simetrică față de X700.']):
        text(1190,737+i*41,t,20,TEAL if i==0 else NAVY,i==0)
    save('Plan.svg')


def cut(new,base):
    start('2','Transferul de la 34.1 la E50','SECȚIUNE CENTRALĂ  /  X700')
    scale=9.2
    ax=lambda y:760+scale*(y-1635)
    az=lambda z:331+scale*(590-z)
    field=clip(1560,530,1718,602)
    def draw(m,color,ring=False):
        edges=tr.intersections.mesh_plane(m,(1,0,0),(X,0,0))[:,:,1:].round(4)
        shapes=[p for p in polygonize([LineString(u) for u in edges]) if p.intersects(field) and (not ring or len(p.interiors)>0)]
        assert len(shapes)==1
        p=shapes[0].intersection(field).simplify(.012)
        paths=[]
        for path in [p.exterior,*p.interiors]:
            paths.append('M'+' '.join(f'{ax(y):.2f},{az(z):.2f}' for y,z in path.coords)+'Z')
        A.append(f'<path d="{" ".join(paths)}" fill="{color}" fill-rule="evenodd" stroke="{NAVY}" stroke-width="1.6"/>')
        return p
    rect(48,253,1504,641,OFF)
    draw(base[ROLA],GREY,True); z34=draw(base[BANDA],'#688da4',True)
    draw(new[PREFIX+'16_Pat'],'#b9d0d8'); draw(new[PREFIX+'02_Nas'],GREY,True)
    draw(new[PREFIX+'04_Nas'],'#c1d5dc');belt=draw(new[PREFIX+'01_Covor'],TEAL,True)
    bridge=draw(new[PREFIX+'14_Punte'],GOLD)
    # Generatoarea de intrare 34, prelungită numai pentru control geometric.
    ty=SEC['Y_tangenta'];tz=SEC['Z_tangenta']
    line(ax(1644),az(590.5+SEC['rezerva_sub_tangenta']),ax(ty),az(tz),AMBER,2.4,'11 6')
    circ(ax(ty),az(tz),4,AMBER,AMBER);circ(ax(N),az(590),4,TEAL,TEAL)
    for a,d,t in [(N,1624,'15'),(1624,1644,'20'),(1644,ty,'28,08')]:dh(ax(a),ax(d),235,t,az(591))
    dh(ax(N),ax(ty),182,'63,08  •  proiecție între tangente',235)
    text(84,215,'SPRE AVAL    /    −Y',20,TEAL,True)
    line(344,264,92,264,TEAL,4); line(92,264,114,251,TEAL,4);line(92,264,114,277,TEAL,4)
    text(90,309,'E50    /    Z590',19,TEAL,True)
    text(1390,315,'34.1',26,SLATE,True,'end');text(1390,345,'Tangentă Z590,66',19,SLATE,False,'end')
    for yc,zc in [(N,Z),(1663.975,561.353)]:
        line(ax(yc)-36,az(zc),ax(yc)+36,az(zc),SLATE,1.6,'14 5 3 5');line(ax(yc),az(zc)-36,ax(yc),az(zc)+36,SLATE,1.6,'14 5 3 5')
    text(ax(N),az(Z)-108,'Rolă Ø40',21,NAVY,True,'middle'); text(ax(N),az(Z)+121,'Y1609   /   Z568,8',19,SLATE,True,'middle')
    text(ax(1663.975),az(561.353)-85,'Tambur Ø57,97',25,NAVY,True,'middle')
    text(ax(1663.975),az(561.353)+76,'Y1663,98   /   Z561,35',21,SLATE,True,'middle')
    text(1355,195,'Punte Z590,5',21,AMBER,True,'middle'); text(1355,224,'R0,6 pe muchii',19,SLATE,False,'middle')
    text(ax(1634),az(587.3),'14',18,NAVY,True,'middle')
    for u,v,label,dx,dz in [(belt,bridge,'A',-13,-40),(bridge,z34,'B',13,-43),(belt,z34,'C',-6,64)]:
        a,d=nearest_points(u,v); x1,x2=ax(a.x),ax(d.x);y1,y2=az(a.y),az(d.y)
        line(x1,y1,x2,y2,AMBER,3); cx=(x1+x2)/2;cy=(y1+y2)/2
        line(cx,cy,cx+dx,cy+dz,AMBER,1.2);circ(cx+dx,cy+dz,15,AMBER,AMBER)
        text(cx+dx,cy+dz+6,label,17,'white',True,'middle')
    text(95,792,'Profil real din GLB  •  cote nominale în mm',20,SLATE,True)
    text(95,827,'Linia întreruptă portocalie prelungește tangenta lui 34.',19,SLATE)
    text(95,858,'Rezerva verticală la Y1644 este 7,94. Nu reprezintă săgeata tivului.',19,SLATE)
    for i,(label,value,description) in enumerate([('A','3,94','bandă E50 – punte'),('B','3,65','punte – benzi 34'),('C','3,87','între cele două benzi')]):
        x=78+i*504; circ(x,946,18,AMBER,AMBER); text(x,953,label,20,'white',True,'middle')
        text(x+37,957,value,31,NAVY,True);text(x+132,954,description,20,SLATE)
    text(62,1023,'Jocuri minime între contururi, nu lungimi de zbor. La exterior: obraz E50 – benzi 34 = 3,57. Niciun joc nu este o cotă de protecție.',20,NAVY,True)
    save('Transfer.svg')

A=[]
if __name__=='__main__':
    new=mm(D/'overlay.glb');base=mm(BASE)
    plan(new,base);cut(new,base)
