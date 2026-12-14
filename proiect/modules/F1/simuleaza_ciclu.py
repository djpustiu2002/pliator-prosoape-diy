"""Sectional kinematics and contact sensitivity for R29 F1, in millimetres."""

import argparse
import json
from math import hypot
from pathlib import Path

from shapely.affinity import translate
from shapely.geometry import LineString, Polygon

from geometrie import TRACE, X_BELTS_LOWER, X_BELTS_UPPER, band, head_shapes, transport_tangent
from verifica_transfer import EDGE_A_Y, EDGE_B_Y, a_lip_surface, section


HERE = Path(__file__).resolve().parent
SPEED = 180.0
PRESSURE_PRELOAD = 0.2   # Illustrative equivalent force, N, in one side section.
CASSETTE_RATE = 0.1      # Illustrative equivalent stiffness, N/mm.
CLOTH_RATE = 2.0         # Illustrative local compression stiffness, N/mm.
B_MAX = 16.0
DROP = 1.0              # Effective downward deflection of a free hem, mm.
PROFILES = (
    ("maini", 500, 900, -12, 4, 7.5, 49, -5, 0),
    ("baie", 700, 1400, 0, 0, 10.0, 47, -3, 2),
    ("baie_mare", 900, 1800, 8, 0, 12.0, 47, -1, 4),
    ("piscina", 1000, 2000, 16, 0, 18.0, 47, 5, 10),
)


def top(solid, y):
    _, bottom, _, ceiling = solid.bounds
    hit = solid.intersection(LineString(((y, bottom - 1), (y, ceiling + 1))))
    return hit.bounds[3]


def extrapolate(tangent, y):
    (y0, z0), (y1, z1) = tangent
    return z0 + (y - y0) * (z1 - z0) / (y1 - y0)


def lip_entry(lip, belt, tangent, edge_y, release_y):
    height = top(lip, edge_y)
    ideal = extrapolate(tangent, edge_y)
    surface = top(belt, edge_y)
    whole = min(extrapolate(tangent, y) - z for y, z in lip.exterior.coords)
    return {
        "muchie": [edge_y, height],
        "desprindere": [release_y, extrapolate(tangent, release_y)],
        "joc_tiv_tangent_mm": ideal - height,
        "joc_tiv_lasat_1mm_mm": ideal - height - DROP,
        "joc_profil_complet_fata_de_tangenta_mm": whole,
        "joc_profil_complet_tiv_lasat_1mm_mm": whole - DROP,
        "ridicare_daca_urmeaza_rola_mm": height - surface,
        "z_banda_la_muchie_mm": surface,
    }


def lateral_support(width):
    left, right = 700 - width / 6, 700 + width / 6
    lower = sum(max(0, min(right, x + 80) - max(left, x)) for x in X_BELTS_LOWER)
    upper = sum(max(0, min(right, x + 60) - max(left, x)) for x in X_BELTS_UPPER)
    return {"margini_X_mm": [left, right], "benzi_inferioare_acoperire_mm": lower,
            "benzi_presoare_acoperire_mm": upper, "marja_buza_pana_la_latura_mm": left - 471}


def presser_clearance(lower, upper, tangent, thickness):
    start, end = tangent
    cross = []
    for tick in range(round(start[0] * 4) + 1, round(end[0] * 4)):
        y = tick / 4
        probe = LineString(((y, 910), (y, 1100)))
        foot = upper.intersection(probe)
        if foot.is_empty:
            continue
        floor = top(lower, y)
        cross.append((foot.bounds[1] - floor, y, floor, foot.bounds[1]))
    gap, y, z_lower, z_upper = min(cross)
    return {
        "joc_vertical_mm": gap, "Y_min_mm": y, "Z_banda_mm": z_lower,
        "Z_presor_mm": z_upper, "marja_fata_de_pachet_mm": gap - thickness,
    }


def relieve(a, b, lip_a, lip_b, initial, reserve, angle, thickness):
    # B can yield only once cloth contact overcomes the equivalent preload.
    # The only movable obstruction is the B-side assembly. The linkage moves
    # the tongue by half the B translation, so A clearance also changes.
    def at(offset):
        blade = head_shapes(offset, angle)["limba"]
        ca = min(blade.distance(a), blade.distance(lip_a))
        cb = min(blade.distance(translate(b, xoff=offset)),
                 blade.distance(translate(lip_b, xoff=offset)))
        return ca, cb

    def balance(delta):
        ca, cb = at(initial + delta)
        load_b = CLOTH_RATE * max(0, thickness - cb)
        return load_b - PRESSURE_PRELOAD - CASSETTE_RATE * delta, ca, cb

    limit = min(reserve, B_MAX - initial)
    low, high = 0.0, limit
    if balance(0)[0] <= 0:
        high = 0.0
    elif balance(high)[0] > 0:
        low = high
    else:
        for _ in range(14):
            mid = (low + high) / 2
            if balance(mid)[0] > 0:
                low = mid
            else:
                high = mid
    delta = (low + high) / 2
    force, ca, cb = balance(delta)
    return {
        "unghi_grade": angle, "cedare_mm": delta, "joc_A_mm": ca, "joc_B_mm": cb,
        "compresie_A_mm": max(0.0, thickness - ca),
        "compresie_B_mm": max(0.0, thickness - cb),
        "reactie_opritor_echivalenta_N": max(0, force),
    }


def route_inside(a, b, offset, min_z=570):
    route = []
    shifted = translate(b, xoff=offset)
    for z in range(885, min_z - 1, -5):
        level = LineString(((2750, z), (2930, z)))
        l = a.intersection(level).bounds[2]
        r = shifted.intersection(level).bounds[0]
        assert l < r, (l, r, offset, z)
        route.append([(l + r) / 2, z])
    return route


def contact_angle(stroke, initial, feed_line):
    for frame in stroke:
        angle = frame["unghi_grade"]
        blade = head_shapes(initial, angle)["limba"]
        y, z = min(blade.exterior.coords, key=lambda point: point[1])
        if z <= extrapolate(feed_line, y):
            return angle
    raise ValueError("The blade does not reach the simulated cloth")


def geometry_list(poly):
    return [list(poly.exterior.coords), *[list(r.coords) for r in poly.interiors]]


def cycle(profile, belts, lip_a, lip_b, lower):
    key, width, length, initial, reserve, thickness, route, h21, h22 = profile
    a, b = belts["19"], belts["20"]
    a_end = transport_tangent("19")[-1]
    b_begin, b_end = transport_tangent("20", initial)
    b_lip = translate(lip_b, xoff=initial)
    feed_a = lip_entry(lip_a, a, transport_tangent("19"), EDGE_A_Y, a_end[0])
    return_b = lip_entry(b_lip, translate(b, xoff=initial),
                         (b_begin, b_end), EDGE_B_Y + initial, b_begin[0])
    b_contact = return_b["muchie"]
    a_nose, a_leave = a_lip_surface(lip_a)
    feed_b_margin = min(extrapolate((a_nose, a_leave), y) - z for y, z in b_lip.exterior.coords)
    a_contact = feed_a["muchie"]
    half_length = length / 2
    crease = 2832.8 + initial / 2
    # The top route is conditioned on a hem which clears the fixed lips.
    approach = [(2500, 953.18), *transport_tangent("19"), a_contact, a_leave,
                b_contact, b_begin, b_end]
    nose_path = LineString(approach)
    s_crease = (LineString(approach[:5]).length
                + hypot(a_leave[0] - b_contact[0], a_leave[1] - b_contact[1])
                * (crease - a_leave[0]) / (b_contact[0] - a_leave[0]))
    available = nose_path.length - s_crease
    excess = max(0, half_length - available)
    stroke = [relieve(a, b, lip_a, lip_b, initial, reserve, tick / 4, thickness)
              for tick in range(40, -41, -1)]
    deepest = stroke[-1]
    opened = initial + deepest["cedare_mm"]
    fixed = relieve(a, b, lip_a, lip_b, initial, 0, -10, thickness)
    throat = a.distance(translate(b, xoff=opened))
    inside = route_inside(a, b, opened)
    tail_distance = s_crease + half_length - LineString(approach[:6]).length
    cross = contact_angle(stroke, initial, (a_leave, b_contact))
    lower_at_throat = top(lower[str(route)], inside[-1][0])
    # Show contact and the start of takeoff towards presser 31. The travel
    # through the receiving station is checked by simuleaza_preluare_34.py.
    direction = -1
    receiver = [[inside[-1][0] + direction * travel,
                 top(lower[str(route)], inside[-1][0] + direction * travel)]
                for travel in range(0, 11, 5)]
    return {
        "id": key, "W_mm": width, "L_mm": length, "B_initial_mm": initial,
        "H21_mm": h21, "H22_mm": h22,
        "sprijin_transversal": lateral_support(width),
        "rezerva_B_mm": reserve, "grosime_semipliu_ipoteza_mm": thickness,
        "rost_buze_alimentare_mm": b_lip.bounds[0] - lip_a.bounds[2],
        "rost_buze_la_coborare_mm": b_lip.bounds[0] - lip_a.bounds[2] + deepest["cedare_mm"],
        "intrare_A": feed_a, "revenire_B": return_b,
        "intrare_B_joc_tangent_A_mm": feed_b_margin,
        "cursa_limba": stroke,
        "compresie_B_fara_cedare_mm": fixed["compresie_B_mm"],
        "rost_minim_benzi_la_coborare_mm": throat,
        "rezerva_rost_doua_semipliuri_mm": throat - 2*thickness,
        "presor_A": presser_clearance(a, translate(belts["21"], yoff=h21),
                                     transport_tangent("19"), thickness),
        "presor_B": presser_clearance(translate(b, xoff=initial),
                                     translate(belts["22"], xoff=initial, yoff=h22),
                                     (b_begin, b_end), thickness),
        "Y_linie_pliu_mm": crease,
        "lungime_sustinuta_pana_la_tangenta_din_spate_mm": available,
        "depasire_tiv_din_fata_mm": excess,
        "unghi_atingere_traiectorie_grade_la_pas_025": cross,
        "rezerva_in_spate_mm": available - half_length,
        "tiv_B_rev_sec_dupa_miscarea_efectiva": tail_distance / SPEED,
        "traseu": approach, "s_mijloc_mm": s_crease, "canal": inside,
        "Z_banda_34_mm": lower_at_throat, "pozitie_34": route,
        "sens_preluare_34": direction, "preluare_34": receiver,
    }


def output():
    belts = {name: band(name) for name in TRACE}
    a, b = map(section, "AB")
    raw = HERE.parent / "Transport34" / "R31_Date_traseu34.scad"
    records = json.loads(next(line for line in raw.read_text(encoding="utf-8").splitlines()
                              if line.startswith("trasee=")).split("=", 1)[1].rstrip(";"))
    lower = {str(code): Polygon(outer, [inner]) for code, _, outer, inner, _ in records}
    sizes = [cycle(profile, belts, a, b, lower) for profile in PROFILES]
    report = {
        "model": "Secțiuni CAD, anvelopă cinematică și ipoteză cvasistatică de contact",
        "viteza_mm_s": SPEED, "test_tiv_lasat_mm": DROP,
        "preincarcare_echivalenta_N": PRESSURE_PRELOAD,
        "rigiditate_B_echivalenta_N_mm": CASSETTE_RATE,
        "rigiditate_textil_echivalenta_N_mm": CLOTH_RATE,
        "formate": sizes,
    }
    # These are model-route acceptance checks with the stated thicknesses and
    # sag. The extended deck must retain room at the wide B stop as well.
    for size in sizes:
        assert size["intrare_A"]["joc_profil_complet_tiv_lasat_1mm_mm"] > 0
        assert size["revenire_B"]["joc_profil_complet_tiv_lasat_1mm_mm"] > 0
        assert size["intrare_B_joc_tangent_A_mm"] > DROP
        assert -.05 > size["presor_A"]["marja_fata_de_pachet_mm"] > -1.5
        assert -.05 > size["presor_B"]["marja_fata_de_pachet_mm"] > -1.5
        assert 0 <= size["cursa_limba"][-1]["cedare_mm"] <= size["rezerva_B_mm"]
        assert size["rezerva_rost_doua_semipliuri_mm"] > 0
        assert all(z < 570 for _, z in size["preluare_34"])
    assert sizes[0]["cursa_limba"][-1]["cedare_mm"] > 0
    assert sizes[1]["rezerva_in_spate_mm"] > 30
    geometry = {name: geometry_list(poly) for name, poly in belts.items()}
    geometry.update(A=geometry_list(a), B=geometry_list(b))
    geometry.update({k: geometry_list(v) for k, v in lower.items() if k in ("47", "49")})
    report_path = HERE / "Audit_ciclu_R29.json"
    report_path.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return dict(report, geometrie=geometry)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--visual", type=Path, help="Absolute destination of the HTML fragment")
    args = cli.parse_args()
    report = output()
    if args.visual:
        template = (HERE / "ciclu_R29_fragment.html").read_text(encoding="utf-8")
        args.visual.write_text(template.replace("/*DATE_F1*/null", json.dumps(
            report, ensure_ascii=False, allow_nan=False, separators=(",", ":"))),
                               encoding="utf-8")
    for size in report["formate"]:
        print(size["id"], "B relief / supported top / return s:",
              *(round(n, 3) for n in (size["cursa_limba"][-1]["cedare_mm"],
                                      size["lungime_sustinuta_pana_la_tangenta_din_spate_mm"],
                                      size["tiv_B_rev_sec_dupa_miscarea_efectiva"])))


if __name__ == "__main__":
    main()
