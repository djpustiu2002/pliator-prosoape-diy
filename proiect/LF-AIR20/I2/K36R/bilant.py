"""Verifică inventarul unic pe apariție, apropierea, contactul și fișierele de livrare."""
from collections import defaultdict,Counter
from ansamblu import *
summary={};sets=[]
for w in (500,700):
    data=json.loads((D/f'Static{w}.json').read_text());meta=json.loads((D/f'Export{w}.json').read_text());bom=readrows(D/f'BOM{w}.csv');assert meta['sha256']==sha(restore(file(w)))
    names={r['id']:r for r in bom};sets.append(names)
    assert meta["sha256"]==(D/f"Static{w}.sha256").read_text().strip()
    assert data['ok'] and not data['truncated'] and not any(data[k] for k in ('interferences','distanceFailures','floatingSuspects'))
    assert len(bom)==len(names)==len(data['bodies'])==len(set(j['label'] for j in data['bodies']))==meta["solide"]
    for j in data['bodies']:
        r=names[j['label']];assert r['cant']=='1';assert abs(float(r['V_mm3'])-j['volumeMm3'])<max(.002,.00001*j['volumeMm3'])
    graph=defaultdict(set);pairs=Counter();interfaces=[]
    for j in data['contacts']:
        a,c=j['partA'],j['partB'];graph[a].add(c);graph[c].add(a)
        x,y=names[a]['modul'],names[c]['modul'];pairs[x+' / '+y]+=1
        if x!=y:interfaces.append(dict(modul_1=x,id_1=a,modul_2=y,id_2=c))
    seen=set();todo=[next(iter(names))]
    while todo:
        n=todo.pop();seen.add(n);todo.extend(graph[n]-seen)
    # E este ancorată separat. Un contact E/mașină impune respingere, nu unificarea grafului.
    e={n for n,x in names.items() if x['modul']=='E'}
    assert seen==set(names)-e
    second=set();todo=[min(e)]
    while todo:
        n=todo.pop();second.add(n);todo.extend(graph[n]-second)
    assert second==e
    assert sum(len(v) for v in (seen,second))==len(names)
    table(D/f'Contacte{w}.csv',interfaces);table(D/f'Jocuri{w}.csv',data['clearancesUnderMarginMm'])
    summary[w]=dict(sha256=meta['sha256'],limite=meta['limite'],solide=len(names),perechi=math.comb(len(names),2),interferente=0,izolate=0,structuri_independente=dict(masina=len(seen),E=len(second)),contacte=len(data['contacts']),intre_module=len(interfaces),detaliu=pairs,jocuri_sub_1_1=len(data['clearancesUnderMarginMm']),tipuri=Counter(r['tip'] for r in bom),cost_partial=round(sum(float(r['eur'] or 0) for r in bom),2),fara_pret_separat=sum(not r['eur'] for r in bom))
assert set(sets[0])==set(sets[1]);group=defaultdict(list)
for n,r in sets[1].items():
    assert all(r[k]==sets[0][n][k] for k in ['tip','cod','material','familie','eur'])
    group[tuple(r[k] for k in ['modul','tip','familie','material','cod','statut','eur','X_mm','Y_mm','Z_mm','V_mm3'])].append(n)
agg=[]
for k,ids in sorted(group.items()):
    m,t,f,mat,code,st,p,x,y,z,v=k;agg.append(dict(modul=m,tip=t,familie=f,material=mat,cod=code,statut=st,unitar_EUR=p,cant=len(ids),suma_EUR=round(float(p)*len(ids),2) if p else '',X=x,Y=y,Z=z,volum=v,id=' | '.join(ids)))
assert sum(r['cant'] for r in agg)==meta["solide"];table(D/'BOM_grupat.csv',agg)
(D/'Sinteza.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n');print(summary[700])
