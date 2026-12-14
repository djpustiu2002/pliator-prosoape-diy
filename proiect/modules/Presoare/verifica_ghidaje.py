"""Verify the modelled HIWIN rail and block mounting envelope against the drawing."""

import json
import math
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"tools"))
from r16_drive_audit import run, solids


def bounds(parts):
    boxes = [solid.bounding_box() for solid,_,_ in parts]
    return [min(box[i] for box in boxes) for i in range(3)] + [
        max(box[i] for box in boxes) for i in range(3,6)]


def contains_probe(parts, xyz, radius):
    from manifold3d import Manifold

    sample = Manifold.sphere(radius,12).translate(xyz)
    return any((body ^ sample).volume() > 0.00001 for body,_,_ in parts)


def main():
    with TemporaryDirectory(prefix="f2-mgn-audit-") as workdir:
        work = Path(workdir)
        parts = {}
        for name,method in (("sina","mgn15_rail()"),("patina","mgn15_block(0)")):
            fixture = work/f"{name}.scad"
            source = (HERE/"F2_Ghidaje_MGN.scad").as_posix()
            fixture.write_text(f"use <{source}>\n{method};\n",encoding="utf-8")
            model = fixture.with_suffix(".csg")
            run(fixture,model,{})
            parts[name] = solids(model)
        actual = {name:[round(x,3) for x in bounds(group)] for name,group in parts.items()}
        assert actual == {"sina":[-75,-7.5,0,75,7.5,10],
                          "patina":[-29.4,-16,4,29.4,16,16]}, actual
        rail = parts["sina"]
        block = parts["patina"]
        for center in (-60,-20,20,60):
            assert not contains_probe(rail,(center,1.65,4.0),.04)
            assert contains_probe(rail,(center,1.88,4.0),.04)
            assert not contains_probe(rail,(center,2.85,7),.04)
            assert contains_probe(rail,(center,3.15,7),.04)
            assert contains_probe(rail,(center,2.5,5.4),.04)
            assert not contains_probe(rail,(center,2.5,5.6),.04)
        for u in (-12.5,12.5):
            for v in (-12.5,12.5):
                assert not contains_probe(block,(u,v,12.1),.04)
                assert contains_probe(block,(u,v,11.9),.04)
                assert contains_probe(block,(u,v+1.4,14),.04)
    stroke = 40*math.sqrt(2)
    # Rail centre is 26 mm along the guide in the mounted assembly.
    margins = [75-58.8/2-abs(p-26) for p in (0,stroke)]
    assert min(margins) > 15
    print(json.dumps({"gabarite_uvw_mm":actual,"cursa_mm":stroke,
                      "joc_pana_la_capetele_sinei_mm":margins},indent=2))


if __name__ == "__main__":
    main()
