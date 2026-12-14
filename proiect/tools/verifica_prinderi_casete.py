"""Verify paired mounting dimensions from the exported millimetre DXFs."""

import json
from pathlib import Path
from math import cos, radians, sin

from r16_drive_audit import dxf_segments


MODULES = Path(__file__).resolve().parents[1] / "modules"
F1 = MODULES / "F1" / "DXF"
F2 = MODULES / "Presoare"
TOL = .06


def hole_at(loops, y, z, diameter):
    for y0, z0, y1, z1 in loops:
        if (abs((y0+y1)/2-y) <= TOL and abs((z0+z1)/2-z) <= TOL
                and abs(y1-y0-diameter) <= TOL and abs(z1-z0-diameter) <= TOL):
            return True
    return False


def verify_holes(file, expected):
    loops = dxf_segments(file)["limite"]
    missing = [values for values in expected if not hole_at(loops, *values)]
    if missing:
        raise ValueError(f"{file.name}: găuri lipsă sau la altă cotă: {missing}")
    return len(expected)


def main():
    slide_datum = (MODULES / "F1/F1_Racord_B.scad").read_text(encoding="utf-8")
    centres = json.loads(slide_datum.split("f1_b_block_y=", 1)[1].split(";", 1)[0])
    stop32 = (3258.276+31*cos(radians(55)), 510+31*sin(radians(55)), 5)
    ties31 = [(y+t, z, 6.6) for y,z in ((2330,701),(2597,745)) for t in (-22,22)]
    ties32 = [(y+t, z, 6.6) for y,z in ((3100,699),(3247,718)) for t in (-22,22)]
    trajectory = (F2/"F2_Trasee_elastice.scad").read_text(encoding="utf-8")
    axes = json.loads(trajectory.split("presser_axes=",1)[1].split(";",1)[0])
    fixes = []
    for k,indices in enumerate(((0,1,3),(1,3))):
        holes = []
        for j in indices:
            y,z,_ = axes[k][0][j]
            holes.append((y,z,30))
            for gap in (-36,36):
                holes.append((y,z+gap,6.6) if k==0 and j in (1,3) else (y+gap,z,6.6))
        fixes.append(holes)
    profiles = {
        F1 / "F1-B-T8.dxf": (
            [(y+offset, 724, 9) for y in centres for offset in (-10, 10)]
            + [(y, z, 9) for y in (3070, 3280) for z in (720, 744)]
            + [(y, z, 9) for y in (3270, 3310) for z in (751, 781)]),
        F1 / "F1-A-T8.dxf": [(2655, z, 9) for z in (680, 715)],
        F1 / "F1-Portlagar-T19.dxf": [(0, 0, 40), (0, -29, 5), (0, 29, 5)],
        F1 / "F1-Retinere-lagar-T4.dxf": [(0, 0, 41), (0, -29, 6.6), (0, 29, 6.6)],
        F2 / "Presor_32G1_bara.dxf": [(3070, z, 9) for z in (720, 744)],
        F2 / "Presor_32G2_bara.dxf": [(3280, z, 9) for z in (720, 744)],
        F2 / "Presor_31G2_bara.dxf": [(2655, z, 9) for z in (680, 715)],
        F2 / "Presor_31_bara.dxf": [(2692, 569, 13), (2692, 600, 5), *ties31,*fixes[0]],
        F2 / "Presor_32_bara.dxf": [(3258.276, 510, 13), stop32, *ties32,*fixes[1]],
        F2 / "Presor_FLG_bara.dxf": [(-36,0,5),(36,0,5),(0,0,40)],
        F2 / "Presor_FLG31-FLAT_bara.dxf": [(-36,0,5),(36,0,5),(0,0,40)],
        F2 / "Presor_TIE_bara.dxf": [(-22,0,5),(22,0,5)],
        F2 / "Presor_31ARM_bara.dxf": [(2692, 569, 17)],
        F2 / "Presor_32ARM_bara.dxf": [(3258.276, 510, 17)],
    }
    for file, holes in profiles.items():
        count = verify_holes(file, holes)
        print(f"{file.name}: {count} poziții verificate")
    print(f"Total: {sum(map(len, profiles.values()))} găuri în {len(profiles)} desene.")


if __name__ == "__main__":
    main()
