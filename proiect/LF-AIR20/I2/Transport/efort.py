"""Triere inginerească, fără valoare de selecție. Toate datele care nu provin din STEP sunt ipoteze.
Se execută după verifica.py. Se folosesc mase din volumele exportului, nu din gabaritul plin al motorului.
"""
import math,json,os,sys,csv,hashlib
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1';sys.dont_write_bytecode=True
import build123d as b
D=Path(__file__).resolve().parent;FILE=D/'AB.step';R=json.loads((D/'control.json').read_text())
assert R['sha256']==hashlib.sha256(FILE.read_bytes()).hexdigest()
P={s.label:s for s in b.import_step(FILE).children}
rows={r['id']:r for r in csv.DictReader((D/'piese.csv').open(encoding='utf8'),delimiter=';')}
pi=math.pi;g=9.81;R0=.03075;E=69000.;T0=20.;ratio=8;eta=.80;Jrot=.0001;acc=1.50
rho={'Al':2700,'C45':7850,'S235':7850,'oțel':7850,'8.8':7850,'POM':1400,'bronz':8800,'textil / PU':1200}
def mass(s):
    if s.label.endswith('_Motor_rezerva'):return 5.5
    if s.label.endswith('_Rulment'):return .068
    if s.label.endswith('_Cilindru_rezerva'):return .65
    return s.volume*rho[rows[s.label]['material']]*1e-9
M={n:mass(s) for n,s in P.items()}
def m(k,tail=''):return sum(v for n,v in M.items() if n.startswith(k+'_') and n.endswith(tail))
result=dict(STEP=R['sha256'],ipoteze=dict(T0_N_pe_banda=T0,raport=ratio,randament=eta,J_rotor_kgm2=Jrot,acc_m_s2=acc,motor_kg=5.5,prosop_kg=.588,banda_kg_m2=1.8,regim='Efort pe întreaga buclă, motor pe tamburul inferior exterior. Sensul B se inversează prin zero.'),rpm={})
for v in (160,240,300,500,600,1000):
    r=.001*v*60/(pi*.0615);result['rpm'][v]={'tambur':r,'motor':r*ratio}
def defl(I,L,F):return F*L**3/(48*E*I)
for k in ('A','B'):
    n=R[k]['n'];l=R[k]['L_neutra']*.001;ml=n*l*.051*1.8
    J=m(k,'_Tambur')*(.030**2+.027**2)/2+m(k,'_Fus')*.027**2+m(k,'_Rulment')*.021**2
    me=ml+J/R0**2+.588+2  # 2 kg pentru accesorii, prinderi rotative etc.
    pit=199 if k=='A' else 158;pitch=746.5 if k=='A' else 511.5
    I=pi*(60**4-54**4)/64; I2=(25*30**3-21*26**3)/12
    Iy=1000*2.5**3/12
    q=9.81*(.0025*2700+1.8)+50 # N/m², greutate + 50 Pa uniform
    ans=dict(masa_modul_kg=m(k),masa_benzi_kg=ml,masa_tamburi_kg=m(k,'_Tambur'),J_majorat_kgm2=J,masa_echiv_kg=me,
        sageata_retur_mm=(.051*1.8*9.81/1000)*pitch**2/(8*T0),
        sageata_pat_mm=5*(q*.001)*pit**4/(384*E*Iy),
        sageata_traversa_mm=5*(q*pit*1.e-6+9.81*(25*30-21*26)*2.7e-6)*824**4/(384*E*I2),
        scenarii={})
    for tag,mus,muk,mud,app,parasite in [('mediu',.28,.20,.25,40,25),('sever',.50,.35,.15,80,60)]:
        N=(ml+.588)*g+app
        F=mus*N+parasite+me*acc;F0=muk*N+parasite
        fall=2*n*T0*math.tanh(mud*pi/4)
        tq=F*R0;tm=tq/(eta*ratio)+Jrot*ratio*acc/R0
        brake=me*R0*acc/(eta*ratio)+Jrot*ratio*acc/R0
        radial=math.hypot(n*T0+F/2,n*T0-F/2)
        motor=5.5*g+tq/.089
        reaction=(radial+(m(k,'_Tambur')+m(k,'_Fus'))*g/4)/2+motor*(1+77/856)
        stress=32*motor*77/(pi*18**3);tau=16*tq*1000/(pi*18**3)
        ans['scenarii'][tag]=dict(normal_N=N,F_pornire_N=F,F_mers_N=F0,capacitate_N=fall,rezerva_N=fall-F,
            rezerva_doar_9_benzi_N=fall*9/n-F,mu_min_tambur=4/pi*math.atanh(F/(2*n*T0)),
            cuplu_tambur_Nm=tq,cuplu_motor_Nm=tm,cuplu_frana_motor_inertial_Nm=brake,P_motor_regim_la_06_W=F0*.60/eta,
            P_motor_varf_la_06_W=tm*ratio*.60/R0,energie_oprire_la_06_J=.5*(me+Jrot*(ratio/R0)**2)*.6**2,
            forta_bolt_reactie_N=tq/.089,forta_tangentiala_pana_N=tq/.009,reactie_lagar_motor_N=reaction,incovoiere_D18_nominal_MPa=stress,
            torsiune_D18_nominal_MPa=tau,sageata_tub_sarcina_concentrata_mm=defl(I,856,radial+20))
    result[k]=ans
# Cursă în gol, căi de rulare orizontale, nivelate. Nu recomandă presiune de lucru.
B=m('B');result['deplasare_B']={'masa_kg':B,'G_per_bucsa_N':B*g/4,'inertie_la_08_N':.8*B,
    'frecare_008_N':.08*B*g,'frecare_020_N':.20*B*g,'cilindru_forta_ideala_N_per_bar':pi*40**2/40,
    'retur_ideal_N_per_bar':pi*(40**2-12**2)/40,'cursa_utila_mm':24}
def rnd(v):return {k:rnd(w) for k,w in v.items()} if isinstance(v,dict) else round(v,6) if isinstance(v,float) else v
(D/'efort.json').write_text(json.dumps(rnd(result),ensure_ascii=False,indent=2)+'\n')
