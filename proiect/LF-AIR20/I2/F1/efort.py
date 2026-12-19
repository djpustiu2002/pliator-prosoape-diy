#!/usr/bin/env python3
"""Simulare F1 la nivel de contacte și eforturi. Unități mm, N, kg, s. Fără ieșiri fizice."""
import os,sys,hashlib,csv,json,math
os.environ['OPENBLAS_NUM_THREADS']='1';sys.dont_write_bytecode=True
from math import pi,cos,sin,sqrt,hypot,asin,atan2,degrees
from model import b,D,I,RHO
from verifica import read,save,STEP,sha,delta,yreach,group,A,B,V
G=9.81

def scrie(fname,data):
    with (D/fname).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,delimiter=';',fieldnames=data[0]);w.writeheader()
        for a in data:w.writerow({k:round(v,5) if isinstance(v,float) else v for k,v in a.items()})

def calc(F):
    with (D/'piese.csv').open(encoding='utf-8') as f: B0={r['id']:r for r in csv.DictReader(f,delimiter=';')}
    mass={};deps=[]
    for n,p in F.items():
        r=B0[n];m=.022 if r['cod'].startswith('NSK') else (2.25 if n=='F1_SMC_Corp' else 0) if r['cod'].startswith('SMC') else p.volume*RHO[r['material']]/1e6
        mass[n]=m;deps.append(dict(id=n,grup=group(n) or 'fix',volum_mm3=p.volume,kg=m,baza='întreg cilindru la corp, masă de referință 150' if 'SMC' in r['cod'] else 'NSK catalog' if 'NSK' in r['cod'] else 'volum×densitate'))
    scrie('mase.csv',deps)
    result=dict(step=sha(STEP),total_kg=sum(mass.values()),portal_fara_picioare_talpi_suruburi_kg=sum(v for n,v in mass.items() if not n.startswith(('F1_Picior_','F1_Talpa_','F1_Portal_'))),sarcina_externa_cilindru_kg=sum(v for n,v in mass.items() if group(n)==V),cilindru_0_4_MPa_ideal_N={'avans':.4*pi*25**2/4,'retragere':.4*pi*(25**2-10**2)/4})
    roll=[];N=[]
    for g in [A,B]:
        ID=g[3:5];yp,zp=I[ID]['pivot_YZ'];s=1 if g==A else -1
        P={k:tuple(p.center(b.CenterOf.MASS)) for k,p in F.items() if group(k)==g};m=sum(mass[n] for n in P)
        nr=sum(mass[n] for n in P if n.startswith(g+'rot_') or 'NSK' in n)
        result[ID]={'masa_pe_brate_kg':m,'masa_rotitoare_sup_kg':nr,'inertie_max_kgm2':nr*.031**2,'accelerare_1_5_m_s2_efort_max_inertie_N':nr*1.5,'rpm_600':60*600/(2*pi*31)}
        for h in [0,5,8,10,12,14,15]:
            t=delta(h)*s;d=yreach(h)
            moment=G*sum(mass[k]*s*((y-yp)*cos(t)-(z-zp)*sin(t)) for k,(x,y,z) in P.items())
            f=moment/d;N.append(f)
            slope=(31-h)/sqrt(62*h-h*h) if h else None
            roll.append(dict(linie=ID,h=h,Y=yp+s*d,Z=981+h,unghi_X=degrees(t),N_grav=f,moment_Nmm=moment,tractiune_bruta_mu_025=f*.25,tractiune_bruta_mu_045=f*.45,
                             urcare_treapta_rigida_plusY_N=N[0]/(slope+s*30/140) if h else '',urcare_treapta_rigida_minusY_N=N[0]/(slope-s*30/140) if h else ''))
    scrie('role.csv',roll)
    result['normal_min_max_N']=[min(N),max(N)]
    result['incovoiere_grinzi']={'sageata_superioara_mm_la_250N':250*920**3/(48*210000*((40*80**3-34*74**3)/12)),
        'sageata_tub_rola_mm':max(N)*350**3/(48*69000*pi*(60**4-56**4)/64),
        'sageata_ax_12_mm_sarcina_centrata':max(N)*386**3/(48*210000*pi*12**4/64),
        'sageata_limba_10N_capat_mm':{str(w):10*160**3/(3*69000*(w*4**3/12)) for w in (160,220,320)}}
    save('efort.json',result)
    rows=[];common=json.loads((D.parent/'Control'/'cicluri.json').read_text(encoding='utf-8'))
    for w,L,t3,t6,free6 in [(500,900,8,16,30),(700,1400,10,20,32)]:
        cycle=common['W'+str(w)];assert (cycle['t3'],cycle['t6'])==(t3,t6)
        steps={p['phase']:p['q1'] for p in cycle['phases']}
        assert steps['INSERTIE']['z']==870 and steps['INSERTIE']['b']==0 and steps['DOVADA']['b']==steps['RETRAGERE']['b']==15-t3
        assert steps['RETRAGERE']['z']==1010 and steps['PRINS']['b']==34-t6
        # Lungime comună pe benzi pe zona centrală de lățime W/3−10; nu lățimea desfășurată a tivului.
        g=w/3-10
        both=sum(max(0,min(i*54+25.5,g/2)-max(i*54-25.5,-g/2)) for i in range(-4,5))
        for seam in [0,1,1.5,2,2.5,3,4,6]:
            t=t3+seam;pre=15-t;post=34-(t6+2*seam)
            margins=dict(intrare=15-t,role=15-t,revenire=free6-34+pre,inchidere_max=24-post,continuare=post-pre)
            refused=[k for k,v in margins.items() if v<1]
            Yc=2810-post/2;U=pi/2*(31.5+t/2)
            rows.append(dict(W=w,tiv_supliment_ramura=seam,T3=t,T6=t6+2*seam,T6_revenit_min=free6,b_pre=pre,b_strans=post,rost_pre=34-pre,
                Y_mediana_pre=2810-pre/2,Y_mediana_strans=Yc,dY_C=Yc-2800,aport_pe_ramura=U,
                suprapunere_X=both,acoperire_procente=100*both/g,ambele_role_la_inserare_rezerva=L/2-U-80,
                **margins,F1='RESPINS: '+','.join(refused) if refused else 'numai fereastră F1',patina_h1_2_5='respins' if 5-2.5-seam<1 else 'intră geometric'))
    scrie('ferestre.csv',rows)
    return result
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Fără -O')
    print(calc(read(STEP)))
