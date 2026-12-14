"""Verify the steel crossmembers, and update the workshop files and GLBs."""

import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import debitare
from r14_coliziuni import checks
from r14_mesh import export_assembly
from r16_drive_audit import run, solids


SOURCE = HERE / "R17_Alimentare.scad"
RECEIVER = HERE / "R17_Receptor_MO.scad"
CASSETTE = HERE / "R17_Caseta_transmisie.scad"
PARTS = (
    ("IN-CHEEK2D", "cheek2d", "R17_MO_cheek2d.dxf", 5, 1),
    ("IN-CHEEK-RETURN2D", "cheek-return2d", "R17_MO_cheek-return2d.dxf", 5, 1),
    ("IN-TR01-FLANSA", "cross-front2d", "R17_MO_TR01-flansa.dxf", 8, 2),
    ("IN-TR02-FLANSA", "cross-rear2d", "R17_MO_TR02-04-flansa.dxf", 8, 6),
    ("IN-TR05-FLANSA", "bed-front2d", "R17_MO_TR05-flansa.dxf", 8, 2),
    ("IN-TR06-FLANSA", "bed-back2d", "R17_MO_TR06-flansa.dxf", 8, 2),
    ("IN-TR07-FLANSA", "optic-end2d", "R17_MO_TR07-flansa.dxf", 8, 2),
    ("IN-TR08-FLANSA", "transfer-end2d", "R17_MO_TR08-flansa.dxf", 8, 2),
)


def audit(directory):
    probes = {"traverse": (SOURCE, {"mode": "crossmembers"}),
              "suruburi": (SOURCE, {"mode": "cross-fasteners"}),
              "suport_pieptene": (SOURCE, {"mode": "transfer-mount"})}
    for mode in ("cheek-left", "cheek-right", "guard-envelope"):
        probes[mode] = (SOURCE, {"mode": mode})
    for mode in ("drive", "rolls", "belts"):
        for travel in (-6, 0, 6):
            probes[f"{mode} / {travel:+}"] = (
                SOURCE, {"mode": mode, "take": travel, "drive_t": travel})
    for angle in (0, 100):
        probes[f"casetă / {angle}°"] = (CASSETTE, {"opening": angle})

    groups = {}
    for index, (name, (source, settings)) in enumerate(probes.items()):
        file = directory / f"audit-{index}.csg"
        run(source, file, settings)
        groups[name] = solids(file)

    report = {}
    audited = ("traverse", "suruburi", "suport_pieptene")
    for assembly in audited:
        for other in groups:
            if other not in audited:
                report[f"{assembly} / {other}"] = checks(assembly, other, groups)
    clashes = {name: result for name, result in report.items()
               if result["intersectii"]}
    if clashes:
        raise ValueError(json.dumps(clashes, indent=2, ensure_ascii=False))
    return report


def audit_takeup(directory):
    probes = {"role_fixe": ("rolls-BCD", 0), "șorț_față": ("guards", 0),
              "traverse": ("crossmembers", 0), "șuruburi": ("cross-fasteners", 0)}
    for setting in range(-10, 11):
        probes[f"A {setting}"] = ("rolls-A", setting)
        probes[f"benzi {setting}"] = ("belts", setting)
    groups = {}
    for name, (mode, travel) in probes.items():
        file = directory / f"take-{len(groups)}.csg"
        run(SOURCE, file, {"mode": mode, "take": travel})
        groups[name] = solids(file)
    reports = {}
    for setting in range(-10, 11):
        pairs = [(f"A {setting}", other) for other in
                 ("role_fixe", "șorț_față", "traverse", "șuruburi")]
        pairs.extend((f"benzi {setting}", other) for other in ("șorț_față", "traverse"))
        results = {f"{a} / {b}": checks(a, b, groups) for a, b in pairs}
        clashes = {name: result for name, result in results.items()
                   if result["intersectii"]}
        if clashes:
            raise ValueError(json.dumps(clashes, indent=2, ensure_ascii=False))
        reports[str(setting)] = results
    return reports


def audit_axial_clearances(directory):
    models = {
        "alimentare": (SOURCE, "mode", ("roll-tubes", "roll-bearings", "belts")),
        "longitudinal": (ROOT / "modules/Longitudinal/LF_29.scad", "part",
                         ("roll-tubes", "roll-bearings", "roll-belts")),
    }
    report = {}
    for model, (source, key, modes) in models.items():
        bounds = {}
        for mode in modes:
            file = directory / f"{model}-{mode}.csg"
            run(source, file, {key: mode})
            bounds[mode] = [box for _, _, box in solids(file)]
        tubes, bearings, belts = map(bounds.get, modes)
        working_band = (min(b[0] for b in belts), max(b[3] for b in belts))
        end_planes = (max(b[3] for b in bearings if b[3]<700),
                      min(b[0] for b in bearings if b[0]>700))
        actual = []
        for tube in (b for b in tubes if b[3]-b[0]>100):
            gaps = (tube[0]-end_planes[0], end_planes[1]-tube[3])
            support = (working_band[0]-tube[0], tube[3]-working_band[1])
            assert min(gaps)>=10 and min(support)>0, (model, gaps, support)
            actual.append({"lungime_țeavă_mm": round(tube[3]-tube[0], 4),
                           "capete_țeavă_X_mm":[round(v, 4) for v in (tube[0], tube[3])],
                           "joc_axial_minim_st_dr_mm": [round(v, 4) for v in gaps],
                           "rezervă_sub_benzi_st_dr_mm": [round(v, 4) for v in support]})
        report[model] = {"planuri_lagăre_și_fixări_X_mm": [round(v, 4) for v in end_planes],
                         "câmp_benzi_X_mm": [round(v, 4) for v in working_band],
                         "role": actual}
    return report


def production_files():
    debitare.DEST = HERE / "Atelier_traverse"
    for name in ("DXF", "STEP"):
        (debitare.DEST / name).mkdir(parents=True, exist_ok=True)
    result = []
    for code, mode, filename, thickness, quantity in PARTS:
        raw = HERE / "Debitare" / filename
        run(SOURCE, raw, {"mode": mode})
        result.append(debitare.sheet({
            "id": code, "source": raw.relative_to(ROOT).as_posix(),
            "t": thickness, "material": "S235JR", "cantitate": quantity,
            "statut": "prototip"
        }))
    return result


def views(directory):
    paths = {}
    for name, source, settings in (
            ("Masă operator", SOURCE, {"mode": "all"}),
            ("Receptoare MO", RECEIVER, {"component": "all"}),
            ("Plăci ancorare MO", RECEIVER, {"component": "seats"}),
            ("Casetă închisă", CASSETTE, {"opening": 0}),
            ("Casetă deschisă", CASSETTE, {"opening": 100})):
        file = directory / f"view-{len(paths)}.csg"
        run(source, file, settings)
        paths[name] = file
    table = ("Masă operator",)
    mounting = table + ("Receptoare MO", "Plăci ancorare MO")
    return {name: export_assembly(HERE / f"{name}.glb", modules, paths)
            for name, modules in (
                ("R17_Alimentare", table),
                ("R17_Alimentare_cu_receptoare", mounting),
                ("R17_Masa_caseta_inchisa", mounting + ("Casetă închisă",)),
                ("R17_Masa_caseta_deschisa", mounting + ("Casetă deschisă",)))}


def main():
    with tempfile.TemporaryDirectory(prefix="r17-traverse-") as directory:
        temporary = Path(directory)
        tests = audit(temporary)
        takeup = audit_takeup(temporary)
        clearances = audit_axial_clearances(temporary)
        parts = production_files()
        previews = views(temporary)
    report = {
        "prag_intersectie_mm3": 0.5,
        "suruburi": {
            "tip": "Bossard BN 2100 3808877 ISO 10642 M6×16",
            "cantitate": 32, "per_capat": 2, "angajare_nominala_mm": 8
        },
        "probe": tests, "cursa_A_mm": [-10, 10], "montaj_lagar_A_grade": 22,
        "probe_cursa_A": takeup, "jocuri_axiale_role": clearances,
        "repere": parts, "vizualizari": previews,
    }
    (HERE / "R17_Audit_traverse.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(tests)} perechi fara intersectie peste prag, "
          f"{len(parts)} repere DXF/STEP si {len(previews)} modele GLB.")


if __name__ == "__main__":
    main()
