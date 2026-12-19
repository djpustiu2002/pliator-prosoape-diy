"""K36R: test cinematic pe loturi omogene. Exclusiv calcule offline, fără ieșiri PLC."""
from pathlib import Path
from math import sqrt, sin, cos, tan, radians, isclose, pi
import sys,csv,json,hashlib
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;R=D.parent
sys.path.insert(0,str(R.parent/'Control'))
import k36 as base
# Refolosim numai generatorul de rampe și testul de grosime. Nu automatul P09.
base.Y0=-105
RD=lambda p:json.loads(p.read_text(encoding='utf8'))
M={k:RD(R/k/'miscare.json') for k in ['E','AB','C']}
assert M['E']['senzori_y']=={'prezenta':-105,'garda':-38} and M['AB']['A']['lanes_X']==M['E']['x']
A=1500.;V=500.;READY=3.; alpha=radians(34.09406924322053)
def table(name,rows):
    with (D/name).open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter=';',lineterminator='\n');w.writeheader();w.writerows(rows)
def t_acc(d):
    return sqrt(2*d/A) if d<=V*V/(2*A) else d/V+V/(2*A)
def feed(job,t,qa):
    # E menține viteza lui A până la coadă pe A la Y115, apoi frânează pe cont propriu.
    dt=t-job['E_brake'];u=min(V/A,max(0,dt));return qa if dt<=0 else job['L']+220+V*u-A*u*u/2

def gap(d):
    # Înălțimea conturului exterior al rampei fără pachet deasupra lui C.
    if d<=21.8*sin(alpha):return 21.8-sqrt(21.8**2-d*d)
    if d<82+7.8*sin(alpha):return d*tan(alpha)-21.8*(1/cos(alpha)-1)
    if d<=89.8:return 60.4-sqrt(max(0,7.8**2-(d-82)**2))
    return 1.e5

def packets(job,q):
    if q['p']<400-1e-6:return []
    l=2800-q['r'];r=l+(q['i'] if job['W']==700 else min(q['r'],job['L']/2));h=job['t6']
    return [(l,r,h)]+([(l,l+min(350,q['r']),job['t12'])] if job['W']==700 and q['r']>1e-7 else [])

def press(k,seg):
    p=M['C'][str(k)];sig=p['semn_osc_X'];h=0
    for _ in range(16):
        y=p['pivot_YZ'][0]+sig*sqrt(180**2-(h-28)**2)
        h1=max([0]+[t-gap(max(a-y,y-b,0)) for a,b,t in seg]);assert 0<=h1<=56
        if abs(h1-h)<1.e-6:return h1,y
        h=h1
    raise ArithmeticError('Nu converge la ridicarea presei')

def admission(present=True,guard_free=True,lf_free=True,clear_f1=True,c_reservation_ok=True,axes_ok=True,enabled=True,format_ok=True,latched=False):
    return all((present,guard_free,lf_free,clear_f1,c_reservation_ok,axes_ok,enabled,format_ok)) and not latched

def fault(stage,e_err=0,mp_err=0,head=True,edge=True,grip=True,release=True,zero=True,entry=True,out=True,energy=True):
    # Martori sintetici. Cele două praguri de viteză sunt ipoteze, nu valori de punere în funcțiune.
    if not energy:return 'RESET_MANUAL'
    checks={'PUNTE':[(head,'FRONT_LIPSA'),(edge,'COADA_LIPSA'),(abs(e_err)<=5,'E_A_DESINCRON')],
      'RETRAGERE':[(grip,'PRIZA_F1')], 'COBORARE':[(release,'LAMA_JOS')],
      'ZERO_C':[(zero,'C_MP_NEOPRITE')], 'PRESOR':[(entry,'INTRARE_BLOCATA'),(abs(mp_err)<=6,'MP_DESINCRON')],
      'GOLIRE':[(out,'EVACUARE_NECONFIRMATA')]}
    return next((why for ok,why in checks[stage] if not ok),'OK')

def failures():
    rows=[];assert admission()
    for name in admission.__code__.co_varnames[:admission.__code__.co_argcount]:
        assert not admission(**{name:name=='latched'});rows.append(dict(etapa='LANSARE',injectie=name,verdict='INHIBAT'))
    for stage,x,v in [('PUNTE','e_err',6),('PUNTE','head',False),('PUNTE','edge',False),('RETRAGERE','grip',False),('COBORARE','release',False),('PRESOR','entry',False),('PRESOR','mp_err',-7),('ZERO_C','zero',False),('GOLIRE','out',False),('PRESOR','energy',False)]:
        reason=fault(stage,**{x:v});assert reason!='OK' and not admission(latched=True)
        rows.append(dict(etapa=stage,injectie=f'{x}={v}',verdict=reason))
    table('Blocaje.csv',rows);return len(rows)
def release31(job):
    # 31 revine prin greutate. Nu accelera C cât timp coada poate solicita încă ridicarea.
    # Comparație cu profilul inițial în revenire.py. Prag Y2570, fără senzor real în acest model.
    old=job['phases']; f=base.Builder();s=base.Speeds();v=s.nip;ve=s.out;length=job['L']/(4 if job['W']==700 else 2)
    assert old[-3]['phase']=='EVACUARE' and s.acc==A and ve>v
    for p in old:
        f.begin(p['phase'],p['group'],p['jet'])
        if p['phase']=='EVACUARE':
            Rclear=2800+length-2570;dr=Rclear-f.q['r'];assert dr>0
            y=M['C']['31']['centru_YZ'][0]-82-7.8
            assert y>2580 and press('31',[(2570-length,2570,base.LOT[job['W']].screen()['final'])])[0]==0
            f.part(dr/v,{'C':-v,'r':v});ramp=f.t
            f.part((ve-v)/A,{'C':-v,'r':v},{'C':-A,'r':A})
            f.part((p['q1']['r']-f.q['r'])/ve,{'C':-ve,'r':ve})
        else:
            for k in p['keys']:f.part(k['t1']-k['t0'],k['v0'],k['a'])
        assert all(abs(x-f.q[n])<1.e-6 for n,x in p['q1'].items()),p['phase']
    meta=dict(coada_Y=2570,degajare_nas_min=y-2570,prelungire_la_300_mm=dr,t_accel_s=ramp,penalizare_s=f.t-job['duration'],initial_s=job['duration'])
    assert abs(meta['penalizare_s']-dr*(1/v-1/ve))<1e-8
    job.update(phases=f.phases,duration=f.t,relaxare_31=meta)
    return job

def trace(w):
    lot=base.LOT[w];j=release31(base.plan(lot));L=j['L'];end=j['duration'];ph={p['phase']:p for p in j['phases']}
    assert M['E']['axe_y'][0]+10<=-105-L and M['E']['x']==M['AB']['A']['lanes_X']
    start=t_acc(L+220);stop=start+V/A
    j.update(t12=lot.t12,E_brake=start,E_stop=stop,E_ready=stop+READY)
    # E pornește cu A. Admit suprapunere doar cu evacuarea precedentă și cu rezervă până la TRANSFER.
    pitch=max(stop+READY,ph['DESCHIDE']['t1']+.10,end-ph['TRANSFER']['t0']+.25)
    assert pitch<end and pitch+ph['TRANSFER']['t0']>=end+.25-1e-8
    j.update(pitch=pitch,starts=[0,pitch,2*pitch],finish=end+2*pitch)
    out=[];seen={};maxh=[0,0];sync_err=0;prev=-1;both=0;passed=0
    def evt(name,condition):
        if condition and name not in seen:seen[name]=round(t,6)
    for p,t,q,v in base.frames(j):
        key=p['phase'];e=feed(j,t,q['A']);ve=v['A'] if t<=start else max(0,V-A*(t-start))
        front=-105+q['A'];tail=front-L
        evt('garda_on',front>=-38);evt('buza_in',front>=44);evt('intrare_A',front>=160);evt('prezenta_off',tail>-105);evt('garda_off',tail>-38);evt('buza_libera',tail>79);evt('E_zero',ve<1e-6 and t>start)
        if tail<=115:
            assert abs(e-q['A'])<1e-6 and abs(ve-v['A'])<1e-6;sync_err=max(sync_err,abs(ve-v['A']))
        if key=='CONFIRMA_LF':assert abs((front+tail)/2-1305)<1e-5 and ve==0
        if key=='CENTRARE':assert abs((front+tail)/2-2810)<1e-5
        if q['z']<950:assert 15-q['b']>=lot.t3-1e-5 and q['b']>=-1e-6
        if key in ('RETRAGERE','DOVADA'):assert abs(15-q['b']-lot.t3)<1e-5 and abs(v['A'])+abs(v['B'])<1e-5
        if key=='COBORARE':assert abs(34-q['b']-lot.t6)<1e-5 and q['z']>1009.999 and abs(v['A']+v['B'])<1e-6
        if key=='ZERO_C':assert abs(v['C'])<1e-6 and abs(q['i']-350)<1e-5
        if key=='JET':assert v['C']<0 and w==700
        evt('varf_Z550',q['p']>=399.999999);evt('coada_F1',q['p']>=L/2+215-1e-6)
        seg=packets(j,q);(h,y),(u,z)=[press(k,seg) for k in (31,32)]
        evt('rampa_31',h>1e-6);evt('priza_31',h>=(16 if w==500 else 40)-1e-6);evt('rampa_32',u>1e-6);evt('priza_32',u>=20-1e-6)
        if seg and seg[0][1]<=145:evt('coada_145',True)
        if seg and seg[0][1]<=55+1e-6:evt('iesire_55',True)
        maxh=[max(maxh[0],h),max(maxh[1],u)];omega=v['C']/21.4
        if key=='EVACUARE' and abs(v['C'])>300.0001:
            assert h==u==0 and seg[-1][1]<=2570+1.e-6
        if h>0 and u>0:both+=1
        if h>0 or u>0:assert abs(omega*21.4-v['C'])<1e-5
        assert e>=prev-1.e-5;prev=e;passed+=1
        row=dict(s=t,faza=key,E=e,A=q['A'],B=q['B'],C=q['C'],vE=ve,vA=v['A'],vB_rel=v['B'],vC=v['C'],omega_MP=omega,lama=q['z'],b=q['b'],p=q['p'],i=q['i'],r=q['r'],h31=h,h32=u,Y31=y,Y32=z)
        out.append({k:round(v,6) if isinstance(v,float) else v for k,v in row.items()})
    assert seen['priza_31']<seen['coada_F1']<seen['coada_145']<seen['iesire_55'] and seen['buza_libera']<seen['E_zero']
    assert maxh==([16,0] if w==500 else [40,20]) and (both>0)==(w==700)
    assert (w==700)==('ZERO_C' in ph) and (w==700)==('JET' in ph)
    if w==700:assert seen['priza_32']<ph['ZERO_C']['t0']<ph['JET']['t0']<seen['priza_31']
    table(f'Trasa{w}.csv',out)
    j['events']=seen
    return j,dict(relaxare_31=j['relaxare_31'],esantioane=passed,etape=len(ph),prima_iesire_s=seen['iesire_55'],durata_s=end,cadenta_s=pitch,durata_3_s=j['finish'],suprapunere_E_C_s=end-pitch,rezerva_inainte_TRANSFER_s=pitch+ph['TRANSFER']['t0']-end,marja_pregatire_s=pitch-stop-READY,eroare_comanda_EA=sync_err,h_max=maxh,esantioane_contact_dublu=both,evenimente=seen)
def permit_transfer(ab_free,lf_done,blade_clear,c_empty,latched):
    return all((ab_free,lf_done,blade_clear,c_empty)) and not latched

def line(job,prep=READY,jam=False):
    # Generator de evenimente cu rezervare exclusivă E, A/B și C. Nu emite comenzi hardware.
    ph={p['phase']:p for p in job['phases']};start=0;rows=[];busy={};reset=False
    for i in range(3):
        ready=0 if i==0 else rows[-1]['zero_E_s']+prep
        free=0 if i==0 else rows[-1]['liber_AB_s']+.10
        slot=0 if i==0 else rows[-1]['liber_C_s']+.25-ph['TRANSFER']['t0']
        start=max(ready,free,slot)
        if jam and i==1 and start>=rows[-1]['liber_C_s']:
            reset=fault('GOLIRE',out=False)!='OK';assert reset and not admission(latched=reset)
            return 'INHIBAT_LANSARE_2',len(rows)
        clear_f1=(i==0 or start>=rows[-1]['liber_F1_s']+.10-1e-8)
        clear_lf=(i==0 or start>=rows[-1]['liber_LF_s']-1e-8)
        assert admission(present=start>=ready,lf_free=clear_lf,clear_f1=clear_f1,c_reservation_ok=start>=slot,latched=reset)
        go=start+ph['TRANSFER']['t0'];lf_done=start+ph['ASEZARE']['t1']<=go+1e-8
        # Cel de-al doilea articol se poate afla deja pe LF. Confirmarea de golire nu se substituie cu un timer.
        receipt=i==0 or (not (jam and i==1) and go>=rows[-1]['liber_C_s']+.25-1e-8)
        reset=fault('GOLIRE',out=receipt)!='OK'
        if not permit_transfer(start>=free,lf_done,clear_f1,receipt,reset):
            assert jam and i==1 and reset and not admission(latched=reset)
            return 'INHIBAT_TRANSFER_2',len(rows)
        row=dict(W=job['W'],articol=i+1,pregatit_s=ready,lansare_s=start,zero_E_s=start+job['E_stop'],transfer_F1_s=start+ph['TRANSFER']['t0'],liber_AB_s=start+ph['DESCHIDE']['t1'],start_C_s=start+ph['COBORARE']['t0'],liber_C_s=start+job['duration'])
        # Rezervări conservatoare: LF rămâne ocupat până la centrare F1; F1 de la transfer până la redeschiderea completă.
        row.update(liber_LF_s=start+ph['CENTRARE']['t1'],liber_F1_s=start+ph['DESCHIDE']['t1'],confirmat_C_la_transfer=receipt)
        for zone,a,b in [('E',ready,row['zero_E_s']),('AB',start,row['liber_AB_s']),('LF',start,row['liber_LF_s']),('F1',go,row['liber_F1_s']),('C',row['start_C_s'],row['liber_C_s'])]:
            assert a>=busy.get(zone,0)-1e-8 and b>a;busy[zone]=b
        if prep==READY:assert isclose(start,job['starts'][i])
        rows.append(row)
    return rows

def main():
    data={};audit={'domeniu':'Cinematic, pachete rigide. Intrări simulate; fără textile deformabile sau PLC.','teste_inhibare':failures()};schedule=[]
    for w in [500,700]:
        key=f'W{w}';j,a=trace(w);data[key]=j;rows=line(j);schedule.extend(rows)
        assert abs(rows[-1]['liber_C_s']-j['finish'])<1e-5
        assert line(j,jam=True)==('INHIBAT_TRANSFER_2',1)
        slow=line(j,prep=15);assert slow[1]['lansare_s']>rows[1]['lansare_s']
        stages={}
        for prep in range(21):
            good=line(j,prep=prep);code,n=line(j,prep=prep,jam=True)
            assert len(good)==3 and n==1 and code==('INHIBAT_LANSARE_2' if good[1]['lansare_s']>=good[0]['liber_C_s'] else 'INHIBAT_TRANSFER_2')
            stages[code]=stages.get(code,0)+1
        a['pregatire_0_20s_pas_1s']={'loturi_nominale':21,'loturi_fara_confirmare_C':stages}
        for k in range(5):
            flags=[True,True,True,True,False];flags[k]=not flags[k];assert not permit_transfer(*flags)
        a.update(blocaj_C='transfer 2 inhibat, reset manual necesar',pregatire_lenta_15s=slow[1]['lansare_s'],coada_libera_la_T1_min_mm=-105-j['L']-M['E']['axe_y'][0]-10)
        print(key,'s / lot',j['finish'],'pas',j['pitch']);audit[key]=a
    table('Loturi.csv',[{k:round(v,6) for k,v in r.items()} for r in schedule]);audit['intrari_sha256']={str(p.relative_to(R.parent)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (R.parent/'Control'/'k36.py',R/'E'/'miscare.json',R/'AB'/'miscare.json',R/'C'/'miscare.json',Path(__file__))}
    (D/'cicluri.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
    audit['cicluri_sha256']=hashlib.sha256((D/'cicluri.json').read_bytes()).hexdigest()
    (D/'Raport.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
