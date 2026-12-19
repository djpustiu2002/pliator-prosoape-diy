"""C380-I1. Casetă E50 în reperul mașinii (mm). Generator STEP + GLB + BOM.
Toate planele sunt globale. X transversal, Y avans inițial, Z vertical.
Piesele S/D folosesc același reper local la fața exterioară a obrazului.
"""
import csv
import json
import math
from pathlib import Path

import build123d as b
import numpy as np
import trimesh as tr

D = Path(__file__).resolve().parent
P = json.loads((D/'interfata.json').read_text(encoding='utf-8'))
X = P['X_central']
N, M = P['Y_rola_intrare'], P['Y_rola_motor']
T, R, W = P['grosime_banda'], P['diametru_tambur']/2, P['latime_banda']
Z = P['Z_suprafata']-R-T  # axele, nu generatoarea
SENS = (P['Y_intrare_E50'], P['Y_iesire_E50'])
B = P['Z_fascicul']
REMOVE = ['Presoare · 50 01', 'Presoare · 50 02']
PREFIX = 'E50_I1_'
AL, STEEL, INOX, PE, DRIVE, DARK, IND = '406988','AABCC6','D4DADD','26887F','D37F39','4C606C','E9B346'

# Cod = un tip funcțional; lungimile diferite și mâna de montaj sunt în lista pe piese.
CAT = {
 '01': ('Bandă plană fără sfârșit', 'PU/textil, dos culisant candidat', '370 × 1,2. L neutră montată calculată, nu L de comandă. Rulare pe Ø40 de confirmat.'),
 '02': ('Mantă tambur', 'Al sau oțel finisat', 'Ø40/35 × 390. Rulare și aderență de validat.'),
 '03': ('Butuc', 'oțel', 'Ø35/18 × 19. Îmbinare solidară cu mantaua și arborele; procedeu de calificat.'),
 '04': ('Arbore în trepte', 'oțel', 'Ø18, fusuri Ø12; lungimi diferite la intrare și motor. Ajustaje nealese.'),
 '05': ('Rulment etanș, anvelopă', 'de selectat', '12 × 28 × 8. Joc axial, sarcină, aliniere și fixare de verificat.'),
 '06': ('Inel de fixare, anvelopă', 'de selectat', 'Ø12/20 × 6. Strângere și sculă de validat.'),
 '07': ('Obraz frezat', 'Al 16', 'Lăcaș lagăr, fereastră arbore, urechi senzori, talon de tensionare integrat.'),
 '08': ('Sanie lagăr', 'Al 16', '84 × 81, patru fante 20,6 × 6,6. Dreapta cu reacție motor.'),
 '09': ('Șurub sanie', 'oțel', 'M6 × 30, cap și suprafață de reazem simplificate.'),
 '10': ('Împingător', 'oțel', 'M8 × 40; reazem plan pe sanie.'),
 '11': ('Contrapiuliță', 'oțel', 'M8; anvelopă rotundă.'),
 '12': ('Grup motor cu reductor și codor', 'rezervare, NU reper ales', 'Corp Ø84 × 165, arbore tubular Ø12, talon de reacție și rezervă conector. Cotare și cuplu de închis.'),
 '13': ('Șurub reacție', 'oțel', 'M6 × 20; interfață propusă.'),
 '14': ('Punte scurtă de transfer', 'inox lustruit', 'Lățime X 462, profil central 20 × 8, muchii de atac/răsfrângere R0,6.'),
 '15': ('Șurub punte', 'inox', 'M4 × 16, cap Ø7 îngropat lateral.'),
 '16': ('Pat alunecare', 'Al finisat, dos compatibil', '408 × 491 × 4, buze R1,5, fixare pe nervuri în afara feței de lucru.'),
 '17': ('Nervură pat', 'Al', '428 × 20 × 24,8; legătură continuă cu patul de calificat.'),
 '18': ('Șurub nervură', 'oțel', 'M6 × 30.'),
 '19': ('Cap optic proces', 'rezervare', 'Două perechi opuse, corp Ø18 + nas M12. Fascicul Z596.'),
 '20': ('Piuliță optică', 'rezervare', 'M12, anvelopă Ø18.'),
 '21': ('Talpă amonte', 'oțel', '43 × 120 × 8, 2 × Ø9; geometria de reazem a lui 50, prinderea existentă.'),
 '22': ('Montant', 'oțel', 'Profil 30 × 40 × 3 amonte / 40 × 40 × 3 aval, înălțime după stație; sudat.'),
 '23': ('Șa de sprijin', 'oțel', '119 × 116 × 12, 2 × Ø9; sudată la montant.'),
 '24': ('Șurub casetă', 'oțel', 'M8 × 30 de jos în sus; acces de jos obligatoriu.'),
 '25': ('Guseu', 'oțel', 'Triunghi 65 sau 70 × 85, grosime 6; sudat.'),
 '26': ('Placă inferioară aval', 'oțel', '60 × 60 × 12, filet M16 convențional.'),
 '27': ('Picior reglabil', 'rezervare', 'Talpă Ø72, tijă M16; sprijin la sol Z0, blocare și ancorare de definit.'),
 '28': ('Piuliță de blocare', 'oțel', 'M16; anvelopă Ø28.'),
 '29': ('Traversă picioare aval', 'oțel', '570 × 40 × 40, perete 3; sudată între montanți.'),
}

def box(x1,x2,y1,y2,z1,z2):
    return b.Solid.make_box(x2-x1,y2-y1,z2-z1,b.Plane(origin=(x1,y1,z1)))

def cyl(a, d, u, v, r, axis=0):
    # interval pe axă, două coordonate în ordinea X,Y,Z cu axa omisă
    start = [(a,u,v),(u,a,v),(u,v,a)][axis]
    return b.Solid.make_cylinder(r,d-a,b.Plane(origin=start,z_dir=[(1,0,0),(0,1,0),(0,0,1)][axis]))

def prism(points, vector):
    return b.Solid.extrude(b.Face(b.Wire.make_polygon(points)),vector)

def slot(a,d,cy,cz,delta,r):
    return (box(a,d,cy-delta,cy+delta,cz-r,cz+r)
            +cyl(a,d,cy-delta,cz,r)+cyl(a,d,cy+delta,cz,r)).clean()

def make():
    parts = {}
    def add(k, name, s, color):
        key = PREFIX+k+'_'+name
        sols = s.clean().solids()
        assert key not in parts and k in CAT and len(sols)==1 and sols[0].is_valid, key
        p = sols[0]; p.label = key; p.color = b.Color('#'+color)
        parts[key] = (p,color,k)
    # Un inel adevărat cu arcuire semicirculară coaxială la ambele capete.
    add('01','Covor',slot(X-W/2,X+W/2,(M+N)/2,Z,(N-M)/2,R+T)
        -slot(X-W/2-1,X+W/2+1,(M+N)/2,Z,(N-M)/2,R), PE)
    for station,y,lo,hi,left,right in [('Nas',N,478,922,460,940),('Motor',M,462,938,444,990)]:
        def roll(a,d,r): return cyl(a,d,y,Z,r)
        add('02',station,roll(505,895,R)-roll(504,896,17.5),STEEL)
        for x,w in [(505,'S'),(876,'D')]:
            add('03',station+'_'+w,roll(x,x+19,17.5)-roll(x-1,x+20,9),DARK)
        add('04',station,roll(left,right,6)+roll(lo,hi,9),STEEL)
        for w,c in [('S',lo-4),('D',hi+4)]:
            add('05',station+'_'+w,roll(c-4,c+4,14)-roll(c-5,c+5,6),IND)
            c += 7 if w=='D' else -7
            add('06',station+'_'+w,roll(c-3,c+3,10)-roll(c-4,c+4,6),DARK)

    # Motor cu arbore tubular, rezervă pentru adaptorul de reacție și ieșirea cablului.
    motor = (cyl(956,1121,M,Z,42)+box(946,956,M-14,M+14,506,544)
             +box(956,982,M-14,M+14,528,544)+box(1070,1110,M-16,M+16,605,650))
    motor -= cyl(955,996,M,Z,6)
    for i,y in enumerate((M-7,M+7)):
        motor -= cyl(945,957,y,516,3.3)
        add('13',str(i+1),cyl(936,956,y,516,3)+cyl(956,962,y,516,5),DARK)
    add('12','Motor_rezerva',motor,DRIVE)

    # Punte detașabilă. Doar profilul subțire intră între cele două arce.
    pts = [(1624,590.5),(1624,589),(1632,582.5),(1636,582.5),(1644,589),(1644,590.5)]
    bridge = prism([(469,y,z) for y,z in pts],(462,0,0))
    edges = [e for e in bridge.edges() if e.length>461 and e.center().Z>588]
    bridge = bridge.fillet(.6,edges)
    for x in (469,902):
        bridge += box(x,x+29,1618,1636,582.5,590.5)
    for x in (481,919):
        bridge -= cyl(581,592,x,1626,2.25,2)+cyl(586,592,x,1626,4.2,2)
        add('15',str(x),cyl(570,586,x,1626,2,2)+cyl(586,590,x,1626,3.5,2),DARK)
    add('14','Punte',bridge,INOX)

    # Pat și nervuri: solidarizare continuă prin dos; fără fixări prin banda de lucru.
    bed=box(496,904,1087,1578,584.8,Z+R)
    bed=bed.fillet(1.5,[e for e in bed.edges() if e.length>407 and e.length<409])
    add('16','Pat',bed,INOX)
    ribs = (1110,1325,1550)
    for y in ribs:
        web=box(486,914,y-10,y+10,560,584.8)
        for x in (486,914):
            web -= cyl(x-18,x+18,y,572,3)
        add('17',str(y),web,STEEL)

    for side,sgn,xo in [('S',1,470),('D',-1,930)]:
        # u=0 pe fața exterioară a obrazului; u pozitiv spre bandă.
        def a(u): return xo+sgn*u
        def rng(u,v): return sorted((a(u),a(v)))
        def block(u,v,*yz): return box(*rng(u,v),*yz)
        def hole(u,v,*yr): return cyl(*rng(u,v),*yr)
        def part(code,name,p,col): add(code,side+'_'+name,p,col)
        cheek = block(0,16,1000,1630,504,586)
        cheek -= block(-1,17,1618,1632,582.5,590)
        cheek -= cyl(568,584,a(11),1626,2,2)
        cheek -= hole(-1,17,N,Z,11)+hole(-1,8,N,Z,14)
        cheek -= slot(*rng(-1,17),M,Z,8,12)
        # Două urechi optice. Nasul filetat traversează obrazul, piulița e la interior.
        for y in SENS:
            cheek += block(0,16,y-12,y+12,586,609)
            cheek -= hole(-1,17,y,B,6.3)
            part('19',str(y),hole(-30,0,y,B,9)+hole(0,26,y,B,6),IND)
            part('20',str(y),hole(16,22,y,B,9)-hole(15,23,y,B,6),DARK)
        for y in ribs:
            cheek -= hole(-1,17,y,572,3.3)
            part('18',str(y),hole(0,30,y,572,3)+hole(-6,0,y,572,5),DARK)
        # Patru fante pe sanie; blocarea se face pe obrajii ficși.
        slide = block(-16,0,M-42,M+42,506,587)
        # Teșire la capătul dinspre bariera de ieșire, liberă la +6 în Y.
        slide -= prism([(a(-17),M+i,z) for i,z in [(35,588),(43,588),(43,580)]],(sgn*18,0,0))
        slide -= hole(-17,1,M,Z,11)+hole(-17,-8,M,Z,14)
        if side=='D':
            for y in (M-7,M+7): slide -= hole(-17,-3,y,516,3)
        for y in (M-26,M+26):
            for z in (547,576):
                slide -= slot(*rng(-17,1),y,z,7,3.3)
                cheek -= hole(-1,17,y,z,3)
                part('09',f'{y}_{z}',hole(-16,14,y,z,3)+hole(-22,-16,y,z,6),DARK)
        part('08','Sanie',slide,STEEL)
        cheek += block(-16,0,1100,1116,510,536)
        cheek -= cyl(1099,1117,a(-8),523,4,1)
        part('10','Reglaj',cyl(M+42,M+82,a(-8),523,4,1)+cyl(M+82,M+90,a(-8),523,6.5,1),STEEL)
        part('11','Blocaj',cyl(1116,1122.5,a(-8),523,7.5,1)-cyl(1115,1123,a(-8),523,4,1),DARK)

        # Două picioare amonte pe interfața lui 50 și două picioare aval pe pardoseală.
        xf = a(-75)
        for tag,y,bottom in [('Aval',1160,60),('Amonte',1560,113)]:
            if tag=='Amonte':
                foot = block(-97,-54,1508,1628,105,113)
                for yy in (1524,1595): foot -= cyl(104,114,xf,yy,4.5,2)
                part('21',tag,foot,AL)
            else:
                part('26',tag,block(-105,-45,y-30,y+30,48,60)-cyl(47,61,xf,y,8,2),AL)
                part('27',tag,cyl(0,12,xf,y,36,2)+cyl(12,85,xf,y,8,2),DARK)
                part('28',tag,cyl(35,48,xf,y,14,2)-cyl(34,49,xf,y,8,2),STEEL)
            h = 15 if tag=='Amonte' else 20
            leg=block(-75-h,-75+h,y-20,y+20,bottom,492)-block(-72-h,-78+h,y-17,y+17,bottom-1,493)
            part('22',tag,leg,AL)
            part('25',tag,prism([(a(-75+h),y-3,492),(a(10),y-3,492),(a(-75+h),y-3,407)],(0,6,0)),AL)
            ys = y-26 if tag=='Amonte' else y  # retragere față de peretele 34 Y1598
            saddle=block(-95,24,ys-58,ys+58,492,504)
            for yy in (ys-40,ys+40):
                saddle -= cyl(491,505,a(8),yy,4.5,2)
                cheek -= cyl(503,528,a(8),yy,4,2)
                part('24',str(yy),cyl(484,492,a(8),yy,6.5,2)+cyl(492,522,a(8),yy,4,2),DARK)
            part('23',tag,saddle,AL)
        part('07','Obraz',cheek,AL)
    add('29','Traversa',box(415,985,1140,1180,150,190)-box(414,986,1143,1177,153,187),AL)
    return parts


def mesh_of(p, color):
    verts,tri = p.tessellate(.012,.08)
    m=tr.Trimesh(np.array([tuple(v) for v in verts]),np.asarray(tri),process=True)
    m.update_faces(m.nondegenerate_faces())
    m.remove_unreferenced_vertices()
    assert m.is_volume and abs(m.volume/p.volume-1)<.003, (p.label,m.is_volume,m.volume,p.volume)
    m.visual.vertex_colors = np.tile([*bytes.fromhex(color),255],(len(m.vertices),1)).astype(np.uint8)
    m.vertices = m.vertices[:,[0,2,1]] * [.001,.001,-.001]
    return m


def write(parts):
    step = b.Compound(label='E50_I1_Caseta_activa_mm', children=[v[0] for v in parts.values()])
    assert b.export_step(step,D/'E50.step')
    scene = tr.Scene()
    for name,(shape,col,_) in parts.items():
        scene.add_geometry(mesh_of(shape,col),node_name=name,geom_name=name)
    scene.export(str(D/'overlay.glb'),include_normals=False)
    manifest = {'remove_nodes': REMOVE,'add_nodes': list(parts), 'notes': [
        'C380-M. W700 de referință; aceeași casetă pentru W500. (X,Z,−Y) în metri; noduri în reper global.',
        'Se păstrează 34, 31, lonjeroanele și cele patru seturi Evac M8 cu bucșe; nu sunt duplicate în STEP.',
        'Șorțul și suporturile lui se scot integral. Tălpile noi au amprenta găurilor existente. Două picioare aval noi.',
        'Motor, conector, reazeme, senzori și șuruburi simplificate. Fără cablaj, protecții, echipament aval sau textile.'
    ]}
    (D/'overlay.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    with (D/'BOM.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter=';',lineterminator='\n'); w.writerow(['Cod','Familie','Buc','Material_orientativ','Interfață_mm','Noduri'])
        for k,(desc,mat,detail) in CAT.items():
            names=[n for n,(_,_,code) in parts.items() if k==code]; assert names
            w.writerow([k,desc,len(names),mat,detail,', '.join(names)])
        w.writerow(['R','Set prindere talpă amonte',4,'existent C380-M','M8 × 60 + tub + șaibă + piuliță. De verificat sub sarcină.','Evac_* în bază, nu în E50.step'])
    with (D/'Piese.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter=';',lineterminator='\n'); w.writerow(['Nod','Familie','Xmin','Ymin','Zmin','Xmax','Ymax','Zmax','V_mm3_anvelopa'])
        for name,(p,_,code) in sorted(parts.items()):
            bb=p.bounding_box(); w.writerow([name,code,*[round(float(v),4) for v in (*bb.min,*bb.max,p.volume)]])
    print('E50:',len(parts),'solide;',step.bounding_box(),'L neutră montată',2*(N-M)+math.pi*(2*R+T))

if __name__=='__main__':
    write(make())
