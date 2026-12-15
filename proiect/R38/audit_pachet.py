"""Audit of the current LF38 package. No physical assertions."""
from pathlib import Path
import csv,json,hashlib,zipfile,re
D=Path(__file__).resolve().parent
M=D.parent/'modules'/'LF38'
def load(p):return json.loads(p.read_text('utf8'))
def read(n):
    with (D/n).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter=';'))
def run():
    for p in (D.parent.parent/'README.md',*D.glob('*.md')):
        for ref in re.findall(r'\]\(([^)]+)\)',p.read_text('utf8')):
            if not ref.startswith(('http','#')):
                assert (p.parent/ref.split('#')[0]).exists(),(p,ref)
    a=load(M/'LF_Audit_geometric.json')
    assert len(a['audit_cazuri'])==56 and len(a['perechi'])==50 and len(a['desene'])==11
    assert not any(a['audit_cazuri'].values()) and not any(a['extreme_întindere'].values())
    for label in ('Extreme_LF38','Ghidaj_LF38'):
        x=load(M/(label+'.json'))['configurations']
        assert len(x)==24 and not any(x.values())
    assert len(list(M.glob('*.glb')))==6
    for p in M.glob('*.glb'):
        with p.open('rb') as f:
            assert f.read(4)==b'glTF'
            assert int.from_bytes(f.read(4),'little')==2 and int.from_bytes(f.read(4),'little')==p.stat().st_size
    with zipfile.ZipFile(D/'R38_LF_500_STEP.zip') as z:
        a=load(D/'Control_STEP.json')
        assert z.testzip() is None and hashlib.sha256(z.read(a['fisier'])).hexdigest()==a['sha256']
    assert len(read('Tolerante_complete.csv'))==15120 and len(read('Retete.csv'))==16
    assert min(float(r['rezerva_dupa_banda']) for r in read('Cale.csv'))>0
    tx=read('Simulari.csv')
    key=lambda r: tuple(r[k] for k in ('W','latura','h','delta','mu','preset','adjust','v'))
    redo=[r for r in tx if r['rafinat']=='True']
    assert len(tx)==215 and len(redo)==15
    assert sorted(key(r) for r in tx if r['calcul']=='instabil')==sorted(key(r) for r in redo)
    assert all(r['calcul']=='evaluabil' for r in redo)
    for w in ('500','700','900','1000'):
        for t in ('3','5','8'):
            for q in ('S','D'):
                b=[r for r in tx if r['W']==w and r['h']==t and r['latura']==q and r['preset']=='True' and r['adjust']!='0' and r['calcul']=='evaluabil' and r['mu']=='0.2']
                assert all(any(r['delta']==v and r['tiv_10mm']=='True' for r in b) for v in ('0','3','-3'))
                assert any(abs(int(r['delta']))>=20 and r['tiv_10mm']=='False' for r in b)
    print('LF38: CAD, STEP, GLB, calcule, cazuri limita si legaturi OK')
if __name__=='__main__':run()
