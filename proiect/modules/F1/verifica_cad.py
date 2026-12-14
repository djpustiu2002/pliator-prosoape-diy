"""Verify and export the assembly and cutting templates using project CAD tools."""

import itertools
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from geometrie import main as generate_belts

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"tools"))
from r14_coliziuni import checks
from r14_mesh import export_assembly
from r16_drive_audit import dxf_segments, run, solids


PARTS=("carcase","benzi","role","lagare","ghidaje","lama","pneumatica","motoare","transfer","presoare")
DXF={
    "dx-A":"F1-A-T8",
    "dx-B":"F1-B-T8",
    "dx-lever17":"F1-Levier17-T8",
    "dx-motor":"F1-AdaptorNMRV-T8",
    "dx-floorA":"F1-Talpa-A-T26",
    "dx-floorB":"F1-Talpa-B-T22",
    "dx-end58":"F1-Dop-rola-58-T8",
    "dx-end55":"F1-Dop-rola-55-T8",
    "dx-lever18":"F1-Levier18-T8",
    "dx-head-end":"F1-Obraz-cap-lama-T8",
    "dx-blade-blank":"F1-Limba-inox-T3",
    "dx-head-nuts":"F1-Platbanda-filetata-T6",
    "dx-brace20-end":"F1-Traversa20-Flansa-T8",
    "dx-p21-slide":"F1-Presor21-Glisor-T8",
    "dx-p22-slide":"F1-Presor22-Glisor-T8",
    "dx-p-lug-base":"F1-Presor-Talpa-reglaj-T10",
    "dx-p-lug-wall":"F1-Presor-Aripa-reglaj-T6",
    "dx-p-jack-pad":"F1-Presor-Ureche-glisor-T8",
    "dx-P10-ear":"F1-P10-Ureche-T12",
    "dx-P16-ear":"F1-P16-Ureche-T12",
    "dx-cylinder-base":"F1-Consola-Talpa",
}
KFL_DXF=("dx-A","dx-B","dx-p21-slide","dx-p22-slide")
KFL_RECIPE_VIEWS=(
    ((-12,10,-5,0),"F1-nominal.glb"),
    ((-12,-10,-5,0),"F1-pliu.glb"),
    ((16,-10,5,10),"F1-piscina.glb"),
)


def kfl_bore_fit(event):
    """Track only the tessellated contact of the nominal Ø20 bore and its journal."""
    colors={tuple(value[:3]) for value in event["culori"]}
    if colors!={(0.643137,0.72549,0.74902),(0.647059,0.670588,0.698039)}:
        return False
    bounds=event["intersectie_XYZ_min_max_mm"]
    dx,dy,dz=(high-low for low,high in zip(bounds[:3],bounds[3:]))
    return 20.99<=dx<=21.01 and 19.95<=dy<=20.01 and 19.95<=dz<=20.01 and event["mm3"]<=10


def audit(B,swing,h21,h22,cache,source):
    paths={}
    for group in PARTS:
        path=cache/f"{group}.csg"
        run(source,path,{"B":B,"swing":swing,"H21":h21,"H22":h22,"part":group})
        paths[group]=path
    csgs={a:solids(p) for a,p in paths.items()}
    clashes={}
    journal_fits=[]
    for a,b in itertools.combinations(PARTS,2):
        events=checks(a,b,csgs)["intersectii"]
        if (a,b)==("role","lagare"):
            journal_fits=[item for item in events if kfl_bore_fit(item)]
            events=[item for item in events if not kfl_bore_fit(item)]
        if events:
            clashes[f"{a}/{b}"]=events
    for group,pieces in csgs.items():
        events=[]
        for i,j in itertools.combinations(range(len(pieces)),2):
            probe=checks("a","b",{"a":[pieces[i]],"b":[pieces[j]]})["intersectii"]
            if probe:
                events.append({"corpuri":[i+1,j+1],**{k:v for k,v in probe[0].items() if k!="corpuri"}})
        if events:
            clashes[group]=events
    entry={"B_mm":B,"swing_grade":swing,"H21_mm":h21,"H22_mm":h22,
           "corpuri":sum(len(x) for x in csgs.values()),
           "reazeme_KFL_la_fus":{"numar":len(journal_fits),
                                 "volum_max_discretizare_mm3":max((i["mm3"] for i in journal_fits),default=0)},
           "intersectii_peste_0_5_mm3":clashes}
    if (B,swing,h21,h22)==(-12,10,-5,0):
        entry["glb"]=export_assembly(HERE/"F1-nominal.glb",paths,paths)
    if (B,swing,h21,h22)==(-12,-10,-5,0):
        entry["glb"]=export_assembly(HERE/"F1-pliu.glb",paths,paths)
    if (B,swing,h21,h22)==(16,-10,5,10):
        entry["glb"]=export_assembly(HERE/"F1-piscina.glb",paths,paths)
    return entry


def audit_kfl():
    source=HERE/"F1.scad"
    outputs={}
    for part in KFL_DXF:
        target=HERE/"DXF"/f"{DXF[part]}.dxf"
        run(source,target,{"part":part})
        outputs[DXF[part]]=dxf_segments(target)
    states=[]
    checks_at=((0,10,0,0),(-12,-10,-6,0),(16,-10,10,16),
               (-12,-10,10,16),(16,10,-6,0))
    with TemporaryDirectory(prefix="F1-KFL-") as directory:
        cache=Path(directory)
        views=dict(KFL_RECIPE_VIEWS)
        for case in (*checks_at,*views):
            B,swing,h21,h22=case
            paths={}
            for group in PARTS:
                target=cache/f"{group}.csg"
                run(source,target,{"B":B,"swing":swing,"H21":h21,"H22":h22,"part":group})
                paths[group]=target
            if case in views:
                export_assembly(HERE/views[case],paths,paths)
                continue
            volumes={name:solids(path) for name,path in paths.items()}
            clashes={}
            journal_fits=[]
            for name in PARTS:
                if name=="lagare":
                    result=checks("lagare",name,volumes)["intersectii"]
                    result=[item for item in result if item["corpuri"][0]<item["corpuri"][1]]
                else:
                    result=checks("lagare",name,volumes)["intersectii"]
                if name=="role":
                    journal_fits=[item for item in result if kfl_bore_fit(item)]
                    result=[item for item in result if not kfl_bore_fit(item)]
                if result:
                    clashes[name]=result
            if clashes:
                raise ValueError(f"{case}: coliziuni KFL004 {clashes}")
            states.append({"B_H21_H22_si_lama": [B,h21,h22,swing],
                           "reazeme_KFL_la_fus":len(journal_fits),
                           "volum_max_discretizare_mm3":max((i["mm3"] for i in journal_fits),default=0),
                           "intersectii_peste_0_5_mm3":clashes})
            print(case, "verificat",flush=True)
    report={"geometrie":"ASAHI KFL004, STEP producător",
            "joc_axial_minim_nominal_mm":{"19_20":13,"21_22":12},
            "rezerva_benzi_margine_mm":{"19_20":1,"21_22":4},
            "stari": states,"profile":outputs}
    (HERE/"Audit_lagare_KFL004.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",
                                                  encoding="utf-8")


def main():
    generate_belts()
    filename=HERE/"F1.scad"
    dxf_dest=HERE/"DXF"
    dxf_dest.mkdir(exist_ok=True)
    report={"profiles":{},"states":[]}
    for part,name in DXF.items():
        fn=dxf_dest/f"{name}.dxf"
        run(filename,fn,{"part":part})
        report["profiles"][name]=dxf_segments(fn)
    with TemporaryDirectory(prefix="F1-csg-") as directory:
        cache=Path(directory)
        spread = ((b, swing, h21, h22) for b, swing, (h21, h22)
                  in itertools.product((-12,0,16),(-10,0,10),((-6,0),(10,16))))
        recipes = ((-12,10,-5,0),(-12,-10,-5,0),(16,-10,5,10),(16,10,5,10),
                   (0,0,-3,2),(8,0,-1,4))
        for b,swing,h21,h22 in itertools.chain(spread, recipes):
            record=audit(b,swing,h21,h22,cache,filename)
            report["states"].append(record)
            print(b,swing,h21,h22,{k:len(v) for k,v in record["intersectii_peste_0_5_mm3"].items()},flush=True)
    (HERE/"Audit_CAD.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    if any(row["intersectii_peste_0_5_mm3"] for row in report["states"]):
        raise SystemExit(1)


if __name__=="__main__":
    if sys.argv[1:]==["--lagare"]:
        audit_kfl()
    else:
        main()
