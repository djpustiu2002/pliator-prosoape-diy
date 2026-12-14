"""Extend Transport34's receiving run without moving the F2 throat or its rocker."""

import csv
import json
import sys
from math import hypot
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "F1"))
from geometrie import loop, tangent


EXTENSION_Y = 230.0
OLD_FRAME_END_Y = 3395
BELT_THICKNESS = 1.4
CAD_CLEARANCE = 0.025
RECEIVING_ROLLER = 5
ROCKER_ROLLER = 4
TAKEUP_ROLLER = 2


def effective_radii(axes, thickness, clearance=0.0):
    return [(y, z, r + thickness + clearance if r > 0 else
             r + thickness - BELT_THICKNESS - clearance) for y, z, r in axes]


def active_loop(axes, thickness=0.0, clearance=0.0):
    effective = effective_radii(axes, thickness, clearance)
    result = loop(effective)
    # Once 35 retreats below the straight belt span, it ceases to guide it.
    # A fictitious full turn around the unclad roller would reverse the path.
    if result[2][ROCKER_ROLLER] < -270:
        return loop(effective[:ROCKER_ROLLER] + effective[ROCKER_ROLLER + 1:])
    return result


def receiving_tangent(axes, thickness=BELT_THICKNESS):
    effective = effective_radii(axes, thickness, CAD_CLEARANCE)
    index = ROCKER_ROLLER if len(active_loop(axes)[2]) == len(axes) else ROCKER_ROLLER - 1
    return tangent(effective[index], effective[RECEIVING_ROLLER])


def extended_axes(axes, dz):
    out = [list(axis) for axis in axes]
    y, z, r = out[RECEIVING_ROLLER]
    out[RECEIVING_ROLLER] = [y + EXTENSION_Y, z + dz, r]
    return out


def neutral_length(axes):
    return active_loop(axes, BELT_THICKNESS / 2)[1]


def compensate(axes, target_length):
    """Find the spring take-up position on the same vertical guides."""
    roller = axes[TAKEUP_ROLLER]
    old_z = roller[1]
    if abs(neutral_length(axes) - target_length) < 1e-8:
        return 0.0
    lo, hi = old_z - 3.0, old_z + 3.0
    roller[1] = lo
    longer = neutral_length(axes)
    roller[1] = hi
    shorter = neutral_length(axes)
    if not shorter < target_length < longer:
        raise ValueError(f"Cursa calculată depășește intervalul investigat: {old_z:.3f} mm")
    for _ in range(25):
        roller[1] = (lo + hi) / 2
        if neutral_length(axes) > target_length:
            lo = roller[1]
        else:
            hi = roller[1]
    return roller[1] - old_z


def contours(axes):
    outer, _, wraps = active_loop(axes, BELT_THICKNESS, CAD_CLEARANCE)
    inner, _, wraps_inner = active_loop(axes, 0.0, CAD_CLEARANCE)
    if len(wraps) != len(wraps_inner) or not Polygon(outer, [inner]).is_valid:
        raise ValueError(f"Contur 34 nevalid la axe {axes}")
    return outer, inner, len(wraps) == len(axes)


def main():
    source = (HERE / "R25_Date_traseu34.scad").read_text(encoding="utf-8")
    originals = json.loads(source.split("trasee=", 1)[1].strip().rstrip(";"))
    datum = next(axes for pose, axes, *_ in originals if pose == 47)
    # Preserve the clearance above disengaged roller 35 during the 49 return.
    datum_return = next(axes for pose, axes, *_ in originals if pose == 49)
    a, b = receiving_tangent(datum_return)
    dz = EXTENSION_Y * (b[1] - a[1]) / (b[0] - a[0])
    old_length = neutral_length(datum)
    target_length = neutral_length(extended_axes(datum, dz))
    new_records, audit = [], {}
    for pose, old, _, _, angle in originals:
        axes = extended_axes(old, dz)
        correction = compensate(axes, target_length)
        outer, inner, on_rocker = contours(axes)
        a, b = receiving_tangent(axes)
        audit[str(pose)] = {
            "lungime_neutra_mm": neutral_length(axes),
            "capete_tangenta_receptie_YZ_mm": [a, b],
            "delta_Z37_mm": correction,
            "rola_35_in_contact": on_rocker,
        }
        new_records.append([pose, axes, outer, inner, angle])

    lengths, compensated, corrections, takeup_z = [], [], [], []
    with (HERE / "R25_Cursa_34.csv").open(newline="", encoding="utf-8-sig") as source:
        for row in csv.DictReader(source):
            axes = extended_axes(datum, dz)
            axes[TAKEUP_ROLLER][1] = float(row["Z37"])
            axes[ROCKER_ROLLER][:2] = [float(row["Y35"]), float(row["Z35"])]
            lengths.append(neutral_length(axes))
            corrections.append(compensate(axes, target_length))
            contours(axes)
            compensated.append(neutral_length(axes))
            takeup_z.append(axes[TAKEUP_ROLLER][1])
    drive = datum[0]
    return_clearances = []
    return_spans = []
    for axes in (datum_return, next(axes for p, axes, *_ in new_records if p == 49)):
        span = LineString(receiving_tangent(axes, thickness=0.0))
        y, z, radius = axes[ROCKER_ROLLER]
        return_clearances.append(span.distance(Point(y, z)) - radius)
        return_spans.append(span.length)
    if return_clearances[1] < return_clearances[0] - 0.01:
        raise ValueError(f"Joc 35 în 49 redus de la {return_clearances[0]} la {return_clearances[1]} mm")
    audit["modificare"] = {
        "delta_rola_extrema_YZ_mm": [EXTENSION_Y, dz],
        "axa_rola_extrema_YZ_mm": new_records[0][1][RECEIVING_ROLLER][:2],
        "axa_motor_M34_YZ_mm": drive[:2],
        "puncte_cursa_35_37_cu_contur_valid": len(compensated),
        "lungime_neutra_nominala_mm": target_length,
        "crestere_lungime_neutra_fata_de_R25_mm": target_length - old_length,
        "lungime_neutra_min_max_fara_compensare_suplimentara_mm": [min(lengths), max(lengths)],
        "delta_Z37_min_max_pentru_compensare_mm": [min(corrections), max(corrections)],
        "Z37_min_max_compensat_mm": [min(takeup_z), max(takeup_z)],
        "delta_lungime_ciclu_compensat_mm": max(compensated) - min(compensated),
        "joc_rola35_banda49_R25_R31_mm_la_gol": return_clearances,
        "deschidere_ramura_libera_49_R25_R31_mm": return_spans,
        "cap_cadru_34_Y_mm": OLD_FRAME_END_Y + EXTENSION_Y,
        "traseu_extensie_mm": hypot(EXTENSION_Y, dz),
    }
    export = json.dumps(new_records, separators=(",", ":"))
    (HERE / "R31_Date_traseu34.scad").write_text(
        f"// Generated by prelungeste_traseu34.py. Units mm.\ntrasee={export};\n", encoding="utf-8")
    (HERE / "R31_Racord_34.scad").write_text(
        f"// Generated by prelungeste_traseu34.py. Units mm.\nt34_cap_cadru_y={OLD_FRAME_END_Y + EXTENSION_Y:g};\n",
        encoding="utf-8",
    )
    (HERE / "R31_Audit_extensie_34.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
