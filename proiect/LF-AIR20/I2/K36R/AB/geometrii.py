"""Primitivelor de atelier din K36/Transport le păstrăm convenția axelor globale."""
import os,sys,math
os.environ['OPENBLAS_NUM_THREADS']='1';sys.dont_write_bytecode=True
import build123d as b
P=b.Pos; X=b.Axis.X; Y=b.Axis.Y; Z=b.Axis.Z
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
def reflect(q):return q.mirror(b.Plane((700,0,0),z_dir=(1,0,0)))
def sided(q,side):return reflect(q) if side=='D' else q
