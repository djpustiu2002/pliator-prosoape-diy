"""Triere locală, ipoteze explicite. Fără credit de aderență din contribuția gravitației."""
from pathlib import Path
from math import *
import json,hashlib
from traseu import *
D=Path(__file__).resolve().parent
T0=30.;e=.003;EA=T0/e;r=.03075;g=9.81;rho=1.8;v=.6
ans=dict(sha256=hashlib.sha256((D/'AB.step').read_bytes()).hexdigest(),ipoteze=dict(T0_N=T0,alungire=e,k_1_procent_N_mm=EA*.01/51,masa_kg_m2=rho,prosop_kg=.588,raport=8,eta=.80,diametru_neutru_mm=61.5,mu_textil=.3),rpm=v*60/(2*pi*r))
# 5 mantale Ø60/54×816 Al, 10 fusuri majorate cu Ø54×23 și Ø25×30; accesorii ca 2 kg echivalenți
J=5*pi*.816*2700*(.030**4-.027**4)/2+10*pi*7850*(.027**4*.023+.0125**4*.030)/2
for k in 'AB':
    p=parcours(k);n=len(LANE[k]);L=p['L_mm'];m=L/1000*.051*n*rho;me=m+.588+J/r**2+2
    a=dict(m_benzi_kg=m,m_echiv_kg=me,L_de_repaus_mm=L/(1+e),scenarii={},reglaj={});ans[k]=a
    for t in [-3,0,3,SERVICE[k]]:
        current=parcours(k,t);a['reglaj'][t]={'L':current['L_mm'],'T_pe_banda_N':max(0,EA*(current['L_mm']/a['L_de_repaus_mm']-1)),'joc_service_mm':max(0,a['L_de_repaus_mm']-current['L_mm'])}
    beta=abs(parcours(k,-3)['segments'][0]['delta'])
    for tag,mus,mud,Nextra,Fextra,acc in [('mediu',.28,.25,40,25,1.5),('sever',.5,.15,80,60,2.5)]:
        F=mus*((m+.588)*g+Nextra)+Fextra+me*acc;cap=2*n*T0*tanh(mud*beta/2);q=F*r
        tight=n*T0+F/2;slack=n*T0-F/2;rad=hypot(tight-slack*cos(beta),slack*sin(beta))
        I=pi*(60**4-54**4)/64;defl=(rad+25)*856**3/(48*69000*I)
        a['scenarii'][tag]=dict(F_N=F,C_N=cap,rezerva_N=cap-F,M2_Nm=q,P_la_06_W=F*.6/.80,radiala_N=rad,sageata_indicativa_tub_mm=defl,T_ramura_slaba_N=slack/n,rezerva_9_piste=cap*9/n-F)
    Y=sorted([p['segments'][3]['Y'],p['segments'][4]['Y'],*COMB[k]])
    dmax=max(b-a for a,b in zip(Y,Y[1:]));a['pas_max_mm']=dmax
    a['sageata_sub_coarda_dupa_reazem_mm']=.051*rho*g/1000*dmax**2/(8*T0)
    a['sageata_fara_ghid_mm']=.051*rho*g/1000*(Y[-1]-Y[0])**2/(8*T0)
    for item in p['segments']:
        a['reactie_initiala_T'+str(item['T'])+'_N']=2*n*T0*sin(abs(item['delta'])/2)
# Ramura verticală: deformare punctiformă în centru (cordon, nu contact FEM); capetele rămân rigide.
ans['verticala']=[]
for g0 in [10,12,16,20]:
    for th in [8,10,16,20,28]:
        dx=max(0,(th-g0)/2);dl=hypot(183.5,2*dx)-183.5
        entry=dict(g=g0,b=34-g0,grosime=th,abatere_pe_fata=dx,plus_lungime=dl,comprimare_la_nip_necesara_mm=2*dx)
        total=0
        for k in 'AB':
            TT=T0+EA*dl/ans[k]['L_de_repaus_mm'];force=2*TT*dx/hypot(91.75,dx)
            entry[k]=dict(T=TT,Q_N_pe_banda=force);total+=force
        entry['aderenta_3_piste_N']=.3*3*total;entry['aderenta_5_piste_N']=.3*5*total
        ans['verticala'].append(entry)
(D/'efort.json').write_text(json.dumps(ans,ensure_ascii=False,indent=2)+'\n')
for k in 'AB':print(k,ans[k]);
for row in ans['verticala'][:5]:print(row)
