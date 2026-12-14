"""Screen roller removal at the current F1/F2 locations in the common Y/Z section."""

import argparse
import json
from pathlib import Path

from shapely.affinity import translate
from shapely.geometry import Polygon

from genereaza_trasee_elastice import HOME, MAX_OPENING, axes_at, belt_outline, neutral_length
from simuleaza_ciclu_F2_R31 import HERE, assignment, motion_outline, top_route
from simuleaza_ciclu import PROFILES, presser_clearance
from geometrie import THICKNESS, axes, band, contour, transport_tangent


def f1_variants():
    remaining = axes("22")[:2]
    two = Polygon(contour(remaining, THICKNESS)[0], [contour(remaining, 0)[0]])
    result = []
    for label, _, _, b, _, thickness, _, _, _ in PROFILES:
        lower = band("20", b)
        row = {"format": label, "B_mm": b}
        for name, upper in (("Trei tamburi, CAD", band("22")), ("Doi tamburi terminali", two)):
            gap = presser_clearance(lower, translate(upper, xoff=b), transport_tangent("20", b),
                                    thickness)["joc_vertical_mm"]
            row[name] = {"joc_la_opritor_mm": round(gap, 3),
                         "marja_la_grosime_estimata_mm": round(gap - thickness, 3)}
        result.append(row)
    return result


def compensator_position(k, keep, h):
    def selected(takeup):
        axles = axes_at(k, h, takeup)
        return [axles[j] for j in keep]

    reference = neutral_length([HOME[k][j] for j in keep])
    lo, hi = (0, 60) if k == 0 else (-70, 0)
    if h == 0:
        return selected(0), 0
    try:
        lower = neutral_length(selected(lo)) - reference
        upper = neutral_length(selected(hi)) - reference
    except ValueError:
        return None
    if lower * upper > 0:
        return None
    for _ in range(25):
        centre = (lo + hi) / 2
        if (neutral_length(selected(centre)) - reference) * lower > 0:
            lo = centre
        else:
            hi = centre
    return selected(centre), centre


def f2_variants():
    lower = {row[0]: Polygon(row[2])
             for row in assignment(HERE.parent / "Transport34/R31_Date_traseu34.scad", "trasee")
             if row[0] in (47, 49)}
    results = []
    cases = (
        (0, (0, 3), False), (0, (0, 3, 4), False), (0, (0, 2, 3, 4), True),
        (1, (0, 3), False), (1, (0, 2, 3), True),
    )
    for k, keep, compensate in cases:
        rise = range(0, MAX_OPENING[k] + 1, 2) if (4, 0)[k] in keep else (0,)
        b = 16 if k == 1 else 0
        geometries = []
        intended_lengths = []
        strokes = []
        for h in rise:
            free_axles = axes_at(k, h, 0)
            free = [free_axles[j] for j in keep]
            position = compensator_position(k, keep, h) if compensate else (free, 0)
            if position is None:
                geometries = []
                break
            subset, stroke = position
            belt = Polygon(belt_outline(subset, THICKNESS), [belt_outline(subset, 0)])
            if not belt.is_valid:
                geometries = []
                break
            geometries.append((h, translate(belt, xoff=b)))
            intended_lengths.append(neutral_length(free))
            strokes.append(stroke)
        row = {"presor": 31+k, "role_pastrate": [j+1 for j in keep],
               "geometrie_valida_toata_cursa": bool(geometries)}
        if geometries:
            floor = lower[49 if k == 0 else 47]
            ref = band("19") if k == 0 else band("20", b)
            endpoints = (2872, 2052.08) if k == 0 else (2872, 3540)
            line = top_route(floor, *endpoints, 72)
            assessed = motion_outline([(h, Polygon(p.exterior)) for h, p in geometries], line, 72, 31+k)
            overlaps = [p.intersection(ref).area for _, p in geometries]
            row.update({
                "suprafata_maxima_intersectie_benzi_F1_mm2": round(max(overlaps), 3),
                "joc_minim_la_repaus_mm": round(floor.distance(geometries[0][1]), 3),
                "variatie_lungime_fara_compensator_mm": round(max(intended_lengths)-min(intended_lengths), 3),
                "lungime_max_min_neutra_fara_compensare_mm": [round(max(intended_lengths), 3), round(min(intended_lengths), 3)],
                "pretensionare_necesara_pentru_minim_4_procente": round(
                    100 * (1.04*max(intended_lengths)/min(intended_lengths)-1), 2),
                "deplasare_necesara_compensator_mm": round(max(strokes)-min(strokes), 3) if compensate else None,
                "marja_72mm_la_opritor_mm": round(assessed["marja_la_cursa_maxima_mm"], 3),
                "apare_contact_la_72_mm": assessed["prim_contact_YZ_mm"] is not None,
                "pozitii_nemonotone": assessed["pozitii_nemonotone"],
            })
        results.append(row)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raport", type=Path)
    args = parser.parse_args()
    report = json.dumps({"F1_p22": f1_variants(), "F2": f2_variants()}, indent=2)
    if args.raport:
        args.raport.write_text(report + "\n", encoding="utf-8")
    print(report)
