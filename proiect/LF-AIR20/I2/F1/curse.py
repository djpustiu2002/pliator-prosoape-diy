#!/usr/bin/env python3
"""Al doilea control geometric, opțional. Necesită utilitarul CAD «inspect» din Adam.
Toate piesele de probă rămân temporar în F1/.control, iar ținta se citește fără editare.
"""
import json,os,subprocess,tempfile,csv,hashlib
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
D=Path(__file__).resolve().parent
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Fără -O')
    target=D/'F1.step';report={'sha256':hashlib.sha256(target.read_bytes()).hexdigest()}
    w=D/'.control';w.mkdir(exist_ok=True)
    def call(*args,cwd=D):
        return subprocess.run(['inspect',*args],check=True,cwd=cwd,text=True,stdout=subprocess.PIPE).stdout
    st=json.loads(call('interference','F1.step','--margin','1.6'))
    assert st['ok'] and not st['truncated'] and not any(st[k] for k in ['interferences','distanceFailures','floatingSuspects'])
    report['static']={k:len(st[k]) for k in ['bodies','interferences','contacts','distanceFailures','floatingSuspects']}
    with tempfile.TemporaryDirectory(dir=w) as tmp:
        dest=Path(tmp)/'piese'
        call('export-parts','F1.step','-o',dest)
        L={p['name']:p['file'] for p in json.loads((dest/'parts.json').read_text())['parts']}
        with (D/'piese.csv').open(encoding='utf8') as f:assert set(L)=={r['id'] for r in csv.DictReader(f,delimiter=';')}
        def test(n,moving,against,v,tol):
            obj=json.loads(call('stroke','--moving',*(L[q] for q in moving),'--against',*(L[q] for q in against),'--translate',*map(str,v),'--min-clearance',str(tol),cwd=dest))
            assert obj['passed'] and not obj['findings']
            report[n]={k:obj[k] for k in ['passed','translationMm','minClearanceMm','precision']}
            report[n].update(mobile=len(moving),obstacole=len(against));print(n,report[n],flush=True)
        T=[q for q in L if q.startswith('F1_Z_')];body='F1_SMC_Corp'
        test('Z',T,[q for q in L if q not in T and q!=body],[0,0,-141.5],.2)
        test('Z_fara_culise',[q for q in T if not any(x in q for x in ['Tija','Ghidaj'])],[body],[0,0,-141.5],.2)
        for a,s in [('21',-1),('22',1)]:
            M=[q for q in L if q.startswith(f'F1_{a}_mob_')]
            test('iesire_'+a,M,[q for q in L if q not in M and not q.startswith(f'F1_{a}_Pivot_')],[0,300*s,0],.12)
    (D/'curse.json').write_text(json.dumps(report,indent=2)+'\n')
