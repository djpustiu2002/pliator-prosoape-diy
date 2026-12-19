"""K36 — predimensionare independentă, exclusiv offline, SI, Python ≥3.10 fără pachete.
Referințe de catalog, ipoteze și limite: README.md + Registru.md. NU comandă piese/ieșiri.
"""
import csv, json, math as m
from collections import Counter
from pathlib import Path
D=Path(__file__).resolve().parent
P=D.parent
G=9.81; R=.03075; PI=m.pi; Jmotor=5.9e-5; Jred=2e-5; eta=.96
# Geometrie [nr. benzi, lățime unitară, distanță Y, înălțime, deschidere rulmenți, nr. role]
Acentres=[350,404,458,538,592,646,700,754,808,862,942,996,1050]
geo={'A':(13,.051,2.6665,.1835,.856,4),'A15':(15,.051,2.6665,.1835,.856,4),'B':(9,.051,.7365,.1835,.856,4),'C':(1,.440,3.305,0,.626,2)}
# mu pat, presiune normală locală F1 [N], rezistență de proces suplim. [N], sarcină presoare [N], mu tambur
cases={'baza':(.15,100,10,25,.15),'greu':(.25,250,30,50,.10),'aderent':(.25,250,30,50,.35),'liber':(.12,0,0,0,.15)}

def table(name,rows):
    assert rows and all(list(i)==list(rows[0]) for i in rows)
    with (D/name).open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,delimiter=';',lineterminator='\n');w.writerow(rows[0]);
        for row in rows:
            assert all(m.isfinite(v) for v in row.values() if isinstance(v,float))
            w.writerow([round(v,7) if isinstance(v,float) else v for v in row.values()])

def body(spec):
    # piese cilindrice (cant, Øext [mm], Øint, lungime, densitate kg/m³)
    mass=J=0.
    for n,d,b,l,rho in spec:
        mi=n*rho*PI/4*(d*d-b*b)*l/1e9;mass+=mi;J+=mi*(d*d+b*b)/8e6
    return mass,J

def properties(k):
    n,b,y,h,L,num=geo[k]; lower=k=='C'; w=n*b
    length=2*(y+h)+2*PI*R
    if lower:
        parts=[(1,60,54,460,7850),(2,54,26,16,7850),(1,26,0,612,7850),(2,20,0,22,7850)]
        ext=[(1,18,0,62,7850)]
        # două presoare și două role de retur, convertite separat la masă liniară
        passive=2*body([(1,58,54,436,2700),(1,62,58,436,1200),(2,54,25,14,2700)])[1]/.031**2
        passive+=2*body([(1,40,36,436,2700),(2,36,25,14,2700)])[1]/.020**2
    else:
        parts=[(1,60,54,816,2700),(2,54,0,23,7850),(2,25,0,14,7850),(2,20,0,12,7850)]
        ext=[(1,18,0,119,7850)]
        passive=body([(1,60,56,350,2700),(1,62,60,350,1200),(2,56,28,18,2700)])[1]/.031**2
    mass,J=body(parts); me,Je=body(ext); belts=1.6*w*length
    return dict(axa=k,n_benzi=n,lat_unit_mm=1000*b,L_mont_mm=1000*length,masa_benzi_kg=belts,
                masa_tambur_motrice_kg=mass+me,masa_tambur_liber_kg=mass,J_tamburi_kgm2=num*J+Je,
                m_eq_pasive_kg=passive,m_eq_fara_prosop_kg=belts+(num*J+Je)/R**2+passive,
                infasurare_grade=180 if lower else 90,deschidere_mm=L*1000)

def belt(k,eps):
    q=properties(k); n,b,*_=geo[k]; w=1000*n*b; L=q['L_mont_mm'];l0=L/(1+.01*eps)
    st=8.5*w*eps;rel=6*w*eps;th=m.radians(q['infasurare_grade'])
    service=18 if k in ('C','A') else 10
    return dict(axa=k,alungire_proc=eps,L_mont_mm=L,L0_teoretic_mm=l0,reglaj_ax_mm=(L-l0)/2,
                retragere_service_mm=service,ramas_service_mm=service-(L-l0)/2,
                T_static_N=st,T_relaxat_N=rel,T_relaxat_unitar_N=rel/n,
                Fcap_mu010_N=2*rel*m.tanh(.10*th/2),Fcap_mu015_N=2*rel*m.tanh(.15*th/2),Fcap_mu035_N=2*rel*m.tanh(.35*th/2))

def calc(k,v,a,c='baza',W=700,gsm=600,i=10,process=True):
    # Viteză inițială/limită [m/s], accelerație [m/s²], algebrice. Consistent pentru v=0 la pornire.
    n,b,y,h,L,num=geo[k];p=properties(k);mu,nip,aux,press,mud=cases[c]
    if not process: nip=0
    if k=='C':nip=0; press*=2
    towel=W*({500:900,700:1400}[W])*gsm/1e9 if c!='liber' else 0
    Me=p['m_eq_fara_prosop_kg']+towel; w=n*b
    # Greutatea ramurii sus + retur (patine A/B; C are role), sarcina suplimentară normală și pierderi de lagăr estimative.
    fs=mu*(G*(towel+w*1.6*y*(1 if k=='C' else 2))+nip+press)+aux+2*num*.012/R
    s=1 if (v if v!=0 else a)>0 else -1
    f=fs*s+Me*a; torque=f*R; alpha=a/R
    tm=torque/i/(eta if torque*s>=0 else 1/eta)+(Jmotor+Jred)*i*alpha
    cap=2*6*w*1000*.30*m.tanh(mud*m.radians(p['infasurare_grade'])/2)
    return dict(m_prosop_kg=towel,m_eq_kg=Me,F_permanent_N=fs,F_inertie_N=Me*a,F_cerut_N=f,F_aderenta_N=cap,
          rezerv_aderenta=cap/max(.0001,abs(f)),M_tambur_Nm=torque,M_motor_Nm=tm,P_tambur_W=f*v,
          P_motor_mec_W=tm*i*v/R,E_cin_J=.5*(Me+(Jmotor+Jred)*i**2/R**2)*v*v,
          raport_J_sarcina_rotor=(Me*R**2/i**2+Jred)/Jmotor)

def beam(k,eps,relaxed):
    # Corp liber al tamburului. Reacțiuni pe lagăre; anvelopă vectorială majorată liniar cu greutatea, fără alte sarcini laterale.
    n,b,y,h,L,num=geo[k]; p=properties(k); W=p['masa_tambur_motrice_kg']*G
    T=belt(k,eps)['T_relaxat_N' if relaxed else 'T_static_N'];
    df=abs(calc(k,.9,2.5,'greu')['F_cerut_N']);Rforce=m.hypot(T+df/2,T-df/2) if k!='C' else 2*T
    # încărcare simetrică pe lățime, inclusiv greutatea repartizată echivalent. Integrăm numai jumătatea stângă.
    xc=[(x-700)*.001 for x in Acentres] if k=='A' else [.054*(j-(n-1)/2) for j in range(n)]
    assert len(xc)==n and abs(sum(xc))<1e-8
    strips=[(L/2+x-b/2,b,Rforce/n) for x in xc]+[(0,L,W)]
    reac=(Rforce+W)/2
    def moment(x):return reac*x-sum(f/2/u*(max(0,x-z)**2-max(0,x-z-u)**2) for z,u,f in strips)
    def sec(d,b=0):return PI/64*(d**4-b**4)
    # Manta C prin butuci, fără credit de rigiditate compusă: forță transmisă la mijlocul fiecărui butuc, arbore Ø26 încovoiat între aceștia.
    def EI(x):
        if k=='C':return 210e9*sec(.020 if x<.007 else .026)
        if x<.006:return 210e9*sec(.020)
        if x<.020:return 210e9*sec(.025)
        return 70e9*sec(.060,.054)
    dx=.00025;delta=rot=bend=0.;Mmax=moment(L/2);sigma=0
    for j in range(round(.5*L/dx)):
        x=(j+.5)*dx
        if k=='C':
            # 91 mm între lagăr și mijlocul butucului, moment constant în fusul central.
            lever=.091;ms=reac*min(x,lever); mc=moment(x)-ms if x>lever else 0
            rot+=ms/EI(x)*dx;delta+=min(x,lever)*ms/EI(x)*dx
            bend+=max(0,x-lever)*max(0,mc)/(210e9*sec(.060,.054))*dx
            sigma=max(sigma,ms*(.010 if x<.007 else .013)/(EI(x)/210e9),max(0,mc)*.03/sec(.06,.054))
        else:
            ms=moment(x);rot+=ms/EI(x)*dx;delta+=x*ms/EI(x)*dx
            sigma=max(sigma,ms*(.010 if x<.006 else .0125 if x<.020 else .03)/(EI(x)/(210e9 if x<.020 else 70e9)))
    # eforturi suplimentare ipotetice: masă suspendată 4 kg la 90 mm și 89 mm la brațul de reacție (A/B).
    M=abs(calc(k,.9,2.5,'greu')['M_tambur_Nm']); Fanti=M/.089 if k!='C' else 0
    Fext=4*G+Fanti if k!='C' else 0;Fmax=reac+Fext*(1+.09/L)
    sigma18=32*(Fext*.09)/(PI*.018**3)/1e6; tau=16*M/(PI*.018**3)/1e6
    return dict(axa=k,eps_proc=eps,stare='relaxat' if relaxed else 'montaj',T_pe_ramura_N=T,
          F_rad_banda_N=Rforce,F_pe_lagar_N=reac,M_inc_max_ansamblu_Nm=Mmax,sageata_total_mm=1000*(delta+bend),
          sageata_manta_intre_butuci_C_mm=1000*bend,panta_reazem_mrad=1000*rot,sigma_inc_nom_MPa=sigma/1e6,
          F_brat_reactie_N=Fanti,F_lagar_ext_brat_N=Fmax,sigma_inc_D18_ext_MPa=sigma18,tau_D18_MPa=tau,
          von_Mises_D18_ext_MPa=m.hypot(sigma18,m.sqrt(3)*tau),C_min_20000h_186rpm_kN=Fmax*(60*186*20000/1e6)**(1/3)/1000)

def cycle(plan,k,case,gsm):
    dt_run=sumtm=summo=work=reg=top=pk=p2=starts=rev=0; s=0;crit='';rows=[]
    for phase in plan['phases']:
        for seg in phase['keys']:
            tag='A' if k=='A15' else k
            dt=seg['t1']-seg['t0'];v=seg['v0'].get(tag,0)/1000;a=seg['a'].get(tag,0)/1000;vf=v+a*dt
            if abs(v)+abs(a)<1e-8:continue
            vs=(v+vf)/2; assert v*vf>=-1e-7
            q=calc(k,vs,a,case,plan['W'],gsm,process=phase['group'] in ('F1','F2','predare','direct'))
            if abs(v)<1e-7:starts+=1
            if s*vs<0:rev+=1
            s=m.copysign(1,vs);dt_run+=dt
            x=q['M_motor_Nm'];y=q['M_tambur_Nm'];w=q['P_motor_mec_W']*dt
            if abs(x)>pk:pk=abs(x);crit=phase['phase']
            p2=max(p2,abs(y));top=max(top,abs(v),abs(vf));sumtm+=x*x*dt;summo+=y*y*dt
            reg-=min(0,w);work+=max(0,w)
            rows.append(dict(W=plan['W'],axa=k,faza=phase['phase'],t0=seg['t0'],t1=seg['t1'],v0_mm_s=v*1000,v1_mm_s=vf*1000,
                         a_mm_s2=a*1000,M_arbore_Nm=y,M_motor_i10_Nm=x,lucru_mec_motor_J=w))
    t=plan['duration']; assert 0<dt_run<=t
    return dict(W=plan['W'],gsm=gsm,axa=k,caz=case,T_ciclu=t,t_activ=dt_run,porniri=starts,inversari=rev,
            M2_max_Nm=p2,M2_RMS_Nm=m.sqrt(summo/t),M1_max_Nm=pk,M1_RMS_Nm=m.sqrt(sumtm/t),M1_RMS_activ_Nm=m.sqrt(sumtm/dt_run),
            faza_critica=crit,v_max_m_s=top,lucru_mec_poz_J=work,lucru_mec_neg_abs_J=reg),rows

def air():
    rows=[]
    for code,n,d,s,v in [('F1_MGPM',25,10,140,.4),('B_ADN',40,12,24,.08)]:
        for p in (1,2,4,6):
            a=PI*n*n/4;ar=a-PI*d*d/4
            rows.append(dict(actuator=code,p_rel_bar=p,D_piston_mm=n,D_tija_mm=d,cursa_utila_mm=s,v_max_m_s=v,F_avans_N=a*p/10,F_retragere_N=ar*p/10,
                   consum_NL_ciclu_ideal=(a+ar)*s*1e-6*(1+p/1.01325),Q_avans_NL_min_ideal=60*a*v*.001*(1+p/1.01325),
                   Q_retragere_NL_min_ideal=60*ar*v*.001*(1+p/1.01325)))
    assert round(rows[-1]['F_retragere_N'])==686  # Festo ADN Ø40 standard, tija Ø12, nu S1
    table('Cilindri.csv',rows)
    jets=[]; duo=[]
    for p in (1,2,3,4,6):
        A=23*PI*(.0012/2)**2; P=101325+p*1e5; T=293.15;gamma=1.4; r=287.05; rhoN=101325/(r*273.15)
        assert 101325/P<(2/(1+gamma))**(gamma/(gamma-1))
        mdot=.70*A*P*m.sqrt(gamma/(r*T))*(2/(gamma+1))**((gamma+1)/(2*(gamma-1)))
        Q=mdot*60000/rhoN
        jets.append(dict(p_tub_rel_bar=p,N=23,A_mm2=1e6*A,kg_s=mdot,Q_NL_min_ideal=Q,impuls_100ms_NL=Q/600))
        q2=Q*32*1.5**2/(23*1.2**2)
        duo.append(dict(p_tub_rel_bar=p,N_pe_tub=32,A_mm2=32*PI*1.5**2/4,Q_NL_min_pe_tub=q2,S_160ms_NL=q2*.16/60,D_220ms_NL=q2*.22/60))
    table('Jet_J40.csv',jets);table('Jet_DUO.csv',duo)

def main():
    def records(path):
        with path.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter=';'))
    plan=json.loads((P/'Control/cicluri.json').read_text(encoding='utf8'))
    assert set(plan)=={'W500','W700'}
    modelc=json.loads((P/'F2/interfata.json').read_text(encoding='utf8'))
    assert modelc['C']['X']==[480,920] and modelc['C']['D']==60 and modelc['C']['t']==1.5
    assert modelc['C']['reglaj_nas_Y_mm']==[-6,6] and modelc['C']['destindere_numai_service_Y_mm']==[6,18]
    assert modelc['J40']['duze']==23
    assert modelc['C']['axe_YZ']==[[95,518.5],[3400,518.5]]
    rows=[r for module in ('Transport','F2','F1') for r in records(P/module/'piese.csv')];codes=Counter(r['cod'] for r in rows)
    for ref,n in [('NSK 6004DDUCM',16),('NSK 6001DDUCM',12),('SKF 6204-2RSH',4)]:
        assert codes[ref]==n,(ref,n,codes[ref])
    io=Counter()
    for row in records(P/'Control/io.csv'):io[row['tip']]+=int(row['nr'])
    sourceAB=records(P/'K36/AB.csv')
    assert [int(r['observatii'].rsplit('X',1)[1].strip('. ')) for r in sourceAB if r['id'].startswith('A_Banda_')]==Acentres
    assert sum(r['id'].startswith('B_Banda_') for r in sourceAB)==9
    assert sum(r['id'].startswith('A_Banda_') for r in rows)==15
    assert sum('32 ieșiri' in r['observatii'] for r in records(P/'K36/DUO.csv'))==2
    assert [io[typ] for typ in ('DI','DO','AI','AO','HSC','BUS')]==[26,8,4,1,3,6]
    print('I/O:',io)
    table('Bucle.csv',[properties(k) for k in geo]);table('Tensionare.csv',[belt(k,e) for k in geo for e in (.3,.5)])
    table('Arbori.csv',[beam(k,e,r) for k in geo for e in (.3,.5) for r in (False,True)])
    duty=[];seq=[];envelope=[]
    for c in cases:
        for w in (500,700):
            for gsm in (500,600):
                for k in geo:
                    q,r=cycle(plan['W'+str(w)],k,c,gsm);duty.append(q)
                    if c=='baza' and gsm==600:seq+=r
                    for v,a in [(.4,1),(.6,1.5),(.9,2.5)]:
                        for i in (8,10):
                            q=calc(k,v,a,c,w,gsm,i);br=calc(k,v,-a,c,w,gsm,i)
                            envelope.append(dict(axa=k,caz=c,W=w,gsm=gsm,v_m_s=v,a_m_s2=a,raport=i,
                              n2_rpm=30*v/PI/R,n1_rpm=i*30*v/PI/R,t_pornire_s=v/a,t_inv_fara_pauza_s=2*v/a,
                              d_stop_40ms_mm=1000*(.04*v+v*v/(2*a)),**q,M_franare_arbore_Nm=br['M_tambur_Nm'],
                              M_franare_motor_Nm=br['M_motor_Nm'],M_arbore_marja_1_5=1.5*q['M_tambur_Nm']))
    assert all(q['inversari']==(1 if q['axa']=='B' or (q['axa']=='C' and q['W']==700) else 0) for q in duty)
    table('Cicluri.csv',duty);table('Tronsoane.csv',seq);table('Sensibilitate.csv',envelope);air()
    assert abs(properties('A')['L_mont_mm']-5893.208)<.01
    assert abs(properties('B')['L_mont_mm']-2033.208)<.01
    assert abs(properties('C')['L_mont_mm']-6803.208)<.01
    assert len(duty)==64 and len(envelope)==384
    # Vârf de desprindere, cuplaj opțional BOS II 28: inerție supraestimată cu inele concentrice la raza maximă.
    out=[]
    for k in geo:
        for mu in (.25,.35,.50):
            for a in (1.5,2.5):
                n,b,y,h,L,num=geo[k]; base=calc(k,.6,a,'greu')
                normal=G*(.588+n*b*1.6*y*(1 if k=='C' else 2))+(100 if k=='C' else 300)
                f=base['F_cerut_N']+(mu-.25)*normal
                Jc=(.380*2+.070)*(.067/2)**2
                T2=R*f+Jc*a/R;T1=T2/(10*eta)+(Jred+Jmotor)*10*a/R
                z=9 if k in ('A','A15') else n
                cap=base['F_aderenta_N'];x=cap*z/n
                assert 0<f<z*2*6*b*1000*.30
                mucrit=2*m.atanh(f/(z*2*6*b*1000*.30))/m.radians(properties(k)['infasurare_grade'])
                out.append(dict(axa=k,mu_start=mu,a_m_s2=a,N_pat_N=normal,F_start_N=f,
                           cap_010_N=cap,efective=z,cap_010_central_N=x,mu_tambur_min_central=mucrit,
                           M2_cu_BOS_limita_Nm=T2,M1_cu_BOS_limita_Nm=T1,M2_marja_1_5_Nm=T2*1.5,
                           M1_marja_1_5_Nm=T1*1.5,F_tangential_pana_D18_N=T2/.009))
    table('Pornire.csv',out)
    print('OK',len(duty),'cicluri/axe,',len(seq),'tronsoane în mișcare,',len(envelope),'puncte de calcul.')

if __name__=='__main__':main()
