"""Screen a rigid presser cassette pivoting on the rear roller axis."""

import json
import math

from shapely.affinity import rotate, translate
from shapely.geometry import LineString, Polygon

from genereaza_trasee_elastice import HOME, MAX_OPENING, FLOAT_INDEX, THICKNESS, belt_outline
from geometrie import band
from simuleaza_ciclu_F2_R31 import HERE, build, motion_outline


def evaluate(cassette, rear, indices, phases):
    offset = 16 if cassette else 0
    y, z, _ = HOME[cassette][rear]
    nose_y, nose_z, _ = HOME[cassette][FLOAT_INDEX[cassette]]
    dy, dz = nose_y-y, nose_z-z
    origin = y+offset, z
    direction = 1 if dy > 0 else -1
    nominal = Polygon(belt_outline([HOME[cassette][i] for i in indices], THICKNESS))
    rest = translate(nominal, xoff=offset)
    front_belt = band("20", offset) if cassette else band("19")
    poses, overlaps = [], []
    for step in range(251):
        angle = direction*step/10
        angle_rad = math.radians(angle)
        lift = dy*math.sin(angle_rad) + dz*(math.cos(angle_rad)-1)
        pose = rotate(rest, angle, origin)
        poses.append((lift, pose))
        overlaps.append((lift, pose.intersection(front_belt).area))
        if lift >= MAX_OPENING[cassette]:
            break
    collision = next(((round(h, 3), round(area, 3)) for h, area in overlaps if area > .1), None)
    paths = []
    for phase in phases:
        if all(contact["sectiune"] != 31+cassette for contact in phase["contacte"]):
            continue
        route = LineString([(y, z) for _, y, z in phase["traseu"]])
        textile = motion_outline(poses, route, phase["t_mm"], 31+cassette)
        paths.append({"faza": phase["nume"],
                      "marja_mm": round(textile["marja_la_cursa_maxima_mm"],3),
                      "primele_puncte_blocate_mm": textile["puncte_blocate_mm"]})
    return {"presor": 31+cassette, "role_pastrate": [i+1 for i in indices], "pivot_YZ_mm": origin,
            "rotatie_grade": angle, "ridicare_tambur_mm": round(lift,3),
            "prima_intersectie_cu_F1_ridicare_mm_arie_mm2": collision,
            "suprafata_maxima_intersectie_cu_F1_mm2": round(max(a for _,a in overlaps),3),
            "traseu_piscina": paths}


if __name__ == "__main__":
    phases = build(HERE/"F2_Trasee_elastice.scad")["cadre"]
    cases = [(0,0,(0,1,2,3,4)), (1,3,(0,1,2,3)), (1,3,(0,3))]
    results = [evaluate(*case, phases) for case in cases]
    report = json.dumps(results, ensure_ascii=False, indent=2)
    (HERE/"Audit_pivot_posterior_R34.json").write_text(report+"\n", encoding="utf-8")
    print(report)
