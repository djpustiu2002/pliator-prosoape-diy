"""Verify portal against the R26 assembly and export illustrative CAD."""

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT/"tools"))

from r14_coliziuni import checks
from r14_mesh import export_assembly
from r16_drive_audit import run, solids


SOURCES = {
    "Alimentare R26": (ROOT/"modules/Alimentare/R17_Alimentare.scad", {"mode":"all"}),
    "Receptor alimentare": (ROOT/"modules/Alimentare/R17_Receptor_MO.scad", {"component":"all"}),
    "Casetă transmisie": (ROOT/"modules/Alimentare/R17_Caseta_transmisie.scad", {"component":"all"}),
    "Cadru R26": (ROOT/"modules/Cadru/Cadru_comun.scad", {"part":"all"}),
    "Portal lățime": (HERE/"Latime.scad", {"part":"frame"}),
    "Carcasă optică 2490": (HERE/"Latime.scad", {"part":"sensor"}),
    "Fascicul orientativ": (HERE/"Latime.scad", {"part":"beam"}),
}


def main():
    with TemporaryDirectory(prefix="pliator-latime-") as tmp:
        cache=Path(tmp)
        paths={}
        bodies={}
        for i,(name,(source,options)) in enumerate(SOURCES.items()):
            paths[name]=cache/f"{i}.csg"
            run(source,paths[name],options)
            bodies[name]=solids(paths[name])

        modules=list(SOURCES)
        interference={}
        for name in modules[4:6]:
            for existing in modules[:4]:
                overlap=checks(name,existing,bodies)["intersectii"]
                if overlap:
                    interference[f"{name}/{existing}"]=overlap
        assert not interference, interference
        clearance = cache/"optical-clearance.csg"
        run(HERE/"Latime.scad",clearance,{"part":"optical-clearance"})
        bodies["Spațiu optic"] = solids(clearance)
        optical_interference = {
            existing: overlap for existing in modules[:5]
            if (overlap:=checks("Spațiu optic",existing,bodies)["intersectii"])
        }
        assert not optical_interference, optical_interference
        design=export_assembly(HERE/"LAT01_Vedere_montata.glb",modules,paths)
    span=1820
    thickness=3
    area=60**2-(60-2*thickness)**2
    inertia=(60**4-(60-2*thickness)**4)/12
    weight=area*7.85e-6*9.81
    optical_mass=1.5+9.8758*0.45359237
    estimate=(5*weight*span**4/384 + (optical_mass+4)*9.81*span**3/48)/(200000*inertia)
    audit = {
        "interferente_corpuri_rigide_mm3": interference,
        "interferente_culoar_optic_peste_Z920_mm3": optical_interference,
        "prag_interferenta_mm3":0.5,
        "geometrii_reimportate":design["noduri_geometrie"],
        "sageata_grinda_estimare_mm": round(estimate,3),
        "cota_nominala_plan_masurare_Y_mm": -760,
        "nota": "Săgeată statică grindă simplu rezemată, greutate proprie, senzor și carcasă "
                "plus 4 kg accesorii. Eliberarea necesită verificarea ancorării, vibrațiilor "
                "și vizibilității reale prin geamurile optice.",
    }
    (HERE/"Audit_CAD.json").write_text(json.dumps(audit,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    for mode,name in (("dxf-foot","LAT-01_Talpa"),("dxf-gusset","LAT-02_Guseu"),("dxf-mount","LAT-03_Adaptor")):
        run(HERE/"Latime.scad",HERE/f"{name}.dxf",{"part":mode})
    print(f"{design['noduri_geometrie']} geometrii, fara interferente portal/masina")


if __name__=="__main__":
    main()
