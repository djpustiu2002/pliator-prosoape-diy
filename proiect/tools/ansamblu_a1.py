"""Interfețele A1, inclusiv 37 blocat. Fără comenzi hardware."""
from asambleaza import ROOT,MOD,sources,run,solids,checks,export_assembly
from pathlib import Path
import tempfile,itertools,json

out=ROOT/'R37/Prim_exemplar'
out.mkdir(parents=True,exist_ok=True)
def main():
    report={}
    with tempfile.TemporaryDirectory() as work:
        cache={};tested={}
        for w,b,h21,h22,c in ((500,-12,-5,0,6),(700,0,-3,2,10),(900,8,-1,4,14)):
            for mode in ('preluare','lama'):
                s=dict(p=49,b=b,h21=h21,h22=h22,c31=c if mode=='preluare' else 0,c32=0,
                       swing=10 if mode=='preluare' else -10,W=w,lf37=True,directA1=True)
                name=f'W{w}_{mode}'
                spec=sources(s,True,True)
                assert not any(n.startswith('35 ·') or n.endswith(('32R','32G','jeturi')) for n in spec)
                ids={};geom={};files={};clash={}
                for n,(g,sc,kw) in spec.items():
                    key=sc,str(kw)
                    if key not in cache:
                        p=Path(work)/f'{len(cache)}.csg'
                        run(MOD/sc,p,kw)
                        cache[key]=p,solids(p)
                        assert cache[key][1],(n,kw)
                    files[n],geom[n]=cache[key]
                    ids[n]=files[n].name
                count=0
                for i,j in itertools.combinations(files,2):
                    if spec[i][0]==spec[j][0] and spec[i][0]!='PF2' and '34 · manual37' not in (i,j):continue
                    pair=(ids[i],ids[j])
                    if pair not in tested: tested[pair]=checks(i,j,geom)['intersectii']
                    if tested[pair]:clash[i+' / '+j]=tested[pair]
                    count+=1
                print(name,count,{k:len(v) for k,v in clash.items()},flush=True)
                report[name]=dict(revizie="R37",setari=s,grupuri=len(files),perechi=count,interferente=clash)
                (out/'Control_CAD.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n','utf8')
                if name=='W500_preluare' and not clash:export_assembly(out/'A1_studiu.glb',files,files)
    if any(v['interferente'] for v in report.values()):raise SystemExit(1)
if __name__=="__main__":main()
