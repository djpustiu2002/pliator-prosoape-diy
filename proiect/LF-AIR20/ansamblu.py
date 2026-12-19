"""C380 · vizualizare de integrare din module proprii. Unități interne mm."""
from compact import *
import trimesh as tr, numpy as np, manifold3d as mf
from collections import Counter
import sys
dest=D/'ansamblu';dest.mkdir(exist_ok=True)
g={}; groups={}
dy=380
cfg,nodes,outline=belt(dy)
S=cfg['rola_laterale'];Q=cfg['rola_retur'];Z=cfg['Z_retur']
th=atan2(nodes[1][1]-nodes[0][1],nodes[1][0]-nodes[0][0])
def world(v):
    x,h,y=(v*1000).T
    return np.column_stack((x,-y,h))
def add(n,m,group,col=None):
    if n in g:raise RuntimeError(n)
    if col:m.visual.vertex_colors=np.tile(np.array([*bytes.fromhex(col),255],np.uint8),(len(m.vertices),1))
    g[n]=m;groups[n]=group
def old():
    sc=tr.load(str(D.parent/'Ansamblu/Utilaj_Intrare.glb'),force='scene',process=False)
    assert len(sc.geometry)==254
    other=tr.load(str(D.parent/'build/C380/Aval700.glb'),force='scene',process=False)
    current={n:m for n,m in sc.geometry.items() if n.startswith(('Masa ','Receptoarele','Plăcile receptoarelor','Caseta transmisiei','Cadru ','Lonjeroane '))}
    current.update(other.geometry)
    for n,m in current.items():
        if n.startswith(('Caseta transmisiei mesei','Cadru și racorduri 04','Presoare · 31','Presoare · 32','F1 · motoare','M34 · motor')) or n in ('F1 · benzi 01','M34 · coupling 01','M34 · coupling 02'):continue
        v=world(m.vertices)
        if n.startswith(('Masa ','Receptoarele','Plăcile receptoarelor','Caseta transmisiei')):
            group='operator'
        elif n.startswith('Cadru '):
            v[v[:,1]>1000,1]-=dy;group='cadru'
        else:
            group='aval';v[:,1]-=dy
        if n.startswith('Lonjeroane fixe') and n.endswith(' 01'):
            v[v[:,1]<1597.1,1]-=100
        if n=='Presoare · 50 01':
            edge=(v[:,1]>1645)|(v[:,1]<1457)
            assert set(np.unique(v[edge,1]).round(1))=={1646.,1645.5,1456.,1455.5}
            v[:,2]-=4-6*52/190
            v[edge,1]-=6
            v[edge,2]-=6*52/190
        if n=='Presoare · 50 02':
            v[v[:,2]>509.9,2]-=4-6*52/190
        if n in ('Masa operatorului 25','Masa operatorului 26'):v[:,0]-=5
        m.vertices=v
        add(n,m,group)
    # Replaced by full one-piece keyed supply in the new STEP.
    for n,first,last,count in [('34 · role 03',384,481,3),('M34 · console 01',318,328,1)]:
        objs=solid(g[n]).decompose()
        rest=[a for a in objs if a.bounding_box()[0]<first-.01 or a.bounding_box()[3]>last+.01 or (first==384 and a.bounding_box()[1]>1700)]
        assert len(objs)-len(rest)==count
        del g[n]
        add(n,convert(mf.Manifold.compose(rest)),'aval','8a9ba8')
    # Take the drive off 19.1. The driven extension now belongs only to B.
    n='F1 · role 03'
    ax=solid(g[n])
    shaft=mf.Manifold.batch_boolean([a for a in ax.decompose() if a.bounding_box()[0]>400 and a.bounding_box()[1]<3450],mf.OpType.Add)
    assert not shaft.is_empty()
    del g[n]
    add(n,convert(shaft),'aval','a5abb2')
    assert 'F1 · benzi 02' in g and 'F1 · benzi 01' not in g
def solid(m):
    a=mf.Mesh(np.array(m.vertices,dtype=np.float32,order='C'),np.array(m.faces,dtype=np.uint32,order='C'))
    a.merge();h=mf.Manifold(a)
    if h.status()!=mf.Error.NoError:raise ValueError(h.status())
    return h
def convert(h):
    a=h.to_mesh()
    return tr.Trimesh(np.array(a.vert_properties)[:,:3],a.tri_verts,process=False)
def cutpart(n,tool,col):
    h=solid(g[n])-tool
    assert h.status()==mf.Error.NoError and not h.is_empty()
    del g[n]
    add(n,convert(h),groups[n],col)
def lf(w):
    scene=tr.load(str(D/f'duo/DUO_{w}_h5.glb'),force='scene',process=False)
    for name,m in scene.geometry.items():
        if name.startswith('Banda') or name=='Tambur0ax':continue
        if name=='Tambur0' or (name.startswith('Tambur0') and 'dop' in name):continue
        if name.startswith('Tambur') and name not in ('Tambur0','Tambur1','Tambur1ax') and 'dop' not in name:continue
        v=world(m.vertices);x,y,z=v.T
        cx=float(np.mean(y))
        if name.startswith(('S700','D700','Traversa','Ancorare')):y-=120
        if name.startswith(('Cala','Reazem')) and cx>1750:continue
        if name.startswith(('Cala','Reazem')) and abs(cx+80)<2:y+=85
        if name.startswith(('Cala','Reazem')) and abs(cx-640)<2:y-=120
        if name.startswith('Tambur1'):y-=Y2-S
        if name.startswith('Obraz'):y[y<-597]=-594
        if name.startswith(('Obraz','Pat')):y[y>2000]-=Y2-S
        if name.startswith('Sablon'):
            # Nose descends from -350 to -280 in this layout. Check entrance before release.
            y[:]=np.interp(y,[-467,-350,-100,1798],[-467,-350,-280,1678])
        # Exact projection along new inclined deck, converting from local longitudinal station.
        v[:,0]+=700
        vv=np.column_stack((v[:,0],y-(z+DECK)*sin(th),898.71221+(y-Y1)*tan(th)+(z+DECK)*cos(th)))
        m.vertices=vv
        add('LF_'+name,m,'LF')
        if name.startswith('Obraz'):
            cutpart('LF_'+name,mf.Manifold.cube((1600,38,25)).translate((0,-622,915)),'386075')
        if name=='Obraz_-1':
            for u,v in [(-88,-57),(75,-58),(-88,8)]:
                cutpart('LF_'+name,mf.Manifold.cylinder(11,5.5,5.5,64).rotate((0,90,0)).translate((262,Y1+235+u,898.71221+v)),'386075')
def fine(pts):
    lines=[F.tangent(a,b) for a,b in zip(pts,pts[1:]+pts[:1])]
    out=[]
    for i,(y,z,r) in enumerate(pts):
        a,b=lines[i-1][1],lines[i][0]
        u=atan2(a[1]-z,a[0]-y);v=atan2(b[1]-z,b[0]-y)
        span=-((u-v)%(2*pi)) if r>0 else (v-u)%(2*pi)
        for t in np.linspace(u,u+span,max(8,ceil(abs(span)*100))):
            out.append((y+abs(r)*cos(t),z+abs(r)*sin(t)))
    return out
def strip(pts,w,x):
    a=fine([(y,z,r+.7) for y,z,r in pts])
    b=fine([(y,z,r-.7) for y,z,r in pts])
    n=len(a)
    verts=[(x+off,y,h) for p in (a,b) for off in (-w/2,w/2) for y,h in p]
    idx=[]
    for i in range(n):
        j=(i+1)%n
        for lo,hi in ((0,1),(1,3),(3,2),(2,0)):
            A,B,C,E=i+lo*n,j+lo*n,j+hi*n,i+hi*n
            idx+=[(A,B,C),(A,C,E)]
    m=tr.Trimesh(verts,idx,process=False)
    if m.volume<0:m.invert()
    assert m.is_watertight
    return m
def cub(n,x,y,z,a,b,c,col='527585'):
    m=tr.creation.box((a,b,c));m.apply_translation((x+a/2,y+b/2,z+c/2));add(n,m,'montaj',col)
def roll(n,x,y,z,length,r,col):
    m=tr.creation.cylinder(r,length,sections=96)
    m.vertices=np.array(m.vertices)[:,[2,0,1]]+[x+length/2,y,z]
    add(n,m,'montaj',col)
def hardware():
    for k,(x,w) in enumerate(BELTS+[(-160,26),(160,26)]):
        center=abs(x)<180
        path=nodes if center else [nodes[0],(S,cfg['Z_laterale'],29.7)]
        add(('Comuna_19_' if center else 'Laterala_')+str(k),strip(path,w,x+700),
            'comuna' if center else 'laterala','216987' if center else '46657A')
    for k,y in enumerate((-458.942,1931.058)):
        h0=767.398+(y+dy*k+458.942)*(922.898-898.6)/(2472.64+559)
        cub('Punte_baza'+str(k),28,y-34,h0,1344,68,31)
        m=g['Punte_baza'+str(k)];v=m.vertices.copy()
        bot=v[:,2]<h0+1
        v[bot,2]+=(v[bot,1]-y)*(922.898-898.6)/(2472.64+559)-.015
        m.vertices=v
        for xa in [43,129,1271,1357]:
            for ya in (y-18,y+18):
                cutpart('Punte_baza'+str(k),mf.Manifold.cylinder(38,4.6,4.6,40).translate((xa,ya,h0-2)),'527585')
        if k:
            for s in (-1,1):
                for xx in [700+s*222,700+s*260]:
                    for yy in (1912,1948):
                        cutpart('Punte_baza1',mf.Manifold.cylinder(38,4.5,4.5,64).translate((xx,yy,h0-2)),'527585')
        for s in (-1,1):
            x=700+s*431
            if k:
                cub('Talpa_aval'+str(s),x-14,1890,h0+31,28,66,5)
                cub('Picior_aval'+str(s),x-9,1894,h0+36,18,16,898.71221+(1902-Y1)*tan(th)+30.4-115-h0-36)
            else:
                cub('Picior_amonte'+str(s),x-9,y-14,h0+31,18,28,898.71221+(y-Y1)*tan(th)+30.4-115-h0-31)
            m=g[('Picior_aval' if k else 'Picior_amonte')+str(s)]
            v=m.vertices.copy();mask=v[:,2]>v[:,2].mean()
            v[mask,2]=898.71221+(v[mask,1]-Y1)*tan(th)+(30.4-115)/cos(th)
            m.vertices=v
    drives=tr.load(str(dest/'Actionari_Q.glb'),force='scene',process=False)
    for n,m in drives.geometry.items():
        m.vertices=world(m.vertices)
        add(n,m,'drive')
    # 26T 5M. Smooth envelope between pulley teeth and the outside face, before meshing.
    p=130/(2*pi)
    add('HTD_600_5M_15',strip([(Y1,898.71221,20.84),(Y1+235,898.71221,20.84)],15,215.75),'montaj','262E41')
    pscene=tr.load(str(dest/'Presoare_scurte.glb'),force='scene',process=False)
    for n,m in pscene.geometry.items():
        m.vertices=world(m.vertices)
        add(n,m,'presor')
    with (D/'aval/Brate.csv').open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f,delimiter=';'):
            if (r['B'],r['pozitie'],r['grosime'])!=('0','47','0'):continue
            y,z,ym,zm,C=[float(r[k]) for k in ('Y_pivot','Z_pivot','Y_mobil','Z_mobil','interax')]
            ym=y+copysign(sqrt(C*C-(zm-z)**2),ym-y)
            for i in range(5):
                add('Banda_P'+r['presor']+'_'+str(i),strip([(y,z,32.2),(ym,zm,32.2)],60,540+80*i),'bpress','CF935E')
    # B carries the fixed flange of 32. Follow the lower edge of the cheek.
    n='F1 · carcase 01'
    for s in (-1,1):
        xl=427 if s<0 else 965
        for k,r in [(0,14),(-1,4.5),(1,4.5)]:
            y,z=2630+k*35.5*cos(radians(11)),560+k*35.5*sin(radians(11))
            hole=mf.Manifold.cylinder(10,r,r,96).rotate((0,90,0)).translate((xl-1,y,z))
            if k:
                if s<0:cs=mf.Manifold.cylinder(4.25,8.25,4,96)
                else:cs=mf.Manifold.cylinder(4.25,4,8.25,96)
                hole+=cs.rotate((0,90,0)).translate((xl if s<0 else xl+3.75,y,z))
            cutpart(n,hole,'51717C')
def operator_edits(tube,block,place,swap):
    def item(j):return f'Masa operatorului {j:02d}'
    def pieces(j):return solid(g[item(j)]).decompose()
    def combine(p):return mf.Manifold.batch_boolean(p,mf.OpType.Add)
    # R17 pressure-free aperture for the lower sensor and bracket.
    cutpart(item(18),block((693,-712,894),(17,22,32)),'A0B0B5')
    # One vendor motor envelope and one boss. Clear M6 holes in B14 face.
    swap(item(23),combine(pieces(23)),'365E78')
    swap(item(24),combine(pieces(24)),'A4B5B9')
    a=solid(g[item(23)])
    for j in range(4):
        y=-675+50*cos(pi/4+j*pi/2);z=710+50*sin(pi/4+j*pi/2)
        a-=tube((-50,y,z),3,13,0)
        place('R17_B14_'+str(j),tube((-59,y,z),3,20,0)+tube((-65,y,z),5,6,0))
    swap(item(23),a,'365E78')
    # Replace the four protruding M8 sets with flush heads. Keep the two pulleys aligned.
    keep=[p for p in pieces(19) if not (-66.1<p.bounding_box()[0]<-58.9 or (p.bounding_box()[0]<-9.9 and abs(p.bounding_box()[3]+4)<.02))]
    assert len(keep)==len(pieces(19))-12
    swap(item(19),mf.Manifold.compose(keep),'9BAAB5')
    for y,z in [(-760,660),(-590,660),(-774,744),(-590,781)]:
        cone=tube((-59,y,z),8.25,4.25,0,4)
        cutpart(item(21),cone,'42627A')
        tag=f'R17_{y}_{z}'
        place(tag+'_M8',cone+tube((-54.75,y,z),4,55.75,0))
        place(tag+'_piulita',tube((-10,y,z),13/sqrt(3),6.5,0,facets=6)-tube((-11,y,z),4,9,0))
    # Three tapped pillars on existing holes. Demountable local cover replaces the intersecting door.
    cov=block((-115,-911,610),(2,322,285))
    for z in (610,893):cov+=block((-113,-911,z),(51,322,2))
    for y in (-911,-591):cov+=block((-113,y,612),(51,2,281))
    cov-=block((-113,-612,807.5),(56,28,36))
    cov+=block((-113,-614,807.5),(51,2,36))
    for z in (807.5,841.5):cov+=block((-113,-612,z),(51,23,2))
    for y,z in ((-835,881),(-601,870),(-601,628)):
        tag=f'R17_capac_{y}_{z}'
        cov-=tube((-116,y,z),3.3,5,0)
        p=tube((-113,y,z),7,98,0)-tube((-114,y,z),3,16,0)-tube((-30,y,z),3,16,0)
        place(tag+'_coloana',p)
        place(tag+'_ext',tube((-121,y,z),5,6,0)+tube((-115,y,z),3,12,0))
        place(tag+'_int',tube((-10,y,z),5,6,0)+tube((-26,y,z),3,16,0))
    place('R17_capac',cov,'437587')
    # Gussets terminate against the mating plates. Clear the washers on both sides.
    pieces12=pieces(12);parts=[]
    for p in pieces12:
        b=p.bounding_box()
        if b[3]-b[0]>10:
            p-=block((-135,-585,780),(1670,20,170))
            p-=block((-15,-620,780),(1430,60,170))
            if b[2]<850:
                for x in (-103,-67,1467,1503):
                    p-=tube((x,-616,827),10,34,1)
        parts.append(p)
    swap(item(12),mf.Manifold.compose(parts),'557787')

def retouches():
    # Mounts in global XYZ. Thread cylinders correspond to the major diameter.
    metal='AEBCC4'
    def tube(p,r,L,ax=2,r2=None,facets=64):
        h=mf.Manifold.cylinder(L,r,r if r2 is None else r2,facets)
        return h.rotate(((0,90,0),(-90,0,0),(0,0,0))[ax]).translate(p)
    def block(p,d):return mf.Manifold.cube(d).translate(p)
    def place(n,h,color=metal):
        assert h.status()==mf.Error.NoError and h.volume()>0,n
        add(n,convert(h),'montaj',color)
    def swap(n,h,col='527585'):
        grp=groups[n];del g[n]
        add(n,convert(h),grp,col)
    def vertical(n,x,y,bottom,top,L):
        z=top-L
        place(n+'_M8',tube((x,y,z),4,L)+tube((x,y,top),6.5,8))
        nut(n,x,y,bottom)
    def nut(n,x,y,z):
        place(n+'_saiba',tube((x,y,z-1.6),8,1.6)-tube((x,y,z-2),4.2,3))
        place(n+'_piulita',tube((x,y,z-8.1),13/sqrt(3),6.5,facets=6)-tube((x,y,z-9),4,8))
    # R17 motor, cells and lateral protection
    operator_edits(tube,block,place,swap)
    # Continuous support under both 50 feet, M8x60 plus crush sleeves in hollow section.
    base=next(n for n in g if n.startswith('Lonjeroane fixe') and n.endswith(' 01'))
    for x in (395,1005):
        for y in (1524,1595):
            tag=f'Evac_{x}_{y}'
            for k in (base,'Presoare · 50 02'):
                cutpart(k,tube((x,y,64),4.5,50),'47677E')
            place(tag+'_tub',tube((x,y,68),7,34)-tube((x,y,67),4.5,36))
            vertical(tag,x,y,65,113,60)
    # Two bridge plates. Existing short shanks had no heads and did not reach through.
    for k,y in enumerate((-458.942,1931.058)):
        h0=767.398+(y+dy*k+458.942)*(922.898-898.6)/(2472.64+559)
        for x in (43,129,1271,1357):
            for i,yy in enumerate((y-18,y+18)):
                vertical(f'Cadru_{k}_{x}_{i}',x,yy,h0-8.0+(yy-y)*tan(th)-.15,h0+31,50)
    for x in (440,478,922,960):
        for yy in (1912,1948):
            datum=h0+(yy-y)*tan(th)+.5
            cutpart('Punte_baza1',tube((x,yy,datum-2),11,2),'527585')
            nut(f'Q_{x}_{yy}',x,yy,datum)
    # Sheet cover of the 34 coupling. Four M5 per half, 1-mm standoffs.
    yc,zc=2043.9750889679715-380,561.3534994068802
    web='M34 · console 02'
    for x in (350,412):
        for s in (-1,1):
            for k in (-1,1):
                z=zc+20*k
                q=yc+s*52
                tag=f'Capac34_{x}_{s}_{k}'
                cutpart(web,tube((x,q-11 if s==1 else q,z),2.5,11,1),'617E83')
                place(tag+'_M5',tube((x,min(q,q-s*10),z),2.5,10,1)+tube((x,min(q,q+s*5),z),4.25,5,1))
                p=(x,min(q-2*s,q-3*s),z)
                place(tag+'_cala',tube(p,5,1,1)-tube(p,2.75,1,1))

def solids(m):
    a=mf.Mesh(np.asarray(m.vertices,dtype=np.float32,order='C').copy(),np.asarray(m.faces,dtype=np.uint32,order='C').copy())
    a.merge()
    h=mf.Manifold(a)
    if h.status()!=mf.Error.NoError:return []
    return [(v,np.array(v.bounding_box())) for v in h.decompose()]
def audit():
    # Evaluate new LF vs legacy geometry, support interfaces and runs as individual triangle solids.
    vol={};bad=[];conf=[];mates=[];nb=0;skips=0
    keys=list(g);bb=np.stack([g[k].bounds.flatten() for k in keys])
    for i,a in enumerate(keys):
        for j in np.where((np.minimum(bb[i,3:],bb[:,3:])-np.maximum(bb[i,:3],bb[:,:3])>.03).all(axis=1))[0]:
            if j<=i:continue
            b=keys[j];pair={groups[a],groups[b]}
            if not pair.intersection({'LF','montaj','comuna','laterala','drive','presor','bpress'}):continue
            if groups[a]==groups[b] and groups[a]!='montaj':continue
            for key in (a,b):
                if key not in vol:
                    vol[key]=solids(g[key])
                    if not vol[key]:bad.append(key)
            if not vol[a] or not vol[b]:skips+=1;continue
            for h,u in vol[a]:
                for t,v in vol[b]:
                    if not (np.minimum(u[3:],v[3:])-np.maximum(u[:3],v[:3])>.03).all():continue
                    nb+=1
                    m=h^t
                    if m.volume()>.5:
                        row=[a,b,round(m.volume(),3),[round(z,3) for z in m.bounding_box()]]
                        # Quantify both cylindrical faces before classifying a mesh fit.
                        spec={frozenset(('F1 · lagare 02','B_Ax')):(3493.524,934.186,10),
                              frozenset(('34 · role 02','T34_Fus')):(1663.975089,561.353499,12.5)}.get(frozenset((a,b)))
                        if spec:
                            y,z,r=spec
                            pts=m.to_mesh().vert_properties[:,1:3]
                            delta=float(np.max(abs(np.linalg.norm(pts-[y,z],axis=1)-r)))
                            if delta<.04:
                                mates.append(row+[round(delta,5)])
                                continue
                        conf.append(row)
    return dict(perechi_solide=nb,noduri_neconvertite=bad,perechi_omise=skips,semnale=conf,contacte_fatetate=mates)
def run(w):
    g.clear();groups.clear()
    old();lf(w);hardware();retouches()
    print('grupe',Counter(groups.values()),flush=True)
    rep=audit()
    rep['setari']={'W':w,'L':1400,'B':0,'H21':-3,'H22':2,'lama':10,'pozitie34':47,'decalajY':-380}
    print(str(rep)[:2000],flush=True)
    result=tr.Scene()
    for n,m in g.items():
        vv=m.vertices
        m.vertices=np.column_stack((vv[:,0],vv[:,2],-vv[:,1]))*.001
        result.add_geometry(m,node_name=n,geom_name=n)
    p=dest/f'C380_{w}.glb'
    result.export(str(p),include_normals=False)
    scene=tr.load(str(p),force='scene',process=False)
    assert len(scene.geometry)==len(g) and np.isfinite(scene.bounds).all()
    rep.update(dict(noduri=len(g),grupe=Counter(groups.values()),gabarit_m=scene.extents.tolist()))
    p.with_suffix('.json').write_text(json.dumps(rep,ensure_ascii=False,indent=2),encoding='utf-8')
    print(w,p.stat().st_size,scene.extents,flush=True)
if __name__=='__main__':run(700)
