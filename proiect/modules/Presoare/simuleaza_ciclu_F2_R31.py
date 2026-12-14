"""Verify the reversible F2 path and the local presser compliance in Y/Z."""

import argparse
import json
import math
from pathlib import Path

from shapely.affinity import translate
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import substring

from simuleaza_pliul_F2 import HERE, assignment, tangent, top_route
from simuleaza_preluare_34 import polygon_rings, top


EXIT_DATUM = HERE / "F2_Iesire.scad"
EXIT_YZ = tuple(assignment(EXIT_DATUM, "outlet_feed_yz"))
EXIT_END_YZ = tuple(assignment(EXIT_DATUM, "outlet_end_yz"))
BRAKE_MM = 35
EDGE_RESERVE_MM = 10
PARK_EYE_OFFSET_Y_MM = 75


def tube_position():
    file = HERE / "F2_Jeturi.scad"
    y, z = assignment(file, "f2_jet_axes")[0]
    theta = math.radians(assignment(file, "f2_jet_down_degrees")[0])
    return (y, z), (math.cos(theta), -math.sin(theta))


def track_slice(path, start, end):
    a = path.project(Point(start, top_path(path, start)))
    b = path.project(Point(end, top_path(path, end)))
    return substring(path, a, b)


def top_path(path, y):
    for endpoint in (path.coords[0], path.coords[-1]):
        if abs(endpoint[0] - y) < 1e-8:
            return endpoint[1]
    return path.intersection(LineString(((y, 0), (y, 2000)))).bounds[3]


def last_tangent(axes):
    a, b = (axes[i] for i in (4, 5))
    return tangent((a[0], a[1], a[2] + 1.42), (b[0], b[1], b[2] + 1.42))[1]


def samples(path, step=1):
    n = math.ceil(path.length / step)
    return [path.interpolate(i * path.length / n) for i in range(n + 1)]


def clearance(path, obstacle, thickness):
    return path.distance(obstacle) - thickness / 2


def solid(record):
    # Treat the whole loop envelope as opaque: cloth cannot cross its skin.
    return Polygon(record[0])


def motion_outline(profile, route, thickness, axis):
    """Pair a belt outline from the actual travel table with each nose sample.

    Return the lowest non-intersecting travel for the entire supported portion.
    Negative clearance means the simulated pack hits the mechanical limit.
    """
    distances = [i * route.length / math.ceil(route.length) for i in range(math.ceil(route.length) + 1)]
    pts = [route.interpolate(distance) for distance in distances]
    # The ±0.15 mm buffer keeps tessellation/rolling-envelope precision from
    # deciding whether nominal contact is numerically negative.
    envelopes = [(h, roof.buffer(thickness / 2 + .15, quad_segs=32), roof)
                 for h, roof in profile]
    motions = []
    for point in pts:
        for i, (h, envelope, _) in enumerate(envelopes):
            if not envelope.contains(point):
                motions.append((i, h, True))
                break
        else:
            i = len(envelopes) - 1
            motions.append((i, envelopes[i][0], False))
    top_index = max(item[0] for item in motions)
    first = next((p for p, (_, h, _) in zip(pts, motions) if h > 0), None)
    # All allowed positions above the calculated minimum must remain clear.
    # A non-monotone contour cannot be represented by this passive model.
    failures = 0
    for point, (i, _, fits) in zip(pts, motions):
        if fits and any(env.contains(point) for _, env, _ in envelopes[i + 1:]):
            failures += 1
    return {
        "sectiune": axis,
        "deschidere_locala_maxima_mm": envelopes[top_index][0],
        "rezerva_cursa_mm": envelopes[-1][0] - envelopes[top_index][0],
        "marja_la_cursa_maxima_mm": clearance(route, envelopes[-1][2], thickness),
        "distanta_minima_la_repaus_mm": clearance(route, envelopes[0][2], thickness),
        "prim_contact_YZ_mm": list(first.coords[0]) if first else None,
        "puncte_blocate_mm": [list(p.coords[0]) for p, (_, _, fits) in zip(pts, motions) if not fits][:8],
        "pozitii_nemonotone": failures,
        "profil_cursa": [[s, p.x, p.y, h] for s, p, (_, h, _) in zip(distances, pts, motions)],
    }


def step_field(result, points_on_route, length):
    """Traction of a rigid thickness envelope over a flexible centreline.

    A local roller stays up as long as any of the package remains under it.
    """
    rows = result["profil_cursa"]
    first = 0
    last = -1
    peak = []
    for p in points_on_route:
        first = max(first, next((i for i in range(first, len(rows)) if rows[i][0] >= p - length),
                                len(rows) - 1))
        while last + 1 < len(rows) and rows[last + 1][0] <= p:
            last += 1
        peak.append(max((row[3] for row in rows[first:last + 1]), default=0))
    return peak


def curves(file, b):
    # Motion table exported from the same roller coordinates as OpenSCAD.
    rows = assignment(file, "presser_travel")
    return [[(row[0], translate(solid(row[1:]), xoff=offset)) for row in entries]
            for entries, offset in zip(rows, (0, b))]


def build(profile_file, format_name="piscina"):
    f1 = json.loads((HERE.parent / "F1/Audit_ciclu_R29.json").read_text(encoding="utf-8"))
    pool = next(row for row in f1["formate"] if row["id"] == format_name)
    release = pool["canal"][-1]
    y_release, z_release = release
    b = pool["B_initial_mm"]
    t6 = 2 * pool["grosime_semipliu_ipoteza_mm"]
    t12 = 2 * t6
    length_f1 = pool["L_mm"] / 2
    length_f2 = length_f1 / 2
    profiles = curves(profile_file, b)
    source = HERE.parent / "Transport34/R31_Date_traseu34.scad"
    records = {p: (axes, outline, inner) for p, axes, outline, inner, _ in assignment(source, "trasee")}
    lower47 = Polygon(records[47][1])
    lower49 = Polygon(records[49][1])
    right_y, _ = last_tangent(records[47][0])
    towards_left = top_route(lower47, y_release, 2085, t6)
    feed = substring(towards_left, 0, length_f2)
    land = feed.coords[0]
    handoff = LineString((release, land))
    towards_right = top_route(lower47, y_release, right_y, t12)
    # Mount the light barrier on B, just inside the entrance at rest.
    # Confirm that the simulated nose has started lifting the roller before
    # reaching the beam, including at the largest opening.
    mouth_y_at_datum = profiles[1][0][1].bounds[0] - b
    sensor_y = math.ceil((mouth_y_at_datum + 5) / 5) * 5 + b
    sensor_s = towards_right.project(Point(sensor_y, top_path(towards_right, sensor_y)))
    park_eye_y = sensor_y + PARK_EYE_OFFSET_Y_MM
    park_eye_s = towards_right.project(Point(park_eye_y, top_path(towards_right, park_eye_y)))
    sensor_interval = park_eye_s - sensor_s
    available = towards_right.length - sensor_s
    park_s = min(sensor_s + length_f2 + BRAKE_MM, towards_right.length)
    park_y = towards_right.interpolate(park_s).x
    forward = substring(towards_right, 0, park_s)
    back = top_route(lower49, park_y, 2052.08, t12)
    back_sensor = substring(towards_right, park_s, park_s - length_f2)
    back_sensor49 = top_route(lower49, back_sensor.coords[0][0], back_sensor.coords[-1][0], t12)
    phases = [
        ("Primul pliu F1 · 6 straturi, −Y", feed, t6, 47, [0], 0, feed.length),
        ("Al doilea pliu · 12 straturi, +Y", forward, t12, 47, [1], 0, forward.length),
        ("Evacuare comună · 12 straturi, −Y", back, t12, 49, [0, 1], back_sensor49.length,
         back.length + length_f2),
    ]
    assessed = []
    for name, path, thickness, pose, indices, start, end in phases:
        contact = [motion_outline(profiles[k], path, thickness, k + 31) for k in indices]
        points = [min(end, start + i * 5) for i in range(math.ceil((end - start) / 5) + 1)]
        lifts = [step_field(item, points, length_f2) for item in contact]
        assessed.append({
            "nume": name, "pozitie_34": pose, "t_mm": thickness, "contacte": contact,
            "cadre": [{"s": round(s, 2), "cursa": list(row)} for s, row in zip(points, zip(*lifts))],
            "traseu": [[step * path.length / math.ceil(path.length / 3), p.x, p.y]
                       for step, p in enumerate(samples(path, 3))],
        })

    (y, z), (dy, dz) = tube_position()
    radius = assignment(HERE / "F2_Jeturi.scad", "f2_jet_od")[0] / 2
    jet_tip = (y + radius * dy, z + radius * dz)
    target = (y_release, z + (y_release - y) * dz / dy)
    jet = LineString((jet_tip, target))
    tube = Point(y, z).buffer(radius, quad_segs=32)
    # The incoming material is six layers at the tube. Check the first location
    # where the full twelve-layer nose can exist without penetrating the tube.
    # The formation law is prescribed here. The jet momentum is not simulated.
    full_thickness_too_early = clearance(forward, tube, t12)
    complete_at_y = max([y_release, *(p.x + 2 for p in samples(forward)
                                     if p.distance(tube) < t12 / 2 + 2)])
    after_fold = track_slice(forward, complete_at_y, park_y)
    if complete_at_y == y_release:
        incoming_to_fold = Point(land)
    else:
        incoming_to_fold = top_route(lower47, y_release, complete_at_y, t6)
    park_x = (back_sensor49.coords[0][0], back_sensor49.coords[-1][0])
    index = []
    for p in (47, 104, 103, 102, 101, 49):
        belt = Polygon(records[p][1])
        supported = top_route(belt, *park_x, t12)
        p32 = motion_outline(profiles[1], supported, t12, 32)
        delta = max(abs(top_path(back_sensor, q.x) - q.y) for q in samples(supported, 5))
        index.append({"punct": p, "variatie_Z_max_mm": delta, "cursa_32_mm": p32["deschidere_locala_maxima_mm"],
                      "interfereaza_32": bool(p32["puncte_blocate_mm"] or p32["pozitii_nemonotone"])})
    short_towel = next(row for row in f1["formate"] if row["id"] == "maini")
    st = 2 * short_towel["grosime_semipliu_ipoteza_mm"]
    hand_path = top_route(lower49, short_towel["canal"][-1][0], 2052.08, st)
    single = motion_outline(profiles[0], hand_path, st, 31)
    single.pop("profil_cursa")
    exit_tangent = (2052.08, top(lower49, 2052.08))
    exit_horizontal = exit_tangent[0] - EXIT_YZ[0]
    exit_vertical = exit_tangent[1] - EXIT_YZ[1]
    outlet_gap = lower49.distance(LineString((EXIT_END_YZ, EXIT_YZ)))
    checks = {
        "toate_culoarele_au_cursa": all(not c["puncte_blocate_mm"] and not c["pozitii_nemonotone"]
                                       for frame in assessed for c in frame["contacte"]),
        "rezerva_dupa_oprire_mm": available - length_f2 - BRAKE_MM,
        "parcare_completa": available >= length_f2 + BRAKE_MM + EDGE_RESERVE_MM,
        "senzor_parcare_in_fereastra":
            BRAKE_MM + EDGE_RESERVE_MM < sensor_interval < length_f2 - EDGE_RESERVE_MM,
        "joc_tub39_cadere_mm": clearance(handoff, tube, t6),
        "joc_tub39_alimentare_6_straturi_mm": clearance(feed, tube, t6),
        "joc_tub39_pliu_complet_prematur_mm": full_thickness_too_early,
        "joc_tub39_6_straturi_pana_la_pliu_mm": clearance(incoming_to_fold, tube, t6),
        "joc_tub39_avans_12_straturi_mm": clearance(after_fold, tube, t12),
        "Y_minim_pentru_12_straturi_mm": complete_at_y,
        "joc_tub39_retur_mm": clearance(back, tube, t12),
        "jet_atinge_banda_inainte_de_tinta": jet.intersects(lower47),
        "tinta_jet_in_anvelopa_pliului_de_6_straturi":
            top(lower47, y_release) < target[1] < top(lower47, y_release) + t6,
        "variatie_Z_sub_pachet_la_indexarea_35_mm": max(row["variatie_Z_max_mm"] for row in index),
        "index_fara_coliziuni_textil_32": not any(row["interfereaza_32"] for row in index),
        "iesire_50_salt_Y_mm": exit_horizontal,
        "iesire_50_diferenta_Z_mm": exit_vertical,
        "iesire_50_joc_minim_banda_mm": outlet_gap,
        "gol_la_repaus_31_in_49_mm": lower49.distance(profiles[0][0][1]),
        "gol_la_repaus_32_in_47_mm": lower47.distance(profiles[1][0][1]),
        "prosop_maini_ridica_31": single["prim_contact_YZ_mm"] is not None,
        "senzor_P32_dupa_contact_initial":
            (first_contact := assessed[1]["contacte"][0]["prim_contact_YZ_mm"]) is not None
            and first_contact[0] < sensor_y,
    }
    return {
        "format_mm": [pool["W_mm"], pool["L_mm"]], "dimensiune_finala_teoretica_mm": [pool["W_mm"] / 3, length_f2],
        "viteza_reper_mm_s": f1["viteza_mm_s"], "cursa_B_mm": b,
        "cota_start_F1_YZ_mm": release, "cadere_F1": list(handoff.coords),
        "primul_pliu_lungime_mm": length_f1, "pozitie_varf_la_inversare_YZ": list(feed.coords[-1]),
        "senzor_P32_studiu_Y_mm": sensor_y, "senzor_parcare_studiu_Y_mm": park_eye_y,
        "dintre_senzori_traiectorie_mm": sensor_interval,
        "tangenta_dreapta_Y_mm": right_y,
        "plaja_activa_de_la_senzor_mm": available, "parcare_varf_Y_mm": park_y,
        "retur_capat_P32_YZ_mm": list(back_sensor49.coords[-1]),
        "stare": checks,
        "jet_YZ": list(jet.coords), "axa_tub39_YZ": [y, z],
        "iesire_50_YZ": [EXIT_YZ, EXIT_END_YZ],
        "cadre": assessed, "indexare_35": index, "prosop_maini_50x90": single,
        "contururi": {
            "sus": [[[h, polygon_rings(translate(Polygon(outline, [inner]), xoff=offset))]
                     for h, outline, inner in rows]
                    for rows, offset in zip(assignment(profile_file, "presser_travel"), (0, b))],
            "jos": {p: polygon_rings(Polygon(records[p][1], [records[p][2]])) for p in (47, 49)},
            "brate": [
                {"pivot": [pivot[0] + offset, pivot[1]],
                 "centre": [[row[0] + offset, row[1]] for row in (pose[j] for pose in poses)]}
                for pivot, poses, j, offset in zip(assignment(profile_file, "presser_pivot"),
                                                  assignment(profile_file, "presser_axes"), (4, 0), (0, b))
            ],
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trasee-presoare", type=Path, default=HERE / "F2_Trasee_elastice.scad")
    parser.add_argument("--date-vizuale", type=Path)
    args = parser.parse_args()
    data = build(args.trasee_presoare)
    sizes = {name: build(args.trasee_presoare, name) for name in ("baie", "baie_mare")}
    data["alte_formate_F2"] = {
        name: {
            "format_mm": row["format_mm"],
            "dimensiune_finala_teoretica_mm": row["dimensiune_finala_teoretica_mm"],
            "stare": row["stare"],
            "senzor_P32_studiu_Y_mm": row["senzor_P32_studiu_Y_mm"],
            "senzor_parcare_studiu_Y_mm": row["senzor_parcare_studiu_Y_mm"],
            "dintre_senzori_traiectorie_mm": row["dintre_senzori_traiectorie_mm"],
            "cursa_32_captura_mm": row["cadre"][1]["contacte"][0]["deschidere_locala_maxima_mm"],
            "cursa_32_retur_mm": row["cadre"][2]["contacte"][1]["deschidere_locala_maxima_mm"],
        }
        for name, row in sizes.items()
    }
    if args.date_vizuale:
        args.date_vizuale.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    data.pop("contururi")
    for phase in data["cadre"]:
        phase.pop("cadre")
        phase.pop("traseu")
        for contact in phase["contacte"]:
            contact.pop("profil_cursa")
    file = HERE / "Audit_ciclu_F2_R31.json"
    file.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(data["stare"], indent=2))
    for row in (data, *sizes.values()):
        state = row["stare"]
        contact = row["cadre"][1]["contacte"][0]
        if not (state["toate_culoarele_au_cursa"] and state["parcare_completa"]
                and state["index_fara_coliziuni_textil_32"]
                and state["senzor_P32_dupa_contact_initial"]
                and state["senzor_parcare_in_fereastra"]
                and state["tinta_jet_in_anvelopa_pliului_de_6_straturi"]
                and not state["jet_atinge_banda_inainte_de_tinta"]
                and contact["deschidere_locala_maxima_mm"] > 0
                and min(state["joc_tub39_cadere_mm"], state["joc_tub39_avans_12_straturi_mm"],
                        state["joc_tub39_retur_mm"]) > 0):
            raise SystemExit(f"Contact sau traseu F2 neconfirmat pentru {row['format_mm']} mm")


if __name__ == "__main__":
    main()
