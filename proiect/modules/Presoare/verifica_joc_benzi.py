"""Verify clearance between distinct sections of each continuous presser belt."""

import json
from itertools import combinations

from shapely.geometry import Polygon

from simuleaza_ciclu_F2_R31 import HERE, assignment


ARC_POINTS = 33


def belt_sections(outside, inside):
    """Split the strip into the same sampled arcs and tangents as the CAD."""
    assert len(outside) == len(inside) and len(outside) % ARC_POINTS == 0
    sections = []
    for start in range(0, len(outside), ARC_POINTS):
        end = start + ARC_POINTS
        following = end % len(outside)
        arc = Polygon(outside[start:end] + inside[start:end][::-1])
        run = Polygon([outside[end-1], outside[following], inside[following], inside[end-1]])
        sections.extend((arc, run))
    return sections


def name(i):
    return f"rola {i//2+1}" if i % 2 == 0 else f"ramura {i//2+1}→următoarea"


def minimum_gap(outside, inside):
    sections = belt_sections(outside, inside)
    if not all(section.is_valid for section in sections):
        raise ValueError("Tronson de bandă invalid")
    return min((a.distance(b), name(i), name(j))
               for (i, a), (j, b) in combinations(enumerate(sections), 2)
               if j-i not in (1, len(sections)-1))


def midpoint(a, b):
    return [[(x+y)/2 for x, y in zip(q, p)] for q, p in zip(a, b)]


def build(profile=HERE/"F2_Trasee_elastice.scad"):
    rows = assignment(profile, "presser_travel")
    audit = []
    for presser, states in enumerate(rows,31):
        scans = []
        for i, (h, outer, inner) in enumerate(states):
            scans.append((h, *minimum_gap(outer, inner)))
            if i+1 < len(states):
                _, following_outer, following_inner = states[i+1]
                scans.append((h+1, *minimum_gap(midpoint(outer, following_outer),
                                                 midpoint(inner, following_inner))))
        critical = min(scans, key=lambda row: row[1])
        audit.append({
            "presor": presser, "pozitii_mm": len(scans), "ridicare_critica_mm": critical[0],
            "joc_nominal_minim_mm": round(critical[1],3), "zone": critical[2:],
            "joc_la_repaus_mm": round(scans[0][1],3),
            "joc_la_opritor_mm": round(scans[-1][1],3),
        })
    return audit


if __name__ == "__main__":
    results = build()
    report = json.dumps(results, ensure_ascii=False, indent=2)
    (HERE/"Audit_joc_benzi.json").write_text(report+"\n", encoding="utf-8")
    print(report)
    if any(row["joc_nominal_minim_mm"] <= 0 for row in results):
        raise SystemExit("Ramurile benzii se ating în secțiunea modelată")
