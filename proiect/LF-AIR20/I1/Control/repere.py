"""Reperele C380-I1: distanțe în mm, timp în ms, unghiul lui 35 în grade.

Numai pentru regresia logică. Sursele și ipotezele sunt descrise în README.md.
"""

import csv
import json
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path

AICI = Path(__file__).resolve().parent
BAZA = AICI.parent.parent


def randuri(nume, **filtre):
    with (BAZA / nume).open(encoding="utf-8-sig", newline="") as f:
        return [r for r in csv.DictReader(f, delimiter=";") if all(r[k] == str(v) for k, v in filtre.items())]


def unic(nume, **filtre):
    (rand,) = randuri(nume, **filtre)
    return rand


# Exclusiv C380-M și extensia activă I1; nu încărcăm controlerul LF separat.
E50 = json.loads((AICI.parent / "E50" / "interfata.json").read_text(encoding="utf-8"))
V = E50["v_nominal"]
ACC = E50["a_nominal"]
LAT = int(1000 * E50["latenta_studiu_s"])
PAS = 10
DT = PAS / 1000
FRANA = V * LAT / 1000 + V**2 / (2 * ACC)
TANGENTA = float(unic("Bucla19.csv", scurtare=380, reglaj=0)["segment_coborare"])
MARTOR = 260
V_CONF = 70
INDEX = "I1/Proces/indexare.csv"
D32_49 = float(unic(INDEX, W=700, B=0, t6=20, pozitie=49)["drum_32"])
Y_LF = 650
Y_MARTOR = 1713
B_OCHI = {"b1": 100, "b2": 175}  # offseturi virtuale de la linia F1
TOL_POZ, TOL_MUCHIE, TOL_V, TOL_DERIVA = 2, 10, 2, 1
S_MS, PAUZA_MS, D_MS, ASEZARE_MS = 160, 150, 220, 80
JET_MS, FEREASTRA_JET = 100, 45
CONFIRMARE_MS = 200
REACTIE_PT = 60

# Pista constantă pe 34 (nu coloana cu Y al frontului fix).
CAMA = tuple(
    (
        int(r["pozitie"]),
        float(r["unghi_35"]),
        float(unic(INDEX, W=700, B=0, t6=20, pozitie=r["pozitie"])["avans_arc_fix"]),
    )
    for r in randuri("aval/Indexare.csv", format="700x1400")
)
UNGHI_47 = CAMA[0][1]
UNGHI_49, COMPENSARE = CAMA[-1][1:]
if (
    tuple(x[0] for x in CAMA) != (47, 104, 103, 102, 101, 49)
    or (V, ACC, LAT) != (160, 800, 40)
    or MARTOR + FRANA + V * DT >= TANGENTA
):
    raise ValueError("Schimbare a interfeței: reverifică 35, viteza și distanța de oprire.")


def interpolare(x, perechi):
    """Interpolează liniar, fără extrapolare, și pe o abscisă descrescătoare."""
    for (a, u), (b, v) in pairwise(perechi):
        if min(a, b) <= x <= max(a, b):
            return u + (x - a) * (v - u) / (b - a)
    raise ValueError("În afara curbei de studiu 35")


def cursa_ab(unghi):
    return interpolare(unghi, [(a, d) for _, a, d in CAMA])


@dataclass(frozen=True)
class Reteta:
    w: int
    lungime: int
    x_s: float
    x_d: float
    b_mm: float
    prag_lf: float
    drum_f1: float
    canal: float
    predare: float
    lung_finala: float
    d32: float
    iesire: dict

    @property
    def dubla(self):
        return self.w == 700

    @property
    def sens(self):
        return 1 if self.dubla else -1

    @property
    def front_martor(self):
        return Y_MARTOR - Y_LF - self.lungime / 2

    def front_b(self, ochi):
        return self.drum_f1 - self.lungime / 2 + B_OCHI[ochi]


def citeste(w, lungime, grosime):
    reglaj = unic("Reglaje_compact.csv", W=w, L=lungime, v=V, corectie_F1=0, slip=0)
    traseu = unic("aval/Traseu.csv", format=f"{w}x{lungime}")
    criterii = {"W": w, "B": traseu["B"], "t6": grosime}
    acop = unic("I1/Proces/predare.csv", **criterii)
    primire = unic(INDEX, **criterii, pozitie=47 if w == 700 else 49)
    g = float(unic("Sabloane_pozitii.csv", W=w, h=5)["G"])
    finala = float(traseu["lungime_finala"])
    tangenta = float(acop["drum_34"])
    d31a = float(acop["dist_31A"])
    d31b = d31a + finala - float(acop["marja_31B"])
    distante = {"p31a": d31a, "p31b": d31b}
    for ochi, camp in [
        ("e_in", "Y_intrare_E50"),
        ("e_out", "Y_iesire_E50"),
        ("aval", "Y_confirmare_aval_propusa"),
    ]:
        distante[ochi] = tangenta + E50["Y_tangenta_34"] - E50[camp]
    f1 = float(reglaj["Y_lama"]) - Y_LF
    if (
        abs(float(reglaj["anticipare"]) - FRANA) > 1e-5
        or abs(float(reglaj["prag_F1_de_la_restart"]) + FRANA - f1) > 1e-4
        or float(reglaj["Y_senzor"]) != -700
        or float(traseu["Y_lama"]) != f1 + Y_LF
        or abs(d31b + finala - float(acop["marja_tangenta_34"]) - tangenta) > 0.001
        or sorted(distante.values()) != list(distante.values())
        or abs(float(traseu["Y_predare"]) - float(primire["Y_predare"])) > 2
    ):
        raise ValueError("Date C380 incompatibile")
    return Reteta(
        w,
        lungime,
        700 - g / 2,
        700 + g / 2,
        float(traseu["B"]),
        float(reglaj["prag_LF_de_la_intrare"]),
        f1,
        float(primire["canal_885_570"]),
        float(primire["cadere"]),
        finala,
        float(primire["drum_32"]) if w == 700 else 0,
        distante,
    )


RETETE = {500: citeste(500, 900, 15), 700: citeste(700, 1400, 20)}
