"""Verify and export the isolated R35 coaxial bearing mechanism."""

import itertools
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"tools"))
from r14_coliziuni import checks
from r14_mesh import export_assembly
from r16_drive_audit import dxf_segments,run,solids


PARTS=("obraz","lagar-zad","brat","tamburi","benzi")
SOURCE=HERE/"R35_Pivot_coaxial.scad"


def verify(k,h,folder):
    paths={}
    for part in PARTS:
        target=folder/f"{part}.csg"
        run(SOURCE,target,{"part":part,"k":k,"h":h})
        paths[part]=target
    solids_by_part={k:solids(p) for k,p in paths.items()}
    clashes={}
    for a,b in itertools.combinations_with_replacement(PARTS,2):
        hits=checks(a,b,solids_by_part)["intersectii"]
        picked=[item for item in hits if a!=b or item["corpuri"][0]<item["corpuri"][1]]
        if picked:
            clashes[f"{a}/{b}"]=picked
    if h in (0,66 if k==0 else 70):
        model=HERE/f"R35_Coaxial_{31+k}_{h:02d}.glb"
        export_assembly(model,PARTS,paths)
    return {"presor":31+k,"ridicare_mm":h,"intersectii_rigide":clashes}


def main():
    rows=[]
    with TemporaryDirectory(prefix="R35-coaxial-") as directory:
        folder=Path(directory)
        for k in (0,1):
            for h in (0,18,36,66 if k==0 else 70):
                row=verify(k,h,folder)
                rows.append(row)
                print(31+k,h,{pair:len(v) for pair,v in row["intersectii_rigide"].items()},flush=True)
            for part in ("dx-wall","dx-arm"):
                target=HERE/f"R35_{31+k}_{part[3:]}.dxf"
                run(SOURCE,target,{"part":part,"k":k})
                dxf_segments(target)
    (HERE/"Audit_R35_coaxial_local.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n",
                                                   encoding="utf-8")
    if any(row["intersectii_rigide"] for row in rows):
        raise SystemExit("Interferențe în Audit_R35_coaxial_local.json")


if __name__=="__main__":
    main()
