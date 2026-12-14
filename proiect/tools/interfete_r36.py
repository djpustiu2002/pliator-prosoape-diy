"""Direct R36 assembly checks for interfaces that the inter-module pass omits."""
from asambleaza import MOD, ROOT, run, solids, checks
from pathlib import Path
from tempfile import TemporaryDirectory
import itertools,json

def main():
    report={}
    with TemporaryDirectory() as work:
        def load(label,src,**params):
            p=Path(work)/(label+".csg")
            run(MOD/src,p,params)
            return solids(p)
        def pair(label,a,b):
            report[label]=checks("a","b",dict(a=a,b=b))
        def internal(label,a):
            for i,element in enumerate(a[:-1]):
                pair(f"{label}/{i+1}",[element],a[i+1:])
        m='Transport34/M34_Actionare.scad'
        fix=load('console',m,part='console')
        internal("M34",fix)
        for part in ('motor','coupling','guard'):
            pair("M34/"+part,fix,load(part,m,part=part))
        for part in ('pereti','fixe','suruburi','role'):
            pair("M34/34/"+part,fix,load(part,'Transport34/R25_Modul_34.scad',part=part))
        tubes={}
        for b in (-12,0,8,16):
            tube=load('jet','Presoare/Presoare.scad',part='jeturi',J40=True,J39=False,b=b)
            internal(f"J40/{b}",tube)
            tubes[b]=tube
            for n in ('carcase','benzi','role','lagare','ghidaje'):
                pair(f"J40/{b}/F1/{n}",tube,load('f'+n,'F1/F1.scad',part=n,B=b))
        for pose in (47,104,103,102,101,49):
            belts=load('b','Transport34/R25_Modul_34.scad',part='banda',pozitie=pose)
            for b,tube in tubes.items():
                pair(f"J40/{b}/34/{pose}",tube,belts)
            for part in ('cylinder','crank','dog'):
                load(part,'Transport34/R27_SC50_35.scad',part=part,pozitie=pose)
    hits={k:v for k,v in report.items() if v["intersectii"]}
    result=dict(controale=len(report),candidati=sum(q['perechi_candidate'] for q in report.values()),
                prag_mm3=.5,interferente=hits,teste=list(report))
    (ROOT/'docs/R36_Interfete_locale.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n','utf8')
    print(len(report),str(hits)[:900])
    if hits: raise SystemExit(1)
if __name__=="__main__":main()
