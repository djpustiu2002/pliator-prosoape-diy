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
PROGRESS = (0.25, 0.5, 0.75, 1)
PAIRS = (
    ("knives", "template_proxy"), ("knives", "wings"), ("knives", "shell"),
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
    "LF-25_Patina_retur_T2":"ramp-slide",
    "LF-24_Suport_intinzator_rampa_T10":"ramp-rear",
    "LF-23_Sa_actionare_T4":"link23",
    "LF-22_Punte_exterioara_T1p35":"lip22",
    "LF-21_Picior_motor_T8":"leg-motor",
    "LF-20_Racord_rampa_T2":"ramp-cap",
    "LF-19_Suport_rampa_T10": "ramp-seat",
    "LF-01_Obraz_fix_T5": "cheek-front",
    "LF-02_Obraz_intinzator_T5": "cheek-back",
    "LF-03_Lama_T2p5": "knife",
    "LF-04_Placa_motor_T10": "motor",
    "LF-05_Combintrare_T1p35": "transfer-in",
    "LF-06_Combesire_T1p4": "transfer-out",
    "LF-07_Placa_ghidaj_T6": "rail-plate",
    "LF-08_Talpa_cadru_T8": "feet",
    "LF-09_Nervura_comb_T3": "comb-web",
    "LF-10_Ureche_comb_T4": "comb-seat",
    "LF-11_Talpa_portal_T6": "former-foot",
    "LF-12_Placa_mobila_sablon_T7": "former-moving",
    "LF-13_Flansa_motor_sablon_T6": "former-nema",
    "LF-14_Placa_lagar_sablon_T8": "former-drive-bearing",
    "LF-15_Placa_idler_sablon_T8": "former-idler",
    "LF-16_Talpa_motor_sablon_T8": "former-motor-saddle",
    "LF-17_Guseu_port_sablon_T6": "former-gusset",
    "LF-18_Aripa_sprijin_inox_T3": "wing-blank",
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
            if w in (500,700):
                samples[:0] = [("intrare", i/8) for i in range(8)]
            for phase, amount in samples:
                bodies = {}
                sources = {}
                for part in sorted(parts):
                    if part in external:
                        script, settings = external[part]
                    else:
                        script, settings = source, {"part": part}
                        if part in ("knives", "guide_moving", "cylinder_envelope", "template_proxy"):
                            settings["W"] = w
                        if part in ("knives", "guide_moving", "cylinder_envelope"):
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
                if (w, phase, amount) in ((500,"intrare",0), (500,"feed",1), (1000,"left",1)):
                    items = {name: path for name, path in sources.items() if name not in external}
                    slug = f"LF_{w}_{phase}"
                    export_assembly(HERE / f"{slug}.glb", items, items)
                print(w, phase, amount, [pair for pair, events in collisions if events], flush=True)

        extremes = {}
        # The outlet and ramp idlers translate independently. Use the largest format
        # and the right stroke endpoint against the stationary wings and supports.
        for ramp in (-3,3):
            for take in (-6,1):
                target=cache / f"shell_{ramp}_{take}.csg"
                run(source,target,{"part":"shell","ramp_takeup":ramp,"takeup":take})
                bodies["shell"]=solids(target)
                test=[(a,b) for a,b in PAIRS if "shell" in (a,b)]
                hits={f"{a} / {b}":v for a,b in test if (v:=checks(a,b,bodies)["intersectii"])}
                extremes[f"W1000/right/ramp={ramp}/LF={take}"]=hits
    drawings = {}
    for label, selection in PROFILES.items():
        target = HERE / "Debitare" / f"{label}.dxf"
        run(source, target, {"part": f"dxf-{selection}"})
        drawings[label] = dxf_segments(target)
    target = HERE / "LF_Audit_geometric.json"
    target.write_text(json.dumps({
        "revizie":"R36","audit_cazuri": results, "extreme_întindere":extremes, "perechi":PAIRS, "desene": drawings,
        "domeniu": "Perechi rigide relevante în cursa LF, plus racord la cadru și masa de alimentare. Prag volum pozitiv 0,5 mm³.",
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if any(results.values()) or any(extremes.values()):
        raise SystemExit("Există interferențe CAD în LF_Audit_geometric.json")


if __name__ == "__main__":
    main()
