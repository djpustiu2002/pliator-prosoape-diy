"""Screen passive drive and the spring-force window using explicit test assumptions."""

import json
import math

from genereaza_trasee_elastice import HOME, neutral_length
from verifica_forta_R31 import build as belt_reactions


STEEL_DENSITY = 7850
FACE_MM = 440
SHAFT_RADIUS_MM = 10
SHAFT_LENGTH_MM = 500
CAP_WIDTH_MM = 8
BELT_WIDTH_M = 0.060
BELT_MASS_KG_M2 = 1.8
BELT_LENGTH_M = tuple(neutral_length(axes)/1000 for axes in HOME)
NUMBER_OF_BELTS = 5
COEFF_LIMITS = (0.20, 0.30, 0.40)
ACCEL_M_S2 = (0.3, 0.7, 1.2)
DRUM_START_TORQUE_NM = (0.02, 0.04, 0.08)
FLEX_AND_GUIDE_N = 3.0
TRACTION_MARGIN = 1.5


def tube_inertia(outer_mm, inner_mm, length_mm):
    a, b, length = outer_mm / 1000, inner_mm / 1000, length_mm / 1000
    mass = STEEL_DENSITY * math.pi * (a*a - b*b) * length
    return mass * (a*a + b*b) / 2


def drum_equivalent_mass(radius, face=FACE_MM, shaft_length=SHAFT_LENGTH_MM):
    inertia = (
        tube_inertia(radius, radius - 2, face)
        + 2 * tube_inertia(radius - 2, SHAFT_RADIUS_MM, CAP_WIDTH_MM)
        + tube_inertia(SHAFT_RADIUS_MM, 0, shaft_length)
    )
    return inertia / (radius / 1000)**2


def resistance_cases(loop, effective_mass):
    radii_m = [abs(r) / 1000 for _, _, r in loop]
    return [{
        "cuplu_start_pe_tambur_Nm": torque, "acceleratie_m_s2": acceleration,
        "rezistenta_N": round(resistance, 2),
        "forta_normala_minima_N": {
            str(mu): round(TRACTION_MARGIN * resistance / mu, 2) for mu in COEFF_LIMITS
        },
    } for torque, acceleration in zip(DRUM_START_TORQUE_NM, ACCEL_M_S2)
      for resistance in (sum(torque / r for r in radii_m)
                         + FLEX_AND_GUIDE_N + effective_mass * acceleration,)]


def minimum_spring_force(normal, upward, weight, lever_ratio):
    """Force per side for symmetric springs, all vertical equivalents in N."""
    if lever_ratio <= 0:
        raise ValueError("Arcul trebuie să apese pe toată cursa")
    return max(0.0, normal + upward - weight) / (2 * lever_ratio)


def build():
    reactions = belt_reactions()["presoare"]
    cases = {}
    for k, loop in enumerate(HOME):
        id = 31 + k
        masses = [drum_equivalent_mass(abs(r)) for _, _, r in loop]
        effective_mass = sum(masses) + NUMBER_OF_BELTS * BELT_LENGTH_M[k] * BELT_WIDTH_M * BELT_MASS_KG_M2
        data = resistance_cases(loop, effective_mass)
        up_n = [p["efort_vertical_catre_sus_N"] for p in reactions[id]]
        cases[str(id)] = {
            "tamburi": len(loop), "masa_echivalenta_mers_kg": round(effective_mass, 3),
            "reactie_benzi_fara_greutatea_bratului_N": {"min": min(up_n), "max": max(up_n)},
            "forta_pe_arc_exemplu_N": round(minimum_spring_force(
                data[1]["forta_normala_minima_N"]["0.3"], max(up_n), 25, .6), 2),
            "scenarii": data,
        }
    return {
        "stare": "screening parametric, fără valori de frecare măsurate",
        "ipoteze": {"mu": COEFF_LIMITS, "forta_flexare_si_ghidaj_N": FLEX_AND_GUIDE_N,
                    "factor_rezerva_tractiune": TRACTION_MARGIN, "tensiune_exemplu_pe_banda_N": 20},
        "exemplu_arc": {"greutate_echivalenta_la_contact_N": 25, "raport_brate": .6},
        "presoare": cases,
    }


if __name__ == "__main__":
    print(json.dumps(build(), ensure_ascii=False, indent=2))
