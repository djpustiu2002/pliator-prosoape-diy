"""Rebuild longitudinal CAD and verify moving solids at every specified format."""

import itertools
import json
import sys
import tempfile
from pathlib import Path


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
from r14_coliziuni import checks
from r14_mesh import export_assembly
from r16_drive_audit import dxf_segments, run, solids


FORMATS = (500, 700, 900, 1000)
PROGRESS = tuple(i/6 for i in range(1,7))
PAIRS = tuple(("deflector",a) for a in ("wings","shell","structure","template_proxy","knives","guide_moving","guide_fixed","operator","frame","motor","transfers","cylinder_envelope")) + (
    ("knife-S","knife-D"), ("knives", "template_proxy"), ("knives", "wings"), ("knives", "shell"),
    ("knives", "structure"), ("knives", "guide_fixed"), ("knives", "motor"),
    ("guide_moving", "shell"), ("guide_moving", "structure"), ("guide_moving", "template_proxy"),
    ("guide_moving", "wings"), ("cylinder_envelope", "shell"), ("cylinder_envelope", "structure"),
    ("cylinder_envelope", "guide_fixed"), ("template_proxy", "shell"), ("template_proxy", "wings"),
    ("template_proxy", "structure"), ("template_proxy", "guide_fixed"), ("template_proxy", "motor"),
    ("template_proxy", "transfers"), ("template_proxy", "operator"), ("template_proxy", "frame"),
    ("wings", "operator"), ("guide_fixed", "structure"), ("cylinder_envelope","guide_moving"), ("cylinder_envelope","knives"), ("shell", "wings"), ("shell", "transfers"), ("shell", "operator"),
    ("shell", "structure"), ("motor", "structure"), ("motor", "wings"), ("structure", "operator"),
    ("motor", "shell"), ("wings", "structure"), ("shell", "guide_fixed"), ("transfers", "wings"), ("knives", "operator"),
)
PROFILES = {
    "LF38-N":"deflector","LF38-H":"shim","LF38-L":"knife", "LF38-I":"index",
    "LF-02":"cheek-back", "LF-18":"wing-blank", "LF-25R":"return-rail",
    "LF-26":"former-flat", "LF-09":"comb-web", "LF-23R":"link23", "LF-27":"saddle-front",
}
def main():
    source = HERE / "LF_29.scad"
    parts = {p for pair in PAIRS for p in pair}
    external = {
        "operator": (HERE.parent / "Alimentare" / "R17_Alimentare.scad", {"mode": "all"}),
        "frame": (HERE.parent / "Cadru" / "Cadru_comun.scad", {"part": "all"}),
    }
    results = {}
    checked = {}
    with tempfile.TemporaryDirectory(prefix="lf-probe-") as tmp:
        cache = Path(tmp)
        evaluated = {}
        for w in FORMATS:
            samples = [("feed", 1), *itertools.product(("left", "right"), PROGRESS)]
            samples[:0] = [("intrare", 0)]
            for phase, amount in samples:
                bodies = {}
                sources = {}
                for part in sorted(parts):
                    if part in external:
                        script, settings = external[part]
                    else:
                        script, settings = source, {"part": part}
                        if part in ("deflector","knife-S","knife-D","knives","guide_moving","cylinder_envelope","template_proxy","wings","shell","structure"):
                            settings["W"] = w
                        if part in ("knife-S","knife-D","knives", "guide_moving", "cylinder_envelope"):
                            settings.update(phase=phase, progress=amount)
                    key = (part, tuple(settings.items()))
                    if key not in evaluated:
                        target = cache / f"{len(evaluated)}.csg"
                        run(script, target, settings)
                        evaluated[key] = (target, solids(target))
                    sources[part], bodies[part] = evaluated[key]
                collisions = []
                for a, b in PAIRS:
                    key = (sources[a], sources[b])
                    if key not in checked:
                        checked[key] = checks(a, b, bodies)["intersectii"]
                    collisions.append(((a, b), checked[key]))
                results[f"{w}/{phase}/{amount}"] = {f"{a} / {b}": c for (a, b), c in collisions if c}
                if (w, phase, amount) in ((500,"intrare",0),(500,"feed",1),(500,"left",1),(700,"feed",1),(900,"feed",1),(1000,"right",1)):
                    items = {name: path for name, path in sources.items() if name not in external and name not in ("knife-S","knife-D")}
                    slug = f"LF38_{w}_{phase}"
                    export_assembly(HERE / f"{slug}.glb", items, items)
                print(w, phase, amount, [pair for pair, events in collisions if events], flush=True)

        extremes = {}
        # The outlet and ramp idlers translate independently. Use the largest format
        # and the right stroke endpoint against the stationary wings and supports.
        for ramp in (0,):
            for take in (-6,1):
                target=cache / f"shell_{ramp}_{take}.csg"
                run(source,target,{"W":1000,"part":"shell","ramp_takeup":ramp,"takeup":take})
                bodies["shell"]=solids(target)
                test=[(a,b) for a,b in PAIRS if "shell" in (a,b)]
                hits={f"{a} / {b}":v for a,b in test if (v:=checks(a,b,bodies)["intersectii"])}
                extremes[f"W1000/right/ramp={ramp}/LF={take}"]=hits
    drawings = {}
    for label, selection in PROFILES.items():
        target = HERE / "Debitare" / f"{label}.dxf"
        run(source, target, {"part": f"dxf-{selection}"})
        drawings[label] = dxf_segments(target)
    extent=drawings["LF38-L"]["limite"][0]
    assert abs(max(e[2] for e in drawings["LF38-L"]["limite"])-377)<0.06,extent
    target = HERE / "LF_Audit_geometric.json"
    target.write_text(json.dumps({
        "revizie":"R38","correction":10,"audit_cazuri": results, "extreme_întindere":extremes, "perechi":PAIRS, "desene": drawings,
        "domeniu": "Perechi rigide relevante în cursa LF, plus racord la cadru și masa de alimentare. Prag volum pozitiv 0,5 mm³.",
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if any(results.values()) or any(extremes.values()):
        raise SystemExit("Există interferențe CAD în LF_Audit_geometric.json")


if __name__ == "__main__":
    main()
