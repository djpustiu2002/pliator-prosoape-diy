"""Sensibilități P11. Calcul de forțe, poziții și timpi. Nu este model PLC sau textil."""
import csv,json,math,hashlib,sys
from pathlib import Path
from math import radians,atanh,tanh,sin,cos
D=Path(__file__).resolve().parent;K=D.parent
sys.path.insert(0,str(K.parent/'Control'))
import k36
read=lambda p:json.loads((K/p).read_text())
def table(n,rs):
    with (D/n).open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rs[0],delimiter=';',lineterminator='\n');w.writeheader()
        for r in rs:w.writerow({k:round(v,6) if isinstance(v,float)else v for k,v in r.items()})
R={'tip':'Calcule ipotetice, mm/s, mm, N; nu măsurări. Pragul 1,25 este o țintă propusă.'}
a=read('AB/efort.json');g=read('AB/control.json');e=read('E/miscare.json');lf=read('Interfete.json');lot=read('Control/cicluri.json');t=30
for z,n in [('A',13),('B',9)]:
    beta=radians(min(q['contact_drive_deg']for q in g[z]['reglaj']));u=a[z]['scenarii']['sever'];F=u['F_N'];cap=2*n*t*tanh(.15*beta/2);assert abs(u['C_N']-cap)<1e-4
    R[z]=dict(beta_rad=beta,T_N=t,mu=.15,F_sever=F,capacitate=cap,deficit=F-cap,deficit_acc_1_5=F-a[z]['m_echiv_kg']-cap,deficit_fara_acc=F-2.5*a[z]['m_echiv_kg']-cap,mu_min=2*atanh(F/(2*n*t))/beta,mu_la_125=2*atanh(1.25*F/(2*n*t))/beta,T_daca_mu_015=F*t/cap,mu_125_pe_9_piste=2*atanh(1.25*F/(18*t))/beta)
y0,y1=e['axe_y'];y=e['senzori_y']['prezenta'];yg=e['senzori_y']['garda'];q=1.8*.051*9.81/1000
R['E']=dict(sageata_libera=q*(y1-y0)**2/(8*t),sageata_la_650=q*650**2/(8*t),cursa_din_repaus_la_03=e['L']*(1-1/1.003)/2,alungire_max_destindere=20/(e['L']-20),front_admis_inainte_garda=yg-y)
rows=[];samples=[];guard=[]
for w in (500,700):
    j=lot['W'+str(w)];p={a['phase']:a for a in j['phases']};c=k36.LOT[w];m=min(lf['LF'+str(w)]['rezerva_LF_Y']);L=j['L']
    for offset in (0,10,15,16,40,66):
        for yaw in (0,1,2,3):
            a=radians(yaw);proj=(L*cos(a)+w*sin(a))/2
            # Reper pe cele două tranziții ale aceleiași bariere. Caz ideal: dreptunghi, fără patinare.
            on=yg-y-offset;off=on+2*proj;aim=(on+off)/2+1305-yg
            ebrake=off+115-yg;abrake=aim-500**2/(2*1500);reserve=m-(off-on-L)/2
            assert 0<on<off<ebrake<abrake and abs(y+offset-proj+aim-1305)<1e-7
            assert abs(y+offset-2*proj+ebrake-115)<1.e-7
            # Offset dat la colțul cel mai avansat. Δt=40 ms scenariu, nu latență măsurată.
            tau=k36.Speeds().tau; lead=tau*500;assert off<ebrake-lead<abrake-lead and ebrake+500**2/(2*1500)<abrake
            guard.append(dict(W=w,eroare_extremitate_Y_mm=offset,unghi_grade=yaw,encoder_intrare=on,encoder_iesire=off,comanda_E_cu_40ms=ebrake-lead,frana_E=ebrake,comanda_A_cu_40ms=abrake-lead,frana_A=abrake,centru_LF_la_encoder=aim,rezerva_dupa_corectie=reserve,acceptare_cu_buget_5mm=int(reserve>=5)))
            for correction in (False,True):
                # Se elimină numai eroarea centrului la corecția ideală, nu și înclinarea.
                center=0 if correction else offset-(proj-L/2)
                loss=proj-L/2+abs(center)
                stop=aim if correction else 1305-y+L/2
                assert abs(min(y+offset+stop-2*proj-590,2020-y-offset-stop)-(m-loss))<1.e-7
                rows.append(dict(W=w,eroare_extremitate_Y_mm=offset,unghi_grade=yaw,recentrare_ideala=int(correction),abatere_centru_mm=center,rezerva_Y_mm=m-loss,in_fereastra=int(loss<=m+1e-9)))
    for seam in [0,1,2,3,4]:
        for rebound in [c.t6,c.free6-4,c.free6]:
            from dataclasses import replace
            d=replace(c,seam=seam,free6=rebound).screen()
            samples.append(dict(W=w,tiv_suplimentar=seam,revenire_libera=rebound,**d))
    with (D/f'Trasa{w}.csv').open() as f:data=list(csv.DictReader(f,delimiter=';'))
    drift={};lift={}
    for k in ('31','32'):
        for field,target in [('Y',drift),('h',lift)]:
            dd=[(float(b[field+k])-float(a[field+k]))/(float(b['s'])-float(a['s'])) for a,b in zip(data,data[1:]) if float(b['s'])>float(a['s'])]
            target[k]=max(map(abs,dd))
    same=[a for a in data if float(a['h31'])>0 and float(a['h32'])>0]
    bpre=c.screen()['b_pre'];R[w]=dict(marja_LF=m,deplasare_40_fara_corectie=m-40,timp_echivalent_la_500_mm_s=m/500,rost_imediat_dupa_lama=34-bpre,exces_revenire=c.free6-(34-bpre),rezerva_A_in_preprindere=15-c.t3,urmarire_s=p['URMARIRE']['t1']-p['URMARIRE']['t0'],max_abs_Ydot_mm_s=drift,max_abs_hdot_mm_s=lift,ambele_s=[same[0]['s'],same[-1]['s']] if same else [],rezerva_coada_dupa_LF_la_centrare=2810-L/2-2020)
    assert 2810-L/2>2020 and c.free6>34-bpre and j['starts'][1]>p['DESCHIDE']['t1']
table('Centrare.csv',rows);table('Grosimi.csv',samples);table('Reper_garda.csv',guard)
(D/'Limite.json').write_text(json.dumps(R,indent=2,ensure_ascii=False)+'\n');print(R)
