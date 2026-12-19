"""Extras local imutabil din I2/Transport/ab.py, primitive, tambur motor K36 și opritoare."""
from pathlib import Path
import sys,os,math,csv
from copy import deepcopy
os.environ['OPENBLAS_NUM_THREADS']='1'
sys.dont_write_bytecode=True
import build123d as b
D=Path(__file__).resolve().parent
P=b.Pos; X=b.Axis.X; Y=b.Axis.Y; Z=b.Axis.Z
AL='Al'; ST='S235'; AX='C45'; BR='bronz'; BOLT='8.8'
C_AL='a8bac5'; C_ST='5d7286'; C_WALL='46667d'; C_TUBE='8ba1ac'; C_AX='c4c9cd'; C_SCREW='364353'; C_BR='bd9659'; C_MOT='286f78'; C_HI='cd813d'; C_BELT='548d87'
OWN='PROPRIU'; STD='STANDARD'; COM='COMERCIAL'
SPECS={'A':(95.,2761.5,15),'B':(2858.5,3595.,9)}
Z0=735.; Z1=918.5; RAD=30.; T=1.5; W=51.; PITCH=54.; TRAVEL=24.
FEET=(215,745,1410,2075,2470,2670); SADDLES=(3025,3475)
PARTS={}; ROWS=[]
def emit(name,s,fam,col,mat,code,price,info='',kind=OWN,state='PROIECT'):
    assert name.isascii() and name not in PARTS and name.startswith(('A_','B_','G_')),name
    ss=s.solids(); assert len(ss)==1 and ss[0].is_valid and ss[0].volume>0,name
    q=ss[0]; q.label=name; q.color=b.Color('#'+col)
    PARTS[name]=q; ROWS.append([name,fam,kind,mat,code,state,price,info]);return q

def box(a,c,d,e,f,g):return b.Solid.make_box(c-a,e-d,g-f,b.Plane(origin=(a,d,f)))
def cyl(x,y,z,v,l,r):return b.Solid.make_cylinder(r,l,b.Plane(origin=(x,y,z),z_dir=v))
def cx(a,c,y,z,r):return cyl(a,y,z,(1,0,0),c-a,r)
def cy(x,a,c,z,r):return cyl(x,a,z,(0,1,0),c-a,r)
def cz(x,y,a,c,r):return cyl(x,y,a,(0,0,1),c-a,r)
def rd(s,axis,r):return b.fillet(s.edges().filter_by(axis),r)
def rhs(a,c,y,dy,z,h,t):
    return rd(box(a,c,y-dy/2,y+dy/2,z,z+h),X,1.5*t)-rd(box(a-1,c+1,y-dy/2+t,y+dy/2-t,z+t,z+h-t),X,.5*t)
def slot(a,c,y,z,r,d):
    if not d:return cx(a,c,y,z,r)
    return (box(a,c,y-d,y+d,z-r,z+r)+cx(a,c,y-d,z,r)+cx(a,c,y+d,z,r)).clean()
def hexbar(p,v,L,flat):
    pl=b.Plane(origin=p,z_dir=v)
    return b.Solid.extrude((pl*b.RegularPolygon(flat/math.sqrt(3),6)).face(),b.Vector(v)*L)
def cap(p,v,d,L):
    h={6:10,8:13}[d]/2; k={6:5,8:6}[d]; a=b.Vector(p); v=b.Vector(v);o=a-v*d
    return (cyl(*a,v,L,d/2)+cyl(*o,v,d,h))-hexbar(o-v,v,d*.6+1,k)
def nutY(x,y,z,d,af,h):return hexbar((x,y,z),(0,1,0),h,af)-cy(x,y-1,y+h+1,z,d/2)
def addbolt(name,s,d,L,note=''):
    emit(name,s,'Șurub CHC',C_SCREW,BOLT,f'M{d}x{L}',.18,note,STD,'NOMINAL')
def reflect(q):return q.mirror(b.Plane((700,0,0),z_dir=(1,0,0)))
def sided(q,side):return reflect(q) if side=='D' else q
def axial_retainer(x,y,z):
    # Șurub M6 cu cap înecat la coordonata x, vârf spre +X
    return b.Solid.make_cone(6,3,3,b.Plane((x,y,z),z_dir=(1,0,0)))+cx(x+3,x+16,y,z,3)-hexbar((x-1,y,z),(1,0,0),3.6,4)

def drum(k,h,y,z,drive):
    nm=f'{k}_T{h}_'
    emit(nm+'Tambur',cx(292,1108,y,z,RAD)-cx(290,1110,y,z,27),'Manta tambur',C_TUBE,AL,'60x3 L816',24,'Finisat Ø60 inclusiv suprafața de tracțiune. Alezare locală la capete.')
    for side in ('S','D'):
        name=nm+side+'_';motor=drive and side=='S'
        def put(q):return sided(q,side)
        # Cep în trepte dintr-un semifabricat; montaj prin lipire cilindrică în manta.
        q=cx(292,315,y,z,27)+cx(278,292,y,z,12.5)+cx(266,278,y,z,10)
        edges=[e for e in q.edges() if e.geom_type==b.GeomType.CIRCLE and abs(e.radius-10)<1.e-6 and abs(e.center().X-278)<1.e-6]
        q=b.fillet(edges,.3)
        if motor:
            q+=cx(147,266,y,z,9)
            q-=cx(145,165,y,z,3)
            q-=box(146,230,y-3,y+3,z+5.5,z+11)
            q-=cz(230,y,z+5.5,z+11,3)
            key=rd(box(168,228,y-3,y+3,z+5.5,z+11.5),Z,2.98)
            emit(name+'Pana',key,'Pană paralelă',C_HI,AX,'6x6x60',1.2,'Canal deschis, lățime nominală, retenție de validat.',STD,'NOMINAL')
        else:
            q-=cx(265,284,y,z,3)
        emit(name+'Fus',put(q),'Fus motor' if motor else 'Fus liber',C_AX,AX,'D54-25-20-18 L168' if motor else 'D54-25-20 L49',35 if motor else 14,'Suprafață de solidarizare Ø54×23, umăr Ø25 R0,3; asigurare electrochimică Al/oțel necesară.')
        washer=147 if motor else 266
        disc=cx(washer-4,washer,y,z,13 if motor else 12.5)-cx(washer-5,washer+1,y,z,3.3)
        disc-=b.Solid.make_cone(6.3,3.3,3,b.Plane((washer-4,y,z),z_dir=(1,0,0)))
        emit(name+'Opritor',put(disc),'Opritor axial',C_AX,AX,'D26x4' if motor else 'D25x4',2.5,'Înecare 90°; la motor reține capătul grupului, nu apasă pe carcasă.')
        emit(name+'Surub',put(axial_retainer(washer-3.7,y,z)),'Șurub înecat',C_SCREW,BOLT,'M6x16',.16,'12,3 mm angajați, înecare 0,3 mm la cap.',STD,'NOMINAL')
        bearing=cx(266,278,y,z,21)-cx(265,279,y,z,10)
        bearing=b.fillet(bearing.edges().filter_by(b.GeomType.CIRCLE),.6)
        # Marcarea etanșărilor prin degajările marginale (un volum / rulment).
        for aa,bb in ((265,266.4),(277.6,279)):
            bearing-=cx(aa,bb,y,z,18.5)-cx(aa-1,bb+1,y,z,13)
        emit(name+'Rulment',put(bearing),'Rulment radial','717c89','oțel / NBR','NSK 6004DDUCM',9.8,'20×42×12, r min. 0,6. Profil de contact conform catalogului; interior și etanșări convenționale.',COM,'INTERFATA_CATALOG')

