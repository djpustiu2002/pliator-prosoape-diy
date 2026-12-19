"""C380-M. Verificare dimensională pe montajul real. X transversal, Y avans, Z sus. mm."""
import sys, csv, json, math as m
from pathlib import Path
import numpy as np
import manifold3d as mf
import trimesh as tr
from ansamblu import D, world, convert, solids, solid, th, nodes
out=D/'mese'
out.mkdir(exist_ok=True)
model=D/'ansamblu/C380_700.glb'
metal='8EA3AC'
spec=[]
new={}
def box(x,y,z,l,w,h):
    return mf.Manifold.cube((l,w,h)).translate((x,y,z))
def cyl(x,y,z,r,h,n=32):
    return mf.Manifold.cylinder(h,r,r,n).translate((x,y,z))
def put(n,p,col=metal):
    assert not p.is_empty() and p.status()==mf.Error.NoError,n
    mesh=convert(p)
    mesh.visual.vertex_colors=np.tile(np.array([*bytes.fromhex(col),255],np.uint8),(len(mesh.vertices),1))
    new[n]=mesh
def csvout(n,r):
    with (out/n).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(r[0]),delimiter=';')
        w.writeheader();w.writerows(r)
def support(mes,x,y):
    sec=tr.intersections.mesh_plane(mes,(0,1,0),(0,y,0))
    iz=sec[(sec[:,:,0].min(axis=1)<=x)&(sec[:,:,0].max(axis=1)>=x)]
    return sorted(iz[:,0,2])[-2]
def plate(code,x0,x1,start,end,z1,z2,stations,full,drop=12):
    # Local XY plane is the underside of belt, longitudinal dimension along belt.
    t=1.5
    alpha=m.atan2(z2-z1,end-start)
    length=m.hypot(end-start,z2-z1)
    def pose(p):return p.rotate((m.degrees(alpha),0,0)).translate((0,start,z1))
    w=x1-x0
    a=box(x0,0,-t,w,length,t)
    for x in (x0,x1-t):a+=box(x,0,-drop,t,length,drop-t)
    put('Pat_'+code,pose(a),'E4B558')
    spec.append(dict(grup=code,X0=x0,X1=x1,Y0=start,Y1=end,Z0=round(z1,5),Z1=round(z2,5),
                     unghi=round(m.degrees(alpha),6),latime=w,L=round(length,4),t=t,H=drop,
                     statii_Y=' / '.join(map(str,stations)),prindere='prezoane M5' if full else 'sectiune candidat'))
    return pose
def build(sc):
    # The operator's existing bed is a different 10-strip module. Keep its sensor opening.
    r17=sc['Masa operatorului 20']
    before=[support(sc['Masa operatorului 01'],200,y)-tr.intersections.mesh_plane(r17,(0,1,0),(0,y,0))[:,:,2].max() for y in (-900,-800,-680)]
    assert max(before)-min(before)<.005
    r17.vertices[:,2]+=min(before)
    # Three rows of contact shims below 10 original R17 wear plates.
    for j in range(10):
        for i,y in enumerate((-913,-809,-702)):
            a=box(158+111*j,y-3,0,85,6,min(before))
            verts=convert(a)
            verts.vertices[:,2]+=895.9205+(verts.vertices[:,1]+895)*38.5/355
            new[f'Shim28_{j}_{i}']=verts
    # Strictly preserve the 14 belt trajectories and the centre-fed tube gaps.
    spans=[(317,480),(520,880),(920,1083)]
    y0,y1=-510,1824
    def top(y):return nodes[0][1]-.001+(y-nodes[0][0])*m.tan(th)+29/m.cos(th)
    posts=(-475,-370,-210,5,175,350,520,735,940,1200,1410,1640,1770)
    names=['LF_S','LF_C','LF_D']
    place=[plate(n,*xs,y0,y1,top(y0),top(y1),posts,True) for n,xs in zip(names,spans)]
    for j,y in enumerate(posts):
        a=(y-y0)/m.cos(th)
        p=box(270,a-10,-44,860,20,30)-box(269,a-8,-42,862,16,26)
        for k,(x0,x1) in enumerate(spans):
            xs=(x0+22,x1-22) if k!=1 else (x0+22,700,x1-22)
            spacer=box(x0+5,a-10,-14,x1-x0-10,20,12.5)
            for x in xs:
                hole=cyl(x,a,-45,2.9,45)
                spacer-=hole
                p-=hole
                n=f'Stud_{x}_{y}'
                put(n,place[0](cyl(x,a,-51.5,2.5,50)),'4A7981')
                put(n+'_bucsa',place[0](cyl(x,a,-42,4.5,26)-hole))
                put(n+'_piulita',place[0]((cyl(x,a,-49.1,4.619,4.1,6)+cyl(x,a,-45,5,1))-cyl(x,a,-50,2.5,7)))
            put(f'Cala_{k}_{j}',place[0](spacer))
        put(f'Reazem_{j}',place[0](p),'3B647C')
    for n in list(sc):
        if n.startswith(('LF_Reazem','LF_Pat','LF_Cala')):del sc[n]
    # Other fixed tangents. Use true underside, not the top surface or a nominal offset.
    cfg=[('F1A','Comuna_19_0',676,2200,2350,514,886,10),
         ('F1B','F1 · benzi 02',700,2600,3420,464,936,12),
         ('Evac34','34 · banda 01',700,1730,2050,470,930,12)]
    for code,n,x,start,end,xa,xb,dep in cfg:
        z1,z2=[support(sc[n],x,v) for v in (start,end)]
        assert abs(support(sc[n],x,(start+end)/2)-(z1+z2)/2)<.01,code
        loc={'F1A':[2264],'F1B':[2685,2810,2990,3170,3350],'Evac34':[1760,1905]}[code]
        pose=plate(code,xa,xb,start,end,z1-.001,z2-.001,loc,False,dep)
        side=449 if code=='Evac34' else 435
        for y in loc:
            a=(y-start)*m.hypot(end-start,z2-z1)/(end-start)
            rib=box(side,a-8,-dep-12,1400-2*side,16,12)-box(side-1,a-6,-dep-10,1402-2*side,12,8)
            put(f'Traversa_{code}_{y}',pose(rib))
            put(f'Suport_{code}_{y}',pose(box(xa+3,a-8,-dep,xb-xa-6,16,dep-1.5)))
    # Only one full width support fits the short F1A panel. Keep its ribs inside the bearing lines.
    return before
def run():
    sc=dict(tr.load(str(model),force='scene',process=False).geometry)
    for m0 in sc.values():m0.vertices=world(m0.vertices)
    initial=build(sc)
    csvout('Paturi.csv',spec)
    # Cross-check every new solid vs the machine and other additions.
    count=0;bad=[];cache={}
    allparts={**sc,**new};names=list(allparts);b=np.array([v.bounds.flatten() for v in allparts.values()])
    for i,n in enumerate(names):
        if n not in new and n!='Masa operatorului 20':continue
        intersect=np.where((np.minimum(b[i,3:],b[:,3:])-np.maximum(b[i,:3],b[:,:3])>.03).all(axis=1))[0]
        for j in intersect:
            k=names[j]
            if k==n or (k in new and (j>i or n=='Masa operatorului 20')):continue
            for key in (k,n):
                if key not in cache:cache[key]=solids(allparts[key])
                assert cache[key],key
            for a,u in cache[n]:
                for t,v in cache[k]:
                    if not (np.minimum(u[3:],v[3:])-np.maximum(u[:3],v[:3])>.03).all():continue
                    count+=1
                    h=a^t
                    if h.volume()>.5:bad.append([n,k,round(h.volume(),3),np.around(h.bounding_box(),2).tolist()])
    print('contacts',count,'signals',len(bad),bad[:8],flush=True)
    rep=dict(R17_delta_z=initial,perechi=count,semnale=bad,noduri=len(allparts))
    (out/'Montaj.json').write_text(json.dumps(rep,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    if bad:raise ValueError('Corecteaza inainte de export')
    result=tr.Scene()
    for n,mesh in allparts.items():
        v=mesh.vertices
        mesh.vertices=np.column_stack((v[:,0],v[:,2],-v[:,1]))*.001
        result.add_geometry(mesh,node_name=n,geom_name=n)
    dest=out/'Mese_C380.glb'
    result.export(str(dest),include_normals=False)
    assert len(tr.load(str(dest),force='scene',process=False).geometry)==len(allparts)
if __name__=='__main__':run()
