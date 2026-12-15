"""Supplementary deflector checks at +1 mm. Study only."""
import json,itertools,tempfile
from pathlib import Path
from verifica_montaj_lf import HERE,PAIRS,FORMATS,solids,run,checks
def test():
    pairs=[p for p in PAIRS if 'deflector' in p]
    checked={};results={};source=HERE/'LF_29.scad'
    moving={'knife-S','knife-D','knives','guide_moving','cylinder_envelope'}
    def checkone(w,ph,c):
        bodies={};ids={}
        for part in sorted({p for pair in pairs for p in pair}):
            f=source;kw=dict(part=part)
            if part=='deflector':kw['shim']=1.5
            if part=='operator':f=HERE.parent/'Alimentare'/'R17_Alimentare.scad';kw=dict(mode='all')
            if part=='frame':f=HERE.parent/'Cadru'/'Cadru_comun.scad';kw=dict(part='all')
            if part in moving|{'template_proxy','deflector'}:kw.update(W=w,correction=c)
            elif part in ('wings','shell','structure'):kw.update(W=500 if w==500 else 700)
            if part in moving:kw.update(phase=ph,progress=1)
            key=part,str(kw)
            if key not in cached:
                tmpfile=Path(tmp)/f'{len(cached)}.csg'
                run(f,tmpfile,kw)
                cached[key]=solids(tmpfile)
                assert cached[key],key
            ids[part]=key;bodies[part]=cached[key]
        hits={}
        for i,j in pairs:
            key=ids[i],ids[j]
            if key not in checked:checked[key]=checks(i,j,bodies)['intersectii']
            if checked[key]:hits[i+'/'+j]=checked[key]
        results[f'{w}/{ph}/{c}']=hits
        print(w,ph,c,len(hits),flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        cached={}
        for w,c,ph in itertools.product(FORMATS,(8,10,14),('feed','right')):checkone(w,ph,c)
    (HERE/'Ghidaj_LF38.json').write_text(json.dumps(dict(shim=1.5,pairs=pairs,configurations=results),indent=2),'utf8')
    assert not any(results.values())
if __name__=='__main__':test()
