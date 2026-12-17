"""Scenarii sintetice. Rularea directă cu --csv scrie cronograma nominală."""
import csv
import sys
import unittest
from dataclasses import replace
from pathlib import Path

from secventa import BARE, IESIRE_Y, contact_sincron, PAS_MS, Citire, Secventa, Timpi, citeste_retete, predare_activa


RETETE = citeste_retete()


class Banc:
    def __init__(self):
        self.automat = Secventa()
        self.i = Citire(-PAS_MS, 0, permis_extern=True, presiune_ok=True, aval_liber=True, presiune_rest_ok=True, preluare_activa=True,
                        oprita=True, jeturi_masurate=())
        self.trace = []
        self.pas("RESET")

    def pas(self, actiune="", reteta=None, **date):
        q = self.automat.q
        self.i = replace(self.i, ms=self.i.ms + PAS_MS, jeturi_masurate=(q.jet,) if q.jet else ())
        self.i = replace(self.i, **date)
        q = self.automat.pas(self.i, actiune, reteta)
        self.trace.append((self.i, q))
        return q

    def cycle(self, r, dx=0, cuta=False, injecte=None):
        def sim(**date):
            if injecte:
                date.update(injecte(self.automat.q.stare))
            return self.pas(**date).stare != "BLOCAT"

        self.pas("SELECT", r)
        xs, xd = r.sabloane
        self.pas("START", xs=xs, xd=xd, clasa_h=r.h, blocare_sabloane=True)
        origine = self.i.encoder + 10
        for y in range(0, int(r.front) + 1, 10):
            if not sim(encoder=origine+y, oprita=False, intrare=y < r.lungime, ocupat=True):
                return
        for _ in range(600):
            phase = self.automat.q.stare
            if phase == "EVACUARE":
                break
            final = phase == "VERIFICARE"
            if not sim(oprita=True, latime=r.w, dx=dx, rotatie=0, aripi_in_camp=True,
                       front=r.front, coada=r.front-r.lungime, cuta_estetica=cuta,
                       stanga_ok=phase in ("PAUZA", "D", "VERIFICARE"),
                       pachet_ok=final, liber_extragere=final, gabarit_ok=final):
                return
        for y in range(10, int(IESIRE_Y-r.front+r.lungime)+11, 10):
            trece = r.front + y >= IESIRE_Y
            ocupat = r.front + y - r.lungime < IESIRE_Y
            if not sim(encoder=origine+r.front+y, oprita=False, iesire=trece and ocupat,
                       ocupat=ocupat, stanga_ok=False, pachet_ok=False,
                       liber_extragere=False, gabarit_ok=False):
                return
        sim(oprita=True)


class TestLF(unittest.TestCase):
    def blocat(self, b):
        q = b.automat.q
        self.assertEqual(q.stare, "BLOCAT")
        self.assertFalse(q.banda or q.jet)
        self.assertTrue(q.motiv)

    def test_retete_si_impulsuri(self):
        self.assertEqual(set(RETETE), {(w, h) for w in (500, 700) for h in (3, 5, 8)})
        for r in RETETE.values():
            b = Banc()
            b.cycle(r)
            self.assertEqual(b.automat.finalizate, 1)
            jets = [(i.ms, q.jet) for i, q in b.trace if q.jet]
            t0 = jets[0][0]
            self.assertEqual(jets, [(t0+start+dt, f"{c}{r.w}")
                                    for c, debut in (("S", (0, 60, 120)), ("D", (310, 370, 430, 490)))
                                    for start in debut for dt in range(0, 40, PAS_MS)])
            for i, q in b.trace:
                if q.jet:
                    self.assertIn(q.jet, BARE)
                    self.assertTrue(i.oprita and not q.banda and i.ocupat and i.aval_liber)
                if q.banda:
                    self.assertEqual(i.jeturi_masurate, ())

    def test_lot_si_schimbari_in_gol(self):
        b = Banc()
        for k, w in enumerate((500, 500, 700, 500, 700, 700), 1):
            b.cycle(RETETE[w, 5])
            self.assertEqual(b.automat.finalizate, k)
            self.assertEqual(b.automat.q.stare, "GOL")

    def test_p2_si_decentrari(self):
        for r in RETETE.values():
            for dx in (0, -3, 3, -10, 10, -20, 20):
                b = Banc()
                b.cycle(r, dx, cuta=True)
                self.assertEqual((b.automat.finalizate, b.automat.p2), (1, 1))

    def test_defecte_comune(self):
        for w in (500, 700):
            for stare in ("ADMISIE", "AVANS", "FRANARE", "S", "PAUZA", "D",
                          "VERIFICARE", "EVACUARE", "ELIBERARE"):
                for cheie, valoare in dict(permis_extern=False, presiune_ok=False, aval_liber=False,
                                           blocaj=True, al_doilea=True, blocare_sabloane=False,
                                           xs=700, xd=700, jeturi_masurate=BARE).items():
                    with self.subTest(w=w, stare=stare, cheie=cheie):
                        b = Banc()
                        b.cycle(RETETE[w, 5], injecte=lambda s: {cheie: valoare} if s == stare else {})
                        self.blocat(b)
                        self.assertEqual(b.automat.finalizate, 0)

    def test_defecte_locale(self):
        for stare, cheie, val in (
            ("AVANS", "encoder", -1), ("AVANS", "intrare", False), ("FRANARE", "oprita", True),
            ("S", "intrare", True), ("S", "oprita", False), ("S", "front", 1250),
            ("S", "dx", float("nan")), ("S", "coada", 331.5), ("S", "rotatie", 45),
            ("S", "latime", 700), ("S", "aripi_in_camp", False), ("S", "jeturi_masurate", ()),
            ("S", "permis_extern", 1), ("S", "stanga_ok", True), ("S", "ms", 99999),
            ("PAUZA", "stanga_ok", False), ("PAUZA", "jeturi_masurate", ("S500",)),
            ("D", "stanga_ok", False), ("D", "pachet_ok", True), ("VERIFICARE", "pachet_ok", False),
            ("VERIFICARE", "liber_extragere", False), ("VERIFICARE", "gabarit_ok", False),
            ("EVACUARE", "iesire", False), ("EVACUARE", "intrare", True),
        ):
            with self.subTest(stare=stare, cheie=cheie):
                b = Banc()
                b.cycle(RETETE[500, 5], dx=20, injecte=lambda s: {cheie: val} if s == stare else {})
                self.blocat(b)
                if cheie == "gabarit_ok":
                    self.assertTrue(b.automat.q.motiv.startswith("P1"))

    def test_front_sau_coada_false_la_iesire(self):
        for w in (500, 700):
            for defect in ("front", "coada", "persistent"):
                b = Banc()
                r = RETETE[w, 5]

                def iesire(stare):
                    if stare != "EVACUARE":
                        return {}
                    if defect == "front":
                        return {"iesire": True}
                    if b.i.iesire:
                        if defect == "coada":
                            return {"iesire": False, "ocupat": False}
                        return {"iesire": True, "ocupat": True}
                    return {}

                b.cycle(r, cuta=True, injecte=iesire)
                if defect == "persistent":
                    for _ in range(3):
                        b.pas(encoder=b.i.encoder+10, oprita=False)
                self.blocat(b)
                self.assertEqual(b.automat.finalizate, 0)
                self.assertEqual(b.automat.p2, 0)
                self.assertIn("ieșire necorelat", b.automat.q.motiv)

    def test_interzis_schimbul_in_ciclu(self):
        b = Banc()
        r = RETETE[500, 5]
        b.pas("SELECT", r)
        b.pas("START", xs=r.sabloane[0], xd=r.sabloane[1], clasa_h=5, blocare_sabloane=True)
        b.pas("SELECT", RETETE[700, 3])
        self.blocat(b)

    def test_fara_repornire(self):
        b = Banc()
        b.cycle(RETETE[500, 5], injecte=lambda s: {"permis_extern": False} if s == "D" else {})
        self.blocat(b)
        b.pas(permis_extern=True)
        self.blocat(b)
        b.pas("RESET")
        self.blocat(b)
        b.pas("RESET", ocupat=False, stanga_ok=False)
        self.assertEqual(b.automat.q.stare, "GOL")
        self.assertFalse(b.automat.q.banda or b.automat.q.jet)
        b.pas("START")
        self.blocat(b)

    def test_timeout_si_blocare(self):
        b = Banc()
        r = RETETE[700, 8]
        b.pas("SELECT", r)
        b.pas("START", xs=r.sabloane[0], xd=r.sabloane[1], clasa_h=8, blocare_sabloane=True)
        for _ in range(501):
            b.pas()
        self.blocat(b)
        self.assertIn("Timp", b.automat.q.motiv)

    def test_parametri(self):
        with self.assertRaises(ValueError):
            replace(RETETE[700, 5], w=900)
        for param in (dict(off=0), dict(on=8), dict(total_d=5010), dict(total_s=150), dict(pauza=-10)):
            with self.assertRaises(ValueError):
                Timpi(**param)

    def test_iesire_si_presiune(self):
        for r in RETETE.values():
            for stare, defect in (("PAUZA","presiune_rest_ok"),("VERIFICARE","presiune_rest_ok"),
                                  ("EVACUARE","preluare_activa")):
                b = Banc()
                b.cycle(r, injecte=lambda s: {defect: False} if s==stare else {})
                self.blocat(b)
                self.assertIn("reziduală" if defect=="presiune_rest_ok" else "preluare", b.automat.q.motiv)

    def test_contact_continuu(self):
        v = [(i,i+1,True,True) for i in range(10,110)]
        self.assertTrue(contact_sincron(v,.01,2,1))
        self.assertFalse(contact_sincron(v,.01,2,.8))
        self.assertFalse(contact_sincron([],.01,2,1))
        v[50]=(50,50,False,True)
        self.assertFalse(contact_sincron(v,.01,2,1))

    def test_predare(self):
        self.assertTrue(predare_activa(100, 101, 1, True, True))
        for v1, v2, m1, m2 in ((100, 102, True, True), (100, 100, False, True),
                               (100, 100, True, False), (100, -100, True, True), (0, 0, True, True)):
            self.assertFalse(predare_activa(v1, v2, 1, m1, m2))


def cronograma():
    b = Banc()
    with Path(__file__).with_name("cronograma.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\n")
        w.writerow(("W", "h", "ms", "encoder_mm", "stare", "banda", "oprita", *BARE))
        for r in RETETE.values():
            start = len(b.trace)
            b.cycle(r)
            if b.automat.q.stare != "GOL":
                raise RuntimeError(b.automat.q)
            anterior = None
            for i, q in b.trace[start:]:
                if q != anterior:
                    w.writerow((r.w, r.h, i.ms, i.encoder, q.stare, int(q.banda),
                                int(i.oprita), *(int(q.jet == nume) for nume in BARE)))
                anterior = q


if __name__ == "__main__":
    if sys.argv[1:] == ["--csv"]:
        cronograma()
    else:
        unittest.main()
