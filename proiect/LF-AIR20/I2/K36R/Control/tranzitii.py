"""Două teste-limită independente de desenul textilului. Niciun semnal către hardware."""
from flux import RD, D, R, M, table, base, press, sqrt, sin, cos, tan, alpha, release31
import math
if not __debug__:raise RuntimeError('Sunt necesare aserțiunile')
# 1. Tiv la A->B înainte de inserție. Punct fără rigiditate, fără reacțiuni după tangenta superioară A.
# Modelul nu determină traiectoria reală; arată efectul poziției casetei asupra ferestrei de captare.
a,b=(M['AB'][s]['segments'][1] for s in 'AB'); assert (a['T'],b['T'])==(2,1)
r=a['R']+1.5;assert a['R']==b['R'] and a['Z']==b['Z']==950-r
rows=[]; jobs=RD(D/'cicluri.json')
for w in (500,700):
    for near in (0,20):
        j=release31(base.plan(base.LOT[w],near=near));p={z['phase']:z for z in j['phases']}
        k=p['TRANSFER']['keys'][1];v=k['v0']['A'];assert k['v0']['B']==v and k['q0']['b']==near and p['INSERTIE']['q0']['b']==0
        d=b['Y']-a['Y']-near-r;z=r-9810*(d/v)**2/2
        first=-105+k['q0']['A'];last=first+(k['t1']-k['t0'])*v
        assert first<a['Y']<b['Y']-near<last and v*v/r>9810
        assert (z>0)==(near==20)
        err=0
        for ph,t,q,u in base.frames(j):
            if ph['phase']=='REDESCHIDE':err=max(err,abs(u['B']-u['b']))
        assert err<1.e-6
        rows.append(dict(W=w,b_mm=near,rost_minim_mm=d-r,distanta_orizontala_mm=d,v_mm_s=v,t_ms=1000*d/v,cadere_libera_mm=r-z,cota_relativa_la_ecuator_B_mm=z,v_limita_ideala_mm_s=d/sqrt(2*r/9810),intarziere_secventa_s=j['duration']-jobs['W'+str(w)]['duration'],eroare_nominala_compensare_B_mm_s=err))
table('TrecereAB.csv',rows)
# 2. Retur gravitațional la 32 pe sfârșitul tronsonului t6 de pe C. Mișcare în -Y după indexare.
x=M['C']['32'];P=x['pivot_YZ'][0];r=x['R_ext'];assert (P,r,x['semn_osc_X'])==(3138,21.8,-1)
case=RD(R/'C/Verificari.json')['cursa']['32'];m=case['masa_caseta_kg'];G=case['N_min_max'][0]
j=jobs['W700'];H=j['t6'];L=180;rows=[]
ph=next(z for z in j['phases'] if z['phase']=='ELIBEREAZA');s0=ph['q0']['r'];v=ph['keys'][0]['v0']['r']
assert v==300 and abs(ph['q0']['i']-350)<1e-8
for i in range(1001):
    t=i*alpha/1000;d=r*sin(t);h=H-r*(1-cos(t));z=h-28;f=sqrt(L**2-z*z)
    s=3150-P+f+d;p=tan(t);q=1/(r*cos(t)**3);ds=1+z*p/f;dds=-L**2*p*p/f**3+z*q/f
    assert s0<s<ph['q1']['r']
    ht=-p*v/ds;htt=(-q*ds+p*dds)*v*v/ds**3;force=-m*(L/f)**2*(htt+z*ht*ht/(f*f))/1000
    def check(u):return press('32',[(2800-u,3150-u,H),(2800-u,2800-u+min(350,u),j['t12'])])[0]
    assert abs(check(s)-h)<2e-6
    if i in (100,450,850):
        dt=.00002;assert abs((check(s+v*dt)+check(s-v*dt)-2*check(s))/dt**2-htt)<10
    rows.append(dict(theta_grade=math.degrees(t),s_mm=s,t_s=ph['t0']+(s-s0)/v,h_mm=h,dh_mm_s=ht,ddh_mm_s2=htt,F_caseta_N=force,G_mecanism_N=G,rezerva_N=G-force))
worst=max(rows,key=lambda x:x['F_caseta_N']);assert worst['rezerva_N']>0;print(worst)
table('Revenire32.csv',[worst]+[x for x in rows[::10] if x is not worst])
