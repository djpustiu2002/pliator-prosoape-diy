"""Referințe virtuale, mm/s. Fără module hardware; b este o reacție sub sarcină, NU un setpoint de poziție în strângere."""

from dataclasses import dataclass
from math import isfinite, sqrt, pi

LEN = {500: 900, 700: 1400}
Y0, PE, LF, F1, LAND, INDEX = 95, 160, 1305, 2810, 2800, 350
Z0, Z1, Z2, ZC = 950, 918.5, 735, 550
# Praguri de proces în proiecție Y (nu coordonate de suport senzor)
Y31, Y32 = 2718, 2920


def rollers(h31, h32):
    if not 0 <= h31 <= 56 or not 0 <= h32 <= 56:
        raise ValueError("cursă de rolă")

    def reach(h):
        return sqrt(140**2 + 31**2 - (31 + h) ** 2)

    return 2578 + reach(h31), 3060 - reach(h32)


OUT = (145, 55)
DT = 0.010
XYZ = ("A", "B", "C", "b", "z", "p", "i", "r")


def take_up(t3):
    # Un sfert de cerc pe fibra medie, apoi vertical; fără corecția arcului în jurul lamei.
    return 0.5 * pi * (31.5 + t3 / 2) + (Z1 - 870) - (F1 - 2761.5)


def valid(*xs):
    if not all(type(x) in (int, float) and isfinite(x) and x > 0 for x in xs):
        raise ValueError("se cer numere finite pozitive")


def widths(w):
    if type(w) is not int or not 500 <= w <= 700:
        raise ValueError("W neacceptat")
    u = round((w - 600) / 6 / 0.05) * 0.05
    return 625 - u, 775 + u, 190 + 2 * u


def travel(d, v, a):
    valid(v, a)
    if not isfinite(d) or d < 0:
        raise ValueError("d negativ/nevalid")
    return d / v + v / a if d >= v * v / a else 2 * sqrt(d / a)


def stop(v, a, tau=0.04):
    valid(v, a)
    if not isfinite(tau) or tau < 0:
        raise ValueError("întârziere nevalidă")
    return v * tau + 0.5 * v * v / a


@dataclass(frozen=True)
class Lot:
    w: int
    t3: float  # fiecare ramură strânsă, mm
    t6: float  # măsură separată sub forță
    free6: float  # grosime de revenire la sarcină minimă
    t12: float  # sub 31 (W700)
    seam: float = 0  # mm suplimentari pe o ramură în poziția critică
    gsm: int = 550  # folosit doar la masă

    h1: float = 2.5  # sub patină, independent de t3 și de masă

    @property
    def length(self):
        return LEN[self.w]

    def __post_init__(self):
        if type(self.w) is not int or self.w not in LEN:
            raise ValueError("numai cele două formate")
        valid(self.t3, self.t6, self.free6, self.t12, self.gsm, self.h1)
        if not isfinite(self.seam) or self.seam < 0 or self.free6 < self.t6:
            raise ValueError("tiv sau revenire nevalide")

    def screen(self):
        # Caz defavorabil: tivuri față în față la ambele plieri.
        h = self.t3 + self.seam
        pre = 15 - h
        g = self.t6 + 2 * self.seam
        final = g if self.w == 500 else self.t12 + 4 * self.seam
        margins = dict(
            patina=5 - self.h1 - self.seam,
            lama=15 - h,
            revenire=self.free6 - (34 - pre),
            cursa_min=g - 10,
            cursa_max=34 - g,
            supliment_B=34 - g - pre,
            rola_sus=15 - h,
            rola_31=56 - final,
            rola_32=56 - g if self.w == 700 else None,
        )
        reject = [key for key, val in margins.items() if val is not None and val < 1 - 1e-9]
        return dict(
            b_pre=pre,
            b_lucru=34 - g,
            g_F1=g,
            final=final,
            dev_Y_aterizare=F1 - (34 - g) / 2 - LAND,
            masa_g=self.gsm * self.w * self.length / 1e6,
            **margins,
            respins=",".join(reject),
        )


LOT = {500: Lot(500, 8, 16, 30, 32), 700: Lot(700, 10, 20, 32, 40)}


@dataclass(frozen=True)
class Speeds:
    feed: float = 500
    top: float = 600
    nip: float = 300
    out: float = 600
    acc: float = 1500
    tau: float = 0.04


def interp(k, t):
    u = min(k["t1"], max(k["t0"], t)) - k["t0"]
    q = {x: q0 + k["v0"].get(x, 0) * u + 0.5 * k["a"].get(x, 0) * u * u for x, q0 in k["q0"].items()}
    v = {x: k["v0"].get(x, 0) + k["a"].get(x, 0) * u for x in q}
    return q, v


class Builder:
    def __init__(self):
        self.q = dict.fromkeys(XYZ, 0.0)
        self.q["z"] = 1010.0
        self.t = 0.0
        self.phases = []
        self.prev_v = dict.fromkeys(XYZ, 0.0)

    def begin(self, name, group, jet=None):
        self.phases.append(dict(phase=name, group=group, t0=self.t, jet=jet, q0=self.q, keys=[]))

    def part(self, dt, v0=None, a=None):
        if abs(dt) < 1e-11:
            return
        valid(dt)
        k = dict(t0=self.t, t1=self.t + dt, q0=self.q, v0=v0 or {}, a=a or {})
        if any(abs(self.prev_v[x] - k["v0"].get(x, 0)) > 1e-6 for x in XYZ[:5]):
            raise ValueError(("salt v", self.phases[-1]["phase"], self.prev_v, k["v0"]))
        self.t += dt
        self.q, self.prev_v = interp(k, self.t)
        f = self.phases[-1]
        f["keys"].append(k)
        f.update(t1=self.t, q1=self.q)

    def hold(self, name, group, dt, jet=None):
        self.begin(name, group, jet)
        self.part(dt)

    def axis(self, signs, d, v, a, carry=None):
        # Trapez/triunghi simetric, cu eventual altă bandă la v constantă
        valid(d, v, a)
        u = min(v, sqrt(a * d))
        extra = carry or {}
        speed = {k: u * s for k, s in signs.items()}
        self.part(u / a, extra, {k: a * s for k, s in signs.items()})
        self.part(max(0, d / u - u / a), extra | speed)
        self.part(u / a, extra | speed, {k: -a * s for k, s in signs.items()})


def plan(lot, near=0, speeds=Speeds()):
    """Traiectorie de referință. Barierele care permit fiecare etapă sunt în automat.py."""
    w, L = lot.w, lot.length
    E = lot.screen()
    if E["respins"] or near not in (0, 20):
        raise ValueError("lot/abordare: " + E["respins"])
    vp, vt, v, ve, a, tau = vars(speeds).values()
    valid(vp, vt, v, ve, a, tau)
    if (
        stop(vp, a, tau) > LF - L / 2 - PE
        or stop(vt, a, tau) > L / 2 - 90
        or stop(v, a, tau) > INDEX
        or v * v / a >= 185
        or v > ve
        or v / a < 0.15 - 1e-9
    ):
        raise ValueError("ferestre insuficiente")
    f = Builder()
    f.begin("ALIMENTARE", "intrare")
    f.axis({"A": 1}, LF + L / 2 - Y0, vp, a)
    f.hold("CONFIRMA_LF", "intrare", 0.04)
    for name, dt, jet in [
        ("LF_S", 0.16, "S"),
        ("PAUZA", 0.15, None),
        ("LF_D", 0.22, "D"),
        ("ASEZARE", 0.08, None),
    ]:
        f.hold(name, "LF", dt, jet)
    if near:
        f.begin("POD", "transfer")
        f.axis({"b": 1}, near, 80, 800)
    f.begin("TRANSFER", "transfer")
    f.axis({"A": 1, "B": 1}, F1 - LF, vt, a)
    if near:
        # b descrește, deci caseta se duce spre +Y. Rularea B compensează local în −Y.
        f.begin("REDESCHIDE", "transfer")
        f.axis({"b": -1, "B": -1}, near, 80, 800)
    f.hold("CENTRARE", "transfer", 0.06)
    f.begin("APROPIERE", "F1")
    f.axis({"z": -1}, 60, 300, 2000)
    f.begin("INSERTIE", "F1")
    k = take_up(lot.t3 + lot.seam) / 80
    f.axis({"z": -1, "A": k, "B": -k, "p": 1}, 80, 240, 1200)
    f.begin("PREPRINDERE", "F1")
    f.axis({"b": 1}, E["b_pre"], 60, 600)
    f.hold("DOVADA", "F1", 0.08)
    f.begin("RETRAGERE", "F1")
    f.axis({"z": 1}, 140, 400, 2500)
    f.begin("URMARIRE", "F1")
    f.axis({"b": 1}, E["supliment_B"], 60, 600)
    f.hold("PRINS", "F1", 0.06)
    s = 1 if w == 700 else -1
    pos = {"A": v, "B": -v, "p": v, "C": s * v}
    acc = {"A": a, "B": -a, "p": a, "C": s * a}
    brake = v * v / (2 * a)
    f.begin("COBORARE", "predare")
    f.part(v / a, {}, acc)
    f.part((Z0 - ZC - 80 - brake) / v, pos)
    # Originea i și r este condiționată de contactul real în logica de monitorizare.
    rev = {"A": v, "B": -v, "C": -v, "p": v, "r": v}
    if w == 700:
        f.begin("INDEX", "F2")
        f.part((INDEX - stop(v, a, tau)) / v, pos | {"i": v})
        f.begin("FRANA_INDEX", "F2")
        f.part(tau, pos | {"i": v})
        f.part(v / a, pos | {"i": v}, {"A": -a, "B": a, "C": -a, "p": -a, "i": -a})
        f.hold("ZERO_C", "F2", 0.06)
        # C schimbă sensul numai după 0 confirmat; jet o singură dată în rampă.
        ar = {"A": a, "B": -a, "C": -a, "p": a, "r": a}
        f.begin("INVERSARE", "F2")
        f.part(0.05, {}, ar)
        f.begin("JET", "F2", "J40")
        f.part(0.10, {x: y * 0.05 for x, y in ar.items()}, ar)
        f.begin("PRELUARE", "F2")
        f.part(v / a - 0.15, {x: y * 0.15 for x, y in ar.items()}, ar)
        f.part((L / 2 - INDEX - (Z2 - ZC) - brake) / v, rev)
    else:
        f.begin("DIRECT", "direct")
        f.part((L / 2 - (Z2 - ZC)) / v, rev)
    group = "F2" if w == 700 else "direct"
    # Coada trece de Z735. Frânarea A/B nu mai determină mersul textilului.
    f.begin("ELIBEREAZA", group)
    f.part(v / a, rev, {"A": -a, "B": a})
    f.part((Z2 - ZC - v * v / a) / v, {"C": -v, "r": v, "p": v})
    f.begin("DESCHIDE", "evacuare")
    f.axis({"b": -1}, E["b_lucru"], 80, 800, {"C": -v, "r": v})
    f.begin("EVACUARE", "evacuare")
    f.part((ve - v) / a, {"C": -v, "r": v}, {"C": -a, "r": a})
    d = LAND - OUT[-1] + (L / 4 if w == 700 else L / 2) - f.q["r"]
    f.part(d / ve, {"C": -ve, "r": ve})
    f.begin("FRANA_C", "evacuare")
    f.part(tau, {"C": -ve, "r": ve})
    f.part(ve / a, {"C": -ve, "r": ve}, {"C": a, "r": -a})
    f.hold("GOLIRE", "evacuare", 0.10)
    return dict(W=w, L=L, g=widths(w)[2], t3=lot.t3, t6=lot.t6, near=near, duration=f.t, phases=f.phases)


def frames(model):
    """Mostre la cel mult 10 ms, întotdeauna și pe frontiere de fază/rampă."""
    from math import ceil

    for phase in model["phases"]:
        for k in phase["keys"]:
            n = ceil((k["t1"] - k["t0"]) / DT - 1e-10)
            for j in range(1, n + 1):
                t = k["t1"] if j == n else k["t0"] + (k["t1"] - k["t0"]) * j / n
                yield phase, t, *interp(k, t)
