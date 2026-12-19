"""Regresie C380-I1. Toate intrările sunt sintetice, inclusiv confirmările de proces."""

import json
import unittest
from copy import deepcopy
from dataclasses import replace

from automat import OCHI, TERMEN, Automat, Cerere
from banc import ciclu, cronologie, harta_io, schimb, simulare, trasa_x, trasare
from latime import DURATE, MEC, STABIL, Defect, Ordin, centre, compara, compara_glb, contract
from repere import (
    AICI,
    CAMA,
    COMPENSARE,
    FRANA,
    MARTOR,
    PAS,
    RETETE,
    TANGENTA,
    UNGHI_47,
    UNGHI_49,
    cursa_ab,
)

INTERDICTII = {
    "valid": False,
    "permis": False,
    "pt0_ok": False,
    "accept_aval": False,
    "dublu": True,
    "blocaj": True,
    "lot_ok": False,
    "fixari_ok": False,
    "cursa37_ok": False,
    "presoare_ok": False,
    "xs": 0,
    "xd": 0,
    "b_mm": 100,
}


def x(i, **patch):
    return replace(i, lfm=replace(i.lfm, **patch))


def la_timp(i, ms, **patch):
    return replace(x(i, t_s=ms, t_d=ms, t_m=ms), t_ms=ms, **patch)


def modifica_axa(i, n, **patch):
    axe = list(i.axe)
    axe[n] = replace(axe[n], **patch)
    return replace(i, axe=tuple(axe))


class Control(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.trasee, cls.puncte, cls.inceput = {}, {}, {}
        for w in RETETE:
            pasi = ciclu(w)
            cls.trasee[w] = pasi
            a = Automat()
            for n, p in enumerate(pasi):
                cls.inceput.setdefault((w, p.cerere.stare), n)
                if n % 100 == 0 or n == cls.inceput[w, p.cerere.stare] + 1:
                    cls.puncte[w, n] = deepcopy(a)
                if a.pas(p.intrari, p.actiune, p.lot) != p.cerere:
                    raise AssertionError("Redarea pe al doilea automat nu coincide")

    def inainte(self, w, n):
        """Reia exact prefixul valid, fără a fabrica starea internă pentru defect."""
        baza = n if (w, n) in self.puncte else n - n % 100
        a = deepcopy(self.puncte[w, baza])
        for p in self.trasee[w][baza:n]:
            self.assertEqual(a.pas(p.intrari, p.actiune, p.lot), p.cerere)
        return a, self.trasee[w][n].intrari

    def in_stare(self, w, s, dupa=1):
        return self.inainte(w, self.inceput[w, s] + dupa)

    def blocat(self, a, cod=""):
        self.assertTrue(a.q.defect.startswith(cod), a.q.defect)
        self.assertEqual(a.q, Cerere("BLOCAT", defect=a.q.defect))
        self.assertIsNone(a.r)
        self.assertEqual(a.finalizate, 0)

    def test_harta_semnalelor_si_calificarea_lotului(self):
        self.assertEqual(harta_io(), (AICI / "I_O.csv").read_text(encoding="utf-8-sig"))
        for w in RETETE:
            a, i = self.inainte(w, self.inceput[w, "SELECTAT"])
            a.pas(replace(i, lot_ok=False), "SELECT", w)
            self.blocat(a, "LOT_NECALIFICAT")

    def test_geometrie_si_rezerve(self):
        self.assertAlmostEqual(FRANA, 22.4)
        self.assertAlmostEqual(TANGENTA - MARTOR - FRANA, 27.11197)
        self.assertAlmostEqual(RETETE[700].lung_finala - FRANA, 327.6)
        self.assertEqual(set(RETETE), {500, 700})
        for w, lf, f1 in [(500, 1778.10546, 1774.4), (700, 2028.11544, 1780.4)]:
            r = RETETE[w]
            self.assertAlmostEqual(r.prag_lf, lf)
            self.assertAlmostEqual(r.drum_f1 - FRANA, f1)
            self.assertAlmostEqual(r.iesire["e_out"] - r.iesire["e_in"], 420)
        self.assertAlmostEqual(COMPENSARE, 57.9056)
        for _, unghi, dist in CAMA:
            self.assertAlmostEqual(cursa_ab(unghi), dist)
        with self.assertRaises(ValueError):
            cursa_ab(-1)

    def test_trasee_complete(self):
        self.assertEqual(set(TERMEN) | set(DURATE), {s for _, s in self.inceput} - {"GOL", "SELECTAT"})
        for w, pasi in self.trasee.items():
            self.assertEqual(trasare(pasi), (AICI / f"Trasa_W{w}.csv").read_text(encoding="utf-8-sig"))
            self.assertEqual(pasi[-1].cerere, Cerere("GOL"))
            self.assertEqual(sum(p.cerere.jet == "S" for p in pasi), 16)
            self.assertEqual(sum(p.cerere.jet == "D" for p in pasi), 22)
            self.assertTrue(all(p.cerere.admit == (p.cerere.stare == "ADMISIE") for p in pasi))
            self.assertTrue(
                all(
                    not p.cerere.jet or p.cerere.jet == "J40" or all(m.oprita for m in p.intrari.axe)
                    for p in pasi
                )
            )
            ochi = ["p31a", "p31b", "e_in", "e_out", "aval"]
            fronts = [next(n for n, p in enumerate(pasi) if getattr(p.intrari, k)) for k in ochi]
            cozi = [max(n for n, p in enumerate(pasi) if getattr(p.intrari, k)) + 1 for k in ochi]
            self.assertEqual(fronts, sorted(fronts))
            self.assertEqual(cozi, sorted(cozi))
            self.assertEqual(fronts[3] < cozi[2], w == 500)  # 420 mm față de 450 / 350
            self.assertEqual(pasi[cozi[-1]].cerere.stare, "GOLIRE")
            self.assertFalse(pasi[cozi[-1]].intrari.liber_aval)
            self.assertGreaterEqual(len(pasi) - 1 - cozi[-1], 20)

    def test_w500_interdictie_f2(self):
        for p in self.trasee[500]:
            q = p.cerere
            self.assertFalse(q.index35 or q.jet == "J40" or q.sensuri[3] > 0)
            self.assertTrue(p.intrari.p49 and p.intrari.zavor)
        for patch in [
            {"p32": True},
            {"p47": True, "p49": False, "unghi35": UNGHI_47},
            {"pt_j40": True, "rest_ok": False},
            {"centru2": True},
        ]:
            a, i = self.in_stare(500, "IESIRE")
            a.pas(replace(i, **patch))
            self.blocat(a)

    def test_w700_frana_index_si_j40(self):
        pasi = self.trasee[700]
        n = self.inceput[700, "FRANA_34"]
        self.assertTrue(pasi[n].intrari.p32)
        self.assertLess(pasi[n - 1].intrari.fibra34, 327.6)
        self.assertAlmostEqual(pasi[n].intrari.fibra34, 328)
        start = self.inceput[700, "INDEX"]
        stop = self.inceput[700, "INVERS"]
        self.assertAlmostEqual(pasi[start].intrari.fibra34, 350.4)
        self.assertTrue(all(a.oprita for a in pasi[start].intrari.axe))
        self.assertTrue(all(p.intrari.axe[3].oprita for p in pasi[start:stop]))
        self.assertTrue(pasi[stop].intrari.p49 and pasi[stop].intrari.zavor)
        avans = [pasi[stop].intrari.axe[k].mm - pasi[start].intrari.axe[k].mm for k in (1, 2)]
        self.assertAlmostEqual(avans[0], COMPENSARE)
        self.assertAlmostEqual(avans[1], -COMPENSARE)
        jet = [n for n, p in enumerate(pasi) if p.cerere.jet == "J40"]
        self.assertEqual(jet, list(range(jet[0], jet[0] + 10)))
        for n in jet:
            i = pasi[n].intrari
            self.assertTrue(i.p49 and i.zavor and i.f1_out and i.p32)
            self.assertLess(i.axe[3].mm, pasi[n - 1].intrari.axe[3].mm)
            self.assertLess(pasi[stop].intrari.axe[3].mm - i.axe[3].mm, 45)

    def test_memorie_martori(self):
        for w in RETETE:
            n = self.inceput[w, "RETRAGERE"]
            self.assertEqual(self.trasee[w][n].martori, (2, 2))
        tardiv = ciclu(700, intarziere_md=75)
        self.assertEqual(tardiv[n].martori, (2, 1))
        self.assertEqual(tardiv[-1].martori, (2, 2))
        with self.assertRaisesRegex(RuntimeError, "MARTOR_260_md"):
            ciclu(700, intarziere_md=400)

    def test_interdictii_pe_toate_starile(self):
        total = 0
        for (w, s), n in self.inceput.items():
            if s not in TERMEN:
                continue
            for comanda in (*INTERDICTII, "STOP", "RESET", "SELECT", "START", "ZERO", "WIDTH"):
                with self.subTest(w=w, stare=s, defect=comanda):
                    a, i = self.inainte(w, n + 1)
                    if comanda in INTERDICTII:
                        a.pas(replace(i, **{comanda: INTERDICTII[comanda]}))
                    else:
                        a.pas(i, comanda, w if comanda in ("SELECT", "WIDTH") else None)
                    self.blocat(a)
                    total += 1
        self.assertEqual(total, 19 * (15 + 22))

    def test_toate_fasciculele_lipsa_blocate_dublate(self):
        total = 0
        for w, pasi in self.trasee.items():
            for k in OCHI:
                if w == 500 and k == "p32":
                    continue
                front = next(n for n, p in enumerate(pasi) if getattr(p.intrari, k))
                coada = max(n for n, p in enumerate(pasi) if getattr(p.intrari, k)) + 1
                for n, valoare in [(front, False), (coada, True), (coada + 1, True)]:
                    with self.subTest(w=w, ochi=k, pas=n):
                        a, _ = self.inainte(w, n)
                        for p in pasi[n:]:
                            q = a.pas(replace(p.intrari, **{k: valoare}))
                            if q.defect:
                                break
                        self.blocat(a, "DUBLU_" + k if n == coada + 1 else "")
                        total += 1
        self.assertEqual(total, 81)

    def test_semnale_vechi_sau_incompatibile(self):
        cazuri = [
            ("LF_AVANS", {"ms": True}),
            ("LF_AVANS", {"pliu_s": True}),
            ("LF_STOP", {"pliu_d": True}),
            ("LF_S", {"centru1": True}),
            ("LF_S", {"pt_d": True, "rest_ok": False}),
            ("PAUZA", {"extractie": True}),
            ("LF_D", {"pliu_s": False}),
            ("ASEZARE", {"pliu_s": False}),
            ("F1_AVANS", {"canal": True}),
            ("F1_AVANS", {"p32": True}),
            ("F1_STOP", {"centru1": True}),
            ("SENS", {"lama_sus": False}),
            ("LAMA", {"lama_sus": True, "lama_jos": True}),
            ("LAMA", {"canal": True}),
            ("PREDARE", {"contact34": True}),
            ("PREDARE", {"p31a": True}),
            ("PLUS", {"centru2": True}),
            ("PLUS", {"fibra34": 42}),
            ("FRANA_34", {"p32": False}),
            ("FRANA_34", {"f1_out": False}),
            ("INDEX", {"unghi35": UNGHI_49, "p49": True, "zavor": True}),
            ("REPER_49", {"p47": True}),
            ("REPER_49", {"zavor": False}),
            ("INVERS", {"pliu2": True}),
            ("INVERS", {"pt_j40": True, "rest_ok": False}),
            ("J40", {"p32": False}),
            ("J40", {"centru2": True}),
            ("CAPTURA2", {"pt_d": True, "pt_j40": True}),
            ("IESIRE", {"gol": True}),
            ("IESIRE", {"pliu2": False}),
            ("IESIRE", {"aval": True}),
            ("GOLIRE", {"r17": True}),
            ("GOLIRE", {"e_out": True}),
        ]
        for st, patch in cazuri:
            with self.subTest(st=st, defect=patch):
                a, i = self.in_stare(700, st)
                a.pas(replace(i, **patch))
                self.blocat(a)

    def test_presiune_lipsa_pierduta_reziduala(self):
        for stare, k in [("LF_S", "pt_s"), ("LF_D", "pt_d"), ("J40", "pt_j40")]:
            for tip in ("absenta", "pierdere", "rezidual"):
                with self.subTest(stare=stare, tip=tip):
                    n = self.inceput[700, stare] + 1
                    a, _ = self.inainte(700, n)
                    for j, p in enumerate(self.trasee[700][n : n + 35]):
                        i = p.intrari
                        if tip == "absenta" or (tip == "pierdere" and j > 4):
                            i = replace(i, **{k: False}, rest_ok=True)
                        if tip == "rezidual" and j > 3:
                            i = replace(i, **{k: True}, rest_ok=False)
                        if a.pas(i).defect:
                            break
                    self.blocat(a, "PT_PERSISTENT" if tip == "rezidual" else "PT_LIPSA")

    def test_cadru_nevalid_sau_repetat(self):
        a, i = self.in_stare(500, "LF_AVANS")
        for fals in [
            None,
            replace(i, t_ms=i.t_ms - 10),
            replace(i, t_ms=i.t_ms + 20),
            replace(i, t_ms=-1),
            replace(i, t_ms=True),
            replace(i, xs=float("inf")),
            replace(i, gol=1),
            replace(i, p32=None),
            replace(i, axe=i.axe[:4]),
            modifica_axa(i, 1, mm=float("nan")),
            modifica_axa(i, 0, mm=False),
        ]:
            with self.subTest(fals=fals):
                b = deepcopy(a)
                b.pas(fals)
                self.blocat(b)
        a.pas(i)
        a.pas(i)
        self.blocat(a, "CEAS")

    def test_motoare_si_deriva(self):
        for st, axa in [
            ("LF_AVANS", 0),
            ("LF_AVANS", 1),
            ("LAMA", 2),
            ("PREDARE", 3),
            ("INVERS", 3),
            ("IESIRE", 4),
        ]:
            for caz in ("pasiv", "salt", "sens", "oprit"):
                with self.subTest(st=st, axa=axa, eroare=caz):
                    a, i = self.in_stare(700, st)
                    p = a.ultim.axe[axa].mm
                    patch = {
                        "pasiv": {"antrenata": False},
                        "salt": {"mm": p + 3},
                        "sens": {"mm": 2 * p - i.axe[axa].mm},
                        "oprit": {"oprita": True},
                    }[caz]
                    a.pas(modifica_axa(i, axa, **patch))
                    self.blocat(a)
        # 1,5 mm/s < limita punctuală de 2; totuși, după 67 de pași se depășește 1 mm.
        for st, axa in [("LF_AVANS", 1), ("F1_AVANS", 2), ("PLUS", 3), ("IESIRE", 4)]:
            n = self.inceput[700, st] + 30
            a, _ = self.inainte(700, n)
            for j, p in enumerate(self.trasee[700][n : n + 67], 1):
                i = p.intrari
                q = a.pas(modifica_axa(i, axa, mm=i.axe[axa].mm + 0.015 * j))
                self.assertEqual(bool(q.defect), j == 67)
            self.blocat(a, "SINCRON_")

    def test_timp_fara_confirmari(self):
        # Menținem DOAR cadrul de repaus din așteptare; ceasul continuă corect.
        for st, patch in [
            ("LF_STOP", {"poz_lf": False}),
            ("F1_STOP", {"centru1": False}),
            ("PAUZA", {"pliu_s": False}),
            ("ASEZARE", {"extractie": False}),
            ("REPER_49", {"centru2": False}),
            ("GOLIRE", {"liber_aval": False}),
        ]:
            n = self.inceput[700, st]
            a, _ = self.inainte(700, n + 1)
            capat = next(
                m for m in range(n + 1, len(self.trasee[700])) if self.trasee[700][m].cerere.stare != st
            )
            for j in range(1, TERMEN[st] // PAS + 2):
                p = self.trasee[700][min(n + j, capat)]
                q = a.pas(la_timp(p.intrari, (n + j) * PAS, **patch))
                self.assertEqual(bool(q.defect), j * PAS > TERMEN[st])
            self.blocat(a, "TIMP_" + st)

    def test_fara_miscare_in_jet_sau_index_nepermis(self):
        a, i = self.in_stare(700, "J40")
        a.pas(modifica_axa(i, 3, mm=a.ultim.axe[3].mm, oprita=True))
        self.blocat(a, "IMOBIL_34")
        a, i = self.in_stare(700, "INDEX")
        a.pas(replace(i, p47=True, zavor=True, unghi35=UNGHI_47))
        self.blocat(a, "MISCARE_ZAVOR")
        a, i = self.in_stare(700, "FRANA_34")
        a.pas(modifica_axa(i, 3, antrenata=False))
        self.blocat(a, "PASIV_34")

    def test_index_blocaj_si_depasire_34(self):
        a, i = self.in_stare(700, "INDEX", 27)
        a.pas(replace(i, unghi35=i.unghi35 - 3))
        self.blocat(a, "CAMA_35")
        a, i = self.in_stare(700, "INDEX", 25)
        a.pas(replace(i, unghi35=UNGHI_47, p47=True))
        self.blocat(a, "SALT_35")
        a, i = self.in_stare(700, "PLUS", 100)
        a.pas(modifica_axa(i, 3, mm=a.ultim.axe[3].mm, oprita=True))
        self.blocat(a, "IMOBIL_34")
        # Aceeași alunecare sintetică la toate cele 3 encodere: controlul de sens nu e suficient.
        n = self.inceput[700, "FRANA_34"]
        a, _ = self.inainte(700, n + 1)
        for j, p in enumerate(self.trasee[700][n + 1 : n + 30], 1):
            i = p.intrari
            deplasare = 1.6 * j
            for k, sens in [(1, 1), (2, -1), (3, 1)]:
                i = modifica_axa(i, k, mm=a.ultim.axe[k].mm + 1.6 * sens, oprita=False)
            if a.pas(replace(i, fibra34=328 + deplasare)).defect:
                break
        self.blocat(a, "DEPASIRE_34")

    def test_fereastra_j40_ratata(self):
        n = self.inceput[700, "CAPTURA2"] + 1
        a, _ = self.inainte(700, n)
        for p in self.trasee[700][n : n + 45]:
            q = a.pas(replace(p.intrari, pliu2=False))
            self.assertFalse(q.jet)
            if q.defect:
                break
        self.blocat(a, "FEREASTRA_J40")

    def test_rearmare_si_repornire_dupa_stop(self):
        a, i = self.in_stare(700, "J40", 5)
        a.pas(i, "STOP")
        self.blocat(a, "STOP")
        # Impulsul întrerupt nu se reia; RESET interzis în sarcină sau fără confirmări valide.
        gol = self.trasee[700][0].intrari
        axe = tuple(replace(x, oprita=True, antrenata=False) for x in i.axe)
        ms = i.t_ms
        for comanda, citire in [
            ("RESET", i),
            ("RESET", replace(gol, gol=False)),
            ("RESET", replace(gol, pt0_ok=False)),
            ("START", gol),
            ("", gol),
        ]:
            ms += PAS
            a.pas(la_timp(citire, ms, axe=axe), comanda)
            self.blocat(a, "STOP")
        # O revenire mecanică externă la 47 este presupusă; nicio reluare a ciclului pierdut.
        for p in self.trasee[700]:
            ms += PAS
            nou = tuple(replace(x, mm=x.mm + decalaj.mm) for x, decalaj in zip(p.intrari.axe, axe))
            q = a.pas(la_timp(p.intrari, ms, axe=nou), p.actiune, p.lot)
            self.assertEqual(q, p.cerere)
        self.assertEqual(a.finalizate, 1)

    def test_comenzi_invalide(self):
        cadre = self.trasee[500][0].intrari
        for comanda, lot in [
            ("SELECT", 900),
            ("SELECT", 500.0),
            ("SELECT", True),
            ("START", None),
            ("RESET", None),
            ("", 500),
            ("SELECT", 700),
        ]:
            a = Automat()
            a.pas(cadre, "RESET")
            a.pas(la_timp(cadre, PAS), comanda, lot)
            self.blocat(a)
        a = Automat()
        a.pas(cadre, "START")
        self.blocat(a, "INITIAL")
        # Legea veche RESET, SELECT, START nu este o cale alternativă.
        for w in RETETE:
            a = Automat()
            gol = self.trasee[w][self.inceput[w, "SELECTAT"]].intrari
            for ms, comanda in enumerate(("RESET", "SELECT", "START")):
                q = a.pas(la_timp(gol, ms * PAS), comanda, w if comanda == "SELECT" else None)
                self.assertFalse(q.admit)
            self.blocat(a, "L_NEVALIDAT")

    def test_lfm_concordanta_glb_si_contract(self):
        doc = json.loads((AICI.parent / "LFM" / "interfata.json").read_text(encoding="utf8"))
        compara(doc)
        self.assertEqual(compara_glb(), 14)
        self.assertEqual(contract(), (AICI / "interfata.json").read_text(encoding="utf8"))
        self.assertFalse(json.loads(contract())["F12"])
        for k, v in [
            ("raport", 1),
            ("pas_curea", 4),
            ("dinti", 22),
            ("rpm_motor", 75),
            ("lift", True),
            ("calificat", True),
            ("hold", "absent"),
            ("limite_X_S", [605, 645]),
            ("origine_X", [624, 775]),
            ("reglaj", "șurub"),
            ("repere", doc["repere"][:2]),
        ]:
            with self.assertRaises(ValueError, msg=k):
                compara(dict(doc, **{k: v}))
        doc["repere"][1]["L"] = 1200
        with self.assertRaises(ValueError):
            compara(doc)
        for w in range(500, 701):
            a, b = centre(w)
            self.assertAlmostEqual(a + b, 1400)
            self.assertAlmostEqual(b - a + 40, w / 3 - 10)
        for w in (499.9, 700.1, True, None, "600", float("inf"), float("nan")):
            with self.assertRaises(Defect):
                centre(w)

    def test_lfm_schimburi_si_pasi_intregi(self):
        p = schimb()
        self.assertEqual(trasa_x(p), (AICI / "Reglaj_LFM.csv").read_text(encoding="utf-8-sig"))
        self.assertEqual([e[-1] for e in cronologie(p)], [0, 4990, 4490, 7820, 4490, 4490, 860])
        tenus = [v for v in p if v.cerere.stare == "GOL"]
        self.assertEqual([v.confirmat for v in tenus], [None, None, 500, 700, 600, 500, 500])
        for v in tenus[1:]:
            m = v.intrari.lfm
            self.assertTrue(m.blocat and all(m.probe))
            for pos, nom in zip((m.x_s, m.x_d), centre(v.w)):
                self.assertLessEqual(abs(pos - nom), 0.02501)
        self.assertAlmostEqual(tenus[3].intrari.lfm.x_d - tenus[2].intrari.lfm.x_d, 33.30)
        self.assertAlmostEqual(tenus[3].intrari.lfm.rot_motor - tenus[2].intrari.lfm.rot_motor, 3.33)
        self.assertTrue(
            all(
                not v.cerere.admit
                and not v.cerere.jet
                and not v.cerere.lama
                and not any(v.cerere.sensuri)
                and not v.cerere.index35
                for v in p
            )
        )
        for w, fin in ((500, 39840), (700, 43500)):
            self.assertEqual(cronologie(self.trasee[w])[-1], ["START", None, 9520, fin])
            for v in self.trasee[w][self.inceput[w, "SELECTAT"] :]:
                self.assertEqual(v.cerere.lfm_x, Ordin())
                self.assertEqual(v.confirmat, w)

    def test_lfm_zero_apropiere_din_ambele_sensuri(self):
        for debut in (500, 600, 700):
            p = simulare(700, [("RESET", None), ("ZERO", None), ("WIDTH", 557.5)], w_initial=debut)
            stari = [v.cerere.stare for v in p]
            self.assertEqual("L_RETRAG" in stari, debut >= 600)
            a = stari.index("L_ZERO")
            b = stari.index("L_BLOCHEAZA")
            self.assertTrue(all(v.cerere.lfm_x.sens_x == 1 for v in p[a:b]))
            self.assertFalse(p[a].intrari.lfm.zero_s or p[a].intrari.lfm.zero_d)
            self.assertTrue(p[b].intrari.lfm.zero_s and p[b].intrari.lfm.zero_d)
            self.assertEqual(stari.count("L_STABIL"), 2 * STABIL // PAS)
            self.assertEqual(p[-1].confirmat, 557.5)
            self.assertAlmostEqual(p[-1].intrari.lfm.x_d, 767.9)

    def test_lfm_limite_si_citiri_invalide(self):
        for w in RETETE:
            a, i = self.in_stare(w, "L_TINTA", 80)
            for k, v in [
                ("t_s", i.t_ms - 10),
                ("t_m", i.t_ms + 10),
                ("t_d", None),
                ("rot_motor", float("nan")),
                ("x_s", None),
                ("x_d", float("inf")),
                ("frana_libera", 1),
                ("drive_ok", False),
                ("cuplu_ok", False),
                ("imobil", True),
                ("frana_pusa", True),
                ("frana_libera", False),
                ("min_s", True),
                ("min_d", True),
                ("max_d", True),
                ("max_s", True),
                ("zero_s", True),
                ("zero_d", True),
            ]:
                with self.subTest(w=w, k=k):
                    c = deepcopy(a)
                    c.pas(x(i, **{k: v}))
                    self.blocat(c, "L_")
            for parte in ("S", "D"):
                for limita in MEC["limite_X_" + parte]:
                    c = deepcopy(a)
                    c.pas(x(i, **{"x_" + parte.lower(): limita}))
                    self.blocat(c, "L_LIMITA")
            a.pas(replace(i, lfm=None))
            self.blocat(a, "L_CADRU")

    def test_lfm_zero_si_tinta_cu_un_cititor_inghetat(self):
        for w in RETETE:
            for stare, j in [("L_ZERO", 4), ("L_TINTA", 70)]:
                n = self.inceput[w, stare] + j
                for k in ("x_s", "x_d", "rot_motor"):
                    a, i = self.inainte(w, n)
                    for v in self.trasee[w][n : n + 12]:
                        if a.pas(x(v.intrari, **{k: getattr(i.lfm, k)})).defect:
                            break
                    self.blocat(a, "L_TRANSMISIE")
            for k in ("zero_s", "zero_d"):
                n = self.inceput[w, "L_ZERO"] + 1
                a, i = self.inainte(w, n)
                for v in self.trasee[w][n : n + 40]:
                    if a.pas(x(v.intrari, **{k: False})).defect:
                        break
                self.blocat(a, "L_REPER")
        # Chiar la o cursă de un pas, niciun cărucior nu poate rămâne nemișcat.
        p = simulare(500, [("RESET", None), ("ZERO", None), ("WIDTH", 600.3)])
        for k, val in [("x_s", 625.0), ("x_d", 775.0)]:
            a = Automat()
            for v in p:
                i = v.intrari
                if a.q.stare == "L_TINTA":
                    i = x(i, **{k: val})
                if a.pas(i, v.actiune, v.lot).defect:
                    break
            self.blocat(a, "L_FARA_MISCARE")

    def test_lfm_jam_sens_deriva_si_timeout(self):
        a, i = self.in_stare(700, "L_TINTA", 90)
        for semn in (-1, 2):
            c = deepcopy(a)
            m = a.ultim.lfm
            c.pas(
                x(i, x_s=m.x_s - semn * 0.05, x_d=m.x_d + semn * 0.05, rot_motor=m.rot_motor + semn * 0.005)
            )
            self.blocat(c, "L_SENS_SALT")
        for n in range(17):
            if a.pas(la_timp(i, i.t_ms + n * PAS)).defect:
                break
        self.blocat(a, "L_IMOBIL")
        self.assertEqual(n, 16)
        # Înaintare lentă, dar suficientă pentru a evita detectarea imobilității.
        a, i = self.in_stare(700, "L_TINTA", 90)
        m = i.lfm
        for n in range(810):
            d = 0.05 * (n // 10)
            j = x(la_timp(i, i.t_ms + n * PAS), x_s=m.x_s - d, x_d=m.x_d + d, rot_motor=m.rot_motor + d / 10)
            if a.pas(j).defect:
                break
        self.blocat(a, "TIMP_L_TINTA")

    def test_lfm_pierderea_cuplului_si_a_franei(self):
        for st, patch in [
            ("L_CUPLU", {"frana_pusa": False}),
            ("L_LIBERA", {"cuplu_ok": False}),
            ("L_BLOCHEAZA", {"cuplu_ok": False}),
            ("L_DECUPLEAZA", {"frana_pusa": False}),
            ("L_STABIL", {"frana_pusa": False}),
            ("L_PROBE", {"cuplu_ok": True}),
        ]:
            a, i = self.in_stare(700, st)
            a.pas(x(i, **patch))
            self.blocat(a, "L_")
        for st in ("L_CUPLU", "L_LIBERA", "L_BLOCHEAZA", "L_DECUPLEAZA"):
            a, i = self.in_stare(700, st)
            for n in range(DURATE[st] // PAS + 1):
                a.pas(la_timp(i, i.t_ms + n * PAS))
            self.blocat(a, "TIMP_" + st)
        for st in ("L_STABIL", "L_CUPLU", "L_DECUPLEAZA"):
            a, i = self.in_stare(500, st)
            a.pas(x(i, x_s=i.lfm.x_s + 0.02))
            self.blocat(a, "L_DERIVA")

    def test_lfm_probe_externe_zero_si_latime(self):
        for w in RETETE:
            for k in ("rosturi_ok", "varf_s", "varf_d"):
                a, i = self.in_stare(w, "L_STABIL", STABIL // PAS)
                a.pas(x(i, **{k: True}))
                self.blocat(a, "L_PREMATUR")
                for n in (self.inceput[w, "L_PROBE"] + 65, self.inceput[w, "SELECTAT"] - 1):
                    a, i = self.inainte(w, n)
                    a.pas(x(i, **{k: False}))
                    if k == "varf_d":
                        self.assertEqual(a.q.stare, "L_PROBE")
                        a.pas(la_timp(i, i.t_ms + PAS), "START")
                    self.blocat(a)
            for k in ("xs", "xd"):
                a, i = self.inainte(w, self.inceput[w, "SELECTAT"] - 1)
                a.pas(replace(i, **{k: getattr(i, k) + 0.5}))
                self.blocat(a, "L_POZITIE")
        # Pozițiile sunt ideale, dar lipsesc probele fizice.
        a, i = self.in_stare(700, "L_PROBE")
        for n in range(DURATE["L_PROBE"] // PAS + 1):
            a.pas(la_timp(i, i.t_ms + n * PAS))
        self.blocat(a, "TIMP_L_PROBE")
        a, i = self.in_stare(500, "L_REVOCA")
        for n in range(DURATE["L_REVOCA"] // PAS + 1):
            a.pas(x(la_timp(i, i.t_ms + n * PAS), varf_s=True))
        self.blocat(a, "TIMP_L_REVOCA")

    def test_lfm_interdictii_pe_toate_fazele(self):
        total = 0
        for stare in DURATE:
            a, i = self.in_stare(700, stare)
            for fals in (
                replace(i, gol=False),
                replace(i, r17=True),
                replace(i, accept_aval=False),
                replace(i, liber_aval=False),
                replace(i, lama_sus=False),
                replace(i, zavor=False),
                replace(i, fixari_ok=False),
                replace(i, b_mm=i.b_mm + 1),
                modifica_axa(i, 1, mm=i.axe[1].mm + 0.1),
                modifica_axa(i, 4, antrenata=True),
                x(i, traversare_ok=False),
                x(i, cale_libera=False),
                replace(i, pt0_ok=False),
            ):
                c = deepcopy(a)
                c.pas(fals)
                self.blocat(c)
                total += 1
            for comanda in ("SELECT", "WIDTH", "START", "STOP", "ZERO", "RESET"):
                c = deepcopy(a)
                c.pas(i, comanda, 700 if comanda in ("SELECT", "WIDTH") else None)
                self.blocat(c)
                total += 1
        self.assertEqual(total, 190)

    def test_lfm_imobilitate_in_ciclu(self):
        total = 0
        for (w, stare), n in self.inceput.items():
            if stare not in TERMEN:
                continue
            a, i = self.inainte(w, n + 1)
            m = i.lfm
            for patch in [
                {"frana_pusa": False},
                {"cuplu_ok": True},
                {"imobil": False},
                {"x_s": m.x_s + 0.02},
                {"x_d": m.x_d - 0.02},
                {"rot_motor": m.rot_motor + 0.003},
                {"rosturi_ok": False},
                {"varf_s": False},
                {"varf_d": False},
                {"traversare_ok": False},
                {"t_s": i.t_ms - PAS},
                {"t_d": i.t_ms - PAS},
                {"t_m": i.t_ms - PAS},
            ]:
                c = deepcopy(a)
                c.pas(x(i, **patch))
                self.blocat(c, "L_")
                total += 1
        self.assertEqual(total, 481)

    def test_lfm_oprire_si_referentiere(self):
        a, i = self.in_stare(700, "L_TINTA", 140)
        a.pas(i, "STOP")
        self.blocat(a, "STOP")
        self.assertIsNone(a.lfm.referinta)
        self.assertIsNone(a.lfm.confirmat)
        a.pas(la_timp(i, i.t_ms + PAS), "RESET")
        self.blocat(a, "STOP")
        m = x(i, cuplu_ok=False, frana_libera=False, frana_pusa=True, imobil=True)
        a.pas(la_timp(m, i.t_ms + 2 * PAS))
        self.blocat(a, "STOP")
        q = a.pas(la_timp(m, i.t_ms + 3 * PAS), "RESET")
        self.assertEqual(q, Cerere("GOL"))
        a.pas(la_timp(m, i.t_ms + 4 * PAS), "WIDTH", 700)
        self.blocat(a, "L_FARA_ZERO")

    def test_lfm_retete_si_respingerea_lotului_intermediar(self):
        a, i = self.inainte(700, self.inceput[700, "SELECTAT"])
        a.pas(i, "SELECT", 500)
        self.blocat(a, "L_NEVALIDAT")
        for w in (600, 553.7):
            p = simulare(500, [("RESET", None), ("ZERO", None), ("WIDTH", w)])
            a = Automat()
            for v in p:
                a.pas(v.intrari, v.actiune, v.lot)
            self.assertEqual(a.lfm.confirmat, w)
            for lot in (500, 700, w):
                c = deepcopy(a)
                c.pas(la_timp(p[-1].intrari, p[-1].intrari.t_ms + PAS), "SELECT", lot)
                self.blocat(c)
        for w in (499.9999, 700.0001, True, None, float("nan"), "700"):
            a, i = self.inainte(700, self.inceput[700, "SELECTAT"])
            a.pas(i, "WIDTH", w)
            self.blocat(a, "L_INTERVAL")
        a, i = self.in_stare(500, "LF_S")
        a.pas(replace(i, latime=700))
        self.blocat(a, "POZ_LF")

    def test_lfm_repetare_fara_reglaj(self):
        # Al doilea articol de același tip, cu continuitatea axelor și a validării.
        for w in RETETE:
            a = Automat()
            p = self.trasee[w]
            for v in p:
                a.pas(v.intrari, v.actiune, v.lot)
            self.assertEqual(a.finalizate, 1)
            debut = self.inceput[w, "SELECTAT"]
            t = p[-1].intrari.t_ms
            # Readucerea 35 la 47 și pregătirea operatorului sunt externe simulării.
            for v in p[debut:]:
                t += PAS
                axes = tuple(replace(x, mm=x.mm + y.mm) for x, y in zip(v.intrari.axe, p[-1].intrari.axe))
                q = a.pas(la_timp(v.intrari, t, axe=axes), v.actiune, v.lot)
                self.assertEqual(q, v.cerere)
                self.assertEqual(q.lfm_x, Ordin())
            self.assertEqual(a.finalizate, 2)

    def test_lfm_asteptare_si_revalidare(self):
        a, i = self.inainte(700, self.inceput[700, "SELECTAT"])
        for j, comanda in enumerate(("", "SELECT", "", "START")):
            q = a.pas(la_timp(i, i.t_ms + j * PAS), comanda, 700 if comanda == "SELECT" else None)
            self.assertEqual(q.stare, ("GOL", "SELECTAT", "SELECTAT", "ADMISIE")[j])
            self.assertEqual(q.lfm_x, Ordin())
        a, i = self.in_stare(500, "SELECTAT")
        a.pas(i, "WIDTH", 500)
        self.blocat(a, "START")
        a, i = self.in_stare(700, "GOL")
        a.pas(x(i, cale_libera=False), "ZERO")
        self.blocat(a, "L_TRAVERSARE")
        a, i = self.in_stare(700, "GOL")
        a.pas(replace(i, fixari_ok=False), "ZERO")
        self.blocat(a, "L_FIXARI")

    def test_lfm_pierderea_reperului_separat_si_decalajul_varfului(self):
        p = self.trasee[700]
        n = next(n for n, v in enumerate(p) if v.cerere.stare == "L_ZERO" and v.intrari.lfm.zero_s)
        a, i = self.inainte(700, n + 1)
        a.pas(x(i, zero_s=False))
        self.blocat(a, "L_REPER_PIERDUT")
        # Muchia rămâne în toleranța nominală, dar abaterea față de cărucior o depășește.
        a, i = self.inainte(700, self.inceput[700, "SELECTAT"] - 1)
        a.pas(replace(i, xs=RETETE[700].x_s - 0.249))
        self.blocat(a, "L_VARFURI")
        a, i = self.in_stare(700, "L_TINTA", 50)
        a.pas(x(i, x_s=i.lfm.x_s + 0.55))
        self.blocat(a, "L_CENTRU")


if __name__ == "__main__":
    unittest.main()
