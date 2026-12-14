"""Compare direct pneumatic drives for the tested R26 roller trajectory."""

import csv
import json
import math
from pathlib import Path


MODULE = Path(__file__).resolve().parents[1] / "modules/Transport34"
STATIONS = {49: 2.589874826, 47: 76.935777251, 48: 112.591512749}
PIVOT = (2880.964541679895, 392.831223562696)
REAR_DISTANCE = 280
ETA = 0.75


def roller_load():
    with (MODULE / "R25_Cursa_34.csv").open(newline="", encoding="utf-8-sig") as source:
        return [
            (float(row["theta35"]),
             float(row["forta_totala_cilindri_calcul_N"]) * float(row["brat_efectiv_mm"]))
            for row in csv.DictReader(source)
        ]


def evaluate(load, final_station, radius, bore, rod, stroke, cylinders=1, phase=None,
             rear_distance=REAR_DISTANCE, rear_tilt=0):
    start, end = STATIONS[49], STATIONS[final_station]
    samples = [(angle, torque) for angle, torque in load if start - 1e-8 <= angle <= end + 1e-8]
    assert math.isclose(samples[0][0], start)
    assert math.isclose(samples[-1][0], end)
    center = (start + end) / 2 if phase is None else phase
    tilt = math.radians(rear_tilt)
    evaluated = []
    for angle, torque in samples:
        phi = math.radians(angle - center)
        dy, dz = radius * math.cos(phi), radius * math.sin(phi)
        travel = math.hypot(dy, rear_distance + dz)
        arm = rear_distance * dy / travel
        assert arm > 0
        evaluated.append((angle, travel, arm, torque / arm))
    low, high = min(item[1] for item in evaluated), max(item[1] for item in evaluated)
    peak = max(evaluated, key=lambda item: item[3])
    return {
        "pozitii": [49, 47] if final_station == 47 else [49, 47, 48],
        "numar_esantioane": len(evaluated),
        "diametru_piston_tija_cursa_mm": [bore, rod, stroke],
        "cilindri": cylinders,
        "raza_parghie_mm": radius,
        "faza_parghie_deg": center,
        "cota_prinderii_spate_YZ_mm": [
            PIVOT[0] - rear_distance * math.sin(tilt),
            PIVOT[1] - rear_distance * math.cos(tilt),
        ],
        "directie_plan_parghie_deg": -rear_tilt,
        "interax_min_max_mm": [low, high],
        "cursa_utila_mm": high - low,
        "brat_efectiv_min_mm": min(item[2] for item in evaluated),
        "forta_necesara_max_N": peak[3],
        "unghi_forta_max_deg": peak[0],
        "interval_interax_retras_cu_rezerva_3mm": [high - stroke + 3, low - 3],
        "forta_retragere_N": {
            str(bar): cylinders * bar * 0.1 * math.pi * (bore**2 - rod**2) / 4 * ETA
            for bar in (5, 6)
        },
    }


def main():
    load = roller_load()
    report = {
        "model": "Sarcina modelată R25, aceeași poziție a pivotului. Prinderea din spate este "
                 "nominală R25 sau deplasată în varianta oblică. Verificare cinematică și statică.",
        "pivot_YZ_mm": PIVOT,
        "ax_spate_YZ_mm": [PIVOT[0], PIVOT[1] - REAR_DISTANCE],
        "unghiuri_deg": STATIONS,
        "coeficient_forta": ETA,
        "cuplul_modelat_max_Nm": max(torque for _, torque in load) / 1000,
        "variante": {
            "R26_SC40_dublu": evaluate(load, 48, 28, 40, 16, 50, 2, phase=78.589874826),
            "SC40_unic_brat55_47_49": evaluate(load, 47, 55, 40, 16, 75),
            "SC50_unic_brat50_47_49": evaluate(load, 47, 50, 50, 20, 75),
            "SC50_unic_oblic_47_49": evaluate(load, 47, 50, 50, 20, 75,
                                              rear_distance=325, rear_tilt=30),
            "SC63_unic_brat50_47_48_49": evaluate(load, 48, 50, 63, 20, 100),
        },
    }
    ref = report["variante"]["R26_SC40_dublu"]
    assert math.isclose(ref["forta_necesara_max_N"], 853.4005284457656)
    assert math.isclose(ref["cursa_utila_mm"], 296.56789498532856 - 252.92244465842168)
    (MODULE / "Compara_actionare_35.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    for name, result in report["variante"].items():
        print(f"{name}: {result['cursa_utila_mm']:.2f} mm, "
              f"{result['forta_necesara_max_N']:.1f} N necesari, "
              f"{result['forta_retragere_N']['6']:.1f} N estimati la 6 bar")


if __name__ == "__main__":
    main()
