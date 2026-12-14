"""Screen the pool-towel F2 reversal, thickness and jet alignment in CAD section."""

import argparse
import json
import math
import sys
from pathlib import Path

from shapely.affinity import translate
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import nearest_points, substring, unary_union

from simuleaza_preluare_34 import (HERE, assignment, path_to_belt, polygon_rings, section,
                                  top, track_phase)

sys.path.insert(0, str(HERE.parent / "F1"))
from geometrie import axes, band, tangent


THICKNESSES = (48, 54, 55, 56, 57, 60, 66, 72)
LEGACY_NOZZLE = (2839, 537, 45)
TUBE_RADIUS = 9


def top_route(floor, start, end, thickness):
    support = floor.buffer(thickness / 2, quad_segs=24)
    count = math.ceil(abs(start - end) / .5)
    points = []
    for i in range(count + 1):
        y = start + i * (end - start) / count
        points.append((y, top(support, y)))
    assert max(abs(p[1] - q[1]) for p, q in zip(points, points[1:])) < 2
    return LineString(points)


def passage(lower, upper, source_y, end, thickness):
    route = top_route(lower, source_y, end, thickness)
    margins, hit = track_phase(route, {"presor": upper}, thickness / 2)
    return {
        "grosime_mm":thickness, "marja_mm":margins["presor"]["marja_mm"], "prim_contact":hit,
        "traseu":list(route.coords),
    }


def corridor(lower, upper, source_y, end, register, phase):
    # Preserve the outer contour for solids. The full belt ring is drawn.
    floor = Polygon(lower.exterior)
    roof = Polygon(upper.exterior)
    low, high = sorted((source_y, end))
    span = Polygon(((low, 180),(high, 180),(high,740),(low,740)))
    floor_point, roof_point = nearest_points(floor.intersection(span), roof.intersection(span))
    return {
        "faza":phase, "reglaj_mm":register, "joc_normal_mm":floor_point.distance(roof_point),
        "sectiune_critica_mm":[[floor_point.x,floor_point.y],[roof_point.x,roof_point.y]],
        "treceri":[passage(floor,roof,source_y,end,t) for t in THICKNESSES],
        "geometrie":{"sus":polygon_rings(upper),"jos":polygon_rings(lower)},
    }


def jet_geometry(nozzle, floor, stationary, textile, release):
    y,z,angle = nozzle
    direction = (math.cos(math.radians(angle)), -math.sin(math.radians(angle)))
    center = Point(y,z)
    muzzle = (y + TUBE_RADIUS * direction[0], z + TUBE_RADIUS * direction[1])
    target_y = release[0]
    target_z = z + (target_y - y) * math.tan(-math.radians(angle))
    end = (2895, z + (2895 - y) * math.tan(-math.radians(angle)))
    ray = LineString((muzzle, end))
    impact = ray.intersection(floor.boundary)
    return {
        "axa_YZ_mm":[y,z], "unghi_in_jos_grade":angle, "gura_YZ_mm":muzzle,
        "raza_YZ_mm":[muzzle,end], "intersectie_cu_banda":not impact.is_empty,
        "degajare_tub_piese_mm":center.distance(stationary)-TUBE_RADIUS,
        "degajare_tub_textil_mm":center.distance(textile)-TUBE_RADIUS,
        "degajare_ax_jet_piese_mm":ray.distance(stationary),
        "tinta_la_Y_iesire_F1_mm":[target_y,target_z],
        "distanta_gura_tinta_mm":round(math.hypot(target_y - muzzle[0], target_z - muzzle[1]),3),
    }


def build():
    f1 = HERE.parent / "F1"
    proof = json.loads((f1 / "Audit_ciclu_R29.json").read_text(encoding="utf-8"))
    pool = next(c for c in proof["formate"] if c["id"] == "piscina")
    release = pool["canal"][-1]
    offset_b = pool["B_initial_mm"]
    thickness = 2 * pool["grosime_semipliu_ipoteza_mm"]
    speed = proof["viteza_mm_s"]
    records = assignment(HERE.parent / "Transport34/R25_Date_traseu34.scad", "trasee")
    loops = {p:section(o,i) for p, _, o, i, _ in records if p in (47,49)}
    upper = [section(*record) for record in assignment(HERE / "Trasee.scad","belts")]
    test_32 = [corridor(loops[47],translate(upper[1],xoff=offset_b+c,yoff=c),release[0],3320,c,"47 +Y · P32")
               for c in (24,40)]
    test_31 = [corridor(loops[49],translate(upper[0],xoff=-c,yoff=c),release[0],2100,c,"49 −Y · P31")
               for c in (20,40)]
    pressure_peak = [test_32[-1]["joc_normal_mm"],test_31[-1]["joc_normal_mm"]]
    roof_32 = translate(Polygon(upper[1].exterior),xoff=offset_b+40,yoff=40)
    floor_47 = Polygon(loops[47].exterior)
    roof_feed = translate(Polygon(upper[0].exterior),xoff=-25,yoff=25)
    approach_with_bight = top_route(floor_47, release[0], roof_32.bounds[0], 54)
    length = max(p[0] for p in approach_with_bight.coords) - release[0]
    assert length > 90
    travel = approach_with_bight.length / speed
    incoming_length = pool["L_mm"] / 2
    reversed_at = incoming_length / 2
    upstream = top_route(floor_47, release[0], release[0] - reversed_at - 10, thickness)
    feed_path = substring(upstream, 0, reversed_at)
    feed_clearance = feed_path.distance(roof_feed)-thickness/2
    assert feed_clearance > 0
    record_47 = next(a for p,a,*_ in records if p == 47)
    a,b = (record_47[i] for i in (4,5))
    last_top_tangent = tangent(tuple(a[:2])+((a[2]+1.42),),
                               tuple(b[:2])+((b[2]+1.42),))[1]
    support_length = last_top_tangent[0] - roof_32.bounds[0]
    without_fold = passage(floor_47, roof_32, release[0], 3320, thickness)
    roof_at_test = translate(Polygon(upper[1].exterior),xoff=offset_b+24,yoff=24)
    without_fold_at_test = passage(floor_47,roof_at_test,release[0],3320,thickness)
    fold32_max = test_32[-1]
    assert without_fold["marja_mm"] > 0
    assert all(56 < clearance < 60 for clearance in pressure_peak), pressure_peak
    assert all(cs[-1]["treceri"][-1]["prim_contact"] is not None for cs in (test_32,test_31))
    assert all(cs[-1]["treceri"][1]["marja_mm"] > 2 for cs in (test_32,test_31))

    press_envelopes = [translate(Polygon(outline.exterior),xoff=offset,yoff=h)
                       for outline,s in zip(upper,(-1,1))
                       for h in range(0,41,5)
                       for offset in ((-h,) if s < 0 else (h-12,h,h+16))]
    f1_envelopes = [band("19",tension=t) for t in (-8,0,8)]
    f1_envelopes += [band("20",b,t) for b in (-12,0,16) for t in (-8,0,8)]
    y_a,z_a,_ = axes("19")[2]
    bearing = unary_union([Point(y_a,z_a).buffer(30.5,quad_segs=30),
                           *[Point(y_a,z_a+dz).buffer(10.5,quad_segs=30) for dz in (-29,29)]])
    stationary = unary_union([*press_envelopes,*f1_envelopes,loops[47],loops[49],bearing.convex_hull])
    trajectories = [path for dy in (-8,0,8) for direction in (-1,1)
                    for path in path_to_belt(floor_47,(release[0]+dy,release[1]),thickness,direction)]
    routes = unary_union([p.buffer(thickness/2,quad_segs=24) for p in trajectories])
    source = HERE/"F2_Jeturi.scad"
    new_axis = assignment(source,"f2_jet_axes")[0]
    new_angle = assignment(source,"f2_jet_down_degrees")[0]
    jets = [jet_geometry(nozzle,loops[47],stationary,routes,release)
            for nozzle in (LEGACY_NOZZLE,(*new_axis,new_angle))]
    assert jets[0]["intersectie_cu_banda"] and not jets[1]["intersectie_cu_banda"], jets
    assert min(jets[1]["degajare_tub_piese_mm"],jets[1]["degajare_tub_textil_mm"]) > 2
    axis_trials = [jet_geometry((*new_axis,angle),loops[47],stationary,routes,release)
                   for angle in (22,26,30)]
    floor_z = top(floor_47,release[0])
    for reference in axis_trials:
        target_z = reference["tinta_la_Y_iesire_F1_mm"][1]
        assert floor_z < target_z < floor_z + thickness
        assert not reference["intersectie_cu_banda"]
    return {
        "date":{"format_cm":[100,200],"t_6_straturi_mm":thickness,
                "t_12_straturi_necomprimat_mm":2*thickness,"viteza_mm_s":speed,"iesire_F1_YZ_mm":release},
        "inversare_fara_tuburi":{
            "lungimea_dupa_F1_mm":incoming_length,"mijlocul_pe_material_mm":incoming_length/2,
            "traseu_pana_la_inversare":list(feed_path.coords),
            "cap_tiv_YZ_la_inversare_mm":list(feed_path.coords[-1]),
            "marja_31_inainte_de_inversare_mm":feed_clearance,
            "geometrie_31":polygon_rings(translate(upper[0],xoff=-25,yoff=25)),
            "deschidere_pana_la_gura_32_mm":length,"timp_avans_ideal_la_180_mm_s_s":travel,
            "traseu_pachet_6_straturi":without_fold,
            "marja_6_straturi_la_reglaj24_mm":without_fold_at_test["marja_mm"],
            "impunere_pliu":{"t":54,"traseu":list(approach_with_bight.coords),
                            "alunecare_relativa_mm_s":[-30,0,30],
                            "abatere_linie_pliu_mm":[-30*travel/2,0,30*travel/2]},
            "lungime_activa_dreapta_de_la_gura_32_mm":support_length,
            "depasire_posibila_tiv_daca_senzorul_este_la_gura_mm":incoming_length/2-support_length,
            "joc_32_la_deschidere_maxima_mm":fold32_max["joc_normal_mm"],
        },
        "culoare":test_32+test_31,
        "jet_39":jets, "plaja_axe_jet_39":axis_trials,
    }


def slim(report, include_scene):
    def format_case(case):
        result = {k:v for k,v in case.items() if k != "geometrie"}
        checks = []
        for item in case["treceri"]:
            base = {k:v for k,v in item.items() if k != "traseu"}
            if include_scene:
                base["traseu"] = item["traseu"][::4]
            checks.append(base)
        result["treceri"] = checks
        if include_scene:
            result["geometrie"] = case["geometrie"]
        return result
    reversal = dict(report["inversare_fara_tuburi"])
    flat = dict(reversal["traseu_pachet_6_straturi"])
    if include_scene:
        flat["traseu"] = flat["traseu"][::4]
    else:
        flat.pop("traseu")
    reversal["traseu_pachet_6_straturi"] = flat
    if include_scene:
        points = reversal["traseu_pana_la_inversare"]
        reversal["traseu_pana_la_inversare"] = [*points[:-1:4],points[-1]]
    else:
        reversal.pop("traseu_pana_la_inversare")
        reversal.pop("geometrie_31")
    imposed = dict(reversal["impunere_pliu"])
    if not include_scene:
        imposed.pop("traseu")
    reversal["impunere_pliu"] = imposed
    return dict(report,culoare=[format_case(c) for c in report["culoare"]],inversare_fara_tuburi=reversal)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--visual", type=Path)
    args = parser.parse_args()
    report = build()
    (HERE/"Audit_pliu_F2.json").write_text(json.dumps(slim(report,False),indent=2,allow_nan=False)+"\n",
                                          encoding="utf-8")
    if args.visual:
        template = (HERE/"pliu_F2_fragment.html").read_text(encoding="utf-8")
        payload = json.dumps(slim(report,True),ensure_ascii=False,allow_nan=False,separators=(",",":"))
        args.visual.write_text(template.replace("/*DATE_PLIU*/null",payload),encoding="utf-8")
    for case in report["culoare"]:
        print(case["faza"],case["reglaj_mm"],round(case["joc_normal_mm"],3))
    print(report["jet_39"])


if __name__ == "__main__":
    main()
