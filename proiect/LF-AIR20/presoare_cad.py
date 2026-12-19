"""Presoare 31A, 31B și 32 în poziția de intrare W700, P47. Dimensiuni mm."""
from piese_c380 import *
def press():
    path=D.parent/'build/catalog_asahi/KFL004.stp'
    rd=STEPControl_Reader()
    assert rd.ReadFile(str(path))==IFSelect_RetDone and rd.TransferRoots()
    refs=sorted(solids(rd.OneShape()),key=lambda a:bounds(a)[0])
    rows=list(csv.DictReader((D/'aval/Brate.csv').open(encoding='utf-8-sig'),delimiter=';'))
    for code in ('31A','31B','32'):
        row=next(r for r in rows if r['presor']==code and r['B']=='0' and r['pozitie']=='47' and float(r['grosime'])==0)
        y,z,ym,zm,C=[float(row[k]) for k in ('Y_pivot','Z_pivot','Y_mobil','Z_mobil','interax')]
        ym=y+copysign(sqrt(C*C-(zm-z)**2),ym-y)
        u,v=(ym-y)/C,(zm-z)/C
        a0=atan2(v,u)
        for j,(yy,zz) in enumerate([(y,z),(ym,zm)]):
            n='P'+code+'_'+str(j)
            put(n+'_teava',ring(507,yy,zz,63,59,386),'inox')
            for side in (-1,1):
                put(n+'_dop'+str(side),ring(507 if side<0 else 885,yy,zz,59,20,8),'corp')
            xa=455 if j else (422 if code=='32' else 391)
            put(n+'_ax',cyl((xa,yy,zz),ex,10,1400-2*xa))
        for side in (-1,1):
            def at(x):return x if side<0 else 1400-x
            def slab(x,l):return min(at(x),at(x+l))
            n='P'+code+'_'+str(side)
            def holes(a,x,b,cy,cz,angle,plate):
                # KFL toward centre. M8 flat-head through the plate, nut at flange.
                tr=gp_Trsf()
                c,s=cos(angle),sin(angle)
                tr.SetValues(0,0,-side,at(x+8),c,side*s,0,cy,s,-side*c,0,cz)
                for k,sh in enumerate(refs):
                    put(n+b+('_KFL004','_insert')[k],BRepBuilderAPI_Transform(sh,tr,True).Shape(),['lagar','inox'][k])
                if a:a=hole(a,(slab(x-plate,plate)-1,cy,cz),ex,14,plate+2)
                for i in [-1,1]:
                    Y,Z=cy+i*c*P,cz+i*s*P
                    key=n+b+str(i)
                    pt=gp_Pnt(at(x-plate),Y,Z)
                    cone=BRepPrimAPI_MakeCone(gp_Ax2(pt,gp_Dir(-side,0,0)),8.25,4,4.25).Shape()
                    if a:
                        a=hole(a,(slab(x-plate,plate)-1,Y,Z),ex,4.5,plate+2)
                        a=remove(a,cone)
                    put(key+'_cap',cone)
                    put(key+'_M8',around(at(x-plate+4.25),Y,Z,-side,4,20.75),'inox')
                    put(key+'_saiba',ring(slab(x+8,1.6),Y,Z,16,8.4,1.6),'inox')
                    put(key+'_piulita',hexnut(at(x+9.6),Y,Z,-side,13,6.5,8))
                return a
            if code=='32':
                holes(None,435,'F',y,z,radians(11),8)
            else:
                ymin=2336 if code=='31A' else 2038
                a=box(slab(397,6),y-52,z-37,6,104,614-z+37)
                for hz in [z-29,z+25]:
                    for station in ([2350,2420] if code=='31A' else [2087]):
                        a=join(a,box(slab(387,10),station-8,hz,10,16,8))
                a=holes(a,403,'F',y,z,0,6)
                put(n+'_sprijin',a,'cadru')
            x=slab(461,6)
            a=join(around(x,y,z,1,30,6),around(x,ym,zm,1,30,6))
            a=join(a,prism(x,6,[(y+m*u-b*v,z+m*v+b*u) for m,b in [(-15,-29),(C+15,-29),(C+15,29),(-15,29)]]))
            for j,(yy,zz) in enumerate([(y,z),(ym,zm)]):
                a=join(a,prism(x,6,[(yy+m*u-b*v,zz+m*v+b*u) for m,b in [(-30,-28),(30,-28),(30,28),(-30,28)]]))
                angle=a0+radians({'31A':(-80,-34),'31B':(0,-37),'32':(0,25)}[code][j])
                for i in (-1,1):a=join(a,around(x,yy+i*cos(angle)*P,zz+i*sin(angle)*P,1,12,6))
                a=holes(a,467,str(j),yy,zz,angle,6)
            put(n+'_brat',a,'cadru')
if __name__=='__main__':
    press()
    st,rows,b=check(parts)
    save('ansamblu/Repere_P',[dict(cod=k,**dict(zip(['xmin','ymin','zmin','xmax','ymax','zmax'],u))) for k,u in b.items()])
    save('ansamblu/Interfete_P',rows)
    export(parts,D0/'Presoare_scurte',st)
    (D0/'Presoare_scurte.json').write_text(json.dumps(st,indent=2)+'\n')
