"""Parametric LF-AIR20. Units mm, N, s. No pressure or machine commands."""
from pathlib import Path
from math import *
import csv,json,itertools
D=Path(__file__).resolve().parent
X={500:160.,700:202.}
L={500:900,700:1400}
N={500:22,700:32}
yc=770.
Y1,Y2=-545.,2460.64
DECK=30.4
HEIGHT=12.
OD=20.
T=1.5
ANGLE=23.
BELTS=[(s*x,w) for s in (-1,1) for x,w in [(24,42),(72,42),(120,42),(249.5,45),(301.5,45),(353.5,45)]]
post_h=90
def half(w):return L[w]/2+90
def jets(w):
    return [yc+(L[w]+80)*(j/(N[w]-1)-.5) for j in range(N[w])]
def supports(w):return [yc-half(w)-13,yc+half(w)+13]
def recipe(w,h,g=None):
    if g is not None:return g
    return w/3-{3:8,5:10,8:14}[h]
def save(name,rows):
    with (D/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as fh:
        writer=csv.DictWriter(fh,fieldnames=rows[0],delimiter=';',lineterminator='\n')
        writer.writeheader()
        for row in rows:writer.writerow({k:round(v,5) if isinstance(v,float) else v for k,v in row.items()})
def ov(a,b,x,y):return max(0,min(b,y)-max(a,x))
def screen():
    cases=[];sensitivity=[];tubes=[];friction=[];fold=[]
    for d,w in itertools.product((20,22,25),L):
        ID=d-2*T
        I=pi*(d**4-ID**4)/64
        A=pi*(d**2-ID**2)/4
        span=2*half(w)+26
        q=9.81*(A*7.9e-6+.60e-6*120)
        for feed_N in (0,10):
            sag=5*q*span**4/(384*193000*I)+feed_N*span**3/(48*193000*I)
            tubes.append(dict(W=w,D=d,DI=ID,kg=2*half(w)*A*7.9e-6,I=I,
              F_racord=feed_N,L_reazeme=span,reactie_cap_N=(q*span+feed_N)/2,
              sageata=sag,sageata_cu_sprijin_median=5*q*(span/2)**4/(384*193000*I),
              sigma_flex_MPa=(q*span**2/8+feed_N*span/4)*d/2/I))
    save('Rigiditate',tubes)
    # Worst-case movement allowance: each axis ±1 including setup, OD ±0.2,
    # former ±1, belt edge ±2, outlet orientation ±2 deg.
    for a,b in [(100,133.33333),(138,178),(160,208),(160,202),(170,223)]:
      for d,height,alpha in itertools.product((20.,22.,25.),(-2.,12.),(15.,21.,23.,25.,30.)):
        r=d/2; theta=radians(alpha)
        outer=700/6 # no width correction, conservative
        gap=b-a-d
        min_template=a-r-outer-2.1
        e=250-20-450*tan(radians(1))-b-r-1.1
        edge=min(abs(x-abs(y))-k/2 for y,k in BELTS for x in (a,b))
        web=(b-a-2)*sin(radians(alpha-2))-r-1.1
        # vertical loss includes relative tube height, horizontal skew included above
        zlip=height-r+r*sin(theta)
        ztarget=height-r+(b-outer)*tan(theta)
        # ray crosses into the central bed at x=141, well before the template
        intrusion=height-r+(a-141)*tan(theta)
        sensitivity.append(dict(x500=a,x700=b,D=d,H=height,angle=alpha,rost=gap,
          joc_sablon700=min_template,margine500=e,rezerva_banda_colier=edge-max(r+.1,13)-3,
          raza_jet_vs_inactiva=web,Z_orificiu=zlip,Z_jet_la_sablon700=ztarget,
          Z_jet500_la_masa=intrusion,ideal_catre_tiv=bool(zlip>0 and intrusion>0 and web>0),
          offset_intersectie_plan_sus=r/tan(theta)))
    save('Variante',sensitivity)
    for w,h in itertools.product(L,(3,5,8)):
        g=recipe(w,h);f=g/2;xt=X[w];r=OD/2
        for dx,yaw,hem in itertools.product((-20,-10,-3,0,3,10,20),(-1,0,1),(0,3,6)):
            shear=L[w]/2*tan(radians(yaw))
            short=w/2-abs(dx)-abs(shear)
            for s in (-1,1):
                mid=(w/2+s*dx+f)/2
                z0=HEIGHT-r
                # reference straight-line contact plane through two tube crowns
                intercept=xt-r/tan(radians(ANGLE))
                reach=xt-f
                gutter=short-X[700]-r-1.1
                usable=(min(jets(w))-(yc-L[w]/2))
                ymargin=-usable-10-5/2-w/2*abs(sin(radians(yaw)))
                zmin=8-(h+hem)
                plans=(w/2+s*dx-f)
                cases.append(dict(W=w,h=h,plus_tiv=hem,dx=dx,yaw=yaw,latura=s,g=g,linia=f,
                 axa_activa=xt,offset=reach,semilatime_min=short,rezerva_margine=gutter,
                 rezerva_Y=ymargin,gura_nas=22-h-hem,joc_sub_sablon=zmin,
                 ridicare_ceruta=max(0,-zmin),Z_jet_la_muchie=z0+reach*tan(radians(ANGLE)),
                 tinta_mijloc=mid,X_jet_la_plan12=intercept,eroare_pe_plan=intercept-mid,
                 abatere_ideala=plans-g,alerta_P0='verifica ridicare' if zmin<0 else 'trecere nominala',
                 calitate='observatie' if abs(dx)+abs(shear)>3 else 'nominal'))
        # Weigh the individual components of feeding resistance, ignoring support from formers
        for density,dx,mu,fixed,loss in itertools.product((500,600),(-20,0,20),(.4,.55,.70),(.15,.3),(0,.5,1.)):
            total=density*1e-3*(w*L[w]*1e-6)*9.81
            contact=sum(ov(dx-w/2,dx+w/2,x-width/2,x+width/2) for x,width in BELTS)
            ratio=contact/w
            ratio*=1-loss
            drag=total*(.008015+.08/9.81)+.1
            rmin=(1.3*(fixed+drag/total))/(mu+1.3*fixed)
            friction.append(dict(W=w,h=h,gsm=density,dx=dx,mu_b=mu,mu_f=fixed,pierdere=loss,
                acoperire=contact,fractie_normala_ipoteza=ratio,fractie_minima=rmin,
                rezerva_N=mu*ratio*total-1.3*(fixed*(1-ratio)*total+drag),
                masa_kg=total/9.81,tractiune_daca_priza_nula=-1.3*(fixed*total+drag)))
        for dx in (-20,0,20):
            # Side lengths for a flat incoming towel. Fold allowances not measured.
            for s in (-1,1):
                width=w/2+s*dx-f
                for density in (.5,.6):
                    weight=width*L[w]*1e-6*density*9.81
                    arm=xt-f
                    fold.append(dict(W=w,h=h,dx=dx,latura=s,gsm=1000*density,aripa=width,
                      brat_jet=arm,greutate=weight,Mgrav_Nmm=weight*width/2,
                      Fz_min_cu_rezultanta_la_teava=weight*width/(2*arm),
                      Fjet_ideal=weight*width/(2*arm*sin(radians(ANGLE))),
                      abatere_fara_consum=width-g))
    save('Sectiuni',cases);save('Tractiune',friction);save('Aripi',fold)
    chosen=next(k for k in sensitivity if k['x500']==X[500] and k['x700']==X[700] and k['D']==20 and k['angle']==ANGLE and k['H']==12)
    assert min(chosen[k] for k in ('joc_sablon700','rezerva_banda_colier','margine500','raza_jet_vs_inactiva'))>0
    assert min(k['rezerva_Y'] for k in cases)>0 and len(cases)==756
    assert len(BELTS)==12 and min(x['rezerva_margine'] for x in cases)>0
    print(chosen)
    for w in L:
        print(w, [round(min(row['rezerva_N'] for row in friction if row['W']==w and row['mu_b']==.55 and row['mu_f']==.3 and row['pierdere']==loss),3) for loss in [0,.5,1]],
              max(row['Fjet_ideal'] for row in fold if row['W']==w))
if __name__=='__main__':screen()
