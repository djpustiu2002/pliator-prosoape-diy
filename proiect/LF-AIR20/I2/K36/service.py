"""P09: măturare conservatoare capăt A pe STEP recitit; cotele traversă și rezervă B."""
import math

def audit(P,L,u):
    v=u.b; limit=1e-5
    moving={n for n in P if n.startswith(('A_T1_','A_T4_','A_Bolt_reactie','A_Motor_rezerva')) or (n.startswith('A_Reglaj_') and n.endswith(('_Palier','_Impingere')))}
    assert len(moving)==25
    fixed=set(P)-moving-{n for n in P if n.startswith('A_Banda_')}
    tested=[];surv=[]
    def rod(x,X,y,z,r):return v.Solid.make_cylinder(r,X-x,v.Plane((x,y,z),z_dir=(1,0,0)))
    def sweep(x,X,y,z,r,dy1=-10,dy2=18):
        a,e=y+dy1,y+dy2
        return u.box(x,a,z-r,X,e,z+r)+rod(x,X,a,z,r)+rod(x,X,e,z,r)
    def exclude(n,k,tool,target):
        vol=u.common(tool,target);assert vol<limit,(n,k,vol);tested.append([n,k,vol])
    # În grosimea obrazului, fusul Ø25 este inclus în cilindrul martor.
    for n in sorted(moving):
        x,y,z,X,Y,Z=L[n];env=x,y-10,z,X,Y+18,Z
        for k in sorted(fixed):
            if not u.overlap(env,L[k]):continue
            surv.append([n,k]);lo,a,h,hi,e,H=L[k]
            if k.endswith('_Obraz') and n.endswith(('_Fus','_Surub')):
                zz=918.5 if n.startswith('A_T1') else 735
                s=sweep(lo,hi,95,zz,12.5)
                slab=u.box(lo,30,zz-32,hi,160,zz+32)
                u.close(u.common(P[n],slab),u.common(P[n],s))
                exclude(n,k,s,P[k])
            elif n.endswith('_Palier') and '_Blocare_' in k:
                # În reperul palierului se mișcă șurubul -18...+10. Lamaj și corp separate.
                zz=(h+H)/2;head=(263,271) if '_S_' in k else (1129,1137);stem=(271,287) if '_S_' in k else (1113,1129)
                s=sweep(*head,95,zz,6.5,-18,10)+sweep(*stem,95,zz,4,-18,10)
                u.close(u.common(P[k],s),P[k].volume);exclude(n,k,s,P[n])
            elif n.endswith('_Impingere'):
                s=u.along((x+X)/2,115,213,808,4)+u.along((x+X)/2,185,221,808,6.5)
                u.close(u.common(P[n],s),P[n].volume);exclude(n,k,s,P[k])
            elif n.endswith('Tambur'):
                s=sweep(x,X,95,(z+Z)/2,30);u.close(u.common(P[n],s),P[n].volume);exclude(n,k,s,P[k])
            else: exclude(n,k,u.box(*env),P[k])
    assert len(tested)==len(surv)
    dmin={}
    for k in ['A_Pat','A_Traversa_01','A_NervPat_340','A_NervPat_700']:
        s=sweep(292,1108,95,918.5,30)
        dmin[k]=s.distance_to(P[k]);assert dmin[k]>4.5,(k,dmin[k]);u.close(dmin[k],u.put(18,P['A_T1_Tambur']).distance_to(P[k]))
    plate=P['G_Traversa_cilindru'];holes=sorted(set((round(f.axis_of_rotation.position.X,3),round(f.axis_of_rotation.position.Z,3)) for f in plate.faces() if f.geom_type==v.GeomType.CYLINDER and abs(f.radius-3.3)<1e-5))
    assert holes==[(681,810),(681,848),(719,810),(719,848)],holes
    for x,z in holes:
        u.close(u.common(u.along(x,3229,3243,z,3.3),plate),0)
        u.close(u.common(u.along(x,3222,3230,z,3),P['G_Cilindru_rezerva']),0)
    ends=[]
    for f in P['G_Cilindru_rezerva'].faces():
        if f.geom_type==v.GeomType.CYLINDER and abs(f.radius-20)<1e-6:ends.extend([u.bbox(f)[1],u.bbox(f)[4]])
    stops=[3186-24-min(ends),max(ends)-3210];assert stops==[3,3],stops
    return dict(translation_Y=[-10,18],numai_service=[10,18],fixe=len(fixed),mobile=len(moving),perechi=len(fixed)*len(moving),controale=tested,distante_maturate_mm=dmin,limite='Benzi A excluse în service; filete netede. Corpuri rigide. Nicio confirmare OEM sau de manevrare.',B_TG38_XZ=holes,B_rezerve=stops)
