"""F1 and LF37, transfer at the common rear drum and rotating envelopes."""
import json, tempfile
from pathlib import Path
from r16_drive_audit import run,solids,ROOT
from r14_coliziuni import checks
from itertools import product

def main():
    with tempfile.TemporaryDirectory() as d:
        parts={}
        def add(key,source,setting):
            path=Path(d)/f"{len(parts)}.csg"
            run(ROOT/'modules'/source,path,setting)
            parts[key]=solids(path)
        a=['structure','wings','transfers']
        for k in a: add(k,'LF37/LF_29.scad',dict(part=k))
        for t in (0,-6,1):
            k=f'shell {t}'
            add(k,'LF37/LF_29.scad',dict(part='shell',takeup=t))
            a.append(k)
        f=['motoare','carcase','benzi','role','lagare','ghidaje','presoare']
        for k in f:add(k,"F1/F1.scad",dict(part=k,B=-12))
        pairs=list(product(a,f))+list(product(a[3:],a[:3]))
        out={f"{i} / {j}":checks(i,j,parts)["intersectii"] for i,j in pairs}
        hits={k:v for k,v in out.items() if v}
        (ROOT/'docs/R37_Transfer.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n','utf8')
        print(len(out),str(hits)[:900])
        if hits:raise SystemExit(1)
if __name__=="__main__":main()
