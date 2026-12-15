"""Rebuild the current CAD and audit rigid interfaces between modules in global mm."""

import argparse
import itertools
import json
import sys
import tempfile
from pathlib import Path

from r14_coliziuni import checks
from r14_mesh import export_assembly
from r16_drive_audit import run, solids


ROOT=Path(__file__).resolve().parents[1]
MOD=ROOT/"modules"
OUT=ROOT/"Ansamblu"
STAGES={
    "01_Cadru": ("CA",),
    "02_Alimentare_28": ("CA","MO"),
    "03_Longitudinala_29": ("CA","MO","LF"),
    "04_F1": ("CA","MO","LF","F1"),
    "05_Bucla_34": ("CA","MO","LF","F1","T34"),
    "06_Presoare_si_iesire_50": ("CA","MO","LF","F1","T34","PF2"),
}


def sources(state, single_cylinder=False, coaxial=False):
    settings_34={"pozitie":state["p"]}
    settings_f1={"B":state["b"],"swing":state["swing"],
                 "H21":state.get("h21", 0),"H22":state.get("h22", 0)}
    settings_pres={"b":state["b"],"c31":state["c31"],"c32":state["c32"]}
    parts = {
        "Masa operatorului": ("MO","Alimentare/R17_Alimentare.scad",{"mode":"all"}),
        "Receptoarele mesei": ("MO","Alimentare/R17_Receptor_MO.scad",{"component":"all"}),
        "Plăcile receptoarelor": ("MO","Alimentare/R17_Receptor_MO.scad",{"component":"seats"}),
        "Caseta transmisiei mesei": ("MO","Alimentare/R17_Caseta_transmisie.scad",{"component":"all","opening":0}),
        "Cadru și racorduri": ("CA","Cadru/Cadru_comun.scad",{"part":"all"}),
        "Lonjeroane fixe și suporturi 34": ("CA","Transport34/R25_Modul_34.scad",{"part":"cadru"}),
        **{f"LF · {part}":("LF","Longitudinal/LF_29.scad",{"part":part,"W":state["W"]})
           for part in ("structure","shell","wings","template_proxy","knives","guide_fixed",
                        "guide_moving","motor","transfers","cylinder_envelope")},
        **{f"F1 · {part}":("F1","F1/F1.scad",{"part":part,**settings_f1})
           for part in ("carcase","benzi","role","lagare","ghidaje","lama","pneumatica","motoare",
                        "transfer","presoare")},
        **{f"34 · {part}":("T34","Transport34/R25_Modul_34.scad",{"part":part,**settings_34})
           for part in ("banda","pereti","role","fixe","suruburi","pivot","brat35",
                        "suport35","pneumatic35","tensionare","arcuri37","index35")},
        **{f"M34 · {part}":("T34","Transport34/M34_Actionare.scad",{"part":part})
           for part in ("console","motor","coupling","guard")},
        **{f"Presoare · {part}":("PF2","Presoare/Presoare.scad",
                                {"part":part,**settings_pres,**({"J39":False,"J40":True} if part=="jeturi" else {})})
           for part in ("31R","32R","31G","32G","50","jeturi")},
    }
    if state.get("lf37"):
        for key,(group,script,options) in parts.items():
            if group=="LF":
                parts[key]=(group,"LF37/LF_29.scad",options)
    if state.get("intrare"):
        for name in ("knives", "guide_moving", "cylinder_envelope"):
            parts[f"LF · {name}"][2].update(phase="intrare",progress=0)
    if single_cylinder:
        for part in ("brat35", "suport35", "pneumatic35", "index35"):
            del parts[f"34 · {part}"]
        parts["34 · pivot"][2]["left35"] = 244
        parts.update({
            f"35 · {part}": ("T34", "Transport34/R27_SC50_35.scad", {"part": part, **settings_34})
            for part in ("crank", "cylinder", "saddle", "dog", "stops")
        })
    if coaxial:
        for i in (0,1):
            number=31+i
            parts[f"Presoare · {number}R"]=(
                "PF2","Presoare/R35_Pivot_coaxial.scad",
                {"part":"all","k":i,"h":state[f"c{number}"],"B":state["b"]})
            parts[f"Presoare · {number}G"][2]["part"]=f"{number}fix"
    if state.get("drop32"):
        if not coaxial or state["p"] != 49:
            raise ValueError("R37 banc 32 necesită poziția 49 și pivoți coaxiali")
        for letter in "RG":
            parts[f"Presoare · 32{letter}"][2].update(drop32=state["drop32"])
        parts["Presoare · jeturi"][2].update(f2_jet_down_degrees=[36,44.59])
    if state.get("directA1"):
        if not coaxial or state["p"]!=49 or state.get("drop32") or state["c32"] or not state.get("lf37"):
            raise ValueError("A1 este direct, fără 32, J40 sau indexare")
        for key,(group,script,options) in list(parts.items()):
            if group=="PF2" and options.get("part") in ("32fix","jeturi") or key=="Presoare · 32R":
                del parts[key]
            if script=="Transport34/R25_Modul_34.scad" and group=="T34":
                if options["part"] in ("role","tensionare","pereti","banda","fixe","suruburi"):
                    options["directA1"]=True
                else:del parts[key]
            elif script=="Transport34/R27_SC50_35.scad":
                del parts[key]
        parts["34 · manual37"]=("T34","Transport34/R25_Modul_34.scad",dict(part="manual37",pozitie=49,directA1=True))
    return parts


def main(out, coaxial=False, intrare=False, lf37=False):
    out.mkdir(parents=True,exist_ok=True)
    stages_dir=out/"Etape"
    stages_dir.mkdir(exist_ok=True)
    modes={
        "Evacuare":dict(p=49,b=16,c31=64,c32=0,swing=10,W=1000,h21=5,h22=10),
        "Pliere":dict(p=47,b=16,c31=0,c32=32,swing=-10,W=1000,h21=5,h22=10),
        "Maini":dict(p=49,b=-12,c31=6,c32=0,swing=10,W=500,h21=-5,h22=0),
        "Piscina":dict(p=49,b=16,c31=62,c32=0,swing=10,W=1000,h21=5,h22=10),
    }
    if lf37:
        if not coaxial or intrare or out.resolve()==OUT.resolve():
            raise ValueError("R37 folosește un director separat și pivoți coaxiali")
        modes["Intrare"]=dict(modes["Maini"],c31=0,intrare=True)
        for v in modes.values():
            v["lf37"]=True
    if intrare:
        if not coaxial:
            raise ValueError("Intrarea R36 cere pivoți coaxiali")
        modes={"Intrare":dict(modes["Maini"], c31=0, intrare=True)}
    results={}
    with tempfile.TemporaryDirectory(prefix="pliator-integrat-") as work:
        cache=Path(work)
        paths={}
        bodies={}
        for mode,state in modes.items():
            single_cylinder=state["p"]!=48
            spec=sources(state,single_cylinder=single_cylinder,coaxial=coaxial)
            files={}
            geometry={}
            for name,(group,source,settings) in spec.items():
                identifier=(source,tuple(settings.items()))
                if identifier not in paths:
                    path=cache/f"{len(paths)}.csg"
                    run(MOD/source,path,settings)
                    paths[identifier]=path
                    bodies[identifier]=solids(path)
                files[name]=paths[identifier]
                geometry[name]=bodies[identifier]
            audit={}
            for a,b in itertools.combinations(spec,2):
                if spec[a][0]==spec[b][0] and not (coaxial and spec[a][0]=="PF2"):
                    continue
                clashes=checks(a,b,geometry)["intersectii"]
                if clashes:
                    audit[f"{a} / {b}"]=clashes
            assembled=export_assembly(out/f"Utilaj_{mode}.glb",files,files)
            results[mode]={"revizie":"R37" if lf37 else "R36" if coaxial else "R34","setari":state,"numar_module":len({v[0] for v in spec.values()}),
                           "circuit_F2":"J40, studiu 47 spre 49, ieșire directă", "actionare35":"R27 SC50" if single_cylinder else "R26 referință 48",
                           "noduri_geometrie":assembled["noduri_geometrie"],"interferente":audit}
            print(mode, {key: len(events) for key,events in audit.items()},flush=True)
            if mode=="Maini" and not lf37:
                stage_results={}
                for stage,groups in STAGES.items():
                    # The last stage is the same CAD already exported for this working pose.
                    stage_file=out/f"Utilaj_{mode}.glb" if stage==next(reversed(STAGES)) else stages_dir/f"{stage}.glb"
                    selection={name:path for name,path in files.items() if spec[name][0] in groups}
                    preview=assembled if stage_file.parent==out else export_assembly(stage_file,selection,selection)
                    clashes={pair:items for pair,items in audit.items() if all(
                        spec[name][0] in groups for name in pair.split(" / "))}
                    stage_results[stage]={"fisier":stage_file.relative_to(out).as_posix(),
                                          "module":list(groups),"noduri_geometrie":preview["noduri_geometrie"],
                                          "interferente_intre_module":clashes}
                    print(stage,preview["noduri_geometrie"],"noduri",flush=True)
        if out == OUT:
            for id,part in (("CB-TALPA","dx-base"),("CB-COLIER","dx-clamp"),
                            ("CB-A1","dx-a1"),("CB-A2","dx-a2"),("CB-A3","dx-a3"),("CB-B","dx-b")):
                run(MOD/"Cadru/Cadru_comun.scad",MOD/"Cadru"/f"{id}.dxf",{"part":part})
    if intrare:
        (out/"Audit_intrare.json").write_text(json.dumps(results,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        if results["Intrare"]["interferente"]:
            raise SystemExit(1)
        return
    (out/"Audit_interfete.json").write_text(json.dumps(results,ensure_ascii=False,indent=2)+"\n",
                                             encoding="utf-8")
    if lf37:
        if any(case["interferente"] for case in results.values()):
            raise SystemExit(1)
        return
    (stages_dir/"Audit_etape.json").write_text(json.dumps(stage_results,ensure_ascii=False,indent=2)+"\n",
                                               encoding="utf-8")
    if any(case["interferente"] for case in results.values()):
        raise SystemExit(1)


if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destinatie", type=Path, default=OUT)
    parser.add_argument("--coaxial", action=argparse.BooleanOptionalAction, default=True,
                        help="Folosește configurația R36 cu pivoți coaxiali, activă implicit.")
    parser.add_argument("--intrare", action="store_true",help="Poziția suplimentară de încărcare 500 mm cu lame retrase.")
    parser.add_argument("--lf37",action="store_true",help="Include rampele joase. Specifică și --destinatie.")
    args=parser.parse_args()
    if not args.coaxial and args.destinatie.resolve()==OUT:
        parser.error("Pentru o variantă istorică specifică o destinație separată.")
    main(args.destinatie.resolve(), args.coaxial, args.intrare, args.lf37)
