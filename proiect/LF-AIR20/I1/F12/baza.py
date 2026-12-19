"""Reper de proiect C380-M, mm; extragere fără schimbarea ansamblului."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Proces'))
from sectiune import read_machine, MODULES, channel, gaps, poses, PIVOT, U
from predare import ORDER, arm, trace, contours, PRES, R
import shapely as sh
import numpy as np
import json, csv, math
from math import radians, degrees, sqrt, sin, cos, pi, atan2, hypot
from shapely.affinity import rotate,translate
from shapely.ops import nearest_points
from functools import lru_cache
import importlib.util


def source(name,f):
    spec=importlib.util.spec_from_file_location(name,f)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod
F=source('F1_vechi',MODULES/'F1/geometrie.py')
FOLDER=HERE.parents[1]
D=FOLDER/'I1'/'Proces'

# B=0 rămâne fix; deplasarea simetrică este internă, transversală canalului.
ZU,ZD=819.,650.
RAD=21.
GP, GN, GX=12.,20.,28.
span=GX-GP
# Reperul local este mijlocul între axele 19 și 20, prin construcție.
A0,A1=np.array(F.axes('19',-380)[1:3])[:,:2]
B0,B1=np.array([F.axes('20',-380)[i][:2] for i in (0,-1)])
center=(A0+B0)/2
v=(A1+B1-A0-B0)/2
v/=np.linalg.norm(v)
n=np.array([-v[1],v[0]])

def med(z): return center+v*((z-center[1])/v[1])

def rollers(g,s):
    assert GP-1e-8<=g<=GX+1e-8
    return [med(z)+s*(n*(RAD+1.4+GN/2)+np.array([(g-GN)/2/n[0],0])) for z in (ZU,ZD)]

def origin(k,adj=0):
    if k=='b':
        return [(y,z,r+math.copysign(.72,r)) for y,z,r in F.adjusted_axes('20',-380,adj)]
    raw=F.adjusted_axes('19',-380,adj)
    end=raw[0][0]; sl=(raw[0][1]-898.71221)/(end+545)
    return [(-545.,898.71221,29.7),*[(y,z,r+math.copysign(.7,r)) for y,z,r in raw],
            (end-145,898.71221+sl*(end-145+545)-59.4*sqrt(1+sl*sl),-29.7)]


def axes(k,g=None,adj=0):
    pts=origin(k,adj)
    if g is not None:
        pair=[(float(y),float(z),RAD+.7) for y,z in rollers(g, -1 if k=='a' else 1)]
        if k=='a': pts[3:3]=pair
        else: pts.extend(pair[::-1])
    return pts


def sectors(ax,offset):
    l=[(y,z,r+offset) for y,z,r in ax]
    tan=[F.tangent(a,b) for a,b in zip(l,l[1:]+l[:1])]
    for i,(y,z,r) in enumerate(l):
        u=atan2(tan[i-1][1][1]-z,tan[i-1][1][0]-y)
        w=atan2(tan[i][0][1]-z,tan[i][0][0]-y)
        wrap=-((u-w)%(2*pi)) if r>0 else (w-u)%(2*pi)
        assert 0<abs(wrap)<radians(271),(i,r,degrees(wrap))
        yield (y,z,abs(r),u,wrap,tan[i-1][1],tan[i][0],tan[i][1])


def profile(k,g=None):
    ax=axes(k,g)
    def coords(offset):
        return [(y+r*cos(a),z+r*sin(a)) for y,z,r,u,w,*_ in sectors(ax,offset)
                for a in np.linspace(u,u+w,max(8,math.ceil(abs(w)*145)))]
    part=sh.Polygon(coords(.7),[coords(-.7)])
    assert part.is_valid,sh.is_valid_reason(part)
    return part


def pair(p,g):
    return {**p,'a':profile('a',g),'b':profile('b',g)}


def blade_points(extra,correction=0):
    # Formă în coordonate proprii la 0°, aceeași aripă de fixare, vârf teșit.
    a=correction
    return [(a-.6,-20-extra),(a+.6,-20-extra),(a+1.5,-19.1-extra),
            (1.5,36),(1.5,42),(4.5,45),(13.5,45),(13.5,48),(4.5,48),(-1.5,42),(-1.5,36),(a-1.5,-19.1-extra)]

def tool(extra,correction):
    return translate(sh.Polygon(blade_points(extra,correction)),2452.8,972)


def at(angle,extra,correction): return rotate(tool(extra,correction),-angle,origin=PIVOT)


def sweep(extra,correction): return poses({'blade':at(10,extra,correction)})

# Parametrii mecanismului liniar și ai presorului 31P.
DIP=810.; TOP=960.; BLADE_LENGTH=298.; RUN=(TOP-DIP)/(-v[1])
WIDTH=420.
TH=3.
PIV=np.array(PRES['31A'][:2]); L=79.; EXT=57.; RP=13.
FIX=np.array([2364.,775.]); PARK=-15.

def tongue(h):
    return sh.Polygon([med(h)+n*x-v*l for x,l in [(-.45,0),(.45,0),(TH/2,1.05),(TH/2,BLADE_LENGTH),(-TH/2,BLADE_LENGTH),(-TH/2,1.05)]])


def lever(a):
    r=np.array([cos(radians(a)),sin(radians(a))])
    axis=PIV+L*r
    pin=PIV-EXT*r
    d=pin-FIX
    length=np.linalg.norm(d)
    moment=EXT*abs(r[0]*d[1]-r[1]*d[0])/length
    return axis,pin,length,moment


def pregrip(floor,t):
    lo,hi=-78.,PARK
    def free(a):return sh.Point(lever(a)[0]).distance(floor)-RP
    if not free(lo)<t<free(hi):return None
    for _ in range(33):
        a=(lo+hi)/2
        if free(a)>t:hi=a
        else:lo=a
    roller,contact=nearest_points(sh.Point(lever(a)[0]),floor)
    yc=contact.x+(roller.x-contact.x)*t/(2*(RP+t))
    return a,yc

# Traseul 34: refacem anvelopa pistei pentru fiecare rând de cursă R25,
# cu rola prelungită a modelului R31; 37 nu influențează ramura superioară.
@lru_cache(None)
def stroke():
    file=MODULES/'Transport34/R31_Date_traseu34.scad'
    poses=json.loads(file.read_text(encoding='utf-8').split('trasee=')[1].split(';')[0])
    rec=next(r for r in poses if r[0]==47)
    points=[(float(y)-380,z,r) for y,z,r in rec[1]]
    out=[]
    with (MODULES/'Transport34/R25_Cursa_34.csv').open(encoding='utf-8-sig') as f:
        src=[(float(r['theta35']),float(r['Y35'])-380,float(r['Z35'])) for r in csv.DictReader(f)]
    src=[c for c in src if c[0]<=rec[4]+1e-5]
    src.extend([(a,pts[4][0]-380,pts[4][1]) for k,pts,_,_,a in poses if k in ORDER])
    for a,y,z in sorted(set(src),reverse=True):
        ax=[(u,h,r+1.425 if r>0 else r-.025) for u,h,r in points]
        ax[4]=(y,z,ax[4][2])
        curve,_,arcs=F.loop(ax)
        if arcs[4]<-270:curve=F.loop(ax[:4]+ax[5:])[0]
        floor=sh.Polygon(curve)
        assert floor.is_valid
        out.append((a,floor,sh.Point(y,z).buffer(points[4][2],quad_segs=64)))
    return out
