"""LFM-C, supraveghere logică offline. Nu emite impulsuri, nu are legătură cu hardware-ul."""

import json
import struct
from dataclasses import dataclass, fields
from math import isfinite

from repere import AICI, RETETE

# Cerințe de proiect independente de datele CAD. O neconcordanță oprește încărcarea.
MEC = {
    "W_min": 500,
    "W_max": 700,
    "pas_curea": 5,
    "dinti": 20,
    "raport": 10,
    "pasi_intregi_motor_rot": 200,
    "avans_pe_rotatie_iesire_pe_parte": 100,
    "pas_liniar_pe_parte": 0.05,
    "viteza_pe_parte": 5,
    "rpm_motor": 30,
    "toleranta_pe_parte": 0.25,
    "toleranta_g": 0.50,
    "toleranta_centru": 0.25,
    "stabilizare_s": 0.2,
    "origine_X": [625, 775],
    "limite_X_S": [606.8, 643.2],
    "limite_X_D": [756.8, 793.2],
    "oprire_mecanica_X_S": [605, 645],
    "oprire_mecanica_X_D": [755, 795],
    "lift": False,
    "calificat": False,
}
S0, D0 = MEC["origine_X"]
MM_ROT = MEC["pas_curea"] * MEC["dinti"] / MEC["raport"]
PAS_X = MM_ROT / MEC["pasi_intregi_motor_rot"]
VX = MEC["viteza_pe_parte"]
STABIL = int(1000 * MEC["stabilizare_s"])
EPS = 1e-7
CAD = AICI.parent / "LFM"
DEPLASARI = {"L_RETRAG", "L_ZERO", "L_TINTA"}
DURATE = {
    "L_REVOCA": 1000,
    "L_CUPLU": 500,
    "L_LIBERA": 500,
    "L_RETRAG": 5000,
    "L_ZERO": 5000,
    "L_TINTA": 8000,
    "L_BLOCHEAZA": 500,
    "L_DECUPLEAZA": 500,
    "L_STABIL": 500,
    "L_PROBE": 30000,
}


class Defect(Exception):
    pass


def cere(conditie, cod):
    if not conditie:
        raise Defect(cod)


def numar(v):
    return type(v) in (int, float) and -1e12 < v < 1e12 and isfinite(v)


def centre(w):
    cere(numar(w) and 500 <= w <= 700, "L_INTERVAL")
    u = (w - 600) / 6
    return S0 - u, D0 + u


def repere():
    return [
        {
            "W": w,
            "L": RETETE[w].lungime if w in RETETE else None,
            "g": round(w / 3 - 10, 6),
            "Xs": round(centre(w)[0], 6),
            "Xd": round(centre(w)[1], 6),
        }
        for w in (500, 600, 700)
    ]


def compara(doc):
    for k, v in MEC.items():
        if doc.get(k) != v or (type(v) is bool and doc[k] is not v):
            raise ValueError(f"LFM-C incompatibil: {k}")
    for k, fragmente in {
        "revizie": ["lfm-c"],
        "reglaj": ["htd", "800-5m-15"],
        "hold": ["arc", "cuplu", "confirmare"],
        "masurare": ["encoder", "doi cititori"],
    }.items():
        if not all(f in doc[k].lower() for f in fragmente):
            raise ValueError(f"LFM-C: revizuiește {k}")
    if len(doc["repere"]) != 3:
        raise ValueError("LFM-C: număr de repere")
    for r, t in zip(sorted(doc["repere"], key=lambda x: x["W"]), repere()):
        if any(r[k] != t[k] for k in ("W", "L")) or any(abs(r[k] - t[k]) > 1e-5 for k in ("Xs", "Xd", "g")):
            raise ValueError("LFM-C: cote sau rețetă")
        if t["W"] in RETETE:
            a = RETETE[t["W"]]
            if max(abs(a.x_s - t["Xs"] + 20), abs(a.x_d - t["Xd"] - 20)) > 1e-5:
                raise ValueError("LFM-C: muchiile h5 nu corespund")


compara(json.loads((CAD / "interfata.json").read_text(encoding="utf-8")))


def compara_glb():
    """Doar structura și cotele X ale anvelopelor GLB în poziția W700; nu coliziuni."""
    with (CAD / "overlay.glb").open("rb") as f:
        magic, version, _, size, kind = struct.unpack("<4sIII4s", f.read(20))
        if (magic, version, kind) != (b"glTF", 2, b"JSON"):
            raise ValueError("LFM: format GLB")
        g = json.loads(f.read(size))
    noduri = {n["name"]: n for n in g["nodes"]}
    for k in (
        "Curea_160",
        "Reductor_10",
        "Frana_arc",
        "Motor",
        "Encoder",
        "S_Falca_dintata",
        "D_Falca_dintata",
    ):
        if "LFM_I1_" + k not in noduri:
            raise ValueError("LFM: lipsește " + k)
    cote = {"Roata_525": 525, "Roata_875": 875, "Zero_625": 625, "Zero_775": 775}
    for parte, x in zip("SD", centre(700)):
        for nume in ("Patina", "Sanie", "Cititor"):
            cote[parte + "_" + nume] = x
        for limita in MEC["limite_X_" + parte]:
            cote["Limita_" + str(limita).replace(".", "_")] = limita
    for k, x in cote.items():
        n = noduri["LFM_I1_" + k]
        if (
            any(a in n for a in ("matrix", "translation", "scale", "rotation"))
            or g["nodes"].index(n) not in g["scenes"][g["scene"]]["nodes"]
        ):
            raise ValueError("LFM: transformări noi; revizuiți controlul GLB")
        prim = g["meshes"][n["mesh"]]["primitives"]
        acces = [g["accessors"][p["attributes"]["POSITION"]] for p in prim]
        lo = min(a["min"][0] for a in acces) * 1000
        hi = max(a["max"][0] for a in acces) * 1000
        if abs((lo + hi) / 2 - x) > 0.02 or (k.endswith("_Patina") and abs(hi - lo - 40) > 0.02):
            raise ValueError(f"LFM: cotă X {k}: {lo}…{hi}")
    return len(cote)


@dataclass(frozen=True)
class Masura:
    t_s: int
    t_d: int
    t_m: int
    x_s: float
    x_d: float
    rot_motor: float
    zero_s: bool
    zero_d: bool
    min_s: bool
    max_s: bool
    min_d: bool
    max_d: bool
    drive_ok: bool
    cuplu_ok: bool
    frana_pusa: bool
    frana_libera: bool
    imobil: bool
    traversare_ok: bool
    cale_libera: bool
    rosturi_ok: bool
    varf_s: bool
    varf_d: bool

    @property
    def probe(self):
        return self.rosturi_ok, self.varf_s, self.varf_d

    @property
    def u(self):
        return S0 - self.x_s, self.x_d - D0, self.rot_motor * MM_ROT

    @property
    def blocat(self):
        return self.imobil and self.frana_pusa and not self.cuplu_ok


@dataclass(frozen=True)
class Ordin:
    cere_cuplu: bool = False
    desface_frana: bool = False
    sens_x: int = 0  # +1 deschide
    tinta_rot: float = 0.0  # numai în fază de poziționare


def contract():
    date = dict(
        MEC,
        modul="Control / LFM-C I1",
        varianta="HTD 800-5M-15",
        repere=repere(),
        centru_X=700,
        talpa_mm=40,
        mm_rot_motor=MM_ROT,
        lege="g=W/3-10; Xs=625-(W-600)/6; Xd=775+(W-600)/6",
        referinta="ZERO dinspre W<600; cititori S și D, două repere și encoder motor",
        hold="Cuplu înaintea eliberării; frână cu arc confirmată înainte și după anularea cuplului",
        origine_pasi_W=600,
        pasi_absoluti={str(w): round((w - 600) / (6 * PAS_X)) for w in (500, 600, 700)},
        proba_fara_articol=[600],
        comenzi=["RESET", "ZERO", "WIDTH", "SELECT", "START", "STOP"],
        unitati="mm; s; termene în ms; rotații motor; rpm",
        feedback_direct=["x_s", "x_d", "rot_motor"],
        fronturi_zero=["zero_s", "zero_d"],
        probe_externe=["traversare_ok", "cale_libera", "rosturi_ok", "varf_s", "varf_d", "xs", "xd"],
        intrari=[k.name for k in fields(Masura)],
        iesiri=[k.name for k in fields(Ordin)],
        termene_ms=DURATE,
        retete=list(RETETE),
        F12=False,
        doar_simulare=True,
    )
    return json.dumps(date, ensure_ascii=False, indent=2) + "\n"


BINARE = tuple(k.name for k in fields(Masura) if k.type is bool)


def verifica_lfm(i):
    m = i.lfm
    cere(
        type(m) is Masura
        and all(type(getattr(m, k)) is bool for k in BINARE)
        and all(numar(v) for v in (m.x_s, m.x_d, m.rot_motor)),
        "L_CADRU",
    )
    cere(all(type(t) is int and t == i.t_ms for t in (m.t_s, m.t_d, m.t_m)), "L_DATE_VECHI")
    cere(m.drive_ok and not (m.frana_libera and m.frana_pusa), "L_DRIVE")
    cere(
        not (m.min_s or m.max_s or m.min_d or m.max_d)
        and all(a < x < b for (a, b), x in zip((MEC["limite_X_S"], MEC["limite_X_D"]), (m.x_s, m.x_d))),
        "L_LIMITA",
    )
    cere(abs((m.x_s + m.x_d) / 2 - 700) <= MEC["toleranta_centru"] + EPS, "L_CENTRU")
    for u, z in zip(m.u, (m.zero_s, m.zero_d)):
        cere((abs(u) <= 0.25 + EPS if z else abs(u) > 0.025), "L_REPER")


def geometrie(s, d, w):
    a, b = centre(w)
    cere(max(abs(s - a), abs(d - b)) <= MEC["toleranta_pe_parte"] + EPS, "L_POZITIE")
    cere(
        abs(d - s + 40 - (w / 3 - 10)) <= MEC["toleranta_g"] + EPS
        and abs((s + d) / 2 - 700) <= MEC["toleranta_centru"] + EPS,
        "L_SIMETRIE",
    )


def diferenta(u, v):
    return max(abs(a - b) for a, b in zip(u, v))


class Latime:
    def __init__(self):
        self.referinta = self.confirmat = self.w = self.ancora = None
        self.faza = ""
        self.ordin = Ordin()

    def rearmeaza(self, m):
        cere(m.blocat, "L_RESET")
        self.ancora = m.u

    def tine(self, i):
        m = i.lfm
        cere(m.blocat and diferenta(m.u, self.ancora) <= 0.01 + EPS, "L_DERIVA")
        if self.referinta is not None:
            self.acord(m)
            self.final(i)

    def autorizeaza(self, w):
        cere(self.referinta is not None and self.confirmat == w, "L_NEVALIDAT")

    def final(self, i):
        m = i.lfm
        cere(m.traversare_ok and all(m.probe), "L_PROBE_PIERDUTE")
        geometrie(m.x_s, m.x_d, self.w)
        geometrie(i.xs + 20, i.xd - 20, self.w)
        cere(max(abs(i.xs + 20 - m.x_s), abs(i.xd - 20 - m.x_d)) <= 0.25 + EPS, "L_VARFURI")

    def acord(self, m):
        a, b, p = m.u
        cere(max(abs(v - (p - self.referinta)) for v in (a, b)) <= 0.15 + EPS, "L_TRANSMISIE")

    def trec(self, i, f):
        self.faza = f
        self.inceput = i.t_ms
        self.ordin = Ordin(f in DEPLASARI or f in ("L_CUPLU", "L_LIBERA", "L_BLOCHEAZA"), f == "L_LIBERA")
        return f

    def incepe(self, i, comanda, w):
        m = i.lfm
        self.tine(i)
        cere(m.traversare_ok and m.cale_libera, "L_TRAVERSARE")
        self.zero = comanda == "ZERO"
        if self.zero:
            self.w = 600
            self.referinta = None
        else:
            centre(w)
            cere(self.referinta is not None, "L_FARA_ZERO")
            self.w = w
        self.confirmat = None
        # Reper provizoriu numai pentru căutare, din poziții absolute independente.
        a, b, p = m.u
        self.origine = p - (a + b) / 2 if self.zero else self.referinta
        self.anterior = m.u
        return self.trec(i, "L_REVOCA")

    def misca(self, i, f, tinta):
        a, b, p = i.lfm.u
        n = round((self.origine + tinta - p) / PAS_X)
        cere(n != 0, "L_TINTA_NULA")
        self.trec(i, f)
        self.sens = 1 if n > 0 else -1
        self.dest = p + n * PAS_X
        self.progres = [i.t_ms] * 3
        self.proba_miscare = [False] * 3
        self.vazut = [False, False]
        if f == "L_ZERO":
            cere(not (i.lfm.zero_s or i.lfm.zero_d) and a < 0 and b < 0 and n > 0, "L_APROPIERE")
        self.ordin = Ordin(True, True, self.sens, self.dest / MM_ROT)
        return f

    def deplasare(self, i):
        m = i.lfm
        cere(m.cuplu_ok and m.frana_libera, "L_IN_MERS")
        s = self.sens
        a, b, p = m.u
        ds = [s * (x - y) for x, y in zip(m.u, self.anterior)]
        cere(min(ds) >= -EPS and max(ds) <= 0.075 + EPS and s * (self.dest - p) >= -0.01, "L_SENS_SALT")
        cere(not m.imobil or max(ds) <= EPS, "L_FALS_REPAUS")
        for k, d in enumerate(ds):
            if d > EPS:
                self.proba_miscare[k] = True
                self.progres[k] = i.t_ms
            cere(i.t_ms - self.progres[k] <= 150, "L_IMOBIL_" + ("S", "D", "M")[k])
        self.anterior = m.u
        for k, z in enumerate((m.zero_s, m.zero_d)):
            if self.faza == "L_ZERO":
                cere(not self.vazut[k] or z, "L_REPER_PIERDUT")
                self.vazut[k] |= z
        if abs(self.dest - p) > 0.01 or not m.imobil:
            return self.faza
        cere(all(self.proba_miscare), "L_FARA_MISCARE")
        if self.faza == "L_RETRAG":
            return self.misca(i, "L_ZERO", 0)
        geometrie(m.x_s, m.x_d, self.w)
        if self.zero:
            cere(all(self.vazut) and m.zero_s and m.zero_d, "L_ZERO_DUBLU")
            self.referinta = p - (a + b) / 2
        self.ancora = m.u
        return self.trec(i, "L_BLOCHEAZA")

    def pas(self, i):
        m, f = i.lfm, self.faza
        t = i.t_ms - self.inceput
        cere(t <= DURATE[f], "TIMP_" + f)
        cere(m.traversare_ok and m.cale_libera, "L_TRAVERSARE")
        a, b, p = m.u
        cere(max(abs(x - (p - self.origine)) for x in (a, b)) <= 0.15 + EPS, "L_TRANSMISIE")
        if f not in ("L_REVOCA", "L_PROBE"):
            cere(not any(m.probe), "L_PREMATUR")
        if f in DEPLASARI:
            return self.deplasare(i)
        cere(m.imobil and diferenta(m.u, self.ancora) <= 0.01 + EPS, "L_DERIVA")
        if f == "L_REVOCA":
            cere(m.blocat, "L_REPAUS")
            if not any(m.probe):
                if not self.zero and round((self.origine + (self.w - 600) / 6 - p) / PAS_X) == 0:
                    return self.trec(i, "L_STABIL")
                return self.trec(i, "L_CUPLU")
        elif f == "L_CUPLU":
            cere(m.frana_pusa, "L_FARA_CUPLU")
            if m.cuplu_ok:
                return self.trec(i, "L_LIBERA")
        elif f == "L_LIBERA":
            cere(m.cuplu_ok, "L_CUPLU_PIERDUT")
            if m.frana_libera:
                if self.zero and p - self.origine > -0.5:
                    return self.misca(i, "L_RETRAG", -1.0)
                return self.misca(i, "L_ZERO" if self.zero else "L_TINTA", (self.w - 600) / 6)
        else:
            geometrie(m.x_s, m.x_d, self.w)
            if self.zero:
                cere(m.zero_s and m.zero_d, "L_ZERO_DUBLU")
            if f == "L_BLOCHEAZA":
                cere(m.cuplu_ok, "L_CUPLU_PIERDUT")
                if m.frana_pusa:
                    return self.trec(i, "L_DECUPLEAZA")
            elif f == "L_DECUPLEAZA":
                cere(m.frana_pusa, "L_FRANA")
                if not m.cuplu_ok:
                    return self.trec(i, "L_STABIL")
            else:
                cere(m.blocat, "L_HOLD")
                if f == "L_STABIL" and t >= STABIL:
                    self.probe = (False, False, False)
                    return self.trec(i, "L_PROBE")
                if f == "L_PROBE":
                    cere(all(not old or new for old, new in zip(self.probe, m.probe)), "L_PROBA_RETRASA")
                    self.probe = m.probe
                    if all(m.probe):
                        self.final(i)
                        if not self.zero:
                            self.confirmat = self.w
                        return self.trec(i, "GOL")
        return f
