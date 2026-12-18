"""LF-AIR20, local X centred, Y process, Z normal. Study only. Python + cadquery-ocp + ezdxf + trimesh."""
from geometrie import *
from OCP.gp import gp_Pnt,gp_Ax2,gp_Dir,gp_Vec
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder,BRepPrimAPI_MakeBox,BRepPrimAPI_MakePrism
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut,BRepAlgoAPI_Fuse,BRepAlgoAPI_Common
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace
from OCP.TopAbs import TopAbs_SOLID,TopAbs_FACE,TopAbs_REVERSED
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS,TopoDS_Compound
from OCP.BRep import BRep_Builder,BRep_Tool
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopLoc import TopLoc_Location
from OCP.STEPControl import STEPControl_AsIs,STEPControl_Writer,STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
import numpy as np, trimesh,ezdxf,sys,zipfile,tempfile,hashlib
DUO='--duo' in sys.argv
SET=(700,) if DUO else tuple(L)
TRACKS=BELTS+([(-160.,26.),(160.,26.)] if DUO else [])
edge=173 if DUO else 141
out=D/('duo' if DUO else 'model');out.mkdir(exist_ok=True)
pal={'corp':'#91a7b3','cadru':'#386075','banda':'#295069','activ':'#e88022','rezerva':'#6aa79d','ghid':'#ebc362','fix':'#587886','lagar':'#618a78','inox':'#c3d2db','intrare':'#9a567a'}
P=35.5
ex=(1,0,0);ey=(0,1,0);ez=(0,0,1)
def box(x,y,z,a,b,c):return BRepPrimAPI_MakeBox(gp_Pnt(x,y,z),a,b,c).Shape()
def cyl(p,vec,r,l):return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(*p),gp_Dir(*vec)),r,l).Shape()
def op(kind,a,b):
    bld=kind(a,b)
    if not bld.IsDone():raise RuntimeError('boolean')
    return bld.Shape()
def hole(a,p,axis,r,l):return op(BRepAlgoAPI_Cut,a,cyl(p,axis,r,l))
def slot(a,x,y,z,halfspan,r,h):
    a=op(BRepAlgoAPI_Cut,a,box(x-halfspan,y-r,z,2*halfspan,2*r,h))
    for k in (-1,1):a=hole(a,(x+k*halfspan,y,z),ez,r,h)
    return a
def prism(x,b,yz):
    wire=BRepBuilderAPI_MakePolygon()
    for y,z in yz:wire.Add(gp_Pnt(x,y,z))
    wire.Close()
    return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(wire.Wire()).Face(),gp_Vec(b,0,0)).Shape()
def bundle(parts):
    b=BRep_Builder();sh=TopoDS_Compound();b.MakeCompound(sh)
    for a in parts:b.Add(sh,a)
    return sh
def solids(sh,t=TopAbs_SOLID):
    e=TopExp_Explorer(sh,t)
    while e.More():yield e.Current();e.Next()
def vol(sh):
    p=GProp_GProps();BRepGProp.VolumeProperties_s(sh,p,1e-8,False,False);return abs(p.Mass())
def bounds(sh):
    b=Bnd_Box();BRepBndLib.AddOptimal_s(sh,b,False,False);return b.CornerMin().Coord()+b.CornerMax().Coord()
def nose(o,t):
    return [(o+t*i,12-12.5*(3*u*u-2*u**3)) for i in [0,25]+list(range(30,126,5)) for u in [max(0,(i-25)/100)]]
def former():
    return [(-467,22),(-350,22)]+[(-350+250*u,22-14*(3*u*u-2*u**3)) for j in range(1,21) for u in [j/20]]+[(1798,8)]
def build(W,H=5):
    parts={}
    def add(key,a,group='corp'):
        assert key not in parts
        parts[key]=(a,group)
    def screw(key,x,y,z,r,h,head,dh,sg=1):
        add(key,cyl((x,y,z),(0,0,-sg),r,h),'fix')
        add(key+'_cap',cyl((x,y,z),(0,0,sg),head,dh),'inox')
    for s in (-1,1):
        x0=min(430*s,435*s)
        a=box(x0,Y1-56,-115,5,Y2-Y1+112,113)
        for y in (Y1,Y2):
            a=hole(a,(x0-1,y,-DECK),ex,15,7)
            for k in (-1,1):a=hole(a,(x0-1,y+k*P,-DECK),ex,5.25,7)
        add('Obraz_'+str(s),a,'cadru')
        add('Stalp_'+str(s),box(x0,-445,-2,5,74,70),'cadru')
    for j,y in enumerate((Y1,Y2)):
        tag='Tambur'+str(j)
        add(tag,hole(cyl((-400,y,-DECK),ex,29,800),(-401,y,-DECK),ex,26.5,802),'inox')
        add(tag+'ax',cyl((-470,y,-DECK),ex,10,940),'fix')
        for s in (-1,1):
            t=tag+str(s);d=(s,0,0)
            add(t+'dop',hole(cyl((390*s,y,-DECK),d,26.5,10),(389*s,y,-DECK),d,10,12))
            # Independent reserved volume, not supplier artwork.
            u=box(min(435*s,451*s),y-45,-DECK-27.5,16,90,55)
            u=hole(u,(434*s,y,-DECK),d,10,19)
            for k in (-1,1):
                u=hole(u,(434*s,y+k*P,-DECK),d,5,19)
                add(t+'tija'+str(k),cyl((422*s,y+k*P,-DECK),d,4,29),'inox')
                add(t+'piulita'+str(k),hole(cyl((423*s,y+k*P,-DECK),d,7,7),(422*s,y+k*P,-DECK),d,4,9),'fix')
                add(t+'cap'+str(k),cyl((451*s,y+k*P,-DECK),d,7,5),'fix')
            add(t+'rezerveKFL',u,'lagar')
            add(t+'insert',hole(cyl((451*s,y,-DECK),d,21,7),(450*s,y,-DECK),d,10,9),'inox')
    for j,(x,b) in enumerate(TRACKS):
        ylen=Y2-Y1; x-=b/2
        a=box(x,Y1,-1.4,b,ylen,1.4)
        lower=box(x,Y1,-60.8,b,ylen,1.4)
        for k,y in enumerate((Y1,Y2)):
            m=hole(cyl((x,y,-DECK),ex,DECK,b),(x-1,y,-DECK),ex,29,b+2)
            halfwrap=op(BRepAlgoAPI_Cut,m,box(x-1,y-40*k,-70,b+2,40,80))
            a=op(BRepAlgoAPI_Fuse,a,halfwrap)
        add('Banda%02d'%j,op(BRepAlgoAPI_Fuse,a,lower),'banda')
        add('Pat%02d'%j,box(x,Y1+25,-5.4,b,ylen-50,4))
    for y in (-370,-80,350,640,940,1200,1640,1940,2300):
        # RHS 30 x 20 x 2. Three wear-bed lands leave both manifold corridors clear.
        m=op(BRepAlgoAPI_Cut,box(-430,y-10,-45.4,860,20,30),box(-431,y-8,-43.4,862,16,26))
        add('Reazem'+str(y),m,'cadru')
        for n,(x,b) in enumerate([(-380,153),(-edge,2*edge),(227,153)]):
            add('Cala%d_%d'%(y,n),box(x,y-10,-15.4,b,20,10),'fix')
    mounts={}
    for w in SET:
        for y in supports(w)+[734.]:
            mounts.setdefault(y,[]).extend([-X[w],X[w]])
    for y,xs in mounts.items():
        a=box(-430,y-14,-98,860,28,8)
        for x in xs:
            for k in (-1,1):
                a=slot(a,x+7*k,y,-99,1,2.8,10)
                screw('Ancorare_%s_%s_%s'%(x,y,k),x+k*7,y,-98,2.5,20,4.25,5,-1)
        add('Traversa'+str(y),a,'cadru')
    for w in SET:
        for s in (-1,1):
            x=s*X[w];z=HEIGHT-OD/2;u=yc-half(w);lung=half(w)*2
            tag=('S' if s<0 else 'D')+str(w)
            body=cyl((x,u,z),ey,OD/2,lung)
            a=hole(body,(x,u+3,z),ey,OD/2-T,lung-6)
            a=hole(a,(x,yc,-15),ez,6.5,16)
            jet=(-s*cos(radians(ANGLE)),0,sin(radians(ANGLE)))
            for y in jets(w):a=hole(a,(x,y,z),jet,.75,13)
            color='activ' if (DUO or w==W) else 'rezerva'
            add(tag,a,color)
            branch=hole(cyl((x,yc,-135),ez,10,136),(x,yc,-136),ez,6.5,138)
            add(tag+'racord',op(BRepAlgoAPI_Cut,branch,body),'intrare')
            for k,y in enumerate(supports(w)+[734.]):
                key=tag+'_p'+str(k)
                lo=box(x-13,y-9,-89,26,18,84 if k==2 else 90.9)
                shim=box(x-13,y-9,-90,26,18,1)
                for d in (-1,1):shim=hole(shim,(x+d*7,y,-91),ez,2.8,3)
                add(key+'reglaj',shim,'inox')
                for d in (-1,1):lo=hole(lo,(x+d*7,y,-91),ez,2.5,16)
                if k==2:
                    add(key,op(BRepAlgoAPI_Cut,lo,body),'fix')
                    continue
                t=k*2-1;o=yc+t*half(w)
                add(key+'fus',cyl((x,o,z),(0,t,0),4,24),'inox')
                cap=box(x-13,y-9,2.1,26,18,7.9)
                lo=hole(lo,(x,y-10,z),ey,4,20)
                cap=hole(cap,(x,y-10,z),ey,4,20)
                for d in (-1,1):
                    q=x+d*8
                    lo=hole(lo,(q,y,-12),ez,1.5,16)
                    cap=hole(cap,(q,y,1),ez,1.7,12)
                    cap=hole(cap,(q,y,6.7),ez,3,5)
                    screw(key+'strangere'+str(d),q,y,6.7,1.5,16,2.7,3)
                add(key,lo,'fix');add(key+'cap',cap,'fix')
                pts=nose(o,t)
                # transitory insert, removable with clamp cap
                add(key+'nas',prism(x-10,20,pts+[(v,h-1.5) for v,h in pts[::-1]]),color)
                add(key+'leg',box(x-4,y-6,10,8,12,.5),'fix')
    bridge=box(-435,-445,68,870,74,10)
    for s in (-1,1):
        x=s*(recipe(W,H)/2-20)
        a=former()
        add('Sablon'+str(s),prism(x-20,40,a+[(y,z+4) for y,z in a[::-1]]),'ghid')
        block=box(x-15,-438,26,30,60,42)
        for y in (-427,-389):
            bridge=slot(bridge,s*75,y,67,21,3.4,12)
            block=hole(block,(x,y,52),ez,3,17)
            screw('Bloc%d_%d'%(s,y),x,y,78,3,24,6,6)
        add('Bloc'+str(s),block)
    add('Punte',bridge,'cadru')
    return parts

def check(parts):
    b={};v=0;rows=[]
    for key,(a,group) in parts.items():
        assert BRepCheck_Analyzer(a).IsValid(),key
        count=len(list(solids(a)))
        assert count==1,(key,count)
        b[key]=bounds(a);v+=vol(a)
    for i,j in itertools.combinations(parts,2):
        u,t=b[i],b[j]
        if any(min(u[k+3],t[k+3])-max(u[k],t[k])<=1.e-6 for k in range(3)):continue
        common=op(BRepAlgoAPI_Common,parts[i][0],parts[j][0])
        val=vol(common)
        rows.append(dict(A=i,B=j,V_mm3=val))
        if val>1.e-4:print('COLLISION',rows[-1],flush=True)
    stats=dict(piese=len(b),perechi=len(b)*(len(b)-1)//2,intersectii_testate=len(rows),
        maxim_mm3=round(max(r['V_mm3'] for r in rows),7),volum_total_mm3=round(v,3))
    print(stats,flush=True)
    assert stats['maxim_mm3']<=1.e-4
    return stats,rows,b
def mesh(sh):
    BRepMesh_IncrementalMesh(sh,.10,False,.21,False).Perform()
    pts=[];idx=[]
    for f in solids(sh,TopAbs_FACE):
        face=TopoDS.Face(f) if hasattr(TopoDS,'Face') else TopoDS.Face_s(f);loc=TopLoc_Location()
        m=BRep_Tool.Triangulation_s(face,loc)
        if not m:continue
        q=len(pts)-1
        for i in range(1,m.NbNodes()+1):
            x,y,z=m.Node(i).Transformed(loc.Transformation()).Coord()
            pts.append((.001*x,.001*z,-.001*y))
        for i in range(1,m.NbTriangles()+1):
            t=m.Triangle(i).Get()
            if face.Orientation()==TopAbs_REVERSED:t=t[::-1]
            idx.append([q+k for k in t])
    return trimesh.Trimesh(pts,idx,process=False)
def export(parts,path,st):
    wr=STEPControl_Writer();sh=bundle([a for a,_ in parts.values()])
    assert wr.Transfer(sh,STEPControl_AsIs)==IFSelect_RetDone
    name=path.name+'.step'
    with tempfile.TemporaryDirectory(dir=out) as folder:
        temp=str(Path(folder)/name)
        assert wr.Write(temp)==IFSelect_RetDone
        rd=STEPControl_Reader()
        assert rd.ReadFile(temp)==IFSelect_RetDone and rd.TransferRoots()
        a=rd.OneShape();st['reimport_STEP']=len(list(solids(a)))
        st['valid_STEP']=BRepCheck_Analyzer(a).IsValid()
        measured=sorted(vol(v) for v in solids(a))
        expected=sorted(vol(v) for v,_ in parts.values())
        st['eroare_volum_mm3']=round(abs(sum(measured)-st['volum_total_mm3']),5)
        st['delta_maxim_piesa_mm3']=round(max(abs(u-v) for u,v in zip(measured,expected)),6)
        assert st['delta_maxim_piesa_mm3']<.02,st
        # The imported KFL004 body has a reproducible STEP round-trip difference
        # of ~0.01552 mm3 per copy. Also test the relative sum, under 0.1 ppm.
        st['delta_ppm']=round(1e6*st['eroare_volum_mm3']/st['volum_total_mm3'],6)
        print(st,flush=True)
        assert st['reimport_STEP']==len(parts) and st['valid_STEP'] and (st['eroare_volum_mm3']<.1 or (path.name=='Presoare_scurte' and st['delta_ppm']<.1))
        with zipfile.ZipFile(path.with_suffix('.zip'),'w',zipfile.ZIP_DEFLATED) as z:z.write(temp,name)
    scene=trimesh.Scene()
    for key,(a,t) in parts.items():
        m=mesh(a)
        m.visual.vertex_colors=np.tile(np.array(list(bytes.fromhex(pal[t][1:]))+[255],dtype=np.uint8),(len(m.vertices),1))
        scene.add_geometry(m,node_name=key,geom_name=key)
    scene.export(str(path.with_suffix('.glb')),include_normals=False)
    test=trimesh.load(str(path.with_suffix('.glb')),force='scene')
    st['reimport_GLB']=len(test.geometry)
    assert st['reimport_GLB']==len(parts)
def dxf(W,path):
    doc=ezdxf.new('R2010');doc.units=4;m=doc.modelspace()
    for la,col in [('MASA',5),('ACTIV',1),('OPRIT',3),('SABLON',2),('RACORD',6),('TEXT',7)]:
        doc.layers.add(la,color=col)
    def loop(p,la,closed=True):m.add_lwpolyline(p,close=closed,dxfattribs={'layer':la})
    def rect(x,y,b,h,l):loop([(x,y),(x+b,y),(x+b,y+h),(x,y+h)],l)
    def text(x,y,s,h=12):m.add_text(s,height=h,dxfattribs={'layer':'TEXT'}).set_placement((x,y))
    text(-430,Y2+140,('LF-AIR20 / %s / W%d / h5   STUDIU   1:1 mm   NU SE DEBITEAZA')%('DUO' if DUO else '4T',W),21)
    text(-430,Y2+95,'PLAN   X,Y | rosu = pereche selectata | verde = pereche oprita | galben = sabloane')
    for s in (-1,1):
        for w in SET:
            x=s*X[w];f=half(w);la='ACTIV' if (DUO or w==W) else 'OPRIT'
            rect(x-10,yc-f,20,2*f,la)
            for y in [yc-f-125,yc+f]:rect(x-10,y,20,125,la)
            for y in jets(w):m.add_circle((x-s*10*cos(radians(ANGLE)),y),.75,dxfattribs={'layer':la})
            m.add_circle((x,yc),10,dxfattribs={'layer':'RACORD'})
        rect(s*(recipe(W,5)/2-20)-20,-467,40,2265,'SABLON')
    for x,b in TRACKS:rect(x-b/2,Y1,b,Y2-Y1,'MASA')
    for z in [0,-59.4]:
        for x,b in TRACKS:rect(x-b/2,-810+z-1.4,b,1.4,'MASA')
    text(-430,-660,'X,Z   la Y770 | orificii proiectate | Z0 la ordonata -810')
    for s in (-1,1):
        rect(s*(recipe(W,5)/2-20)-20,-802,40,4,'SABLON')
        for w in SET:
            x=s*X[w];la='ACTIV' if (DUO or w==W) else 'OPRIT'
            for r in [10,8.5]:m.add_circle((x,-808),r,dxfattribs={'layer':la})
            rect(x-10,-945,20,125,'RACORD')
            if (DUO or w==W):loop([(x,-808),(x-s*100,-808+100*tan(radians(ANGLE)))],la,False)
    text(-545,-1100,'Y,Z   la axa tubului activ | sablon si banda proiectate | Z0 la -1220')
    for z in [-1221.4,-1280.8]:rect(Y1,z,Y2-Y1,1.4,'MASA')
    a=former();loop([(y,z-1220) for y,z in a]+[(y,z-1216) for y,z in a[::-1]],'SABLON')
    length=half(700 if DUO else W)
    rect(yc-length,-1228,2*length,20,'ACTIV')
    rect(yc-10,-1355,20,127,'RACORD')
    for t in (-1,1):loop([(y,z-1220) for y,z in nose(yc+length*t,t)],'ACTIV',False)
    doc.saveas(path)
    d=ezdxf.readfile(path);audit=d.audit()
    assert d.units==4 and not audit.errors and not audit.fixes
    return len(d.modelspace())
def run(W):
    p=out/((('DUO_' if DUO else 'LF_')+'%d_h5')%W)
    parts=build(W);st,rows,b=check(parts)
    save(out.name+'/Interferente_'+str(W),rows)
    save(out.name+'/Identificare_'+str(W),[dict(ordine=i+1,cod=k,clasa=parts[k][1],
          **dict(zip(['xmin','ymin','zmin','xmax','ymax','zmax'],u))) for i,(k,u) in enumerate(b.items())])
    export(parts,p,st);st['entitati_DXF']=dxf(W,p.with_suffix('.dxf'))
    p.with_suffix('.json').write_text(json.dumps(st,indent=2)+'\n')
if __name__=='__main__':
    for w in ([int(k) for k in sys.argv[1:] if k!='--duo'] or L):run(w)
