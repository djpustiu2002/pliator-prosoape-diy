"""Banc sintetic în buclă închisă. Nu reprezintă dinamica textilelor ori a aerului."""

import argparse
import csv
import io
import re
from dataclasses import dataclass, fields

from automat import AXE, CONFIRMARI, OCHI, Automat, Axa, Cerere, Intrari
from banc_latime import BancX
from latime import Masura, Ordin, centre, compara_glb, contract
from repere import (
    ACC,
    AICI,
    B_OCHI,
    CAMA,
    COMPENSARE,
    D32_49,
    DT,
    FRANA,
    LAT,
    PAS,
    RETETE,
    UNGHI_47,
    UNGHI_49,
    Y_LF,
    V,
    interpolare,
)


class Motor:
    def __init__(self):
        self.mm = self.v = self.astept = 0

    def pas(self, sens, tinta=None):
        vechi = self.mm
        if tinta is not None:  # numai A/B în regim de urmărire
            self.mm = tinta
        else:
            if sens:
                self.astept = LAT
            if not sens and self.astept:
                self.astept -= PAS
                viitor = self.v
            else:
                viitor = self.v + max(-ACC * DT, min(ACC * DT, sens * V - self.v))
            self.mm += (self.v + viitor) * DT / 2
            self.v = viitor
        oprita = abs(vechi - self.mm) < 1e-7
        # Stabilizează numai erorile de reprezentare la trecerile exact pe prag.
        return Axa(round(self.mm, 8), oprita, bool(sens) or not oprita)


def profil(t_ms):
    """Banc doar: profil trapezoidal pentru a parcurge curba, nu comandă temporizată 35."""
    durata, rampa = 0.650, 0.200
    v = COMPENSARE / (durata - rampa)
    t = min(t_ms / 1000, durata)
    if t < rampa:
        return v * t * t / (2 * rampa)
    if t < durata - rampa:
        return v * (t - rampa / 2)
    return COMPENSARE - v * (durata - t) ** 2 / (2 * rampa)


class Banc:
    """Generează intrările numai din ultima cerere și propriile repere cinematice."""

    def __init__(self, w, intarziere_md=0, w_initial=700):
        self.x = BancX(w_initial)
        self.probe = True
        self.r = RETETE[w]
        self.intarziere_md = intarziere_md
        self.motoare = [Motor() for _ in AXE]
        self.poz = [0.0] * len(AXE)
        self.varsta = 0
        self.ultima_stare = ""
        self.aer = [""]  # răspuns sintetic decalat cu două scanări
        self.admis = self.evacuare = False
        self.intrare = self.repornire = self.captura = self.primire = self.iesire = None
        self.unghi = UNGHI_47 if self.r.dubla else UNGHI_49

    def cadru(self, q, t_ms):
        r, s = self.r, q.stare
        if s != self.ultima_stare:
            self.ultima_stare = s
            self.varsta = 0
            if s == "F1_AVANS":
                self.repornire = self.poz[1]
            if s == "INDEX":
                self.baza_index = self.poz[1:3]
            if s == "INVERS":
                self.iesire = self.poz[3]
        self.varsta += PAS
        t = self.varsta
        tinte = [None] * 5
        if q.index35:
            d = profil(t)
            self.unghi = interpolare(d, [(x, a) for _, a, x in CAMA])
            tinte[1], tinte[2] = self.baza_index[0] + d, self.baza_index[1] - d
        axe = tuple(m.pas(direction, tinta) for m, direction, tinta in zip(self.motoare, q.sensuri, tinte))
        self.poz = [a.mm for a in axe]
        p17, pa, _, p34, _ = self.poz
        oprit = all(a.oprita for a in axe)
        if q.admit and p17 >= 48 - 1e-7:
            self.admis = True
            self.intrare = p17
        d17 = round(p17 - self.intrare, 8) if self.admis else -1
        d1 = pa - self.repornire if self.repornire is not None else -1
        if q.lama == "JOS" and t >= 150:
            self.captura = pa
        dc = pa - self.captura if self.captura is not None else -1
        if dc >= r.canal + r.predare and self.primire is None:
            self.primire = p34
            if not r.dubla:
                self.iesire = self.primire
        plus = p34 - self.primire if self.primire is not None else -1
        drum_final = self.iesire - p34 if self.iesire is not None else -1
        if drum_final >= r.iesire["aval"] + r.lung_finala:
            self.evacuare = True
        ochi = {k: d <= drum_final < d + r.lung_finala for k, d in r.iesire.items()}
        for k, offset in B_OCHI.items():
            ochi[k] = d1 >= r.front_b(k) and dc < r.lungime / 2 - offset
        for k, lag in [("ms", 0), ("md", self.intarziere_md)]:
            ochi[k] = r.front_martor <= d1 < r.front_martor + r.lungime + lag
        self.aer.append(q.jet)
        jet = self.aer.pop(0)
        y = Y_LF + r.lungime / 2 + d17 - (r.prag_lf + FRANA)
        m = self.x.citire(q, t_ms, traversare=True, cale=oprit and not self.admis, probe=self.probe)
        return Intrari(
            lfm=m,
            t_ms=t_ms,
            valid=True,
            axe=axe,
            permis=True,
            accept_aval=True,
            gol=not self.admis or (s == "GOLIRE" and t >= 80),
            liber_aval=drum_final < r.iesire["aval"] or (self.evacuare and s == "GOLIRE" and t >= 80),
            blocaj=False,
            dublu=False,
            pt0_ok=True,
            pt_s=jet == "S",
            pt_d=jet == "D",
            pt_j40=jet == "J40",
            rest_ok=not jet,
            lot_ok=True,  # injectat pentru regresie, nu rezultat al unui test de material
            fixari_ok=True,
            # Muchii ideale pe banc; cele trei confirmări externe sunt stimuli separați.
            xs=m.x_s - 20,
            xd=m.x_d + 20,
            b_mm=r.b_mm,
            p47=self.unghi == UNGHI_47,
            p49=self.unghi == UNGHI_49,
            zavor=not q.index35 or t >= 660,
            unghi35=self.unghi,
            cursa37_ok=True,
            presoare_ok=True,
            lama_sus=not q.lama or (q.lama == "SUS" and t >= 90),
            lama_jos=q.lama == "JOS" and t >= 100,
            latime=float(r.w),
            y_front=y,
            y_coada=y - r.lungime,
            poz_lf=s in ("LF_STOP", "LF_S", "PAUZA", "LF_D", "ASEZARE") and oprit,
            pliu_s=s in ("LF_D", "ASEZARE") or (s == "PAUZA" and t >= 50),
            pliu_d=s == "ASEZARE" and t >= 50,
            extractie=s == "ASEZARE" and t >= 60,
            centru1=s == "F1_STOP" and oprit,
            centru2=s == "REPER_49" and t >= 30,
            pliu2=r.dubla and ((s == "CAPTURA2" and t >= 60) or (s == "IESIRE" and not self.evacuare)),
            r17=0 <= d17 < r.lungime,
            canal=0 <= dc < r.lungime / 2,
            f1_out=r.canal <= dc < r.canal + r.lungime / 2,
            contact34=self.primire is not None and drum_final < r.lung_finala,
            fibra34=plus if self.primire is not None else 0.0,
            p32=r.dubla
            and ((self.iesire is None and plus >= r.d32) or 0 <= drum_final < r.lung_finala - D32_49),
            **ochi,
        )


@dataclass(frozen=True)
class Pas:
    intrari: Intrari
    actiune: str
    lot: float | None
    cerere: Cerere
    date: dict
    martori: tuple
    max_deriva: float
    w: float | None
    confirmat: float | None


def simulare(w, program, intarziere_md=0, w_initial=700):
    """Evenimentele operatorului se aplică doar când s-a atins starea așteptată."""
    automat, banc = Automat(), Banc(w, intarziere_md, w_initial)
    pasi = []
    coada = list(program)
    for ms in range(0, 200000, PAS):
        i = banc.cadru(automat.q, ms)
        actiune, lot = "", None
        if coada and automat.q.stare in ("BLOCAT", "GOL", "SELECTAT"):
            actiune, lot = coada.pop(0)
        q = automat.pas(i, actiune, lot)
        if q.defect:
            raise RuntimeError(f"W{w}, {ms} ms, {banc.ultima_stare}: {q.defect}")
        pasi.append(
            Pas(
                i,
                actiune,
                lot,
                q,
                automat.rep.copy(),
                (automat.treceri["ms"], automat.treceri["md"]),
                max(automat.deriva.values(), default=0.0),
                automat.lfm.w,
                automat.lfm.confirmat,
            )
        )
        if not coada and q.stare == "GOL":
            return pasi
    raise TimeoutError("Ciclu incomplet")


def ciclu(w, intarziere_md=0):
    return simulare(
        w, [("RESET", None), ("ZERO", None), ("WIDTH", w), ("SELECT", w), ("START", None)], intarziere_md
    )


def schimb():
    return simulare(
        500, [("RESET", None), ("ZERO", None)] + [("WIDTH", w) for w in (500, 700, 600, 500, 500)]
    )


def cronologie(pasi):
    etape = []
    for p in pasi:
        t = p.intrari.t_ms
        if p.actiune:
            etape.append([p.actiune, p.lot, t, None])
        if p.cerere.stare in ("GOL", "SELECTAT"):
            etape[-1][-1] = t - etape[-1][-2]
    return etape


def trasa_x(pasi):
    f = io.StringIO(newline="")
    w = csv.writer(f, delimiter=";", lineterminator="\n")
    w.writerow(
        [
            "ms",
            "eveniment",
            "W_cerut",
            "stare",
            "W_tinta",
            "W_validat",
            "cer_cuplu",
            "cer_eliberare",
            "sens",
            "tinta_rot",
            "tinta_Xs",
            "tinta_Xd",
            "Xs",
            "Xd",
            "g",
            "centru",
            "rot_motor",
            "zero_S",
            "zero_D",
            "cuplu",
            "frana",
            "repaus",
            "traversare",
            "cale_libera",
            "rosturi",
            "varf_S",
            "varf_D",
            "muchie_S",
            "muchie_D",
        ]
    )
    for p in pasi:
        i = p.intrari
        m, cmd = i.lfm, p.cerere.lfm_x
        tint = tuple(round(x, 6) for x in centre(p.w)) if p.w else ("", "")
        w.writerow(
            [
                i.t_ms,
                p.actiune,
                p.lot,
                p.cerere.stare,
                p.w,
                p.confirmat,
                int(cmd.cere_cuplu),
                int(cmd.desface_frana),
                cmd.sens_x,
                round(cmd.tinta_rot, 6) if cmd.sens_x else "",
                *tint,
                m.x_s,
                m.x_d,
                round(m.x_d - m.x_s + 40, 5),
                round((m.x_d + m.x_s) / 2, 5),
                round(m.rot_motor, 6),
                *map(
                    int,
                    (
                        m.zero_s,
                        m.zero_d,
                        m.cuplu_ok,
                        m.frana_pusa,
                        m.imobil,
                        m.traversare_ok,
                        m.cale_libera,
                        *m.probe,
                    ),
                ),
                i.xs,
                i.xd,
            ]
        )
    return f.getvalue()


def trasare(pasi):
    f = io.StringIO(newline="")
    w = csv.writer(f, delimiter=";", lineterminator="\n")
    w.writerow(
        [
            "ms",
            "actiune",
            "stare",
            "W_HMI",
            "W_tinta",
            "W_validat",
            "sens_X",
            "zero_S_D",
            "cuplu_frana_imobil",
            "rosturi_varfS_varfD",
            "admit",
            "R17_A_B_34_E50",
            "axe_oprite",
            "axe_antrenate",
            "lama",
            "jet",
            "index35",
            "cama_mm",
            "grade35",
            "pozitii",
            "presiune",
            "ochi_activi",
            "confirmari",
            "memorie_S_D",
            "gol",
            "liber_aval",
            *[x + "_mm" for x in AXE],
            "A_de_la_captura",
            "34_de_la_contact",
            "34_spre_iesire",
            "max_deriva_mm",
            "Xs_mm",
            "Xd_mm",
            "rot_motor",
        ]
    )
    precedent = None
    for p in pasi:
        i, q = p.intrari, p.cerere
        semnale = [
            " ".join(k for k in grup if getattr(i, k))
            for grup in (
                ("lama_sus", "lama_jos", "p47", "p49", "zavor"),
                ("pt_s", "pt_d", "pt_j40", "rest_ok"),
                OCHI,
                CONFIRMARI,
            )
        ]
        rand = [
            p.actiune,
            q.stare,
            p.lot,
            p.w,
            p.confirmat,
            q.lfm_x.sens_x,
            "/".join(map(str, map(int, (i.lfm.zero_s, i.lfm.zero_d)))),
            "/".join(map(str, map(int, (i.lfm.cuplu_ok, i.lfm.frana_pusa, i.lfm.imobil)))),
            "/".join(map(str, map(int, i.lfm.probe))),
            int(q.admit),
            " ".join(map(str, q.sensuri)),
            " ".join(k for k, a in zip(AXE, i.axe) if a.oprita),
            " ".join(k for k, a in zip(AXE, i.axe) if a.antrenata),
            q.lama,
            q.jet,
            int(q.index35),
            round(q.cama_mm, 3),
            round(i.unghi35, 3),
            *semnale,
            "/".join(map(str, p.martori)),
            int(i.gol),
            int(i.liber_aval),
        ]
        if rand != precedent or i.t_ms % 200 == 0:
            poz = [a.mm for a in i.axe]
            drumuri = [
                round(semn * (poz[n] - p.date[k]), 3) if k in p.date else ""
                for k, n, semn in [("captura", 1, 1), ("predare", 3, 1), ("iesire", 3, -1)]
            ]
            w.writerow(
                [
                    i.t_ms,
                    *rand,
                    *[round(x, 3) for x in poz],
                    *drumuri,
                    round(p.max_deriva, 5),
                    i.lfm.x_s,
                    i.lfm.x_d,
                    round(i.lfm.rot_motor, 6),
                ]
            )
        precedent = rand
    return f.getvalue()


def harta_io():
    """Exportă din aceeași hartă citită de proiectant; refuză etichete lipsă sau duplicate."""
    categorii = {
        "actiune": ("Operator", "str"),
        "format_lot": ("Operator", "WIDTH: real; SELECT: int; altfel nul"),
    }
    for tip, grup in (
        (Intrari, "Intrari"),
        (Axa, "Axa × 5"),
        (Cerere, "Cerere"),
        (Masura, "Masura LFM-C"),
        (Ordin, "Ordin LFM-C"),
    ):
        categorii.update({camp.name: (grup, camp.type.__name__) for camp in fields(tip)})
    f = io.StringIO(newline="")
    w = csv.writer(f, delimiter=";", lineterminator="\n")
    w.writerow(["Grup", "Semnal", "Tip model", "Repere comune", "Interpretare", "Metodă de verificare"])
    for linie in (AICI / "Semnale.md").read_text(encoding="utf-8").splitlines():
        if not linie.startswith("| `"):
            continue
        taguri, _, rol, metoda = [c.strip() for c in linie.strip("|").split("|")]
        for nume in re.findall(r"`(\w+)`", taguri):
            grup, tip = categorii.pop(nume)
            w.writerow([grup, nume, tip, taguri.replace("`", ""), rol, metoda])
    if categorii:
        raise ValueError(f"Semnale nedocumentate: {sorted(categorii)}")
    return f.getvalue()


def export(nume, text, verifica):
    fisier = AICI / nume
    if verifica:
        if text != fisier.read_text(encoding="utf-8-sig"):
            raise SystemExit(f"Diferențe în {fisier.name}")
    else:
        fisier.write_bytes(text.encode("utf-8-sig"))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true", help="recalculează și compară fără scriere")
    args = cli.parse_args()
    print(f"LFM-C: {compara_glb()} cote X din GLB conforme")
    fisier = AICI / "interfata.json"
    if args.check:
        if contract() != fisier.read_text(encoding="utf-8"):
            raise SystemExit("Diferențe în interfata.json")
    else:
        fisier.write_text(contract(), encoding="utf-8")
    probe = schimb()
    export("Reglaj_LFM.csv", trasa_x(probe), args.check)
    print("Schimburi simulate [eveniment, W, început ms, durată ms]:", cronologie(probe))
    harta = harta_io()
    export("I_O.csv", harta, args.check)
    print(f"{len(harta.splitlines()) - 1} câmpuri documentate")
    for w in RETETE:
        pasi = ciclu(w)
        text = trasare(pasi)
        export(f"Trasa_W{w}.csv", text, args.check)
        print(
            f"W{w}: {len(pasi)} citiri, {len(text.splitlines()) - 1} rânduri, "
            f"START → GOL {cronologie(pasi)[-1][-1]} ms, RESET → GOL final {pasi[-1].intrari.t_ms} ms, "
            f"{sum(p.cerere.jet == 'J40' for p in pasi) * PAS} ms comandă J40"
        )


if __name__ == "__main__":
    main()
