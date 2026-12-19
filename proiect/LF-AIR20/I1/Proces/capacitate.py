"""Sume de drumuri și bugete temporale. Exclusiv pentru comparații offline."""
from itertools import product
from math import sqrt, radians, sin, tan
import json
from sectiune import REG, HERE, common

E = json.loads((HERE.parent/'E50'/'interfata.json').read_text(encoding='utf-8'))
D_E = E['Y_tangenta_34']-E['Y_confirmare_aval_propusa']
CHANNEL, CHECK = 309.512,260.


def stop(v,a,tau):
    return v*tau+v*v/(2*a)


def travel(d,v,a):
    return d/v+v/a if d>=v*v/a else 2*sqrt(d/a)


def braking():
    for v,a,ms in product((120,160,200,240,1000/3,500,2000/3),(600,800),(40,50,80)):
        d=stop(v,a,ms/1000)
        yield dict(v=v,a=a,ms=ms,oprire=d,marja_260=CHANNEL-CHECK-d,
                   marja_260_cu_10=CHANNEL-CHECK-d-10,prag_34_de_la_contact=350-d,
                   eroare_fata_de_160_800_40=d-stop(160,800,.04))


def skew(belts, chain):
    for row in chain:
        b,w,t = row['B'],row['W'],row['t6']
        length=REG[w][0]
        for dx,ang,dy,slip in product((0,20,-20),(0,1,-1),(0,5),(.0,.01)):
            # Muchiile transversală și longitudinală se verifică separat.
            yaw = radians(ang)
            width = w/3-10
            worst_dx = abs(dx)+length/2*abs(sin(yaw))
            yerr = dy+width/2*abs(tan(yaw))+350*slip
            drift = abs(slip)*260
            def min_width(i,j):
                return min(common(width,700+dx+y*sin(yaw),(belts[i],belts[j]))
                           for y in (-length/2,0,length/2))
            yield dict(W=w,B=b,t6=t,dx=dx,rot_deg=ang,dy=dy,slip=slip,
                       minim_19_21=min_width('19','21'), minim_19_20=min_width('19','20'),
                       minim_20_22=min_width('20','22'), minim_34_31=min_width('34','31A'),
                       rezerva_E50=(E['latime_banda']-w/3)/2-worst_dx,
                       decalaj_tivuri_F1=2*dy+width*abs(tan(yaw))+drift,
                       deriva_260=drift, rezerva_31A_cu_pierderi=row['marja_31A']-yerr,
                       limita_extra_fara_contact=row['marja_31A']-yerr-10)


def timing(head, chain):
    """Plafon pe distanțe obligatorii în Y și model cinematic serial, fără operator."""
    w,b=chain['W'],chain['B']
    length=REG[w][0]
    large=w==700
    final=length/(4 if large else 2)
    pre=1350+length/2
    pitch=2452.8+b/2-650
    through=head['canal_885_570']+head['cadere']
    first=through+350 if large else 0
    last=chain['drum_34']+D_E+final+(0 if large else through)
    # De la sesizarea R17 până la centrul pe F1, apoi avansul pe E50 până la coadă.
    minimum=pre+pitch+(350 if large else 0)+E['Y_intrare_E50']-E['Y_confirmare_aval_propusa']+final
    for v in (160,200,1000/3,500,2000/3):
        a=800
        d=stop(v,a,.04)
        t1,t2,t3,t4=[travel(s,v,a) for s in (pre,pitch,first,last)]
        add=.61+.25+.20+(.65 if large else 0)
        duration=t1+t2+t3+t4+add
        yield dict(W=w,B=b,v=v,drum_min=minimum,plafon_ideal_h=3600*v/minimum,
                   marja_260=CHANNEL-CHECK-d, d_R17=pre,d_LF_F1=pitch,d_47=first,
                   d_49_aval=last,t_R17=t1,t_LF_F1=t2,t_47=t3,t_49_aval=t4,
                   pauze=add,ciclu_s=duration, ritm_scenariu_h=3600/duration)


def split(case):
    # Variantă separată: tampon amonte, LF și F1-A autonome. Intrarea nouă
    # în pas cu relansarea LF. F1/34 rămân exclusive.
    for v,a in [(160,800),(2000/3,800),(1000,5000),(1200,6000),(1500,10000)]:
        d=stop(v,a,.04)
        index=travel(case['d_LF_F1'],v,a)
        f1=travel(case['d_47'],v,a)
        last=travel(case['d_49_aval']-E['Y_intrare_E50']+E['Y_confirmare_aval_propusa'],v,a)
        tail=travel(E['Y_intrare_E50']-E['Y_confirmare_aval_propusa'],v,a)+.20
        reset=.40
        downstream=.25+f1+.65+last+.20+reset
        # E50 eliberează separat coada de la Y1520; îi bugetăm o repornire
        # și o suprapunem cel mult peste durata unui pas.
        takt=max(index,tail)+max(.61,downstream)
        yield dict(v=v,a=a,ms=40,d_stop=d,marja_260=CHANNEL-CHECK-d,
                   marja_80=CHANNEL-80-d, prag_34=350-d,t_pas=index,t_LF=.61,t_47=f1,
                   t_49_pana_la_E50=last,t_reset=reset,t_coada_E50=tail,t_aval=downstream,
                   tact=takt,rest_600=6-takt,rest_800=4.5-takt,ritm_h=3600/takt)


def footprint(meta):
    start = meta['minim_XYZ_mm'][1]
    for w,(length,b,*_) in REG.items():
        tip = 2452.8+b/2+length/2
        for target in (3500,3700,4000):
            yield dict(W=w,tinta=target,lungime_actuala=meta['lungime_mm'],
                       lipsa=meta['lungime_mm']-target,Y_front=tip,
                       lungime_masa_front=tip-start,rest_fara_role=target-tip+start,
                       Y_min_cu_100_aval=tip+100-target)
