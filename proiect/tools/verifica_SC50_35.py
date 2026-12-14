"""Verify the single-cylinder 35 against the current mounted modules."""

import argparse
import itertools
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from asambleaza import MOD, OUT, sources
from r14_coliziuni import checks
from r14_mesh import export_assembly
from r16_drive_audit import run, solids


MODULE = MOD / "Transport34"
SOURCE = MODULE / "R27_SC50_35.scad"
DRAWINGS = ("crank", "cheek", "receptor", "rear-lug", "dog", "stop-web",
            "stop-receiver", "stop-cheek", "stop-base", "stop-gusset",
            "saddle-base", "saddle-rib", "stop-block")
POSES = {
    49: {"b": -12, "W": 500, "c31": 6, "c32": 0, "swing": -10},
    101: {"b": 0, "W": 700, "c31": 35, "c32": 20, "swing": -5},
    102: {"b": 0, "W": 700, "c31": 20, "c32": 20, "swing": 0},
    103: {"b": 16, "W": 1000, "c31": 40, "c32": 22, "swing": 5},
    104: {"b": 16, "W": 1000, "c31": 30, "c32": 20, "swing": 10},
    47: {"b": 16, "W": 1000, "c31": 0, "c32": 20, "swing": 10},
}


def contact_area(moving, supports, axis):
    shift = [0.0, 0.0, 0.0]
    shift[abs(axis) - 1] = 0.02 if axis > 0 else -0.02
    probe = moving[0].translate(shift)
    area = 0.0
    for solid, _, _ in supports:
        common = probe ^ solid
        if not common.is_empty():
            area += common.volume() / 0.02
    return round(area, 1)


def mounting_faces(geometry):
    frame = geometry["Lonjeroane fixe și suporturi 34"][:2]
    saddle = geometry["35 · saddle"]
    stops = geometry["35 · stops"]
    interfaces = {
        "Receptor cilindru pe exteriorul lonjeronului": (saddle[0], frame, 1, 3000),
        "Placa cilindrului pe receptor": (saddle[1], saddle[:1], 1, 6800),
        "Receptor opritoare pe exteriorul lonjeronului": (stops[1], frame, 1, 2800),
        "Placa opritoarelor pe receptor": (stops[2], stops[1:2], 1, 7000),
        "Montant opritoare pe talpă": (stops[0], stops[3:4], -3, 660),
        "Bloc filet 49 pe montant": (stops[14], stops[:1], -1, 540),
        "Bloc filet 47 pe montant": (stops[17], stops[:1], -1, 540),
    }
    return {
        name: {"arie_CAD_mm2": contact_area(body, sockets, axis), "minim_proiect_mm2": minimum}
        for name, (body, sockets, axis, minimum) in interfaces.items()
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--longitudinal", type=Path, help="Use a frozen longitudinal CAD revision")
    parser.add_argument("--poses", type=int, nargs="+", choices=POSES, default=list(POSES))
    args = parser.parse_args()
    audit = {}
    with TemporaryDirectory(prefix="pliator-r27-35-") as work:
        cache = Path(work)
        compiled = {}
        for position in args.poses:
            state = POSES[position]
            spec = {
                name: (MOD / source, parameters)
                for name, (_, source, parameters) in sources(dict(state, p=position), single_cylinder=True).items()
            }
            additions = {name for name, (source, _) in spec.items() if source == SOURCE}
            if args.longitudinal:
                for name, (source, parameters) in spec.items():
                    if source.name == "LF_29.scad":
                        spec[name] = (args.longitudinal, parameters)
            geometry = {}
            files = {}
            for name, (source, parameters) in spec.items():
                key = (source, tuple(parameters.items()))
                if key not in compiled:
                    csg = cache / f"{len(compiled)}.csg"
                    run(source, csg, parameters)
                    compiled[key] = (csg, solids(csg))
                files[name], geometry[name] = compiled[key]
            failures = {}
            for a, b in itertools.combinations_with_replacement(spec, 2):
                if a not in additions and b not in additions:
                    continue
                clashes = checks(a, b, geometry)["intersectii"]
                if a == b:
                    clashes = [c for c in clashes if c["corpuri"][0] < c["corpuri"][1]]
                if clashes:
                    failures[f"{a} / {b}"] = clashes
            faces = mounting_faces(geometry) if position == 49 else {}
            report = {"parametri": state, "interferente": failures, "reazeme": faces}
            audit[position] = report
            print(position, {pair: len(found) for pair, found in failures.items()}, flush=True)
            for name, face in faces.items():
                print(name, face, flush=True)
            if position in (47, 49) and not failures and not args.longitudinal:
                target = OUT / f"R27_SC50_Utilaj_{position}.glb"
                report["vedere"] = target.name
                report["noduri"] = export_assembly(target, files, files)["noduri_geometrie"]
        report_path = MODULE / "R27_SC50_Audit.json"
        if args.longitudinal or args.poses != list(POSES):
            report_path = OUT.parent / "build" / "R27_SC50_diagnostic.json"
            report_path.parent.mkdir(exist_ok=True)
        report_path.write_text(json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        if any(case["interferente"] or any(
            item["arie_CAD_mm2"] < item["minim_proiect_mm2"] for item in case["reazeme"].values()
        ) for case in audit.values()):
            raise SystemExit(1)
        if args.longitudinal or args.poses != list(POSES):
            return
        folder = MODULE / "R27_Debitare"
        folder.mkdir(exist_ok=True)
        for part in DRAWINGS:
            run(SOURCE, folder / f"{part}.dxf", {"part": f"dxf-{part}"})


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
