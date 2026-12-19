"""Secțiuni reale YZ (= t,H) din STEP-ul recitit, nu ilustrații de catalog. A3 SVG 3:1."""
from math import ceil,dist
from html import escape
from verificare import b,read_step,positions,D,bounds,fasteners

ink='#142e40';teal='#026560';orange='#994815';muted='#385668';grey='#607784'
svg=['''<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 1680 1188">
<title>C380-I2 • LFM-C • Montaj HG15 • secțiuni reale W500</title>
<desc>Ghidaje: LiMo Bearing, https://limobearing.com/3d-step-files . LiMo nu avizează proiectul.</desc>
<defs>
<pattern id="plate" width="15" height="15" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="15" height="15" fill="#e4eaed"/><path d="M0 0V15" stroke="#9eafb9" stroke-width="2.3"/></pattern>
<pattern id="block" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><rect width="12" height="12" fill="#d8efeb"/><path d="M0 0V12" stroke="#76b5ac" stroke-width="1.8"/></pattern>
<pattern id="rail" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(48)"><rect width="10" height="10" fill="#abc6d3"/><path d="M0 0V10" stroke="#7796a7" stroke-width="1.6"/></pattern>
<marker id="arr" markerWidth="9" markerHeight="6" refX="8" refY="3" orient="auto-start-reverse"><path d="M0 0L9 3 0 6Z" fill="#142e40"/></marker>
</defs>
<rect width="1680" height="1188" fill="white"/><rect x="24" y="24" width="1632" height="1140" fill="none" stroke="#142e40" stroke-width="2"/>
<g font-family="DejaVu Sans, sans-serif" fill="#142e40">''']
def text(x,y,v,size=20,weight=400,anchor='start',color=ink,extra=''):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}" {extra}>{escape(v)}</text>')
def line(x,y,u,v,color=ink,width=1.45,extra=''):
    svg.append(f'<path d="M{x} {y}L{u} {v}" stroke="{color}" stroke-width="{width}" fill="none" {extra}/>')
def rect(x,y,w,h,color):svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')
def H(z):return round(242+(118-z)*12,4)
def vdim(x,edge,h1,h2,label):
    for z in [h1,h2]:line(x+(-9 if x<edge else 9),H(z),edge,H(z),grey,1.15)
    line(x,H(h1),x,H(h2),extra='marker-start="url(#arr)" marker-end="url(#arr)"')
    m=(H(h1)+H(h2))/2;a=x+(-10 if x<edge else 23)
    text(a,m,label,20,700,'middle',extra=f'transform="rotate(-90 {a} {m})"')
def hdim(x,u,v,y,y0,label):
    for pt in [x+u*12,x+v*12]:line(pt,y0,pt,y-9,grey,1.2)
    line(x+u*12,y,x+v*12,y,extra='marker-start="url(#arr)" marker-end="url(#arr)"')
    text(x+(u+v)*6,y-9,label,19,700,'middle')
def path(wire,center):
    # Leagă muchiile topologice consecutive. Arcele sunt eșantionate la ≤ 0,2 mm pe piesă.
    pts=[]
    for edge in wire.order_edges():
        count=1 if edge.geom_type==b.GeomType.LINE else max(8,ceil(edge.length/.2))
        vals=[edge.position_at(i/count) for i in range(count+1)]
        curve=[(round(center+12*(pt.Y+57),4),H(pt.Z)) for pt in vals]
        if pts and dist(pts[-1],curve[0])>.005:
            if len(pts)==2 and min(dist(pts[0],curve[0]),dist(pts[0],curve[-1]))<.005:pts.reverse()
            if dist(pts[-1],curve[0])>.005:curve.reverse()
            assert dist(pts[-1],curve[0])<.005,(pts[-1],curve[0])
        pts.extend(curve[1:] if pts else curve)
    assert dist(pts[0],pts[-1])<.005
    return 'M'+'L'.join(f'{x},{y}' for x,y in pts)+'Z'

def cut(p,center,x,first):
    code='A' if first else 'B'
    svg.append(f'<clipPath id="{code}"><rect x="{center-270}" y="226" width="540" height="636"/></clipPath><g clip-path="url(#{code})">')
    tools=[('S_Ghidare_0_0','#ffd9aa'),('S_Ghidare_0_1','#ffd9aa')] if first else [('Fixare_sina_-1_640','#ffd9aa')]
    for name,fill in [('Traversa','url(#plate)'),('Sina_-1','url(#rail)'),('S_Patinaj_0','url(#block)'),('S_Sanie','url(#plate)'),*tools]:
        faces=p[name].intersect(b.Plane.YZ.offset(x));assert faces
        for f in faces:
            if f.bounding_box().min.Y>-34.5 or f.bounding_box().max.Y<-79.5:continue
            contour=' '.join(path(w,center) for w in f.wires())
            svg.append(f'<path d="{contour}" fill-rule="evenodd" stroke-linejoin="round" fill="{fill}" stroke="{ink}" stroke-width="2.05"/>')
    svg.append('</g>')
    for s in [-1,1]:
        u=center+s*270
        for top,bot in [(118,108),(80,68)]:
            y=H(top);m=(H(bot)+y)/2
            svg.append(f'<path d="M{u} {y} V{m-10} l-5 7 10 6 -5 7 V{H(bot)}" stroke="{ink}" fill="none" stroke-width="1.6"/>')
    for pos in [-156,156] if first else [0]:
        line(center+pos,223 if first else 470,center+pos,460 if first else 864,muted,1.45,'stroke-dasharray="19 4 3 4"')
    def tag(y,label,width):
        rect(center-width/2,y-22,width,32,'#ffffff');text(center,y,label,18,700,'middle')
    tag(308,'Sanie',94);tag(430,'HGH15CA',127)
    if first:
        hdim(center,-13,13,210,232,'26')
        vdim(95,center-270,108,118,'10');vdim(95,center-204,80,108,'28');vdim(95,center-270,68,80,'12')
        vdim(738,center+204,104,112,'8');vdim(738,center+270,112,118,'6')
        tag(783,'Traversă',128);tag(639,'HGR15',90)
    else:
        hdim(center,-17,17,210,235,'34')
        # Liniile ajutătoare ajung până la bloc, nu la placă.
        for u in [center-204,center+204]:line(u,235,u,376,grey,1.3,'stroke-dasharray="5 4"')
        vdim(911,center-45,73.7,89.7,'16');vdim(1576,center+90,80,95,'15');vdim(1576,center+270,68,80,'12')
        text(921,482,'Dop 0,50',18,700,color=teal);line(1002,490,center-21,H(94.74),teal,1.8,'marker-end="url(#arr)"')
        text(1442,747,'H80',18,700,color=muted);line(1470,725,1470,699,muted,1.5,'marker-end="url(#arr)"')

def main():
    p=read_step(500);fasteners(500,p,{n:bounds(q) for n,q in p.items()})
    text(54,78,'Ghidaj LiMo HG15   /   secțiuni de montaj',36,700)
    text(1622,61,'ATF-01    •    C380-I2    /    LFM-C',21,700,'end',teal)
    text(1622,89,'Sanie stângă   ·   W500   ·   axă t = −57',18,400,'end',muted)
    line(24,110,1656,110,width=2);line(835,110,835,1072,'#8a9eaa')
    text(63,156,'A–A   /   Placă pe bloc',26,700,color=teal);text(778,155,'X = 628,667',20,400,'end',muted)
    text(875,156,'B–B   /   Șină pe traversă',26,700,color=teal);text(1610,155,'X = 640',20,400,'end',muted)
    cut(p,416,positions(500)['S']-13,True);cut(p,1240,640,False)
    line(24,888,1656,888,'#8a9eaa')
    text(60,928,'16 × M4 × 8   /   4 pe bloc, pas 26 × 26',22,700,color=orange)
    text(875,928,'10 × M4 × 16   /   5 pe șină, pas 60',22,700,color=orange)
    for x,lines in [(60,['Placă Ø4,5, lamaj Ø8 adânc de 6. Cap Ø7 × 4 retras cu 2.',
                         'Prindere: 4 în placă + 4 în bloc. Miez Ø3,30 × 5; rezervă 1.',
                         'Filet M4 convențional. Lungimea utilă se confirmă la ofertă.']),
                    (875,['Șină Ø4,5, lamaj Ø7,5. Cap Ø7 × 4 la 0,79 sub dop.',
                          'Prindere: 9,7 în șină + 6,3 în traversă. Rezervă 3,7.',
                          'Lungime 280 = 20 + 4 × 60 + 20. Montați dopul după șurub.'])]:
        for i,n in enumerate(lines):text(x,968+36*i,n,19)
    line(24,1072,1656,1072,width=2)
    text(57,1110,'Secțiuni t–H din STEP   ·   H68 / 80 / 108 / 118   ·   distanțier cartuș 40   ·   fără cală sub sanie',18,700)
    text(57,1140,'CAD ghidaje: LiMo Bearing   •   https://limobearing.com/3d-step-files   •   Proiectul nu este avizat de LiMo.',16,400,color=muted)
    text(1625,1110,'A3   /   3:1   /   mm   /   1 din 1',19,700,'end')
    text(1625,1140,'STUDIU   •   NU PENTRU EXECUȚIE',16,700,'end',orange)
    svg.append('</g></svg>');(D/'Sectiuni.svg').write_text('\n'.join(svg)+'\n',encoding='utf-8')
if __name__=='__main__':main()
