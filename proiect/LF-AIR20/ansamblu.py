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
        if n.startswith(('Presoare · 31','Presoare · 32','F1 · motoare','M34 · motor')) or n in ('F1 · benzi 01','M34 · coupling 01'):continue
        v=world(m.vertices)
        if n.startswith(('Masa ','Receptoarele','Plăcile receptoarelor','Caseta transmisiei')):
            group='operator'
        elif n.startswith('Cadru '):
            v[v[:,1]>1000,1]-=dy;group='cadru'
        else:
            group='aval';v[:,1]-=dy
        m.vertices=v
        add(n,m,group)
    k='M34 · coupling 02'
    rest=[a for a in solid(g[k]).decompose() if a.bounding_box()[0]>380]
    assert len(rest)==1
    del g[k]
    add(k,convert(rest[0]),'aval','8a9ba8')
    # Take the drive off 19.1. The driven extension now belongs only to B.
    n='F1 · role 03'
    ax=solid(g[n])
    shaft=mf.Manifold.batch_boolean([a for a in ax.decompose() if a.bounding_box()[0]>400],mf.OpType.Add)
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
                add('Banda_P'+r['presor']+'_'+str(i),strip([(y,z,28.2),(ym,zm,28.2)],60,540+80*i),'bpress','CF935E')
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
def solids(m):
    a=mf.Mesh(np.asarray(m.vertices,dtype=np.float32,order='C').copy(),np.asarray(m.faces,dtype=np.uint32,order='C').copy())
    a.merge()
    h=mf.Manifold(a)
    if h.status()!=mf.Error.NoError:return []
    return [(v,np.array(v.bounding_box())) for v in h.decompose()]
def audit():
    # Evaluate new LF vs legacy geometry, support interfaces and runs as individual triangle solids.
    vol={};bad=[];conf=[];nb=0;skips=0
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
                        conf.append([a,b,round(m.volume(),2),[round(z,2) for z in m.bounding_box()]])
    return dict(perechi_solide=nb,noduri_neconvertite=bad,perechi_omise=skips,semnale=conf)
def run(w):
    g.clear();groups.clear()
    old();lf(w);hardware()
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
