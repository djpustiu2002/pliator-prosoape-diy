"""Stimuli independenți pentru LFM-C. Modelul mecanic discret NU este un driver de motor."""

from math import ceil, sqrt

from latime import D0, MEC, PAS_X, S0, VX
from repere import DT, PAS


class BancX:
    def __init__(self, w_initial=700):
        if not 500 <= w_initial <= 700:
            raise ValueError("poziție inițială")
        self.pasi = round((w_initial - 600) / 6 / PAS_X)
        self.baza = 11.25  # decalat arbitrar: encoderul nu este zero la pornire
        self.cuplu = False
        self.frana = True
        self.stare = ""
        self.probe = (False, False, False)

    def pornire(self, q):
        self.stare = q.stare
        self.t = 0
        self.start = self.pasi
        if q.lfm_x.sens_x:
            self.final = round((q.lfm_x.tinta_rot - self.baza) * MEC["pasi_intregi_motor_rot"])
            drum = abs(self.final - self.start) * PAS_X
            acc = 50.0  # mm/s², numai simulare
            self.rampa = min(VX / acc, sqrt(drum / acc))
            self.v = self.rampa * acc
            self.timp = ceil((drum / self.v + self.rampa) / DT - 1e-8) * DT

    def motor(self, q):
        if q.stare != self.stare:
            self.pornire(q)
        self.t += PAS
        if self.t >= 40:
            self.cuplu = q.lfm_x.cere_cuplu
        if self.t >= 60:
            self.frana = not q.lfm_x.desface_frana
        if not q.lfm_x.sens_x or self.frana or not self.cuplu:
            return True
        t = min(self.t / 1000, self.timp)
        r = self.rampa
        # La pas întreg; ambele rampe sunt incluse chiar și la curse scurte.
        if t < r:
            aria = t * t / (2 * r)
        elif t > self.timp - r:
            aria = self.timp - r - (self.timp - t) ** 2 / (2 * r)
        else:
            aria = t - r / 2
        anterior = self.pasi
        self.pasi = self.start + round((self.final - self.start) * aria / (self.timp - r))
        return t >= self.timp and self.pasi == anterior

    def citire(self, q, t_ms, *, traversare, cale, probe):
        from latime import Masura

        imobil = self.motor(q)
        u = round(self.pasi * PAS_X, 5)
        s, d = S0 - u, D0 + u
        # Răspunsuri EXTERNE scriptate pe banc, nu calculate din X, din motor sau din frână.
        if q.stare in ("L_REVOCA", "BLOCAT"):
            self.probe = (False, False, False)
        if q.stare == "L_PROBE" and probe:
            self.probe = tuple(self.t >= t for t in (450, 550, 650))
        return Masura(
            t_s=t_ms,
            t_d=t_ms,
            t_m=t_ms,
            x_s=s,
            x_d=d,
            rot_motor=self.baza + self.pasi / 200,
            zero_s=abs(s - 625) <= 0.101,
            zero_d=abs(d - 775) <= 0.051,
            min_s=s <= 606.8,
            max_s=s >= 643.2,
            min_d=d <= 756.8,
            max_d=d >= 793.2,
            drive_ok=True,
            cuplu_ok=self.cuplu,
            frana_pusa=self.frana,
            frana_libera=not self.frana,
            imobil=imobil,
            traversare_ok=traversare,
            cale_libera=cale,
            rosturi_ok=self.probe[0],
            varf_s=self.probe[1],
            varf_d=self.probe[2],
        )
