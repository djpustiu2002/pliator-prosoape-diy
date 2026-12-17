"""Anvelopa de integrare a LF cu 19. F1 şi F2 originale rămân intacte."""
from geometrie import *
from shapely.geometry import LineString,Polygon,Point
from pathlib import Path
import importlib.util
spec=importlib.util.spec_from_file_location('f1',D.parent/'modules'/'F1'/'geometrie.py')
F=importlib.util.module_from_spec(spec);spec.loader.exec_module(F)
def belt(delta,adjust=0):
    # Tangency check of rear branch. Positive wraps use inner radius + t/2;
    # counter-bends use -(r+t/2). No manufacturer prescription.
    raw=F.adjusted_axes('19',-delta,adjust)
    old=[(x,z,r+copysign(.7,r)) for x,z,r in raw]
    end=old[0][0]; slope=(old[0][1]-898.71221)/(end-Y1)
    def z(y):return 898.71221+slope*(y-Y1)
    side=end-300
    q=end-145
    nodes=[(Y1,z(Y1),29.7),*old,(q,z(q)-59.4*sqrt(1+slope**2),-29.7)]
    outline,length,arcs=F.loop(nodes)
    belt=Polygon(outline)
    # Minimum centreline clearance to every non-adjacent roller on the line segments
    free=[]
    for i,pt in enumerate(nodes):
        j=(i+1)%len(nodes)
        line=LineString(F.tangent(pt,nodes[j]))
        for k,(y,h,r) in enumerate(nodes):
            if k not in (i,j):free.append((line.distance(Point(y,h))-abs(r),i,k))
    pairs=[hypot(y-u,h-v)-abs(r)-abs(t) for (y,h,r),(u,v,t) in itertools.combinations(nodes,2)]
    tangent=F.tangent(nodes[2],nodes[3])
    return dict(ok=belt.is_valid,lungime=length,unghi_max=max(map(abs,arcs)),infasurare_G=abs(arcs[1]),
        joc_alte_role=min(free)[0],joc_intre_role=min(pairs),segment_coborare=dist(*tangent),
        rola_laterale=side,rola_retur=q,Z_retur=nodes[-1][1],Z_laterale=z(side),
        laterala_L=2*hypot(side-Y1,z(side)-z(Y1))+2*pi*29.7),nodes,outline
def run():
    # Nominal x3 formats. 900 x 1800 is a hypothesis from R39.
    tests=[]; fr=[]; center=650.
    for delta in (0,120,250,300,350,380,400,420,450,500):
        for adj in (-12,0,12):
            b,_,_=belt(delta,adj)
            fr.append(dict(scurtare=delta,reglaj=adj,**b))
        b,_,_=belt(delta)
        for length,width in [(900,500),(1400,700),(1800,900)]:
            for shift in (-12,0,16):
                # min blade Y over operating swing, independent of actual state
                y=min(F.blade_position(shift,a)[0] for a in range(-10,11))-delta
                yend=center+1028
                tail=y-length/2
                retain=max(0,yend-tail)
                # Independent scenarios, additive bounds on required feed. Not measured errors.
                late=10+2.5+width/2*sin(radians(1))+15
                held=max(0,yend-tail+late)
                margin=.9*b['segment_coborare']-held
                tip=center+900+90+125
                gap=b['rola_laterale']-DECK-tip
                tests.append(dict(L=length,W=width,scurtare=delta,B=shift,linie_min=y,coada_initiala=tail,
                      ghid_aval=yend,retinut=retain,retinut_majorat=held,rezerva_coborare=margin,
                      liber_rola=gap,plafon_fara_suprapunere=tail-yend-late,
                      capat_B=F.axes('20',shift)[1][0]-delta,interval_axe=F.axes('20',shift)[1][0]-delta-Y1,
                      trecut_filtru=gap>=20 and margin>=50 and b['ok'] and b['joc_alte_role']>0))
    save('Compact',tests);save('Bucla19',fr)
    print(fr[0]);print(fr[1]);print(fr[2])
    for q in tests:
        if q['L']==1800 and q['B']==-12:print([round(q[k],2) for k in ('scurtare','retinut','retinut_majorat','rezerva_coborare','liber_rola','trecut_filtru')])
    for delta in (0,380):
        for q in fr:
            if q['scurtare']==delta:assert q['ok'] and q['joc_alte_role']>0 and q['joc_intre_role']>0 and q['unghi_max']<270

def sequence():
    # The gap is static during this kinematic check. Arc displacement is shared, no gravitational hand-off.
    b,nodes,p=belt(380)
    out=[]
    for length,width in [(900,500),(1400,700),(1800,900)]:
        initial=F.blade_position(-12,0)[0]-380-length/2
        for deviation in (0,10+2.5+width/2*sin(radians(1))+15):
            for slip in (0,.10,.50,1):
                for advance in (0,50,100,150,180,200,230,260,b['segment_coborare']):
                    tail=initial-deviation+(1-slip)*advance
                    out.append(dict(L=length,majorare=deviation,alunecare=slip,drum_comun=advance,
                        Y_coada=tail,retinut=max(0,1678-tail),senzor_liber=tail>=1713,
                        faza='control_aval' if advance>300 else 'ambii_transportori_spre_fanta',
                        eroare_diferentiala=slip*advance))
    save("Eliberare",out)
    end=[k for k in out if k['L']==1800 and k['drum_comun']>300 and k['majorare']>0]
    assert [k['senzor_liber'] for k in end]==[True,True,False,False]
    # Draw actual neutral tangents and roller positions of the candidate, with exit overlap inset.
    col='#17354c';green='#196f64';red='#b94716';gold='#cc9228'
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="800" viewBox="0 0 1360 800"><style>text{font-family:Arial,sans-serif}</style><rect width="1360" height="800" fill="#f3f6f9"/>']
    def txt(x,y,v,sz=17,c=col):
        parts.append(f'<text x="{x}" y="{y}" font-size="{sz}" fill="{c}">{v}</text>')
    def line(pts,c,t=2,d='none'):
        parts.append('<polyline points="'+' '.join('%.2f,%.2f'%k for k in pts)+f'" fill="none" stroke="{c}" stroke-width="{t}" stroke-dasharray="{d}" stroke-linecap="round"/>')
    txt(40,47,'LF + F1   /   Coada iese în timpul coborârii',31)
    txt(40,81,'Scurtare de studiu 380 mm    •    L = 1 800 mm    •    B = −12    •    coordonate Y, Z în mm    •    fără verificarea ansamblului complet')
    x=lambda y:50+(y+580)*.303
    v=lambda z:135+(1030-z)*.303
    def draw_loop(pts,ax,c):
        line([(x(y),v(z)) for y,z in pts+[pts[0]]],c,3)
        for y,z,r in ax:parts.append(f'<circle cx="{x(y)}" cy="{v(z)}" r="{abs(r)*.303-.9}" fill="#dde7ef" stroke="{c}"/>')
    draw_loop(p,nodes,green)
    for k in ('20','21','22'):
        aa=F.axes(k,-380-(12 if k in ('20','22') else 0))
        pp=[(y,z,r+copysign(.7,r)) for y,z,r in aa]
        draw_loop(F.loop(pp)[0],pp,col)
    line([(x(-400),v(957)),(x(1678),v(957))],gold,5)
    txt(50,130,'Tambur față');txt(345,138,'Șabloane cu ieșire liberă',17,gold)
    txt(900,116,'Fanta F1',17,red)
    line([(x(2446.8),122),(x(2446.8),216)],red,2,'4 4')
    txt(1010,116,'B independentă, reversibilă')
    txt(65,235,'Benzile centrale continuă pe 19',18,green)
    txt(467,235,'Retur deviat sub masă')
    line([(675,226),(x(nodes[-1][0]),v(nodes[-1][1])+10)],col)
    txt(1082,251,'Spre F2',17,red)
    line([(x(2446.8),225),(x(2446.8),275)],red,3)
    line([(x(2446.8)-6,266),(x(2446.8),276),(x(2446.8)+6,266)],red,3)
    txt(40,334,'Mărire la ieșirea șabloanelor   /   avans spre dreapta',22)
    txt(40,364,'Caz nefavorabil geometric +35,35 mm. Avansul cozii este redus cu 10% în acest scenariu. Rozul indică material încă reținut.')
    xx=lambda y:333+(y-1450)*2.02
    for y,k in [(1678,'Capăt 1678'),(1713,'Celulă 1713')]:
        line([(xx(y),407),(xx(y),695)],col,1.3,'4 5')
        txt(xx(y)-105 if y==1678 else xx(y)+2,401,k,15)
    for j,d in enumerate((0,100,200,230,260)):
        a=next(k for k in out if k['drum_comun']==d and k['majorare'] and k['L']==1800 and k['alunecare']==.1)
        h=440+54*j
        txt(45,h+6,f'Avans benzi {d} mm',18)
        line([(xx(1450),h-12),(xx(1678),h-12)],gold,6)
        line([(xx(a['Y_coada']),h),(xx(1850),h)],green,9)
        if a['retinut']:line([(xx(a['Y_coada']),h),(xx(1678),h)],'#a13866',9)
        lab=('Liber la celulă' if a['senzor_liber'] else 'Ieşit, de confirmat') if not a['retinut'] else ('Pe ghid %.1f mm'%a['retinut'])
        txt(1168,h+5,lab,16)
    txt(40,737,'Predare activă spre F2. Rezerva geometrică nu compensează alunecarea dintre cele două jumătăți.',20,red)
    txt(40,773,'Traseu calculat pe fibra neutră. Rola de întoarcere a benzilor laterale și suporturile nu apar în această secțiune.',16)
    (D/'Compact.svg').write_text('\n'.join(parts+['</svg>']),encoding='utf-8')
if __name__=='__main__':run();sequence()
