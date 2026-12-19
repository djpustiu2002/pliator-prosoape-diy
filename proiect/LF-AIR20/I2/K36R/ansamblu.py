"""Integrare pe STEP în coordonate absolute; verifică inventarul fără a modifica piesele.
python -B ansamblu.py 700 [500]   •   cotare mm   •   vezi README.md
"""
import sys, os, csv, json, hashlib, itertools, math, lzma
os.environ['OPENBLAS_NUM_THREADS']='1';sys.dont_write_bytecode=True
from pathlib import Path
import build123d as b
D=Path(__file__).resolve().parent; ROOT=D.parent

def readrows(file):
    with file.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter=';'))
def table(file,rows):
    with file.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter=';',lineterminator='\n');w.writeheader();w.writerows(rows)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def bbox(q):
    box=q.bounding_box();return [round(i,5) for i in (*box.min,*box.max)]
def src(w):
    K=ROOT/'K36'
    return dict(Cadru=K/'Cadru',E=D/'E'/'E',AB=D/'AB'/'AB',DUO=K/'DUO',LF=K/('LF'+str(w)),F1=ROOT/'F1'/'F1',C=D/'C'/'C')
def file(w):return D/f'ATF-01_C380-I2R_W{w}.step'
def restore(f):
    if not f.exists():f.write_bytes(lzma.decompress(Path(str(f)+'.xz').read_bytes()))
    return f
def make(w):
    assert w in (500,700)
    modules=[];bom=[];seen=set();info={}
    for name,base in src(w).items():
        inp=restore(base.with_suffix('.step'));start_sha=sha(inp);obj=b.import_step(inp);obj.label=name
        rows=readrows(base.with_suffix('.csv') if name!="F1" else base.parent/'piese.csv')
        parts={s.label:s for s in obj.children}
        assert len(parts)==len(rows)==len(obj.solids())==len(obj.children) and set(parts)=={r['id'] for r in rows},(name,len(parts),len(rows),set(parts)^{r['id'] for r in rows})
        for r in rows:
            n=r['id'];q=parts[n];assert n not in seen and n and len(q.solids())==1 and q.is_valid and q.volume>0 and q.color is not None,n
            seen.add(n);bb=bbox(q);sizes={k:round(bb[i+3]-bb[i],4) for i,k in enumerate(('X_mm','Y_mm','Z_mm'))}
            bom.append(dict(modul=name,**r,cant=1,**sizes,V_mm3=round(q.volume,4)))
        assert sha(inp)==start_sha
        info[name]=dict(sursa=inp.name,sha256=sha(inp),solide=len(parts),limite=bbox(obj));modules.append(obj);print(name,info[name],flush=True)
    output=b.Compound(label=f'ATF-01_C380-I2R_W{w}',children=modules)
    assert b.export_step(output,file(w),write_pcurves=False)
    q=b.import_step(file(w));actual={s.label:s for m in q.children for s in m.children}
    assert set(actual)==seen and len(q.solids())==len(seen) and all(s.is_valid and s.volume>0 for s in actual.values())
    assert all(abs(actual[r['id']].volume-r['V_mm3'])<max(.001,r['V_mm3']*1e-5) for r in bom)
    bounds=bbox(q);assert bounds==[143,-1645,0,1250,3670,1427.5] and len(seen)==1065 and info['E']['solide']==119
    out=dict(format=w,step=file(w).name,sha256=sha(file(w)),solide=len(seen),limite=bounds,module=info)
    (D/f'Export{w}.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print('STEP',w,len(actual),bounds,flush=True)
    table(D/f'BOM{w}.csv',bom)
    if w==700:
        table(D/'Debitare.csv',[r for r in bom if r['tip']=='PROPRIU']);table(D/'Achizitii.csv',[r for r in bom if r['tip']!='PROPRIU'])
    return actual

if __name__=='__main__':
    for w in sys.argv[1:] or ['700','500']:make(int(w))
