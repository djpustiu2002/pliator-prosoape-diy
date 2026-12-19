"""Teste de regresie K36. Rulare: python -B test_control.py -v"""

import json
import math
import unittest
from dataclasses import replace
import analize
from automat import IDLE_FALSE, PLC
from banc import idle, run_x, run, ready, stimulus, play, faults
from k36 import LOT, LEN, Speeds, XYZ, plan, interp, frames, travel, stop, widths, rollers
from verifica import ROOT, check_interfaces
from hmi import HMI


def phases(w, b=0):
    return {q["phase"]: q for q in plan(LOT[w], b)["phases"]}


class Proces(unittest.TestCase):
    def test_interfete(self):
        self.assertEqual(check_interfaces(), 22)
        self.assertAlmostEqual(rollers(40, 20)[0], 2702.579292, 5)
        self.assertAlmostEqual(rollers(40, 20)[1], 2925.985075, 5)

    def test_kinematica(self):
        self.assertAlmostEqual(stop(300, 1500), 42)
        self.assertAlmostEqual(travel(5, 60, 600), 2 * math.sqrt(5 / 600))
        self.assertAlmostEqual(travel(1505, 600, 1500), 1505 / 600 + 0.4)
        with self.assertRaises(ValueError):
            plan(LOT[500], speeds=Speeds(top=1500, acc=800))
        for w in LEN:
            for b in (0, 20):
                q0 = None
                t0 = 0
                end = None
                for ph in plan(LOT[w], b)["phases"]:
                    self.assertGreater(ph["t1"], ph["t0"])
                    self.assertAlmostEqual(t0, ph["t0"])
                    for k in ph["keys"]:
                        self.assertAlmostEqual(k["t0"], t0)
                        t0 = k["t1"]
                        if q0 is not None:
                            for axis in XYZ:
                                self.assertAlmostEqual(k["q0"][axis], q0[axis])
                                if axis in "ABCbz":
                                    self.assertAlmostEqual(k["v0"].get(axis, 0), end[axis])
                        q0, end = interp(k, t0)
                    self.assertEqual(q0, ph["q1"])
                for x in "ABCbz":
                    self.assertAlmostEqual(end[x], 0)

    def test_nominal(self):
        for w in LEN:
            p = run(w)
            self.assertEqual((p.mode, p.reason, p.count), ("GOL", "", 1))
            self.assertAlmostEqual(p.t, 17.2991666667 if w == 500 else 18.8000741858, 7)
            self.assertAlmostEqual(p.setup, 9.48)
            self.assertTrue(all(k == 2 for k in p.edges.values()))
            ph = phases(w)
            self.assertAlmostEqual(95 + ph["ALIMENTARE"]["q1"]["A"] - LEN[w] / 2, 1305)
            self.assertAlmostEqual(95 + ph["TRANSFER"]["q1"]["A"] - LEN[w] / 2, 2810)
            self.assertEqual((ph["LF_S"]["jet"], ph["LF_D"]["jet"]), ("S", "D"))
            self.assertAlmostEqual(ph["ASEZARE"]["t1"] - ph["LF_S"]["t0"], 0.61)
            self.assertAlmostEqual(ph["COBORARE"]["q1"]["p"], 400)
            self.assertAlmostEqual(ph["ELIBEREAZA"]["q1"]["p"], 400 + LEN[w] / 2)
            self.assertEqual(
                [x[1:3] for x in p.events if x[1] in ("iesire", "aval55")],
                [("iesire", "front"), ("aval55", "front"), ("iesire", "coada"), ("aval55", "coada")],
            )
            self.assertAlmostEqual(ph["EVACUARE"]["q1"]["r"], 3195 if w == 500 else 3095)
            self.assertAlmostEqual(ph["FRANA_C"]["q1"]["r"] - ph["EVACUARE"]["q1"]["r"], 144)

    def test_abordare_si_prindere(self):
        for w in LEN:
            p = run(w, near=20)
            self.assertEqual(p.count, 1)
            self.assertAlmostEqual(p.t - run(w).t, 0.7)
            ph = phases(w, 20)
            for name in ("POD", "TRANSFER"):
                self.assertAlmostEqual(ph[name]["q1"]["b"], 20)
            for name in ("REDESCHIDE", "CENTRARE", "APROPIERE", "INSERTIE"):
                self.assertAlmostEqual(ph[name]["q1"]["b"], 0)
            x = ph["REDESCHIDE"]
            self.assertAlmostEqual(x["q1"]["B"] - x["q0"]["B"], -20)
            self.assertAlmostEqual(ph["DOVADA"]["q1"]["z"], 870)
            self.assertAlmostEqual(ph["DOVADA"]["q1"]["b"], 15 - LOT[w].t3)
            self.assertAlmostEqual(ph["RETRAGERE"]["q1"]["z"], 1010)
            self.assertAlmostEqual(ph["PRINS"]["q1"]["b"], 34 - LOT[w].t6)
            self.assertAlmostEqual(ph["GOLIRE"]["q1"]["b"], 0)

    def test_w500_direct(self):
        p = run(500)
        for f, t, q, v in frames(p.model):
            self.assertLessEqual(v["C"], 1e-6)
            self.assertAlmostEqual(q["i"], 0)
            self.assertNotEqual(f["jet"], "J40")
        self.assertNotIn("R32", p.edges)
        self.assertFalse(p.j40)
        self.assertLess(phases(500)["INSERTIE"]["q1"]["B"], 1505)

    def test_w700_index_de_la_aterizare(self):
        f = phases(700)
        self.assertAlmostEqual(f["COBORARE"]["q1"]["C"], 320)
        self.assertAlmostEqual(f["INDEX"]["q0"]["i"], 0)
        self.assertAlmostEqual(f["INDEX"]["q1"]["i"], 308)
        self.assertAlmostEqual(f["ZERO_C"]["q1"]["C"], 670)
        self.assertAlmostEqual(f["ZERO_C"]["q1"]["i"], 350)
        self.assertAlmostEqual(f["JET"]["q0"]["r"], 1.875)
        self.assertAlmostEqual(f["JET"]["q1"]["r"], 16.875)
        self.assertAlmostEqual(f["PRELUARE"]["q1"]["r"], 165)
        self.assertEqual(sum(q["jet"] == "J40" for q in f.values()), 1)
        count = 0

        def monitor(p, s):
            nonlocal count
            q = p.next[2]
            if q["i"] >= 300 and q["r"] <= 15:
                self.assertTrue(s["canal"] and not s["punte"] and s["contact"] and s["R32"])
                self.assertGreaterEqual(q["p"], 700 - 1e-6)
                count += 1

        run(700, hook=monitor)
        self.assertGreater(count, 30)

    def test_grosime_independenta_si_tiv(self):
        rows = list(analize.lots())
        self.assertEqual(len(rows), 512)
        pairs = {}
        for r in rows:
            key = tuple(r[k] for k in ("w", "t3", "t6", "free6", "t12", "h1", "seam"))
            if key in pairs:
                a = pairs[key]
                self.assertNotEqual(a["masa_g"], r["masa_g"])
                for k in r:
                    if k not in ("masa_g", "gsm"):
                        self.assertEqual(r[k], a[k])
            else:
                pairs[key] = r
        self.assertEqual(len(pairs), 256)
        self.assertEqual(sum(not row["respins"] for row in rows), 126)
        self.assertIn("rola_31", replace(LOT[700], t12=56).screen()["respins"])
        self.assertIn("revenire", replace(LOT[500], free6=24).screen()["respins"])
        self.assertIn("patina", replace(LOT[500], seam=3).screen()["respins"])
        for w in LEN:
            alt = replace(LOT[w], seam=1)
            p = play(*ready(alt))
            self.assertEqual(p.count, 1)
            self.assertEqual(p.model["phases"][10]["phase"], "PREPRINDERE")
        for x in (0, -1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                replace(LOT[500], t6=x)
            with self.assertRaises(ValueError):
                travel(100, x, 1000)

    def test_rezerve_negative(self):
        self.assertTrue(any(r["rezerva_la_31"] < 0 for r in analize.handoff()))
        self.assertTrue(any(r["marja_fereastra_25"] < 0 for r in analize.jet()))
        self.assertTrue(any(r["eroare_index"] > 20 for r in analize.errors()))
        for r in analize.capacity():
            self.assertLess(r["h_resurse"], 600)
            self.assertEqual(r["pas_resurse"], r["rezervare_A"])
            self.assertAlmostEqual(
                r["T"],
                sum(
                    r[x]
                    for x in ("intrare", "LF", "transfer", "F1", "predare", "F2", "direct", "evacuare")
                ),
            )
        for row in analize.overlap():
            if row["h"] >= 600:
                self.assertGreater(row["suprapunere_A"], 0)

    def test_json_interpolare(self):
        doc = json.loads((ROOT / "cicluri.json").read_text(encoding="utf8"))
        for w in LEN:
            ex = doc["W" + str(w)]
            self.assertAlmostEqual(ex["duration"], plan(LOT[w])["duration"])
            for ph in ex["phases"]:
                end = ph["q0"]
                for k in ph["keys"]:
                    for x in XYZ:
                        self.assertAlmostEqual(end[x], k["q0"][x], 5)
                    end = interp(k, k["t1"])[0]
                for x in XYZ:
                    self.assertAlmostEqual(end[x], ph["q1"][x], 5)


class Reglaj(unittest.TestCase):
    def test_fara_zero_si_start_fara_admitere(self):
        for cmd, arg in (("START", None), ("SELECT", LOT[500]), ("WIDTH", 500), ("MANUAL", 500)):
            p = PLC()
            s = idle()
            p.press("RESET", s)
            self.assertFalse(p.press(cmd, s, arg))
            self.assertIsNone(p.request)
        p = PLC()
        s = idle()
        p.press("RESET", s)
        run_x(p, s)
        run_x(p, s, "WIDTH", 600)
        self.assertFalse(p.press("SELECT", s, LOT[500]))
        self.assertFalse(p.ref)

    def test_baleiaj_motorizat(self):
        s = idle()
        p = PLC()
        p.press("RESET", s)
        run_x(p, s)
        self.assertAlmostEqual(p.setup, 4.99)
        run_x(p, s, "WIDTH", 500)
        self.assertAlmostEqual(p.setup, 9.48)
        run_x(p, s, "WIDTH", 700)
        self.assertAlmostEqual(p.setup - 9.48, 7.82)
        self.assertEqual(p.width, 700)
        self.assertAlmostEqual(widths(500)[2], 156.7)
        self.assertAlmostEqual(widths(700)[2], 223.3)
        self.assertNotEqual(s["xs"], s["xd"])
        self.assertTrue(s["frana"] and not s["cuplu"])
        p.press("SELECT", s, LOT[700])
        p.press("START", s)
        play(p, s)
        self.assertEqual(p.mode, "GOL")
        p.press("SELECT", s, LOT[700])
        p.press("START", s)
        play(p, s)
        self.assertEqual(p.count, 2)
        self.assertAlmostEqual(p.setup, 17.3)

    def test_interblocari_si_referinte(self):
        for phase, k, bad in [
            ("ZERO", "ref_s", False),
            ("ZERO", "ref_d", True),
            ("RETRAGE", "gol", False),
            ("BLOCARE", "frana", False),
            ("RETRAGE", "xd", 0),
            ("RETRAGE", "xs", 641.65),
            ("CUPLU", "cuplu", False),
            ("STABIL", "limite_ok", False),
            ("PROBA", "varfuri", False),
            ("DEBLOCARE", "aer", False),
            ("PROBA", "t", 0),
            ("REVOCARE", "varfuri", True),
        ]:
            p = PLC()
            s = idle()
            p.press("RESET", s)

            def alter(name, frame):
                if name == phase:
                    frame[k] = bad

            self.assertFalse(run_x(p, s, inject=alter), (phase, k))
            self.assertEqual(p.mode, "BLOCAT")
            self.assertFalse(p.ref)
            self.assertIsNone(p.request)

    def test_hmi_consola(self):
        panel = HMI()

        def process(cmds):
            for cmd in cmds.split(";"):
                z = panel.command(cmd)
            return z

        start = "RESET;ZERO;WIDTH 500;SELECT 500;START"
        self.assertEqual(process(start + ";PAS;FAZA")["mod"], "CONFIRMA_LF")
        self.assertEqual(process("LIPSA aer;RESET")["alarma"], "LIPSA_AER")
        self.assertIsNone(process("GOL_SIM;STARE")["cerere"])
        self.assertEqual(process(start + ";AUTO")["articole"], 1)
        self.assertEqual(process("WIDTH 700;SELECT 700;START;AUTO")["articole"], 2)

    def test_reset_martori_activi(self):
        for k in IDLE_FALSE:
            p = PLC()
            self.assertFalse(p.press("RESET", idle() | {k: True}))
            self.assertEqual(p.reason, "MARTOR_VECHI")

    def test_lot_extern_si_ordine(self):
        for cmd, arg, ok in [
            ("SELECT", LOT[700], True),
            ("SELECT", LOT[500], False),
            ("START", None, True),
        ]:
            s = idle()
            p = PLC()
            p.press("RESET", s)
            run_x(p, s)
            run_x(p, s, "WIDTH", 500)
            self.assertFalse(p.press(cmd, s | dict(lot_ok=ok), arg))
        for bad in (-120, 499, 701, False, 600.5, "500", None, float("nan")):
            s = idle()
            p = PLC()
            p.press("RESET", s)
            run_x(p, s)
            self.assertFalse(p.press("WIDTH", s, bad))


class Avarii(unittest.TestCase):
    def test_matrice(self):
        self.assertEqual(len(list(faults())), 89)

    def test_toate_fazele_intreruptibile(self):
        # Clone superficiale la intrarea în fiecare fază: condițiile globale preced orice actualizare a istoricului.
        from copy import copy

        for w in LEN:
            tested = set()

            def inject_each(p, s):
                if p.mode in tested:
                    return
                tested.add(p.mode)
                for key in (
                    "siguranta",
                    "putere",
                    "protectii",
                    "aer",
                    "aval",
                    "unic",
                    "variatoare",
                    "date",
                ):
                    sim = copy(p)
                    self.assertFalse(sim.scan(s | {key: False}))
                    self.assertEqual(sim.mode, "BLOCAT")
                    self.assertIsNone(sim.request)
                    self.assertFalse(sim.ref)
                    self.assertFalse(sim.scan(s))
                    self.assertIsNone(sim.request)
                    self.assertEqual(sim.count, 0)
                for cmd in ("STOP", "RESET", "ZERO", "WIDTH", "SELECT", "START"):
                    sim = copy(p)
                    self.assertFalse(sim.press(cmd, s))
                    self.assertIsNone(sim.request)

            p = run(w, near=20, hook=inject_each)
            self.assertEqual(p.count, 1)
            self.assertEqual(tested, set(phases(w, 20)))

    def test_cadru_anormal(self):
        for key in ("A", "vB", "C", "u", "b_d", "force", "z", "t"):
            p, s = ready(LOT[500])
            self.assertFalse(p.scan(stimulus(p, s) | {key: float("nan")}))
        p, s = ready(LOT[500])
        data = stimulus(p, s)
        self.assertTrue(p.scan(data))
        self.assertFalse(p.scan(data))
        self.assertEqual(p.reason, "TIMP")

    def test_recuperare(self):
        p, s = ready(LOT[700])
        play(p, s, lambda name, frame: frame.update(putere=False) if name == "JET" else None)
        self.assertEqual(p.reason, "LIPSA_PUTERE")
        self.assertIsNone(p.request)
        self.assertIsNone(p.width)
        self.assertFalse(p.ref)
        self.assertFalse(p.press("START", s))
        self.assertFalse(p.press("RESET", s | dict(gol=False)))
        self.assertEqual(p.reason, "LIPSA_PUTERE")
        self.assertTrue(p.press("RESET", s))
        self.assertFalse(p.ref)
        self.assertEqual(p.mode, "GOL")
        self.assertIsNone(p.request)
        run_x(p, s)
        run_x(p, s, "WIDTH", 700)
        self.assertTrue(p.press("SELECT", s, LOT[700]))
        self.assertIsNone(p.request)
        self.assertTrue(p.press("START", s))
        play(p, s)
        self.assertEqual(p.count, 1)

    def test_iesire_blocata(self):
        for key in ("iesire", "aval55"):
            latch = False

            def stuck(name, s):
                nonlocal latch
                if s[key]:
                    latch = True
                s[key] = latch

            p = run(700, stuck)
            self.assertEqual(p.mode, "BLOCAT")
            self.assertEqual(p.count, 0)
            self.assertIn(p.reason, ("BLOCAJ_iesire", "RECEPTOR"))

    def test_fara_confirmare_nu_retrage(self):
        p = run(700, lambda n, s: s.update(priza=False) if n == "DOVADA" else None)
        self.assertEqual(p.reason, "LIPSA_PRIZA")
        self.assertEqual(p.history[-1][0], "PREPRINDERE")
        self.assertIsNone(p.request)


if __name__ == "__main__":
    unittest.main()
