"""Comparație între două și patru bare. Scenarii independente de codul de comandă."""
from geometrie import *
from contact import extra,traction
from aer import calcul_aer as aer
from control.secventa import Timpi,citeste_retete,IESIRE_Y
from pathlib import Path
import csv
def fields(w):
    # 22 central orifices plus 5 per extension for the third (non-CAD) concept.
    zones=jets(500)+[yc+s*(490+50*i) for s in (-1,1) for i in range(1,6)]
    return (('4T',X[w],jets(w),141,252,2*half(w)),
            ('DUO',X[700],jets(700),173,304,2*half(700)),
            ('DUO_Z',X[700],jets(500) if w==500 else zones,173,304,2*half(w)))
def momentum(n,lg):
    # Same lumped line model as aer.calcul_aer, nominal ID13, transient momentum term only.
    a=aer;dt=1.e-4;T=Timpi();p=a.ATM;out=[]
    duration=T.total_s+T.pauza+T.total_d+T.asezare
    V=lg/1000*a.area(17)+a.PIPE_L*a.area(a.PIPE_ID)
    for i in range(10*duration):
        t=i/10
        start=T.total_s+T.pauza
        rel=t if t<start else t-start
        active=rel<(T.total_s if t<start else T.total_d) and rel%(T.on+T.off)<T.on
        mi,me=rates(p)
        mj=a.gas(p,a.ATM,n*a.CD*a.area(1.5))
        v=sqrt(2*a.GAMMA*a.R*a.T/(a.GAMMA-1)*(1-max(a.CRIT,a.ATM/p)**((a.GAMMA-1)/a.GAMMA)))
        out.append((t,mj*v,mi if active else 0,p/a.BAR))
        p=max(a.ATM,p+a.R*a.T/V*dt*((mi if active else -me)-mj))
    q=a.free(sum(k[2] for k in out)*dt)
    assert abs(out[10*start][-1]-a.ATM/a.BAR)<1.e-5
    return q,max(v[1] for v in out),sum(v[1] for v in out if v[0]<start)*dt, max(v[3] for v in out)
def hit(w,x,d):
    # Lowest face, constant circle plus tangent from nearest belt or a taut bridge
    if w==700 and d==141:return x-10/tan(radians(ANGLE))
    l=x-d;theta=asin(10/hypot(l,-2))-atan2(-2,l)
    return x-(l*tan(theta)-2)/(tan(theta)+tan(radians(ANGLE)))
def run():
    global rates
    rates=aer.paths(13)
    results=[]; moment={}
    assert IESIRE_Y-20>Y2+DECK and IESIRE_Y-20>1798
    for (w,h),r in citeste_retete().items():
        assert abs(r.g-recipe(w,h))<1e-4
        for key,x,holes,d,bc,lg in fields(w):
            n=len(holes)
            if (n,lg) not in moment:moment[n,lg]=momentum(n,lg)
            q,F,J,p=moment[n,lg]
            for dx,angle,dy in itertools.product((0,20,-20),(-1,0,1),(-10,0,10)):
                # Toward a fixed active outlet on the long or short side, no assumed jet spread.
                f=r.g/2
                for s in (-1,1):
                    a=radians(angle)
                    xo=s*(x-10*cos(radians(ANGLE)))-dx
                    covered=sum(abs(xo*cos(a)+(yy-yc-dy)*sin(a))<=w/2 and
                               abs((yy-yc-dy)*cos(a)-xo*sin(a))<=L[w]/2 for yy in holes)
                    wing=w/2+s*dx-f
                    grav=.6*wing*L[w]*1e-6*9.81*wing/2
                    aim=hit(w,x,d)
                    demand=grav/((aim-f)*sin(radians(ANGLE)))
                    useful=F*covered/n
                    edge=w/2*cos(a)-abs(dx)-L[w]/2*abs(sin(a))
                    reserve=edge-(x+1)-10.1-extra(x-1-(d+2),HEIGHT,10.1+h/2) if d==173 else None
                    results.append(dict(W=w,h=h,varianta=key,dx=dx,yaw=angle,dy=dy,latura=s,axe=x,
                      deschidere=r.g,brat_mm=x-f,acoperite=covered,total=n,
                      expuse_pct=100*(n-covered)/n,consum_L20=q,p_varf_abs=p,
                      rezerva_latura_mm=reserve,tractiune_doar_centru_N=traction(w,bc/w,500),
                      X_prima_intersectie=aim,mijloc=f+wing/2,moment_Nmm=grav,
                      F_necesar_N=demand,F_flux_N=F,F_sub_textil_N=useful,
                      raport_cerut=demand/useful,impuls_S_Ns=J*covered/n))
    assert len(results)==972
    save("Comparatie_bare",results)
    for w in L:
        for label in ('4T','DUO','DUO_Z'):
            ss=[r for r in results if r['W']==w and r['varianta']==label]
            mid=next(k for k in ss if k['h']==5 and k['dx']==k['yaw']==k['dy']==0)
            print(w,label,{k:round(mid[k],3) for k in ('acoperite','total','consum_L20','tractiune_doar_centru_N','X_prima_intersectie','mijloc','F_flux_N','F_necesar_N','raport_cerut')})
            print('min cov',min(r['acoperite'] for r in ss),'max ratio',round(max(r['raport_cerut'] for r in ss),3),'reserve',min((r['rezerva_latura_mm'] for r in ss if r['rezerva_latura_mm'] is not None),default='-'))
def extension():
    # Physical length changes for 1,800 mm, coordinate grids and port flow must be requalified.
    rows=[]
    for lg,n in [(1580,32),(1980,40)]:
        q,F,J,p=momentum(n,lg)
        coords=[(lg-100)*(j/(n-1)-.5) for j in range(n)]
        for w,length in [(500,900),(700,1400),(700,1800),(900,1800)]:
            if length>lg:continue
            for x in ([202,300] if w==900 else [202]):
                for alpha in (15,19,21,23,25):
                    l=29
                    theta=asin(10/hypot(l,-2))-atan2(-2,l)
                    aim=x-(l*tan(theta)-2)/(tan(theta)+tan(radians(alpha)))
                    for dx in (0,20):
                        cnt=sum(abs(v)<=length/2 for v in coords)
                        f=recipe(w,5)/2
                        wing=w/2+dx-f
                        grav=.6*wing*length*1e-6*9.81*wing/2
                        demand=grav/((aim-f)*sin(radians(alpha)))
                        rows.append(dict(W=w,L=length,L_teava=lg,ax=x,unghi=alpha,dx=dx,
                            tinta=aim,acoperite=cnt,n=n,consum_L20=q,F_flux_N=F,
                            F_necesar_N=demand,raport=demand/(F*cnt/n)))
    save("Extensie1800",rows)
    for r in rows:
        if r['dx']==0 and r['unghi'] in (23,25):print([round(k,3) for k in r.values()])
if __name__=='__main__':run();extension()
