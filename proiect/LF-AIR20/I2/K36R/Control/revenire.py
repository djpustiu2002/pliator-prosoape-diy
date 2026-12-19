"""Controlul revenirii 31. Treaptă rigidă, fără frecare sau forțe de antrenare în coordonata de ridicare.
Se compară forța generalizată de greutate cu necesarul numai pentru masa translatată de casetă.
Este o triere, nu un calcul complet de impact sau un rezultat de simulare textilă.
"""
from flux import D,R,base,RD,table,alpha,press,M,sqrt,tan,sin,cos
import math,hashlib
if not __debug__:raise RuntimeError('Fără -O')
res=RD(R/'C/Verificari.json')['cursa']['31'];m=res['masa_caseta_kg'];G=res['N_min_max'][0]
J=RD(D/'cicluri.json');assert RD(D/'Raport.json')['cicluri_sha256']==hashlib.sha256((D/'cicluri.json').read_bytes()).hexdigest()
L=180.;r=M['C']['31']['R_ext'];P=M['C']['31']['pivot_YZ'][0];assert (P,r)==(2493,21.8)
summary=[];points=[]
for w in (500,700):
    lot=base.LOT[w];H=lot.screen()['final'];lp=lot.length/(4 if w==700 else 2)
    for tag,job in [('initial',base.plan(lot)),('P11',J['W'+str(w)])]:
        ev=next(p for p in job['phases'] if p['phase']=='EVACUARE');k=ev['keys'][0]
        r0=k['q0']['r'];v0=k['v0']['r'];a=k['a'].get('r',0);samples=[]
        # d = distanță Y între centrul tamburului și coada dreptunghiului. h=H-u(d).
        # f=proiecția brațului; deplasarea covorului s=2800+lp-P-f+d. Derivăm pe arcul central.
        for i in range(1001):
            t=i*alpha/1000;d=r*sin(t);h=H-r*(1-cos(t));z=h-28;f=sqrt(L**2-z*z);s=2800+lp-P-f+d
            p=tan(t);q=1/(r*cos(t)**3);ds=1-z*p/f;dds=L**2*p*p/f**3-z*q/f
            dh=-p/ds;ddh=(-q*ds+p*dds)/ds**3
            v=sqrt(v0**2+2*a*(s-r0));dt=2*(s-r0)/(v+v0);assert 0<dt<k['t1']-k['t0']
            ht=dh*v;htt=ddh*v*v+dh*a
            # Ecuația Lagrange pentru translația Y(h), Z=h: M=m(1+Y'²), 0,5 M'/M=z/f².
            force=-m*(L/f)**2*(htt+z*ht*ht/(f*f))/1000
            check=lambda x:press('31',[(2800-x,2800-x+lp,H)])[0]
            assert abs(check(s)-h)<2e-6
            if i in (100,450,850):
                delta=.00002
                def numeric(t0):return check(s+v*t0+a*t0*t0/2)
                err=abs((numeric(delta)+numeric(-delta)-2*numeric(0))/delta**2-htt)
                assert err<max(10,abs(htt)*.005),err
            rec=dict(W=w,profil=tag,theta_grade=math.degrees(t),s_mm=s,v_mm_s=v,h_mm=h,dh_mm_s=ht,ddh_mm_s2=htt,F_caseta_N=force,G_mecanism_N=G,rezerva_N=G-force)
            samples.append(rec)
            if i%10==0:points.append(rec)
        worst=max(samples,key=lambda x:x['F_caseta_N']);assert (worst['rezerva_N']>0)==(tag=='P11')
        summary.append(dict(**worst,acceleratie_cov_mm_s2=a,n=len(samples),durata_s=job['duration']))
        print(w,tag,'v, F, rezervă',*[round(worst[k],4) for k in ('v_mm_s','F_caseta_N','rezerva_N')])
table('Revenire31.csv',summary);table('Profil31.csv',points)
