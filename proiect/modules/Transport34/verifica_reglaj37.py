"""Check the enlarged roller 37 travel without changing the working belt poses."""

import json
import re
import sys
from math import hypot
from pathlib import Path
from tempfile import TemporaryDirectory

from prelungeste_traseu34 import contours, neutral_length
from shapely.geometry import Point, Polygon, box


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
from r14_coliziuni import checks
from r16_drive_audit import run, solids

SOURCE = HERE / "R25_Modul_34.scad"
SCAD = SOURCE.read_text(encoding="utf-8")
MIN = int(re.search(r"z37_min=(\d+);", SCAD)[1])
MAX = int(re.search(r"z37_max=(\d+);", SCAD)[1])
GUIDE_BASE = int(re.search(r"z37_base_top=(\d+);", SCAD)[1])
WINDOW = box(2472, 312, 2547, 383).buffer(5, quad_segs=8)
YOKE_WINDOW = box(2472, 128, 2547, 214).buffer(5, quad_segs=8)


def belt_study():
    text = (HERE / "R31_Date_traseu34.scad").read_text(encoding="utf-8")
    records = json.loads(text.split("trasee=", 1)[1].strip().rstrip(";"))
    belt = {}
    min_roller_gap = float("inf")
    min_wall_gap = float("inf")
    min_yoke_belt_gap = float("inf")
    min_yoke_wall_gap = float("inf")
    for pose, points, *_ in records:
        axes = [point[:] for point in points]
        extent = {}
        for z in range(MIN, MAX + 1):
            axes[2][1] = z
            outer, inner, _ = contours(axes)
            y, _, r = axes[2]
            yoke = box(y-18, z-197, y+18, z-157)
            min_wall_gap = min(min_wall_gap, WINDOW.boundary.distance(Point(y, z)) - 12.5)
            assert YOKE_WINDOW.contains(yoke)
            min_yoke_wall_gap = min(min_yoke_wall_gap, YOKE_WINDOW.boundary.distance(yoke))
            min_yoke_belt_gap = min(min_yoke_belt_gap, Polygon(outer,[inner]).distance(yoke))
            min_roller_gap = min(min_roller_gap, *(hypot(y-yy, z-zz)-abs(r)-abs(rr)
                                                  for j, (yy, zz, rr) in enumerate(axes) if j != 2))
            if z in (MIN, MAX):
                extent[z] = round(neutral_length(axes), 3)
        belt[pose] = extent
    assert min_roller_gap > 10 and min_wall_gap > 4 and min_yoke_wall_gap > 4 and min_yoke_belt_gap > 4
    return {
        "puncte_traseu_verificate": len(records) * (MAX - MIN + 1),
        "joc_minim_tambur_37_fata_de_celelalte_role_mm": round(min_roller_gap, 3),
        "joc_minim_fus_25_fata_de_fereastra_obrajilor_mm": round(min_wall_gap, 3),
        "joc_minim_traversa_mobila_fata_de_fereastra_obrajilor_mm": round(min_yoke_wall_gap, 3),
        "joc_minim_traversa_mobila_fata_de_banda_mm": round(min_yoke_belt_gap, 3),
        "lungimea_neutra_a_conturului_la_capete_mm": belt,
    }


def collision_study():
    static = ("cadru", "pereti", "fixe", "suruburi")
    movable = ("tensionare", "arcuri37", "role")
    with TemporaryDirectory(prefix="reglaj-37-") as temporary:
        cache = Path(temporary)
        geometry = {}
        for part in static:
            path = cache / f"{part}.csg"
            run(SOURCE, path, {"part":part})
            geometry[part] = solids(path)
        for pose in (47, 48, 49):
            for z in (MIN, MAX):
                for part in movable:
                    path = cache / f"{part}-{pose}-{z}.csg"
                    run(SOURCE, path, {"part":part,"pozitie":pose,"z37_control":z})
                    geometry[part] = solids(path)
                for part in movable:
                    other = static + movable[movable.index(part)+1:]
                    for target in other:
                        clashes = checks(part,target,geometry)["intersectii"]
                        assert not clashes, (pose,z,part,target,clashes)
    return 6


def axial_study():
    audit = {}
    with TemporaryDirectory(prefix="joc-axial-34-") as temporary:
        cache = Path(temporary)
        for pose in (47, 48, 49):
            geometry = {}
            for part in ("role", "fixe", "pivot", "tensionare"):
                path = cache / f"{pose}-{part}.csg"
                run(SOURCE, path, {"part":part, "pozitie":pose})
                geometry[part] = solids(path)
            tubes = [bounds for _, _, bounds in geometry["role"] if abs(bounds[3]-bounds[0]-458)<.01]
            assert len(tubes) == 7
            data = {}
            for index, tube in enumerate(tubes, 1):
                group = "tensionare" if index == 3 else "pivot" if index == 5 else "fixe"
                y, z = (tube[1:3]+tube[4:6])/2
                left, right = [], []
                for _, _, limits in geometry[group]:
                    if limits[3]-limits[0] > 70 or not (
                        limits[1]-45 < y < limits[4]+45 and limits[2]-45 < z < limits[5]+45
                    ):
                        continue
                    if limits[3] < 700:
                        left.append(tube[0]-limits[3])
                    elif limits[0] > 700:
                        right.append(limits[0]-tube[3])
                gap = min(left), min(right)
                assert min(gap) >= 10, (pose,index,gap)
                data[f"34.{index}"] = {"joc_minim_stanga_dreapta_mm": [round(x,3) for x in gap]}
            audit[pose] = data
    return audit


if __name__ == "__main__":
    reference = json.loads((HERE / "R31_Audit_extensie_34.json").read_text(encoding="utf-8"))
    low, high = reference["modificare"]["Z37_min_max_compensat_mm"]
    audit = {"cursa_ax_Z37_mm": [MIN,MAX], "cursa_utila_mm": MAX-MIN,
             "cursa_functionala_Z37_mm": [low,high],
             "rezerva_sub_deasupra_cursei_functionale_mm": [round(low-MIN,3),round(MAX-high,3)],
             "joc_bucsa_fata_de_talpa_in_pozitia_inferioara_mm": MIN-199-GUIDE_BASE}
    audit.update(belt_study())
    audit["pozitii_CAD_la_opritor_fara_intersectii"] = collision_study()
    audit["jocuri_axiale_fata_de_portlagare_si_suruburi"] = axial_study()
    (HERE / "Audit_reglaj37.json").write_text(json.dumps(audit,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
