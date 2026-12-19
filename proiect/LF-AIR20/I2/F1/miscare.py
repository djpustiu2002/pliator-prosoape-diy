#!/usr/bin/env python3
"""K36 • interfața F1–Control. Reia rampele din cicluri.json, nu comandă mașina.
Model de contact nominal; alunecarea, impactul și răspunsul pneumatic nu sunt rezolvate.
"""
from pathlib import Path
import csv, hashlib, json, math, os
os.environ['OPENBLAS_NUM_THREADS']='1'
D=Path(__file__).resolve().parent
I=json.loads((D/'interfata.json').read_text(encoding='utf8'))

def control():
    with (D/'piese.csv').open(encoding='utf8') as f: names=[r['id'] for r in csv.DictReader(f,delimiter=';')]
    groups={k:[n for n in names if n.startswith(pre)] for k,pre in [('Z',I['lama']['prefix_mobil']),('21',I['21']['prefix_osc']),('22',I['22']['prefix_osc'])]}
    groups['fix']=[n for n in names if not any(n in a for a in groups.values())]
    assert sum(map(len,groups.values()))==len(set(names))==77
    for k in ('21','22'):
        groups['rot_'+k]=[n for n in groups[k] if n.startswith(I[k]['prefix_rot_pe_osc'])]
        assert len(groups['rot_'+k])==4
    c=(D.parent/'Control'/'cicluri.json').read_bytes()
    out=dict(grupuri=groups,nota='rot_21 și rot_22 sunt submulțimi ale grupurilor 21 și 22; mișcare compusă conform interfata.json. p=0 la Z950, p=400 la contactul ideal pe C. Unități mm și s.',sha256_cicluri=hashlib.sha256(c).hexdigest())
    for w,seq in json.loads(c).items():
        if w not in ('W500','W700'):continue
        t3=seq['t3'];t6=seq['t6'];ne=0;notes=[];ph=[p for p in seq['phases'] if p['group']=='F1']
        assert [p['phase'] for p in ph]==['APROPIERE','INSERTIE','PREPRINDERE','DOVADA','RETRAGERE','URMARIRE','PRINS']
        def near(a,b):assert abs(a-b)<1e-5,(a,b)
        near(ph[3]['t1']-ph[3]['t0'],.080);near(ph[6]['t1']-ph[6]['t0'],.060)
        for step in seq['phases']:
            phase=step['phase']
            for r in step['keys']:
                dt=r['t1']-r['t0'];times={0,dt}
                # Marjele geometrice b și z sunt afine pe fiecare direcție;
                # extremele fiecărei rampe sunt la capete sau v=0.
                for k in ('A','B','b','z'):
                    a=r['a'].get(k,0);v=r['v0'].get(k,0)
                    if a and 0<-v/a<dt:times.add(-v/a)
                for t in times:
                    ne+=1;q={k:q0+t*r['v0'].get(k,0)+.5*t*t*r['a'].get(k,0) for k,q0 in r['q0'].items()}
                    z,b=q['z'],q['b'];assert 870-1e-5<=z<=1010+1e-5 and -1e-5<=b<=24+1e-5
                    if z<1010-1e-5:assert b<=14+1e-5
                    if phase in ('APROPIERE','INSERTIE'):near(b,0)
                    if phase in ('PREPRINDERE','DOVADA'):near(z,870);assert b<=15-t3+1e-5
                    if phase in ('DOVADA','RETRAGERE'):near(b,15-t3)
                    if phase in ('URMARIRE','PRINS'):near(z,1010)
                    if phase=='PRINS':near(b,34-t6)
                    if phase in ('INSERTIE','COBORARE'):
                        v=lambda k:r['v0'].get(k,0)+t*r['a'].get(k,0)
                        near(v('A'),-v('B'));assert v('A')>=-1e-5
                if phase=='TRANSFER':near(r['v0'].get('A',0),r['v0'].get('B',0));near(r['a'].get('A',0),r['a'].get('B',0))
            if step['group']=='F1':
                q=step['q1'];notes.append(dict(faza=phase,t=step['t1'],z=q['z'],b=q['b'],A=q['A'],B=q['B'],rost=34-q['b'],mediana=2810-q['b']/2))
        d=notes[1]['A']-notes[0]['A'];near(d,notes[0]['B']-notes[1]['B']);near(d,math.pi/2*(31.5+t3/2))
        # Pentru 22, două limite fără corecția pentru revenirea brațului: caseta trage complet ramura sau alunecă sub ea.
        Y21=2590+math.sqrt(140**2+30**2-(t3-30)**2)
        p21=seq['L']/2-(2810-Y21)-d+80
        out[w]=dict(extreme_verificate=ne,capete_faze=notes,aport_pe_ramura=round(d,5),p_pierdere_21=round(p21,5),p_pierdere_22_interval= [round(p21-(34-t6),5),round(p21,5)],p_contact_C=400,p_inversare_C=750 if w=='W700' else None,observatie='Pierderea rolelor este estimată la grosime constantă. Nu este un semnal de confirmare a prinderii în canal.')
    assert all(w in out for w in ['W500','W700']);(D/'miscare.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    for w in ('W500','W700'):print(w,out[w]['p_pierdere_21'],out[w]['p_pierdere_22_interval'])
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Fără -O')
    control()
