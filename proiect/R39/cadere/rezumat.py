from pathlib import Path
import csv
D=Path(__file__).resolve().parent
def read(n):
    rows=[]
    for raw in csv.DictReader((D/(n+'.csv')).open(encoding='utf8'),delimiter=';'):
        rows.append({k:(float(v) if k not in ('lot','latura') else v) for k,v in raw.items()})
    return rows
for file in ['Cazuri','Limite','Reactii']:
    if (D/(file+'.csv')).exists():
        rows=read(file)
        for lot in sorted(set(r['lot'] for r in rows)):
            for d in ([0,3,20] if file=='Cazuri' else [0]):
                S=[r for r in rows if r['lot']==lot and abs(r['delta'])==d]
                G=[r for r in S if r['numeric_ok']]
                def hits(n):
                    return sum(any(r['contact_'+side+'_'+n] for side in ('sus','varf','jos')) for r in G)
                ok=[r for r in G if r['revenire_simulata'] and not r['recontact']]
                print(lot,d,'n',len(S),'numeric',len(G),'contact A/B',hits('A'),hits('B'),'react',int(sum(r['recontact'] for r in G)),'liber',len(ok),'maxdef',max(abs(r['deficit']) for r in ok),'er10',sum(abs(r['deficit'])<=10 for r in ok),'dist',min(r['dist_lama_opusa_X'] for r in G))
                if file=='Reactii':print('force', max(r['reactie_medie_max_N_m'] for r in G), max(r['reactie_varf_N_m'] for r in G))
                for r in S:
                    if not r['numeric_ok'] or not r['revenire_simulata'] or r['recontact'] or (d<=3 and abs(r['deficit'])>10):
                        print(' ',r['W'],r['latura'],r['h'],r['mu'],r['delta'],'def',r['deficit'],'release',r['revenire_simulata'],r['recontact'],'err',r['eroare_locala_pct'])
