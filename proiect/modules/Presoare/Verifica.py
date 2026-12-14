"""Re-export presser models, validate cut contours, and test #34 interfaces."""
from itertools import combinations_with_replacement
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from r14_coliziuni import checks
from r14_mesh import export_assembly
from r16_drive_audit import dxf_segments, run, solids
from asambleaza import sources


MODULE = HERE / "Presoare.scad"
PARTS = ("31R","32R","31G","32G","50","jeturi")
POSES = (
    (49,-12,6,0), (47,0,0,0), (47,16,30,0),
    (47,16,0,66), (49,16,64,0), (49,16,66,70),
    (47,16,66,70), (47,-12,66,70), (49,-12,66,70),
    (47,0,38,32), (103,16,50,66), (101,16,60,66),
)


def extract(source, output, **settings):
    run(source, output, settings)
    return solids(output)


def audit(cache):
    cases = {}
    compiled = {}
    for i, (p,b,c31,c32) in enumerate(POSES):
        state = dict(p=p,b=b,c31=c31,c32=c32,swing=-10 if i==2 else 10,
                     W=500 if b<0 else 1000,h21=-5 if b<0 else 5,h22=0 if b<0 else 10)
        spec = sources(state,single_cylinder=True)
        names = {}
        geometry = {}
        for label,(group,source,settings) in spec.items():
            if group not in ("CA","F1","T34","PF2"):
                continue
            signature = (source, tuple(settings.items()))
            if signature not in compiled:
                path = cache / f"{len(compiled)}.csg"
                compiled[signature] = path, extract(HERE.parent/source,path,**settings)
            label = label.split(" · ")[-1] if group=="PF2" else label
            names[label], geometry[label] = compiled[signature]
        opposites = ((part, other) for part in PARTS for other in geometry if other not in PARTS)
        pairs = (*combinations_with_replacement(PARTS,2), *opposites)
        clashes = {}
        for a,z in pairs:
            found = checks(a,z,geometry)["intersectii"]
            relevant = [e for e in found if a!=z or e["corpuri"][0]<e["corpuri"][1]]
            if relevant:
                clashes[f"{a}/{z}"] = relevant
        cases[str(i)] = {"pozitie_34":p,"B_c31_c32_mm":[b,c31,c32],"intersectii":clashes}
        print(i,(p,b,c31,c32),{key: len(entries) for key,entries in clashes.items()},flush=True)
        if i in (1,4):
            export_assembly(HERE / f"Istoric_R31_Presoare_{i}.glb",PARTS,names)
    return cases


def main():
    with TemporaryDirectory(prefix="Jensen-F2-") as directory:
        cases = audit(Path(directory))
    for key in ("31","32","31G1","31G2","32G1","32G2","31ARM","32ARM","TIE","32GC","32GU","50","39","40",
                "FLG","FLG31-FLAT","CAP51","CAP54","31POST","31LUG","50BASE","50SHOE","50HEAD"):
        path = HERE / f"Presor_{key}_bara.dxf"
        run(MODULE,path,{"part":f"DXF-{key}"})
        dxf_segments(path)
    (HERE/"Audit.json").write_text(json.dumps(cases,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if any(item["intersectii"] for item in cases.values()):
        raise SystemExit("Interferențe în Audit.json.")


if __name__ == "__main__":
    main()
