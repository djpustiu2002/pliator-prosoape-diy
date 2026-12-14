"""Export actuated roller 34 plus its current drive for collision review."""

import itertools
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from r14_coliziuni import checks
from r14_mesh import export_assembly
from r16_drive_audit import run, solids


ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "modules/Transport34"
ROL = DEST / "R25_Modul_34.scad"
DRV = DEST / "M34_Actionare.scad"
SOURCE = {
    ROL: ["banda", "role", "cadru", "pereti", "fixe", "suruburi", "pivot",
          "brat35", "suport35", "pneumatic35", "tensionare", "arcuri37", "index35"],
    DRV: ["console", "motor", "coupling", "guard"],
}


def main():
    audit = {}
    with TemporaryDirectory(prefix="pliator34-") as work:
        cache = Path(work)
        for state in (47, 48, 49):
            paths = {}
            for source, parts in SOURCE.items():
                for part in parts:
                    suffix = state if source == ROL else "drive"
                    path = cache / f"{suffix}-{part}.csg"
                    if not path.exists():
                        settings = {"part": part}
                        if source == ROL:
                            settings["pozitie"] = state
                        run(source, path, settings)
                    paths[part] = path
            geometry = {name: solids(path) for name, path in paths.items()}
            results = {}
            for a, b in itertools.combinations_with_replacement(geometry, 2):
                overlap = checks(a, b, geometry)["intersectii"]
                relevant = [x for x in overlap if a != b or x["corpuri"][0] < x["corpuri"][1]]
                if relevant:
                    results[f"{a}/{b}"] = relevant
            audit[state] = results
            print(state, {k: len(v) for k, v in results.items()}, flush=True)
            glb = DEST / f"Transport34_{state}_montat.glb"
            export_assembly(glb, paths, paths)
        for source, names in ((ROL, ("dxf-perete-motor",)),
                              (DRV, ("dxf-gear", "dxf-wall", "dxf-web", "dxf-guard-flat", "dxf-guard-side"))):
            for name in names:
                run(source, DEST / f"M34-{name[4:]}.dxf", {"part": name})
        run(ROL, DEST / "R31_Perete34_5mm_prototip.dxf", {"part": "dxf-perete"})
    (DEST / "Audit_34_integrat.json").write_text(json.dumps(audit, indent=2, ensure_ascii=False)+"\n",
                                                  encoding="utf-8")


if __name__ == "__main__":
    main()
