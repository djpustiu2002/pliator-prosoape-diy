"""Verify passive transfer lips against nominal F1 and export the transfer kit."""

import json
import sys
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from shapely.affinity import translate
from shapely.geometry import LineString, Polygon

from geometrie import band, transport_tangent


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
from r14_coliziuni import checks
from r14_mesh import mass_boolean, read_tree
from r16_drive_audit import dxf_segments, run, solids


SOURCE = HERE / "F1_Transfer.scad"
EDGE_A_Y = 2807
EDGE_B_Y = 2868
PARTS = ("carcase", "benzi", "role", "lagare", "ghidaje", "motoare", "presoare")
HEAD_PARTS = ("lama", "pneumatica")
PRESSER_POSES = ((0, 0), (0, 2), (9, 14), (10, 16))
PLACEMENT_TOLERANCE = 0.15
DXF = {
    "dx-A": "F1-Transfer-SuportA-T8",
    "dx-B": "F1-Transfer-SuportB-T8",
    "dx-lip-A": "F1-Transfer-BuzaA-T2",
    "dx-lip-B": "F1-Transfer-BuzaB-T2",
}


def section(name):
    with TemporaryDirectory(prefix="f1-lip-profile-") as workdir:
        target = Path(workdir) / "sectiune.csg"
        run(SOURCE, target, {"part": "sect-" + name})
        contour, = mass_boolean(read_tree(target), 2).to_polygons()
        return Polygon(contour)


def tangent_z(name, y):
    start, end = transport_tangent(name)
    return start[1] + (y-start[0])*(end[1]-start[1])/(end[0]-start[0])


def section_top(body, y):
    return body.intersection(LineString(((y, 500), (y, 1100)))).bounds[3]


def a_lip_surface(lip):
    outline = list(lip.exterior.coords)[:-1]
    nose = min(range(len(outline)),
               key=lambda i: (abs(outline[i][0] - EDGE_A_Y), -outline[i][1]))
    neighbours = (outline[nose - 1], outline[(nose + 1) % len(outline)])
    end = max(neighbours, key=lambda point: point[0])
    return outline[nose], end


def placement_tolerance(lip, belt_name):
    extremes = (-PLACEMENT_TOLERANCE, PLACEMENT_TOLERANCE)
    samples = [translate(lip, xoff=y, yoff=z) for y,z in product(extremes,repeat=2)]
    belts = [band(belt_name, tension=t) for t in (-8,0,8)]
    mechanical = min(profile.distance(belt) for profile,belt in product(samples,belts))
    margin = min(tangent_z(belt_name, y) - z for profile in samples for y,z in profile.exterior.coords)
    assert mechanical >= 1 and margin >= 1, (belt_name, mechanical, margin)
    return {
        "abatere_fiecare_axa_Y_si_Z_mm": PLACEMENT_TOLERANCE,
        "joc_minim_banda_proprie_mm": mechanical,
        "marja_minima_sub_tangenta_mm": margin,
    }


def transfer_report():
    a = section("A")
    b = section("B")
    (ay, az), leave_a = a_lip_surface(a)
    slope = (leave_a[1] - az) / (leave_a[0] - ay)
    rows = []
    for offset in range(-12, 17):
        shifted_b = translate(b, xoff=offset)
        clearances = []
        for tension in (-8, 0, 8):
            loops = [band("19", 0, tension), band("20", offset, tension),
                     band("21", 0, tension), band("22", offset, tension)]
            clearances.extend(min(lip.distance(belt) for belt in loops) for lip in (a, shifted_b))
        feed_margin = min(az + (y-ay)*slope - z for y,z in shifted_b.exterior.coords)
        rows.append({
            "B_mm": offset,
            "gol_orizontal_buze_mm": shifted_b.bounds[0] - a.bounds[2],
            "joc_benzi_min_mm": min(clearances),
            "marja_minima_intrare_A_spre_profil_B_mm": feed_margin,
        })
    assert min(row["joc_benzi_min_mm"] for row in rows) > 1
    assert min(row["marja_minima_intrare_A_spre_profil_B_mm"] for row in rows) > 1
    za = section_top(a, EDGE_A_Y)
    zb = section_top(b, EDGE_B_Y)
    a_forward_lip = min(tangent_z("19", y) - z for y, z in a.exterior.coords)
    b_reverse_lip = min(tangent_z("20", y) - z for y, z in b.exterior.coords)
    assert min(a_forward_lip,b_reverse_lip) >= 1.5, (a_forward_lip,b_reverse_lip)
    return {
        "sectiuni": rows,
        "buza_A_YZ_intrare_mm": [EDGE_A_Y, za],
        "buza_A_YZ_iesire_din_fata_plana_mm": leave_a,
        "buza_B_YZ_intrare_invers_mm": [EDGE_B_Y, zb],
        "buza_A_intrare_sub_tangenta_prelungita_mm": tangent_z("19", EDGE_A_Y) - za,
        "buza_A_marja_minima_profil_inainte_mm": a_forward_lip,
        "buza_B_muchia_langa_banda_sub_tangenta_prelungita_mm":
            tangent_z("20", EDGE_B_Y) - zb,
        "buza_B_marja_minima_profil_invers_mm": b_reverse_lip,
        "buza_B_ridicare_de_la_infasurarea_pe_tambur_mm": zb - section_top(band("20"), EDGE_B_Y),
        "buza_B_joc_minim_banda_proprie_mm": min(b.distance(band("20", 0, t)) for t in (-8, 0, 8)),
        "tolerante_pozitie": {"A": placement_tolerance(a, "19"), "B": placement_tolerance(b, "20")},
    }


def audit_cad():
    rows = []
    with TemporaryDirectory(prefix="f1-transfer-") as workdir:
        work = Path(workdir)
        for offset in (-12, 0, 16):
            cfg = {"B": offset}
            bridge = work / "bridge.csg"
            run(SOURCE, bridge, cfg)
            parts = {"transfer": solids(bridge)}
            same_part = [case for case in checks("transfer", "transfer", parts)["intersectii"]
                         if case["corpuri"][0] < case["corpuri"][1]]
            static = {}
            for h21, h22 in PRESSER_POSES:
                for name in PARTS:
                    cached = work / (name + ".csg")
                    run(HERE / "F1.scad", cached, dict(cfg, part=name, H21=h21, H22=h22))
                    parts[name] = solids(cached)
                static[h21, h22] = {name: result for name in PARTS
                                   if (result := checks("transfer", name, parts)["intersectii"])}
            for angle in (-10, -5, 0, 5, 10):
                for name in HEAD_PARTS:
                    moving = work / (name + ".csg")
                    run(HERE / "F1.scad", moving, dict(cfg, part=name, swing=angle))
                    parts[name] = solids(moving)
                clashes = {name: result for name in HEAD_PARTS
                           if (result := checks("transfer", name, parts)["intersectii"])}
                if same_part:
                    clashes["transfer"] = same_part
                for (h21,h22), fixed_clashes in static.items():
                    hits = dict(clashes, **fixed_clashes)
                    rows.append({"B_mm": offset, "lama_grade": angle, "H21_mm":h21,
                                 "H22_mm":h22, "coliziuni": hits})
                    if hits:
                        print(offset, angle, h21, h22, list(hits), flush=True)
    return rows


def main():
    report = transfer_report()
    report["pozitii_CAD"] = audit_cad()
    if not any(row["coliziuni"] for row in report["pozitii_CAD"]):
        report["profile_DXF"] = {}
        for part, name in DXF.items():
            path = HERE / "DXF" / (name + ".dxf")
            run(SOURCE, path, {"part": part})
            report["profile_DXF"][name] = dxf_segments(path)
    (HERE / "Audit_Transfer.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if any(row["coliziuni"] for row in report["pozitii_CAD"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
