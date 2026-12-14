"""Section model of F1 handoff to conveyor 34 with jets 39 and 40 off."""

import argparse
import json
import math
from pathlib import Path

from shapely.affinity import translate
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import nearest_points


HERE = Path(__file__).resolve().parent
TRAVEL_MM = 300
STEP_MM = 1
LANDING_OFFSETS = (-8, -4, 0, 4, 8)
RECEIVE_CONFIGS = (
    (47, -1, 25, 24),  # Both directions share these settings in position 47.
    (47, +1, 25, 24),
    (48, +1, 25, 24),  # Alternative contour from the three-position drawing.
    (49, -1, 20, 20),
    (49, +1, 20, 20),  # A receiving test; the production outlet is on the other side.
)


def assignment(file, name):
    with file.open(encoding="utf-8") as source:
        for line in source:
            if line.startswith(name + "="):
                return json.loads(line.split("=", 1)[1].strip().rstrip(";"))
    raise ValueError(f"{name} missing from {file}")


def top(solid, y):
    _, z_min, _, z_max = solid.bounds
    boundary = solid.intersection(LineString(((y, z_min - 1), (y, z_max + 1))))
    if boundary.is_empty:
        raise ValueError(f"The CAD belt does not extend to Y={y:.2f} mm")
    return boundary.bounds[3]


def section(outer, inner):
    return Polygon(outer, [inner])


def path_to_belt(lower_outer, release, thickness, direction):
    radius = thickness / 2
    # The nose is an envelope, with a round end of diameter equal to stack
    # thickness. Its centre cannot lie below the contact surface plus radius.
    envelope = lower_outer.buffer(radius, quad_segs=24)
    y, z = release
    land = (y, top(envelope, y))
    if land[1] >= z:
        raise ValueError(f"Towel envelope touches belt before release (Z{z:.2f} mm)")
    guided = [land]
    for advance in range(STEP_MM, TRAVEL_MM + 1, STEP_MM):
        x = y + advance * direction
        point = (x, top(envelope, x))
        if abs(point[1] - guided[-1][1]) > 1.5 * STEP_MM:
            break  # An upper branch ends here. The return is not a support deck.
        guided.append(point)
    assert len(guided) > 1
    return LineString([(y, z), land]), LineString(guided)


def track_phase(track, obstacles, radius):
    remarks = {}
    first = None
    for name, obstacle in obstacles.items():
        close, surface = nearest_points(track, obstacle)
        margin = close.distance(surface) - radius
        remarks[name] = {"marja_mm": margin, "YZ_centru_mm": [close.x, close.y]}
        if margin >= -1e-6:
            continue
        collision = track.intersection(obstacle.buffer(radius, quad_segs=24))
        # Select the first entry along the centreline, including curved tracks.
        pieces = collision.geoms if hasattr(collision, "geoms") else (collision,)
        candidates = [track.project(Point(point)) for piece in pieces
                      if not piece.is_empty for point in piece.coords]
        travel = min(candidates) if candidates else track.project(close)
        start = track.interpolate(travel)
        if first is None or travel < first["distanta_mm"]:
            first = {"reper":name,"distanta_mm":travel,"YZ_centru_mm":[start.x,start.y]}
    return remarks, first


def minimum_margin(path, obstacles, radius):
    return min(path.distance(solid) - radius for solid in obstacles.values())


def trial(lower, release, direction, thickness, obstacles):
    fall, guided = path_to_belt(lower, release, thickness, direction)
    radius = thickness / 2
    vertical, hit_drop = track_phase(fall, obstacles, radius)
    transfer, hit_guide = track_phase(guided, obstacles, radius)
    y, z = guided.coords[0]
    y_next, z_next = guided.coords[1]
    rise = (z_next - z) / math.fabs(y_next - y)
    return {
        "trasee": [list(fall.coords), list(guided.coords)],
        "marje_cadere": vertical, "marje_preluare": transfer,
        "prim_contact_cadere": hit_drop, "prim_contact_dupa_asezare": hit_guide,
        "lungime_orizontala_verificata_mm": abs(guided.coords[-1][0] - y),
        "cadere_pana_la_banda_mm": release[1] - top(lower,y),
        "timp_cadere_libera_s_de_la_570_la_contact":
            (math.sqrt(180**2 + 2 * 9810 * fall.length) - 180) / 9810,
        "panta_initiala_in_sensul_benzii": rise,
    }


def max_thickness(lower, release, direction, obstacles):
    a, b = 1.0, 80.0
    for _ in range(13):
        middle = (a + b) / 2
        fall, route = path_to_belt(lower, release, middle, direction)
        if min(minimum_margin(fall, obstacles, middle / 2),
               minimum_margin(route, obstacles, middle / 2)) >= 0:
            a = middle
        else:
            b = middle
    return a


def polygon_rings(solid):
    # Simplification is for the viewer. Metrics use the CAD contour.
    outline = solid.simplify(.12, preserve_topology=True)
    return [list(outline.exterior.coords), *[list(r.coords) for r in outline.interiors]]


def build():
    f1 = HERE.parent / "F1"
    f1_audit = json.loads((f1 / "Audit_ciclu_R29.json").read_text(encoding="utf-8"))
    belt_upper = [section(*record) for record in assignment(HERE / "Trasee.scad", "belts")]
    lower_records = assignment(HERE.parent / "Transport34/R25_Date_traseu34.scad", "trasee")
    loops = {pose:section(outer, inner) for pose, _, outer, inner, _ in lower_records
             if pose in (47,48,49)}
    # Historical R29 comparison: both tubes originally mounted.
    nozzles = ((2839,537),(2898,536))
    cases = []
    for article in f1_audit["formate"]:
        nominal = article["grosime_semipliu_ipoteza_mm"] * 2
        b_move = article["B_initial_mm"] + article["cursa_limba"][-1]["cedare_mm"]
        release = article["canal"][-1]
        jet_yz = [nozzles[0], [nozzles[1][0] + b_move, nozzles[1][1]]]
        jets = {str(code): Point(*center).buffer(9, quad_segs=60)
                for code, center in zip((39,40), jet_yz)}
        for position, direction, c31, c32 in RECEIVE_CONFIGS:
            floor = Polygon(loops[position].exterior)
            press = {"31":translate(Polygon(belt_upper[0].exterior),xoff=-c31,yoff=c31),
                     "32":translate(Polygon(belt_upper[1].exterior),xoff=b_move+c32,yoff=c32)}
            obstacles = press | jets
            result = trial(floor, release, direction, nominal, obstacles)
            deviation = trial(floor, (release[0] - 8, release[1]), direction, nominal, obstacles)
            sweep = []
            for offset in LANDING_OFFSETS:
                drop, follow = path_to_belt(floor, (release[0] + offset, release[1]), nominal, direction)
                sweep.append({"delta_Y_mm":offset,
                              "marja_cadere_mm":minimum_margin(drop, obstacles, nominal/2),
                              "marja_urmarire_mm":minimum_margin(follow, obstacles, nominal/2)})
            cases.append({
                "format":article["id"], "B_mm":b_move, "pozitie_35":position, "sens":direction,
                "c31_mm":c31, "c32_mm":c32, "jeturi_pornite":False, "rezultat":result,
                "rezultat_decalat_minus8_mm":deviation,
                "t_6_straturi_mm":nominal, "jeturi_YZ_mm":jet_yz, "abateri_cadere":sweep,
                "t_max_tuburi_montate_mm":max_thickness(floor, release, direction, obstacles),
                "t_max_fara_tuburi_mm":max_thickness(floor, release, direction, press),
                "geometrie": {
                    "31":polygon_rings(translate(belt_upper[0],xoff=-c31,yoff=c31)),
                    "32":polygon_rings(translate(belt_upper[1],xoff=b_move+c32,yoff=c32)),
                },
            })
    for case in cases:
        result = case["rezultat"]
        assert result["prim_contact_cadere"] is None
        assert result["lungime_orizontala_verificata_mm"] == TRAVEL_MM
        assert case["t_max_tuburi_montate_mm"] <= case["t_max_fara_tuburi_mm"]
        assert case["rezultat_decalat_minus8_mm"]["prim_contact_cadere"]["reper"] == "39"
    for direction in (-1, 1):
        select = lambda shape, pose: next(c for c in cases if
            c["format"]==shape and c["pozitie_35"]==pose and c["sens"]==direction)
        assert select("maini",47)["rezultat"]["prim_contact_dupa_asezare"] is None
        assert select("piscina",47)["rezultat"]["prim_contact_dupa_asezare"]["reper"] in {"39", "40"}
        assert select("piscina",49)["rezultat"]["prim_contact_dupa_asezare"] is None
    return {"viteza_benzi_referinta_mm_s":f1_audit["viteza_mm_s"],
            "cazuri":cases, "trasee_34":{k:polygon_rings(v) for k,v in loops.items()}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--visual", type=Path)
    args = parser.parse_args()
    model = build()
    audit_cases = []
    for case in model["cazuri"]:
        record = {k:v for k,v in case.items() if k != "geometrie"}
        for name in ("rezultat","rezultat_decalat_minus8_mm"):
            record[name] = {k:v for k,v in case[name].items() if k != "trasee"}
        audit_cases.append(record)
    audit = {"viteza_benzi_referinta_mm_s":model["viteza_benzi_referinta_mm_s"], "cazuri":audit_cases}
    (HERE / "Audit_preluare_34.json").write_text(json.dumps(audit,indent=2,allow_nan=False)+"\n",
                                                  encoding="utf-8")
    if args.visual:
        template = (HERE / "preluare_34_fragment.html").read_text(encoding="utf-8")
        for case in model["cazuri"]:
            for name in ("rezultat","rezultat_decalat_minus8_mm"):
                fall, deck = case[name]["trasee"]
                case[name]["trasee"] = [fall, deck[::3] + ([deck[-1]] if len(deck) % 3 != 1 else [])]
        args.visual.write_text(template.replace("/*DATE_PRELUARE*/null",
            json.dumps(model,ensure_ascii=False,allow_nan=False,separators=(",",":"))), encoding="utf-8")
    for case in model["cazuri"]:
        result = case["rezultat"]
        print(case["format"],case["pozitie_35"],f'{case["sens"]:+}',
              result["prim_contact_dupa_asezare"],round(case["t_max_tuburi_montate_mm"],2))


if __name__ == "__main__":
    main()
