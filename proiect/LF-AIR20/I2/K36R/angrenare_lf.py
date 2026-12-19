"""Fazarea în planul median al curelei LF: probă geometrică 2D, nu dinamică a materialului.
Profil de studiu conform I1/LFM/lfm.py (toothway, clamp). Angrenare identică prin simetrie la X525 și X875.
"""
from math import cos,sin,pi,hypot
from pathlib import Path
import json,hashlib
from shapely.geometry import Polygon
D=Path(__file__).resolve().parent;source=D.parents[1]/'I1/LFM/lfm.py'
if not __debug__:raise RuntimeError('Fără -O')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
R=100/(2*pi);Ro=1.208*25.4/2; pitch=5.; N=40
assert 350/pitch==70 and abs(R*pi/pitch-10)<1e-8
# Arce de cap: 40 coarde pe porțiunea dintre locașuri. Raza pasului nu este raza de cap.
def polar(s,u=0):return ((Ro-u)*sin(s/R),(Ro-u)*cos(s/R))
path=[]
for j in range(20):
    s=j*pitch;path.extend(polar(s+a,u)for a,u in [(-1.62,0),(-1.42,2.05),(1.42,2.05),(1.62,0)])
    path.extend(polar(s+1.62+1.76*i/N)for i in range(1,N))
wheel=Polygon(path);assert wheel.is_valid
profile=[(-1.27,-1),(-1.27,0),(-.68,1.85),(.68,1.85),(1.27,0),(1.27,-1)]
# Falca se deplasează odată cu ramura. Se evaluează flancurile, nu sprijinul intenționat pe umeri.
jaw=Polygon([(-2.5,0),(-1.4,0),(-.85,2.05),(.85,2.05),(1.4,0),(2.5,0),(2.5,4),(-2.5,4)])
def tooth(s,delta):
    # Dintele este continuat 1 mm în materialul spatelui. Punctele de flanc trec individual prin tangență.
    # Ramurile drepte s<0 și s>50, înfășurare s=0…50. Transformare inversă în reperul roții.
    t=(s+delta)/R;c=cos(t);v=sin(t)
    def point(a,u):
        k=s+a;x,y=(k,Ro-u) if k<0 else (50-k,-Ro+u) if k>50 else polar(k,u)
        return x*c-y*v,x*v+y*c
    return Polygon([point(*a)for a in profile])
# Orice centru la peste 10 mm de tangentă pe dreaptă e în afara razei roții chiar la vârful dintelui.
assert hypot(10-1.27,Ro-1.85)>Ro
out=dict(sursa_sha256=sha(source),formate_sha256=sha(D/'Formate.json'),pas_mm=pitch,interax_mm=350,unghi_grade=-120,
         sageata_discretizare_cap_mm=Ro*(1-cos(1.76/(2*N*R))),probe=[],
         limite='Scanare 2D centrată, fără alungire și fără joc axial. Contactul pe umăr este intenționat. Nu este profil OEM. Decalajele sunt injecții independente, nu toleranțe de comandă.')
# 0,01 mm pe intervalul −10…60 acoperă ambele tangențe și arcul. La mers invers succesiunea se citește invers.
for delta in [0,.1,-.1,.25,-.25,.5,-.5]:
    minimum=(1e9,0);peak=0;hits=0
    for j in range(-1000,6001):
        s=j/100;item=tooth(s,delta);assert item.is_valid
        d=item.distance(wheel);minimum=min(minimum,(d,s))
        if d<1e-9:
            area=item.intersection(wheel).area;peak=max(peak,area);hits+=int(area>1e-8)
    a=Polygon([(x+delta,y)for x,y in profile]);p=dict(decalaj_mm=delta,pozitii=7001,joc_dinte_roata_mm=minimum[0],s_la_minim_mm=minimum[1],max_comun_roata_mm2=peak,pozitii_suprapuse=hits,joc_dinte_falca_mm=a.distance(jaw),comun_falca_mm2=a.intersection(jaw).area)
    if delta==0: assert minimum[0]>.18 and hits==0 and p['joc_dinte_falca_mm']>.1
    if abs(delta)>=.25:assert hits and p['comun_falca_mm2']>0
    out['probe'].append(p);print(p,flush=True)
(D/'Angrenare_LF.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
