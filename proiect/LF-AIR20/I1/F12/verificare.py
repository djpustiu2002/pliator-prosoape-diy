"""Control independent de cote, schimb CAD, coliziuni CAD și frontierele modelării."""
from mecanica import *
from itertools import combinations
from sectiune import section


def reimport(parts,objs,m):
    doc=json.loads((HERE/'overlay.json').read_text(encoding='utf-8'))
    scene=tr.load(str(HERE/'overlay.glb'),force='scene',process=False)
    assert doc['sha256_baza']==m['sha256'] and doc['includere_automata'] is False
    assert sorted(remove(objs))==doc['remove_nodes'] and len(remove(objs))==20
    assert not set(parts)&set(objs) and set(parts)==set(scene.graph.nodes_geometry)==set(doc['add_nodes'])
    assert len(parts)==len(doc['add_nodes'])==89
    step=b.import_step(HERE/'F12.step'); solids=step.solids()
    assert len(solids)==len(parts) and step.is_valid
    total=sum(s.volume for s,*_ in parts.values());assert abs(step.volume/total-1)<1e-7
    def bounds(s):
        bb=s.bounding_box();return np.array([list(bb.min),list(bb.max)])
    readback={s.label:s for s in step.children}
    assert set(readback)==set(parts)
    err_step=err_gltf=0
    for name,(s,*_) in parts.items():
        pose,key=scene.graph.get(name)
        obj=scene.geometry[key].copy();obj.vertices=tr.transform_points(obj.vertices,pose)[:,[0,2,1]]*[1000,-1000,1000]
        err_step=max(err_step,np.max(abs(bounds(s)-bounds(readback[name]))))
        err_gltf=max(err_gltf,np.max(abs(bounds(s)-obj.bounds)))
        assert abs(obj.volume/s.volume-1)<.002
        if name in (NAME+'T19_4',NAME+'T20_3'):
            sec=section(obj,677);ref=profile('a' if 'T19' in name else 'b',GP)
            assert sec.hausdorff_distance(ref)<.02
    assert err_step<.001 and err_gltf<.02,(err_step,err_gltf)
    print('schimb STEP / GLB',len(solids),round(float(err_step),7),round(float(err_gltf),5),flush=True)


def selfcheck(parts):
    checked=0
    for (k,(p,*_)),(q,(s,*_)) in combinations(parts.items(),2):
        if any(a>b or c>d for a,b,c,d in zip(p.bounding_box().min,s.bounding_box().max,s.bounding_box().min,p.bounding_box().max)):continue
        checked+=1
        if p.distance_to(s)<1e-5:
            ov=p&s
            assert not ov or ov.volume<1e-5,(k,q,ov.volume)
    return checked


def manager(objs,skip):
    c=tr.collision.CollisionManager()
    for k,o in objs.items():
        if k not in skip:c.add_object(k,o)
    return c


def external(parts,c,skipP=False):
    # Vor exista interfețe intenționate pe GLB-ul nominal, inclusiv poligoane de tangență.
    limits={'L01':{'F1 · carcase 02'},'C05':{'F1 · carcase 01'},'C07':{'F1 · carcase 01'},
            'P02':{'P31A_0_ax'},'P07':{'F1 · carcase 01'},
            'T19':{'Q_tambur','F1 · role 01','LF_Tambur1','A_Tambur'},'T20':{'F1 · role 01'}}
    found={}
    for name,(shape,col,_) in parts.items():
        code=name[len(NAME):][:3]
        if skipP and code.startswith('P'):continue
        obj=mesh(shape,col)
        _,hits=c.in_collision_single(obj,return_names=True)
        unexpected=hits-limits.get(code,set())
        assert not unexpected,(name,unexpected)
        if hits:found.setdefault(code,set()).update(hits)
    print('contacte declarate GLB:',sorted(found),flush=True)


def move_bell(parts,c):
    # La 49 nu mai folosim banda și rola 35 GLB de la 47; le verificăm în plan,
    # inclusiv axul comun și reazemele, în calcule.py. 31A rămâne static în GLB.
    pa={k:mesh(s,col) for k,(s,col,_) in parts.items() if k.startswith(NAME+'P') and k[len(NAME):][:3] not in ('P02','P07','P08')}
    _,pin,ln,_=lever(PARK);zero=atan2(*(pin-FIX)[::-1])
    for a in np.arange(PARK,-65.01,-1.):
        _,p,lg,_=lever(a);u=atan2(*(p-FIX)[::-1])-zero
        for name,obj in pa.items():
            code=name[len(NAME):][:3]
            trunnion=code in ('P09','P10')
            pose=tr.transformations.rotation_matrix(u if trunnion else radians(a-PARK),[1,0,0],(0,*(FIX if trunnion else PIV)))
            if code=='P10':pose[1:3,3]+=(p-FIX)*(lg-ln)/lg
            _,contacts=c.in_collision_single(obj,transform=pose,return_names=True)
            assert not contacts,(a,name,contacts)
    print('31P, 51 unghiuri cu 34 în 49 verificat separat',flush=True)


def mounts(objs):
    free=[]
    for x in (434.5,965.5):
        seg=tr.intersections.mesh_plane(objs['F1 · carcase 01'],(1,0,0),(x,0,0))[:,:,1:]
        loops=sh.polygonize(sh.linestrings(seg.round(6)))
        wall=sh.union_all([p for p in loops.geoms if p.area>1e5])
        pads=[sh.Point(FIX).buffer(10)]
        for j in (-1,1):
            y,z=np.mean(rollers(GN,j),axis=0)
            y0,y1=sorted([y+j*57,y+j*67])
            pads.extend([sh.Point(y,z-45).buffer(9),sh.Point(y,z+45).buffer(9),sh.box(y0,z-14,y1,z+14)])
        for pad in pads:
            assert wall.covers(pad)
            free.append(pad.distance(wall.boundary))
    lines=tr.intersections.mesh_plane(objs['F1 · carcase 02'],(0,0,1),(0,0,653.95))[:,:,:2]
    support=sh.union_all(sh.polygonize(sh.linestrings(lines.round(5))).geoms)
    for x in (357,1011):
        foot=sh.box(x,2352,x+32,2384)-sh.box(x+3,2355,x+29,2381)
        assert support.covers(foot) and abs(foot.area-348)<.0001
    assert min(free)>10
    print('14 reazeme pe obraji, margine minimă',round(min(free),3),'mm; tălpi 2×348 mm²',flush=True)


def verify():
    p,m,objects=read_machine(True)
    mounts(objects)
    first=make();reimport(first,objects,m)
    static=manager(objects,set(remove(objects)))
    for g,h,a in [(GP,TOP,PARK),(20.,DIP,pregrip(contours()[49],40)[0]),(GX,DIP,-65.)]:
        parts=first if g==GP else make(g,h,a)
        print('g, Z, unghi, perechi în cutii comune:',g,h,round(a,4),selfcheck(parts),flush=True)
        external(parts,static,g!=GP)
    del static
    active=manager(objects,set(remove(objects))|{'34 · banda 01','34 · role 01','34 · role 02','34 · role 03'})
    move_bell(first,active)
    print('OK · F12, exclusiv domeniul declarat')

if __name__=='__main__':verify()
