"""Verify transfer hardware from the current CAD and sample the F1 head stroke."""
import json
from math import cos, sin, hypot, radians
from pathlib import Path
from tempfile import TemporaryDirectory

from shapely.affinity import translate, rotate
from shapely.geometry import MultiPoint, box

from geometrie import SHIFT, band, blade_position, head_shapes
from verifica_transfer import HERE, SOURCE, run, solids, section, tangent_z


def transfer():
    # Identify the role of each part by its actual X span, mirrored about X700.
    spans = {(469,931): "buza", (461,469): "suport", (435,461): "distantier",
             (427,467): "tija_M6", (421,427): "cap_M6"}
    margins = {"A": {}, "B": {}}
    contours = {}
    with TemporaryDirectory(prefix="F1-R35-") as directory:
        target = Path(directory) / "transfer.csg"
        run(SOURCE, target, {"B": 0})
        parts = solids(target)
        assert len(parts) == 30, len(parts)
        for solid, _, (x0,y0,z0,x1,y1,z1) in parts:
            if x0 > 700:
                x0,x1 = 1400-x1,1400-x0
            kind = spans[round(x0,3),round(x1,3)]
            side,belt = ("A","19") if y1 < 2840 else ("B","20")
            points = solid.to_mesh64().vert_properties[:,1:3]
            margin = min(tangent_z(belt,y)-z for y,z in points)
            assert margin >= 1.5, (side,kind,margin)
            row = margins[side]
            row[kind] = round(min(margin,row.get(kind,1e9)),4)
            if kind == "suport":
                contours[side] = MultiPoint(points).convex_hull
    for row in margins.values():
        assert set(row) == set(spans.values())
    return margins, contours


def stroke():
    margins, supports = transfer()
    lips = {side:section(side) for side in "AB"}
    clear = {side:round(min(lips[side].distance(band(name,0,t)) for t in (-12,0,12)),4)
             for side,name in zip("AB",("19","20"))}
    poses = []
    for b in SHIFT:
        gaps = {}
        ends = []
        targets = {key:{k:translate(v,xoff=b if k=="B" else 0) for k,v in values.items()}
                   for key,values in (("buza",lips),("suport",supports))}
        for step in range(40,-41,-1):
            a = step/4
            c,s = cos(radians(a)),sin(radians(a))
            y,z = blade_position(b,a)
            length = hypot(80-b/2-80*c,269+80*s)
            assert 242 < length < 292
            if abs(a)==10:
                ends.append({"unghi_grade":a, "interax_P16_mm":round(length,4),
                             "nas_YZ_mm":[round(y-20*s,4),round(z-20*c,4)]})
            shapes = head_shapes(b,a)
            shapes["cap_M5"] = translate(rotate(box(4.55,42,13.05,45),-a,origin=(0,0)),y,z)
            for name,shape in shapes.items():
                match = "suport" if name=="portlama" else "buza"
                for side,profile in targets[match].items():
                    key = f"{name}_{match}_{side}"
                    gap = shape.distance(profile)
                    assert gap>0,(b,a,key)
                    gaps[key] = min(gaps.get(key,1e9),gap)
        poses.append({"B_mm":b,"extreme":ends,"joc_min_mm":{k:round(v,4) for k,v in gaps.items()}})
    return {"marje_minime_sub_tangente_CAD_mm":margins,"joc_buza_banda_la_intindere_mm":clear,
            "pas_grade":0.25,"pozitii":poses}


if __name__ == "__main__":
    result = stroke()
    (HERE/"Audit_lama_transfer_R35.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
