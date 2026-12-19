"""F12-P1. Geometrie parametrică în reperul C380-M. Fără comenzi hardware."""
import build123d as b
import trimesh as tr
from baza import *

BLUE='27577D'; GRAY='94A7B3'; DARK='374857'; HOT='DF7D2E'; LITE='C8D6DC'; TEAL='318980'; FLEX='CA9B40'
NAME='F12_P1_'


def block(x,X,y,Y,z,Z):
    return b.Solid.make_box(X-x,Y-y,Z-z,b.Plane(origin=(x,y,z)))


def cylinder(x,X,q,r):
    return b.Solid.make_cylinder(r,X-x,b.Plane(origin=(x,*q),z_dir=(1,0,0)))


def tube(x,X,q,r,inner):return cylinder(x,X,q,r)-cylinder(x-1,X+1,q,inner)


def panel(x,X,pts):
    return b.Solid.extrude(b.Face(b.Wire.make_polygon([(x,*p) for p in pts])),(X-x,0,0))


def beam(x,X,q,d,a,A,h,H):
    u=np.array([d[1],-d[0]])
    return panel(x,X,[q+u*w+d*l for w,l in [(a,h),(a,H),(A,H),(A,h)]])


def line(x,q,d,l,L,r):
    return b.Solid.make_cylinder(r,L-l,b.Plane(origin=(x,*(q+l*d)),z_dir=(0,*d)))


def capsule(x,X,q,r,w):
    return (block(x,X,q[0]-w,q[0]+w,q[1]-r,q[1]+r)
            +cylinder(x,X,q-[w,0],r)+cylinder(x,X,q+[w,0],r))


def belt(x,X,ax):
    def wire(t):
        edges=[]
        for y,z,r,u,w,start,end,nxt in sectors(ax,t):
            mid=(x,y+r*cos(u+w/2),z+r*sin(u+w/2))
            edges.append(b.Edge.make_three_point_arc((x,*start),mid,(x,*end)))
            edges.append(b.Edge.make_line((x,*end),(x,*nxt)))
        return b.Wire(edges)
    return b.Solid.extrude(b.Face(wire(.7),[wire(-.7)]),(X-x,0,0))


def make(g=GP,h=TOP,a=PARK,belts=True,only=None):
    parts={}
    def put(label,shape,color,desc):
        if only and not label.startswith(only):return
        assert len(shape.solids())==1 and shape.volume>0 and shape.is_valid,label
        shape=shape.solids()[0]
        shape.label=NAME+label;shape.color=b.Color('#'+color)
        assert shape.label not in parts
        parts[shape.label]=(shape,color,desc)
    def side(label,s,color,desc):
        put(label+'_S',s,color,desc);put(label+'_D',s.mirror(b.Plane.YZ.offset(700)),color,desc)
    if not only or only=='L':
        # L: montanți pe traversele lui A. Actuator liniar ghidat, reprezentat prin gabarit.
        S=med(DIP)
        side('L01_montant',block(357,389,2352,2384,654,1330)-block(360,386,2355,2381,653,1331),BLUE,'Profil pătrat 32×3 pe suportul fix A; îmbinare de proiectat')
        def rail(x,X,r,R,h,H):return beam(x,X,S,-v,r,R,h,H)
        lo,hi=232,523
        support=panel(326,357,[(2352,1044),S-n*18-v*lo,S-n*18-v*hi,(2352,1324)])
        side('L02_consola',support,GRAY,'Consolă de reacție înclinată')
        # Corp în două trepte: talpa corpului se suprapune în X cu suportul.
        side('L03_axa',rail(326,355,-18,18,lo,hi),DARK,'Anvelopă axă liniară ghidată, 291 mm; cursă de verificat')
        u=(h-DIP)/(-v[1]); length=BLADE_LENGTH+u
        side('L04_sanie',rail(355,385,-16,16,length-11,length+51),HOT,'Patină solidară cu traversa, 62 mm pe ghidaj')
        p=rail(385,1015,-17,17,length,length+40)-rail(384,1016,-14,14,length+3,length+37)
        put('L05_traversa',p,BLUE,'Traversă 630×34×40, perete 3')
        put('L06_limba',panel(700-WIDTH/2,700+WIDTH/2,list(tongue(h).exterior.coords)[:-1]),LITE,'Limbă 420×298×3, nas teșit cu față de 0,90. Solidarizare de calificat')
    if not only or only=='C':
        # C: două cadre mobile independente, fiecare cu două role pe fusuri fixe.
        for j,s in [('A',-1),('B',1)]:
            ends=rollers(g,s); ref=np.mean(rollers(GN,s),axis=0)
            cy,cz=np.mean(ends,axis=0)
            lower,upper=ends[1][1]-11,ends[0][1]+11
            sled=block(453,463,cy-21,cy+21,lower,upper)
            for k,q in enumerate(ends):
                sled-=cylinder(452,464,q,7.5)
                ident=j+str(k+1)
                put('C01_ax_'+ident,cylinder(453,947,q,7.5),DARK,'Ax fix Ø15×494 solidar cu săniile, reținere de definit')
                put('C02_manta_'+ident,tube(471,929,q,RAD,16),TEAL,'Tub de contrapresiune Ø42/32 ×458')
                side('C03_lagar_'+ident,tube(471,480,q,16,7.5),GRAY,'Anvelopă rulment 15×32×9, ajustaje și reținere de verificat')
            for k,dz in enumerate((-45.,45.)):
                ident=j+str(k+1); q=np.array([ref[0],cz+dz]); half=(GX-GP)/(4*n[0])
                sled-=capsule(452,464,np.array([cy,cz+dz]),5.,half)
                side('C05_bucsa_'+ident,tube(435,453,q,9,4),BLUE,'Bucșă filetată M8 pe fața interioară a obrazului; sudură de verificat')
                pin=cylinder(438,453,q,4)+cylinder(453,463.3,q,5)+cylinder(463.3,468.3,q,8)
                side('C06_ghidaj_'+ident,pin,DARK,'Șurub cu umăr Ø10×10,3 și cap Ø16; M8 schematic')
            y1,y2=sorted([cy+s*21,cy+s*25])
            sled+=block(450,466,y1,y2,cz-8,cz+8)
            side('C04_sanie_'+j,sled,BLUE,'Sanie 10×42, taler integrat 16×16×4, cu două fante R5 orientate Y, două locașuri Ø15')
            foot=ref[0]+s*57
            y,Y=sorted([foot,foot+s*10])
            boss=block(435,467,y,Y,cz-14,cz+14)
            def yy(a,b,r):return bld(min(a,b),max(a,b),r)
            def bld(a,d,r):return b.Solid.make_cylinder(r,d-a,b.Plane(origin=(458,a,cz),z_dir=(0,1,0)))
            boss-=yy(y-1,Y+1,3.5)
            side('C07_scaun_'+j,boss,GRAY,'Consolă fixă de arc, solidară cu obrazul; gaură Ø7')
            screw=yy(foot+s*10,foot-s*19,3.5)+yy(foot+s*10,foot+s*15,6)
            side('C08_pilot_'+j,screw,DARK,'Ghidaj filetat schematic, porțiune liberă 19')
            face=cy+s*25
            spring=yy(face,foot,7)-yy(face-s,foot+s,4)
            side('C09_arc_'+j,spring,FLEX,'Anvelopă resort de compresiune Ø14/8, forță de ales pe banc')
    if not only or only=='P':
        # P: doi balansieri independenți de rotația lui 31A, articulați coaxial pe axul lui.
        end,pin,lg,_=lever(a);d=(end-PIV)/L
        leverplate=beam(492,498,PIV,d,-9,9,-EXT,L)+cylinder(492,498,PIV,16)+cylinder(492,498,pin,9)+cylinder(492,498,end,9)
        for q,r in [(end,6),(PIV,12),(pin,3)]:leverplate-=cylinder(491,499,q,r)
        side('P01_brat',leverplate,HOT,'Balansier 6 mm, brațe 79 și 57 pe același ax Ø20 cu 31A')
        side('P02_bucsa',tube(491.5,499,PIV,12,10),GRAY,'Bucșă pivot Ø20/24, joc de funcționare de stabilit')
        put('P03_ax',cylinder(492,908,end,6),DARK,'Ax fix Ø12×416, capete de asigurat')
        put('P04_rola',tube(512,888,end,RP,11),HOT,'Rolă de preluare Ø26/22×376; cămașă de calificat')
        side('P05_lagar',tube(512,517,end,11,6),GRAY,'Anvelopă rulment 12×22×5')
        side('P06_bolt',cylinder(492,505,pin,3),GRAY,'Articulație Ø6; fixare axială de ales')
        side('P07_suport',cylinder(435,491,FIX,10),BLUE,'Consolă pe obraz A, Ø20×56; îmbinare de calculat')
        side('P08_pivot',cylinder(491,509,FIX,4),GRAY,'Pivot superior Ø8, fixare axială de ales')
        d=(pin-FIX)/lg
        eye=tube(494,509,FIX,9,4)
        barrel=line(501.5,FIX,d,7,113,8.5)-line(501.5,FIX,d,47,114,3)
        side('P09_corp',barrel+eye,BLUE,'Anvelopă actuator reglabil: corp Ø17 și ochi pe Ø8')
        lower=tube(498,505,pin,6,3)
        rod=line(501.5,FIX,d,lg-112,lg-5,3)
        side('P10_tija',rod+lower,LITE,'Tijă Ø6 și ochi Ø6; actuator neales')
    if belts:
        _,meta=read_machine()
        for k,j in [('a','19'),('b','20')]:
            for i,(x,X) in enumerate(meta['benzi_X_mm'][j]):
                put('T'+j+'_'+str(i+1),belt(x,X,axes(k,g)),'4C8286','Buclă completă '+j+', înlocuiește traseul inițial. Grosime 1,4')
    return parts


def mesh(p,c):
    vert,tri=p.tessellate(.008,.08)
    obj=tr.Trimesh(np.array([tuple(q) for q in vert]),np.array(tri),process=True)
    obj.update_faces(obj.nondegenerate_faces());obj.remove_unreferenced_vertices()
    assert obj.is_volume and abs(obj.volume/p.volume-1)<.002,(p.label,obj.is_volume,obj.volume,p.volume)
    obj.visual.vertex_colors=np.tile([*bytes.fromhex(c),255],(len(obj.vertices),1)).astype(np.uint8)
    return obj


def remove(objects):return [k for k in objects if k.startswith(('F1 · lama ','F1 · benzi 02','Comuna_19_'))]


def export():
    p,m,objs=read_machine(True)
    parts=make()
    shape=b.Compound(label='F12_P1_B0_47_C380_mm',children=[s for s,*_ in parts.values()])
    assert b.export_step(shape,HERE/'F12.step')
    scene=tr.Scene()
    with (HERE/'Piese.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter=';',lineterminator='\n'); w.writerow(['Nod','Funcție și ipoteze','Xmin','Ymin','Zmin','Xmax','Ymax','Zmax','Volum_anvelopa_mm3'])
        for name,(s,col,descr) in parts.items():
            bb=s.bounding_box();w.writerow([name,descr,*[round(float(j),5) for j in (*bb.min,*bb.max,s.volume)]])
            mm=mesh(s,col)
            mm.vertices=mm.vertices[:,[0,2,1]]*[.001,.001,-.001]
            scene.add_geometry(mm,node_name=name,geom_name=name)
    scene.export(str(HERE/'overlay.glb'),include_normals=False)
    manifest={'remove_nodes':sorted(remove(objs)),'add_nodes':list(parts), 'notes':[
      'EXCLUS DIN I1. Variantă de banc F12-P1, NU o suprapunere cumulativă. Aplicare separată peste Mese_C380.glb.',
      'C380-M W700 la 47, B=0, fără articol; g12, Z vârf 960, braț 31P la −15°. glTF (X,Z,−Y) m; STEP (X,Y,Z) mm.',
      'Înlocuire integrală levier și limbă F1, 8 bucle 19 și 5 bucle 20. 31P are pivot independent pe arborele lui 31A. Paturile se păstrează.',
      'Sunt anvelope: actuatoare, rulmenți, resorturi, șuruburi. Îmbinări, ghidare axială, cabluri, apărători și senzori de definit. Fără textile.',
      'Nu coborî 31P în modelul 47. Numai 49 confirmat pentru studiul 31P. Rețetele Control nu includ F12.'
      ],'sha256_baza':m['sha256'],'includere_automata':False}
    (HERE/'overlay.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(len(parts),'piese;',len(remove(objs)),'noduri înlocuite',shape.bounding_box())

if __name__=='__main__':export()
