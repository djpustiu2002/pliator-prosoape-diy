"""Interferențe locale R37, arcuri de probă și preîncărcare. Cote în mm."""
from asambleaza import ROOT, MOD, solids, run, checks, export_assembly
import json,tempfile,itertools
from pathlib import Path
from r16_drive_audit import dxf_segments

def check():
    out=ROOT/'R37'/'Banc_F2'
    out.mkdir(exist_ok=True,parents=True)
    records={}
    with tempfile.TemporaryDirectory() as work:
        for i,cap in enumerate((66,70)):
            path=MOD/'Presoare/R35_Pivot_coaxial.scad'
            for h in sorted({0,6,12,16,30,32,38,62,cap}):
                tag=f'{31+i}_{h}'
                paths={}; data={}
                for part in ('arc','obraz','brat','tamburi','benzi','lagar-zad'):
                    p=Path(work)/f'{tag}_{part}.csg'
                    run(path,p,dict(part=part,k=i,h=h,B=0,drop32=46,spring37=True))
                    paths[part]=p
                    data[part]=solids(p)
                    if not data[part]:raise ValueError((part,tag))
                hits={p:q for p in paths if p!='arc' and (q:=checks('arc',p,data)['intersectii'])}
                for j,body in enumerate(data['arc']):
                    inner=checks('a','b',{'a':[body],'b':data['arc'][j+1:]})['intersectii']
                    if inner:hits[f'intern{j}']=inner
                records[tag]=hits
                print(tag,{k:len(v) for k,v in hits.items()},flush=True)
                if h==[62,32][i] and not hits:export_assembly(out/f'Arc_{31+i}.glb',paths,paths)
                (out/'Control_arcuri.json').write_text(json.dumps(records,indent=2,ensure_ascii=False)+'\n','utf8')
    if any(records.values()):raise SystemExit(1)
if __name__=="__main__":check()
