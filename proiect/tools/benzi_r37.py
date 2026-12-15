"""Studiu offline LF și rola 37. Python standard, ipoteze explicite."""
import csv
import json
import math as m
from pathlib import Path

DOC = Path(__file__).resolve().parents[1] / "docs"
T34 = DOC.parent / "modules" / "Transport34"
C = m.cos(m.atan2(24.08961,3005.64))
LANES = (("LS",490.5,25),("CS",604,180),("CD",796,180),("LD",909.5,25))
TARGET = .004
LOW, HIGH = .003,.005


def loop(points,wraps=None):
    """Tangente exterioare și interioare; raza semnată include jumătate din grosime."""
    angles, length = [], 0
    for (x,y,r),(u,v,s) in zip(points,points[1:]+points[:1]):
        d = m.hypot(u-x,v-y)
        angles.append(m.atan2(v-y,u-x)-m.asin((r-s)/d))
        length += m.sqrt(d*d-(r-s)**2)
    for i,(_,_,r) in enumerate(points):
        arc = m.copysign(1,r)*(angles[i-1]-angles[i]) % m.tau
        length += abs(r)*arc
        if wraps is not None:
            wraps.append(arc)
    return length


def lf(t,b):
    extra = [(205/C,54,20.7),(2423/C,54,20.7)] if b==25 else []
    return loop([(0,0,29.7),*extra,(3005.64/C+t,0,29.7)])


def inverse(fn,target,lo,hi):
    if not fn(lo)<=target<=fn(hi):
        raise ValueError("Țintă în afara domeniului numeric")
    for _ in range(45):
        mid = (lo+hi)/2
        if fn(mid)<target:
            lo=mid
        else:
            hi=mid
    return (lo+hi)/2


def shared(tol,skew,loss):
    # Diferență de poziție Y între reazemele X447 și X953. Erori independente ±tol.
    left,right = -6+abs(skew)/2,1-abs(skew)/2
    for name,x,b in LANES:
        f = lambda t: lf(t+skew*(x-700)/506,b)
        rest = lf(0,b)/(1+TARGET)+loss
        left = max(left,inverse(f,(rest+tol)*(1+LOW),-30,30))
        right = min(right,inverse(f,(rest-tol)*(1+HIGH),-30,30))
    return left,right


def metrics(belt_mm,textile_mm,up_n,down_n):
    """Deplasări semnate într-o singură fază și forțe la aceeași cotă, același sens pozitiv."""
    if not all(map(m.isfinite,(belt_mm,textile_mm,up_n,down_n))) or not belt_mm:
        raise ValueError("Date lipsă sau deplasare nulă a benzii")
    return dict(alunecare_pct=100*(1-textile_mm/belt_mm),histerezis_N=abs(up_n-down_n),
                forta_medie_N=(up_n+down_n)/2)


def direct(axes,add):
    """34.5 absent. 34.3 reglabilă manual și blocată mecanic în producție."""
    def at(z,wraps=None):
        return loop([(y,z if i==2 else h,r+m.copysign(.7,r))
                     for i,(y,h,r) in enumerate(axes) if i!=4],wraps)
    z0=axes[2][1]
    arcs=[]
    nominal=at(z0,arcs)
    rest=nominal/(1+TARGET)
    def ordinate(value):
        return inverse(lambda x:-at(x),-value,325,371)
    def window(lmin,lmax,skew=0):
        # Z minim dat de banda cea mai scurtă, maxim de cea mai lungă.
        return (ordinate(lmin*(1+HIGH))+abs(skew)/2,
                ordinate(lmax*(1+LOW))-abs(skew)/2)
    assert 3627.369<nominal<3627.370 and len(arcs)==6
    assert all(at(z)>at(z+1) for z in range(325,371))
    for z in (325,ordinate(rest*1.005),z0-1.75/6,z0,z0+1.75/6,ordinate(rest*1.003),
              ordinate(rest),365,371):
        l=at(z)
        e=max(0,100*(l/rest-1))
        gain=(at(z-.001)-at(z+.001))/.002
        lower=z-196-2.5-10.8
        gap=264-2.5-10.8-(z-174+2.5+2*10.8)
        assert lower>110+3.5 and gap>29
        add("direct_34",Z37_mm=z,L_montata_mm=l,L_libera_mm=rest,
            alungire_pct=e,rezerva_libera_mm=max(0,rest-l),N_banda_relaxat=400*e,
            N_banda_static=520*e,N_37_total_relaxat=5*gain*400*e,
            N_37_total_static=5*gain*520*e,raport_dL_dZ_abs=gain,
            rotatii_de_la_Z365=(365-z)/1.75,joc_intre_piulite_mm=gap)
    for tol,skew,drift in ((0,0,0),(2,.2,0),(3,.2,0),(4,.2,0),(2,.2,5)):
        a,b=window(rest-tol+drift,rest+tol+drift,skew)
        add("direct_34_tolerante",toleranta_L_mm=tol,abatere_Z_lagare_mm=skew,deriva_L_mm=drift,
            Z_min_mm=a,Z_max_mm=b,intersectie="da" if a<=b else "nu")
    # Bucla 34 este unica sarcină de tracțiune considerată aici.
    for e in (.30,.40,.50):
        force=2*5*400*e*m.tanh(.15*arcs[0]/2)
        torque=force*(axes[0][2]+.7)/1000
        span=m.dist(axes[3][:2],axes[5][:2])/1000
        sag=1.3*.08*9.81*span**2/(8*400*e)
        add("direct_34_aderenta",alungire_pct=e,unghi_grade=m.degrees(arcs[0]),
            F_max_ideal_N=force,M_max_ideal_Nm=torque,sageata_goala_mm=1000*sag)


def main():
    rows = []
    def add(test,**kw):
        rows.append(dict(studiu=test,**kw))
    geo=json.loads((DOC/"R37_Margini.json").read_text(encoding="utf-8-sig"))["traseu"]
    for b,key in [(180,"centrala"),(25,"laterala")]:
        assert abs(lf(0,b)-geo[f"bucla_{key}_mm"])<1e-6
    for e in (.002,.003,.004,.005):
        for name,x,b in LANES:
            l0=lf(0,b)/(1+e)
            for t in (-6,0,1):
                length=lf(t,b)
                ep=100*(length/l0-1)
                add("LF",pista=name,X_mm=x,latime_mm=b,alungire_tinta_pct=100*e,
                    reglaj_Y_mm=t,L_montata_mm=length,L_libera_mm=l0,alungire_pct=ep,
                    N_banda_relaxat=5.5*b*max(0,ep))
    windows=[]
    for tol,skew,loss in [(0,0,0),(2,0,0),(2,.5,0),(5,1,0),(6,1,0),(2,.5,7)]:
        a,b=shared(tol,skew,loss)
        windows.append((tol,skew,loss,a,b))
        add("LF_tolerante",toleranta_L_mm=tol,abatere_Y_lagare_mm=skew,deriva_L_mm=loss,
            unghi_grade=m.degrees(m.atan(skew/506)),Y_min_mm=a,Y_max_mm=b,
            intersectie="da" if a<=b else "nu")
    audit=json.loads((T34/"Audit_reglaj37.json").read_text(encoding="utf-8-sig"))
    runs=json.loads((T34/"R31_Date_traseu34.scad").read_text().split("trasee=",1)[1].strip().rstrip(";"))
    zmin,zmax=audit["cursa_ax_Z37_mm"]
    baseline=json.loads((T34/"R31_Audit_extensie_34.json").read_text(encoding="utf-8-sig"))
    poses=[]
    for p,axes,*_ in runs:
        if p not in (47,48,49):
            continue
        def length(z):
            return loop([(y,z if i==2 else h,r+m.copysign(.7,r)) for i,(y,h,r) in enumerate(axes)
                         if i!=4 or baseline[str(p)]["rola_35_in_contact"]])
        for z in (zmin,zmax):
            assert abs(length(z)-audit["lungimea_neutra_a_conturului_la_capete_mm"][str(p)][str(z)]) < .0006
        z0=axes[2][1]
        l=length(z0)
        assert abs(l-baseline[str(p)]["lungime_neutra_mm"])<1e-6
        def gain(z):
            return (length(z-.001)-length(z+.001))/.002
        poses.append((p,z0,gain(z0),length(zmin),length(zmax)))
        for e in (.002,.003,.004,.005):
            for dz in (zmin-z0,-1,0,1,zmax-z0):
                z=z0+dz
                rest=l/(1+e)
                ep=100*(length(z)/rest-1)
                tension=80*max(0,ep)
                add("T34_istoric",postura=p,Z37_mm=z,L_arc_instalat_mm=438-z,
                    alungire_tinta_pct=e*100,L_montata_mm=length(z),L_libera_mm=rest,
                    alungire_pct=ep,stare="destinsă" if ep<=0 else "întinsă",
                    N_banda_relaxat=5*tension,N_banda_static=6.5*tension,
                    raport_dL_dZ_abs=gain(z),N_37_total_relaxat=5*gain(z)*5*tension,
                    N_37_total_static=5*gain(z)*6.5*tension)
    direct(next(ax for p,ax,*_ in runs if p==49),add)
    assert abs(metrics(-200,-198,40,44)["alunecare_pct"]-1)<1e-9
    with (DOC/"R37_Benzi.csv").open("w",encoding="utf-8-sig",newline="") as out:
        wr=csv.DictWriter(out,dict.fromkeys(k for r in rows for k in r),delimiter=";")
        wr.writeheader()
        wr.writerows({k:round(v,6) if isinstance(v,float) else v for k,v in r.items()} for r in rows)
    print("LF",[(b,lf(-6,b),lf(0,b),lf(1,b),lf(0,b)/1.004,100*(lf(1,b)/lf(-6,b)-1)) for b in (180,25)])
    print(windows,poses)
    print("Cazuri",len(rows))

if __name__=="__main__":
    main()
