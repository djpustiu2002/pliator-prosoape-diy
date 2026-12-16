"""Screening LF39-B. SI for mass/force/speed, mm for lengths. No hardware commands."""
from pathlib import Path
import csv, math, itertools

D = Path(__file__).resolve().parent
LENS = {500: 900, 700: 1400, 900: 1800, 1000: 2000}
HEIGHT = {3:8, 5:10, 8:14}   # sensitivity using prior template width compensation
G = 9.81
TH = math.atan2(922.80182-898.71221, 2460.64+545)
CT,ST = math.cos(TH),math.sin(TH)
NOSE = 240.
START = -507.
LIP = -571.
H_LIP = 33.6-((928.8-898.71221)*CT+26*ST)
RUN_LIP = 26*CT-(928.8-898.71221)*ST
STOP = 770.
ROLL = -400.
SPEED = .15
FOS = 1.30
CR = .03
# belt static coefficient, blade sliding coefficient, additional drag, acceleration
CASES = {'favorabil':(.55,.12,0.,0.), 'audit':(.40,.20,0.,0.),
         'pornire':(.40,.20,.30,.20), 'dificil':(.30,.30,.60,.20)}

def save(name,rows):
    with (D/name).open('w',encoding='utf-8-sig',newline='') as f:
        wr=csv.DictWriter(f, fieldnames=rows[0].keys(),delimiter=';')
        wr.writeheader()
        for r in rows:
            wr.writerow({k:round(v,5) if isinstance(v,float) else v for k,v in r.items()})

def geom(w,h,c,track=152):
    # 12 mm between belts, gap kept free. Unloaded bridge beyond each outer edge.
    span=w/3-c
    strips=[(6,57),(63,114),(120,171)] if track==51 else [(6,6+track)]
    widths=[max(0.,min(span/2,b)-a) for a,b in strips]
    arm=sum((start+extent/2)*extent for (start,end),extent in zip(strips,widths))/sum(widths)
    return span,2*sum(widths),arm

def angle(h):
    return 17+2*h,17+3*h

def roll_yaw(force,moment,arm,grip,mu,P):
    # For equal vertical load on each half, both belt and pressed zones can
    # provide non-negative longitudinal force up to their respective capacities.
    # Greedy allocation in decreasing x order maximizes Mz at a prescribed sum.
    remaining=FOS*(force+CR*P)
    maximum=0.
    for x,cap in ((arm,grip/2),(18,mu*P/2),(-18,mu*P/2),(-arm,grip/2)):
        delivered=min(remaining,cap)
        remaining-=delivered
        maximum+=x*delivered
    return remaining<=1e-10 and maximum+1e-9>=abs(moment)*FOS

def case(w,h,c,gsm,dx,yaw,scenario,track=152,zone='nas',mu_override=None,rise_delta=0.):
    # Towel fully clear of upstream feed. One snapshot with rear edge on nose,
    # another on the flat deck. Signed x from centre, right positive.
    L=LENS[w]
    mu,ml,fr,acc=CASES[scenario]
    if mu_override is not None: mu=mu_override
    m=w*L*gsm*1e-9
    span,a,arm=geom(w,h,c,track)
    wt=m*G
    grip=wt*CT*mu*a/w
    cap_high=wt*CT*mu*span/w
    force=m*(G*ST+acc)+fr
    moment=m*(G*ST+acc)*dx
    slope=math.tan(math.radians(yaw))
    # Exact first and second moments of u in [0,L] for uniform contact and
    # by weighting with derivative of cubic ease 3s²-2s³, s=u/NOSE.
    for sign,rise in zip((-1,1),angle(h)):
        rise+=rise_delta
        d=sign*dx
        x0=w/2+d
        factor=wt/(w*L)
        R=ml*CT*L
        force+=factor*R*(x0-span/2)
        moment+=sign*factor*R*(x0*x0+(L*slope)**2/12-(span/2)**2)/2
        if zone=='nas':
            xn=x0+sign*slope*(NOSE-L)/2
            K=rise*(CT-ml*ST)
            force+=factor*K*(xn-span/2)
            moment+=sign*factor*K*(xn*xn+(NOSE*slope)**2/20-(span/2)**2)/2
    # Grip: conservative area assumption. No reaction at centre gap or overhang.
    # Unknown residual load is given no credit. Roller is free-running.
    P=max(0,(force-grip)/(mu-CR))
    P30=max(0,(FOS*force-grip)/(mu-FOS*CR))
    # First allow both tracks to saturate. At higher P, the added drive capacity
    # exceeds the rolling loss. The attainable moment interval can only expand.
    lo,hi=P30,200.
    assert roll_yaw(force,moment,arm,grip,mu,hi)
    if roll_yaw(force,moment,arm,grip,mu,P30):hi=P30
    else:
        for i in range(32):
            mid=(lo+hi)/2
            if roll_yaw(force,moment,arm,grip,mu,mid):hi=mid
            else:lo=mid
    return dict(W=w,L=L,h=h,c=c,gsm=gsm,dx=dx,yaw=yaw,caz=scenario,zona=zone,
                g_mm=span,latime_banda=track,acoperire_mm=a,m_kg=m,
                aderenta_N=grip,rezistenta_N=force,marja_N=grip-force,
                marja_cu_redistributie_N=cap_high-force,
                mu=mu,mu_min=force/(wt*CT*a/w),mu_130=FOS*force/(wt*CT*a/w),
                mu_130_cu_moment=FOS*(force+abs(moment)/arm)/(wt*CT*a/w),moment_Nmm=moment,
                rezerva_pista_N=(grip-force-abs(moment)/arm)/2,
                presor_min_N=P,presor_130_N=P30,
                P130_cu_moment_N=hi,apasare_liniara_N_mm=hi/48)

def coast(w,h,c,gsm,y0=ROLL,step=1.):
    # Optimistic kinetic range after losing the pressure roller. No guides, no former
    # drag. Entire towel fed. No acceleration demanded, static=kinetic as sensitivity.
    a=case(w,h,c,gsm,0,0,'audit')
    b=case(w,h,c,gsm,0,0,'audit',zone='plat')
    E=.5*a['m_kg']*SPEED**2
    y=y0
    finish=STOP-LENS[w]/2
    while y<finish-1e-8 and E>0:
        ds=min(finish-y,step)
        s=max(0,min(1,(y+ds/2-START)/NOSE))
        margin=b['marja_N']+(a['marja_N']-b['marja_N'])*(1-3*s*s+2*s**3)
        if margin<0 and E+margin*ds/1000<=0:
            y+=1000*E/(-margin)
            E=0
            break
        E=min(E+margin*ds/1000,.5*a['m_kg']*SPEED**2)
        y+=ds
    return dict(W=w,h=h,c=c,plecare_mm=y0,tinta_coada_mm=finish,
                drum_cerut_mm=finish-y0,drum_calculat_mm=y-y0,deficit_mm=finish-y)

def six():
    rows=[]
    for w,h,mu in itertools.product(LENS,HEIGHT,(.40,.60,.80,1.0)):
        base=case(w,h,HEIGHT[h],600,0,0,'audit',51,mu_override=mu)
        grid=[case(w,h,HEIGHT[h],600,dx,yaw,'audit',51,mu_override=mu)
              for dx,yaw in itertools.product((-20,-10,-3,0,3,10,20),(-1,0,1))]
        pre=[v for v in grid if abs(v['dx'])<=3 and v['yaw']==0]
        # Ideal full-width upstream traction until the start of the nose.
        # Leading edge about to touch the centre pressure roller.
        u=360.-START
        L=LENS[w]
        f=u/L
        wt=base['m_kg']*G
        available=mu*wt*CT*(1-f+f*base['acoperire_mm']/w)
        drag=base['rezistenta_N']-(1-f)*.20*wt*CT*(1-base['g_mm']/w)
        rows.append(dict(W=w,h=h,mu=mu,acoperire_mm=base['acoperire_mm'],marja_N=base['marja_N'],
                         mu_130_centrat=base['mu_130'],mu_130_max=max(v['mu_130'] for v in grid),
                         mu_130_cu_moment_max=max(v['mu_130_cu_moment'] for v in grid),
                         marja_130_inainte_Y360_N=available-FOS*drag,
                         tinta_Y_coada=STOP-L/2,rezerva_la_oprire_Y=360-(STOP-L/2),
                         P130_centrat_N=base['presor_130_N'],
                         P130_rotire_3mm_N=max(v['P130_cu_moment_N'] for v in pre),
                         P130_rotire_20mm_N=max(v['P130_cu_moment_N'] for v in grid)))
    save('Sase_benzi.csv',rows)
    for mu in (.4,.6,.8,1.):
        sub=[v for v in rows if v['mu']==mu]
        print(mu,'max',*[round(max(v[k] for v in sub),4) for k in ('mu_130_max','mu_130_cu_moment_max','P130_centrat_N','P130_rotire_3mm_N','P130_rotire_20mm_N')])
    pert=[]
    for k in ('pornire','dificil'):
        for w,h in itertools.product(LENS,HEIGHT):
            batch=[case(w,h,HEIGHT[h],gsm,dx,yaw,k,51)
                   for gsm,dx,yaw in itertools.product((500,600),(-20,-10,-3,0,3,10,20),(-1,0,1))]
            pert.append(dict(caz=k,W=w,h=h,P130_max_N=max(v['presor_130_N'] for v in batch),
                             P130_cu_moment_3mm_N=max(v['P130_cu_moment_N'] for v in batch if abs(v['dx'])<=3 and not v['yaw']),
                             P130_cu_moment_max_N=max(v['P130_cu_moment_N'] for v in batch)))
        print(k,'6x51 max',*[round(max(v[field] for v in pert if v['caz']==k),3) for field in list(pert[0])[3:]])
    save('Sase_sensibilitate.csv',pert)
    real=[]
    # Compare the head geometry actually in Transfer.scad. Include the first
    # positive rise of the lip for a separate, more conservative energy balance.
    for w,h in itertools.product(LENS,HEIGHT):
        blob=lambda dh:case(w,h,HEIGHT[h],600,0,0,'audit',51,rise_delta=dh)
        z=blob(-2.75)
        q=blob(-2.75+H_LIP)
        riseS,riseD=angle(h)
        real.append(dict(W=w,h=h,nas_S_mm=riseS-2.75,nas_D_mm=riseD-2.75,
                         unghi_D_max=math.degrees(math.atan(1.5*(riseD-2.75)/NOSE)+TH),
                         unghi_buza=math.degrees(math.atan(H_LIP/RUN_LIP)+TH),
                         mu130_fara_buza=z['mu_130'],mu130_cu_buza=q['mu_130'],
                         presor_cu_buza_N=q['presor_130_N'],
                         lipsa_cu_o_rola_mm=max(0.,360.-LIP-LENS[w]),
                         contact_dublu_mm=LENS[w]-665))
    save('Racord.csv',real)

def main():
    six()
    summary,allrows,drift=[],[],[]
    for w,h in itertools.product(LENS,HEIGHT):
        c=HEIGHT[h]
        z=case(w,h,c,600,0,0,'audit')
        flat=case(w,h,c,600,0,0,'audit',zone='plat')
        wider=case(w,h,c,600,0,0,'audit',160)
        r=case(w,h,c,600,0,0,'pornire')
        worst=case(w,h,c,600,0,0,'dificil')
        p=coast(w,h,c,600)
        assert abs(p['drum_calculat_mm']-coast(w,h,c,600,step=.25)['drum_calculat_mm'])<.01
        drift.append(p)
        rows=[case(w,h,cc,gsm,dx,yaw,k,zone=zone) for cc,gsm,dx,yaw,k,zone in
              itertools.product((0,c),(500,600),(-20,-10,-3,0,3,10,20),(-1,0,1),CASES,('nas','plat'))]
        allrows.extend(rows)
        subset=[v for v in rows if v['caz']=='audit' and v['zona']=='nas' and v['c']==c and v['gsm']==600]
        assert abs(z['marja_N']-z['aderenta_N']+z['rezistenta_N'])<1e-9
        assert all(v['presor_130_N']>=v['presor_min_N']-1e-8 for v in rows)
        summary.append(dict(W=w,h=h,c=c,latime_mm=z['g_mm'],acoperire_mm=z['acoperire_mm'],
                            beneficiu_160_N=wider['aderenta_N']-z['aderenta_N'],
                            unghi_max_S=math.degrees(math.atan(1.5*angle(h)[0]/NOSE)+TH),
                            unghi_max_D=math.degrees(math.atan(1.5*angle(h)[1]/NOSE)+TH),
                            aderenta_N=z['aderenta_N'],cerut_nas_N=z['rezistenta_N'],
                            marja_nas_N=z['marja_N'],marja_plat_N=flat['marja_N'],
                            mu_min=z['mu_min'],P130_audit=z['presor_130_N'],
                            P130_pornire=r['presor_130_N'],P130_dificil=worst['presor_130_N'],
                            P130_cu_moment_max_audit_N=max(v['P130_cu_moment_N'] for v in subset),
                            deficit_pista_max_N=-min(v['rezerva_pista_N'] for v in subset),
                            coada_fara_presor_mm=p['drum_cerut_mm'],inertie_mm=p['drum_calculat_mm']))
    save('Rezumat.csv',summary)
    save('Tractiune.csv',allrows)
    save('Inertie.csv',drift)
    print(len(allrows),'scenarii')
    for k in CASES:
        s=[r for r in allrows if r['caz']==k and r['c'] and r['zona']=='nas']
        print(k,'ok',sum(r['marja_N']>=0 for r in s),'/',len(s),'P130max',round(max(r['presor_130_N'] for r in s),4),
              'P+Mz',round(max(r['P130_cu_moment_N'] for r in s),4))

if __name__=='__main__':main()
