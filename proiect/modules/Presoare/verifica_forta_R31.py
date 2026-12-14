"""Quasi-static load from the F2 belt path on each floating roller."""

import json
import math

from genereaza_trasee_elastice import (
    HERE, HOME, MAX_OPENING, TAKEUP_DIRECTION, TAKEUP_INDEX,
    axes_at, neutral_length, position,
)


BELTS_PER_PRESSER = 5
EXAMPLE_TENSION_N = 20


def points(k):
    results = []
    for h in range(0, MAX_OPENING[k] + 1, 2):
        fixed_takeup = position(k, h)[TAKEUP_INDEX[k]]
        home_y, home_z, _ = HOME[k][TAKEUP_INDEX[k]]
        dy, dz = TAKEUP_DIRECTION[k]
        s = (fixed_takeup[0] - home_y) * dy + (fixed_takeup[1] - home_z) * dz
        h_minus = max(0, h - .1)
        h_plus = min(MAX_OPENING[k], h + .1)
        d_length_d_h = (neutral_length(axes_at(k, h_plus, s)) -
                        neutral_length(axes_at(k, h_minus, s))) / (h_plus - h_minus)
        d_length_d_s = (neutral_length(axes_at(k, h, s + .1)) -
                        neutral_length(axes_at(k, h, s - .1))) / .2
        sum_tension = BELTS_PER_PRESSER * EXAMPLE_TENSION_N
        # Virtual work F·dh = -T·dL when pulley position is the only change.
        # A controlled take-up must provide this tension in the opposite direction.
        results.append({
            "ridicare_rola_mm": h, "pozitie_compensator_mm": round(s, 4),
            "dL_dh_mm_mm": round(d_length_d_h, 5), "dL_ds_mm_mm": round(d_length_d_s, 5),
            "efort_vertical_catre_sus_N": round(-sum_tension * d_length_d_h, 3),
            "efort_compensator_sens_pozitiv_N": round(sum_tension * d_length_d_s, 3),
            "masa_echivalenta_minima_doar_pentru_a_mentine_jos_kg":
                round(max(0, -sum_tension * d_length_d_h / 9.81), 3),
        })
    return results


def build():
    return {
        "metoda": "Lucru mecanic virtual la compensator fix, tensiune egală pe ramuri, fără frecare.",
        "tensiune_exemplu_pe_banda_N": EXAMPLE_TENSION_N,
        "numar_benzi_pe_presor": BELTS_PER_PRESSER,
        "presoare": {k + 31: points(k) for k in (0, 1)},
    }


if __name__ == "__main__":
    data = build()
    assert all(math.isfinite(p["dL_dh_mm_mm"]) for rows in data["presoare"].values() for p in rows)
    (HERE / "Audit_forta_presoare_R31.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    for k, cases in data["presoare"].items():
        forces = [case["efort_vertical_catre_sus_N"] for case in cases]
        print(f"{k}: {min(forces):.1f}…{max(forces):.1f} N (+Z, exemplu)")
