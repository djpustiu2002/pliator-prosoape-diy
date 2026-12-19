"""C380-I1, automat de proces discret. Fără conexiuni, timp real sau funcții de siguranță."""

from dataclasses import dataclass, field, fields

from latime import DURATE, Defect, Latime, Masura, Ordin, cere, numar, verifica_lfm
from repere import (
    ASEZARE_MS,
    B_OCHI,
    COMPENSARE,
    CONFIRMARE_MS,
    D32_49,
    D_MS,
    DT,
    FEREASTRA_JET,
    FRANA,
    JET_MS,
    MARTOR,
    PAS,
    PAUZA_MS,
    REACTIE_PT,
    RETETE,
    S_MS,
    TOL_DERIVA,
    TOL_MUCHIE,
    TOL_POZ,
    TOL_V,
    UNGHI_47,
    UNGHI_49,
    V_CONF,
    Y_LF,
    V,
    cursa_ab,
)

# Numai stările de lucru au termen maxim. Niciun termen nu înlocuiește un senzor.
TERMEN = {
    "ADMISIE": 5000,
    "LF_AVANS": 15000,
    "LF_STOP": 500,
    "LF_S": S_MS,
    "PAUZA": 500,
    "LF_D": D_MS,
    "ASEZARE": 500,
    "F1_AVANS": 13000,
    "F1_STOP": 500,
    "SENS": 200,
    "LAMA": 500,
    "RETRAGERE": 500,
    "PREDARE": 3500,
    "PLUS": 2700,
    "FRANA_34": 500,
    "INDEX": 1000,
    "REPER_49": 300,
    "INVERS": 200,
    "J40": JET_MS,
    "CAPTURA2": 400,
    "IESIRE": 14000,
    "GOLIRE": 1000,
}
INACTIVE = {"BLOCAT", "GOL", "SELECTAT"}
SUFLARE = {"LF_S", "PAUZA", "LF_D", "ASEZARE"}
DUPA_INDEX = {"REPER_49", "INVERS", "J40", "CAPTURA2", "IESIRE", "GOLIRE"}
OCHI = (
    "r17",
    "ms",
    "md",
    "b1",
    "b2",
    "canal",
    "f1_out",
    "contact34",
    "p32",
    "p31a",
    "p31b",
    "e_in",
    "e_out",
    "aval",
)
CONFIRMARI = ("poz_lf", "pliu_s", "pliu_d", "extractie", "centru1", "centru2", "pliu2")
AXE = ("R17", "A", "B", "34", "E50")
OPRITE = (0, 0, 0, 0, 0)
EPS = 1e-7


@dataclass(frozen=True)
class Axa:
    mm: float  # poziție cumulată, semn +Y
    oprita: bool  # confirmarea independentă pentru intervalul încheiat
    antrenata: bool  # tracțiune activă, nu inferată din impulsuri


@dataclass(frozen=True)
class Intrari:
    # Fără valori implicite. Un cadru conține TOATE canalele, inclusiv zero.
    lfm: Masura
    t_ms: int
    valid: bool
    axe: tuple
    permis: bool
    accept_aval: bool
    gol: bool
    liber_aval: bool
    blocaj: bool
    dublu: bool
    pt0_ok: bool
    pt_s: bool
    pt_d: bool
    pt_j40: bool
    rest_ok: bool
    lot_ok: bool
    fixari_ok: bool
    xs: float
    xd: float
    b_mm: float
    p47: bool
    p49: bool
    zavor: bool
    unghi35: float
    cursa37_ok: bool
    presoare_ok: bool
    lama_sus: bool
    lama_jos: bool
    latime: float
    y_front: float
    y_coada: float
    poz_lf: bool
    pliu_s: bool
    pliu_d: bool
    extractie: bool
    centru1: bool
    centru2: bool
    pliu2: bool
    r17: bool
    ms: bool
    md: bool
    b1: bool
    b2: bool
    canal: bool
    f1_out: bool
    contact34: bool
    fibra34: float
    p32: bool
    p31a: bool
    p31b: bool
    e_in: bool
    e_out: bool
    aval: bool

    def liber(self):
        return (
            self.gol
            and self.liber_aval
            and self.lama_sus
            and not self.lama_jos
            and all(a.oprita and not a.antrenata for a in self.axe)
            and self.zavor
            and self.rest_ok
            and not any(getattr(self, k) for k in OCHI + CONFIRMARI)
        )


@dataclass(frozen=True)
class Cerere:
    stare: str
    sensuri: tuple = OPRITE  # R17, A/19, B/20, 34, E50
    admit: bool = False
    lama: str = ""  # cerere de cursă, nu stare fizică
    jet: str = ""  # exclusiv S, D sau J40
    index35: bool = False
    cama_mm: float = 0.0  # poziția comună A/−B aferentă unghiului citit
    defect: str = ""
    lfm_x: Ordin = field(default_factory=Ordin)


BOOL = tuple(f.name for f in fields(Intrari) if f.type is bool)
REALE = tuple(f.name for f in fields(Intrari) if f.type is float)


def verifica_cadru(i):
    cere(
        type(i) is Intrari
        and type(i.t_ms) is int
        and i.t_ms >= 0
        and all(type(getattr(i, k)) is bool for k in BOOL)
        and i.valid
        and all(numar(getattr(i, k)) for k in REALE)
        and type(i.axe) is tuple
        and len(i.axe) == len(AXE)
        and all(
            type(a) is Axa and type(a.oprita) is type(a.antrenata) is bool and numar(a.mm) for a in i.axe
        ),
        "CADRU",
    )
    verifica_lfm(i)
    cere(i.permis and i.pt0_ok and i.accept_aval and not (i.blocaj or i.dublu), "INTERDICTIE")
    cere(i.cursa37_ok and i.presoare_ok, "CURSE")
    cere(not (i.lama_sus and i.lama_jos), "LAMA_CONFLICT")
    cere(
        not (i.p47 and i.p49)
        and UNGHI_49 <= i.unghi35 <= UNGHI_47
        and (not i.p47 or abs(i.unghi35 - UNGHI_47) <= 0.1)
        and (not i.p49 or abs(i.unghi35 - UNGHI_49) <= 0.1)
        and (not i.zavor or i.p47 or i.p49),
        "POZITIE_35",
    )


class Automat:
    def __init__(self):
        self.lfm = Latime()
        self.q = Cerere("BLOCAT", defect="INITIAL")
        self.ultim = self.r = None
        self.finalizate = self.inceput = 0
        self.reset_memorie()

    def reset_memorie(self):
        self.treceri = dict.fromkeys(OCHI, 0)  # 0 liber, 1 acoperit, 2 eliberat
        self.confirmari = set()
        self.deriva = {}
        self.rep = {}
        self.jet_anterior = ""
        self.pt_vazut = self.pt_stins = self.j40_dat = False
        self.jos_vazut = False
        self.liber_de_la = None

    def blochez(self, cauza):
        if self.q.stare != "BLOCAT" or self.q.defect == "INITIAL":
            self.q = Cerere("BLOCAT", defect=cauza)
        self.lfm = Latime()
        self.r = None
        return self.q

    def pas(self, i, actiune="", format_lot=None):
        """Un cadru sincron. RESET, ZERO, WIDTH + W, SELECT + lot, START, STOP."""
        try:
            verifica_cadru(i)
            vechi = self.ultim
            if vechi is None or i.t_ms > vechi.t_ms:
                self.ultim = i
            if actiune == "STOP":
                return self.blochez("STOP")
            cere(type(actiune) is str, "COMANDA")
            if vechi is not None:
                cere(i.t_ms - vechi.t_ms == PAS, "CEAS")
            self.poz = tuple(a.mm for a in i.axe)
            self.delta = tuple(p - a.mm for p, a in zip(self.poz, (vechi or i).axe))
            self.oprit = all(a.oprita for a in i.axe) and max(map(abs, self.delta)) <= EPS
            self.t = i.t_ms - self.inceput
            self.s = self.q.stare
            self.presiune(i)
            cere(actiune in ("WIDTH", "SELECT") or format_lot is None, "PARAMETRI")
            if self.s in DURATE:
                cere(not actiune, "COMANDA_IN_REGLAJ")
                cere(i.liber() and self.oprit and i.fixari_ok, "L_INTERDICTIE")
                cere((i.b_mm, i.unghi35, i.p47, i.p49) == self.pozitie_f1, "L_F1_F2")
                return self.reglaj(self.lfm.pas(i))
            if self.s not in ("BLOCAT", "GOL"):
                self.lfm.tine(i)
            if self.s in INACTIVE:
                return self.repaus(i, actiune, format_lot)
            cere(actiune == "", "COMANDA_IN_CICLU")
            cere(self.t <= TERMEN[self.s], "TIMP_" + self.s)
            self.configuratie(i)
            self.miscare(i)
            self.senzori(i, vechi)
            return self.avans(i)
        except Defect as e:
            return self.blochez(str(e))

    def reglaj(self, stare):
        self.q = Cerere(stare, lfm_x=self.lfm.ordin)
        return self.q

    def repaus(self, i, actiune, lot):
        if self.s == "BLOCAT":
            if actiune != "RESET" or not (i.liber() and self.oprit):
                return self.q
            self.lfm.rearmeaza(i.lfm)
            self.reset_memorie()
            return self.trec("GOL")
        cere(i.liber() and self.oprit, "NU_E_GOL")
        if self.s == "GOL":
            if actiune in ("ZERO", "WIDTH"):
                cere(i.fixari_ok, "L_FIXARI")
                self.pozitie_f1 = i.b_mm, i.unghi35, i.p47, i.p49
                return self.reglaj(self.lfm.incepe(i, actiune, lot))
            self.lfm.tine(i)
            if not actiune:
                return self.q
            cere(actiune == "SELECT" and type(lot) is int and lot in RETETE, "SELECTIE")
            self.r = RETETE[lot]
            self.configuratie(i)
            return self.trec("SELECTAT")
        self.configuratie(i)
        if not actiune:
            return self.q
        cere(actiune == "START", "START")
        self.reset_memorie()
        return self.trec("ADMISIE")

    def configuratie(self, i):
        r = self.r
        cere(i.lot_ok, "LOT_NECALIFICAT")
        self.lfm.autorizeaza(r.w)
        cere(
            i.fixari_ok and max(abs(i.xs - r.x_s), abs(i.xd - r.x_d), abs(i.b_mm - r.b_mm)) <= 0.25, "REGLAJ"
        )
        if self.s != "INDEX":
            in_47 = r.dubla and self.s not in DUPA_INDEX
            cere(i.zavor and (i.p47 if in_47 else i.p49), "ZAVOR")
        if self.s not in ("LAMA", "RETRAGERE"):
            cere(i.lama_sus, "LAMA_NERETRASA")

    def presiune(self, i):
        active = [j for j, prezent in (("S", i.pt_s), ("D", i.pt_d), ("J40", i.pt_j40)) if prezent]
        cere(len(active) <= 1 and not (active and i.rest_ok), "PT_CONFLICT")
        if self.q.jet:
            cere(not active or active[0] == self.q.jet, "PT_RAMURA")
            if active:
                self.pt_vazut = True
            else:
                cere(not self.pt_vazut and self.t < REACTIE_PT, "PT_LIPSA")
        elif self.s in ("PAUZA", "ASEZARE", "CAPTURA2"):
            if not active and i.rest_ok:
                self.pt_stins = True
            else:
                cere(
                    not self.pt_stins
                    and self.t < REACTIE_PT
                    and (not active or active[0] == self.jet_anterior),
                    "PT_PERSISTENT",
                )
        else:
            cere(not active and i.rest_ok, "PT_REZIDUAL")

    def miscare(self, i):
        # Vitezele sunt medii pe un pas. O comandă nu dovedește mișcarea.
        franare = {
            "LF_STOP": (1, 1, 0, 0, 0),
            "F1_STOP": (0, 1, 1, 0, 0),
            "FRANA_34": (0, 1, -1, 1, 0),
            "GOLIRE": (0, 0, 0, -1, -1),
        }
        sens = franare.get(self.s, self.q.sensuri)
        if self.s == "IESIRE" and "stop_ab" in self.rep:
            sens = (0, 1, -1, -1, -1)
            cere(i.t_ms - self.rep["stop_ab"] <= 500 or (i.axe[1].oprita and i.axe[2].oprita), "STOP_AB")
        for nom, a, d, direction, cerut in zip(AXE, i.axe, self.delta, sens, self.q.sensuri):
            cere(abs(d) <= (V + TOL_V) * DT + EPS and d * direction >= -EPS, "ENC_" + nom)
            cere(
                (abs(d) <= EPS and a.oprita) or (abs(d) > EPS and not a.oprita and direction), "REPAUS_" + nom
            )
            cere(a.antrenata or (not cerut and a.oprita), "PASIV_" + nom)
            if cerut:
                pornire = self.s in ("ADMISIE", "F1_AVANS", "SENS", "INVERS") and self.t <= 50
                cere(abs(d) > EPS or pornire or self.s == "INDEX", "IMOBIL_" + nom)
                if self.s in ("J40", "LAMA"):
                    cere(abs(d) >= V_CONF * DT, "VITEZA_" + nom)
        # Direcții proiectate local, inclusiv la frânare. Bugete pe pereche/articol.
        for a, b in ((0, 1), (1, 2), (1, 3), (3, 4)):
            if not (sens[a] and sens[b]) or (a == 1 and b == 3 and "stop_ab" in self.rep):
                continue
            abat = abs(self.delta[a] * sens[a] - self.delta[b] * sens[b])
            self.deriva[a, b] = self.deriva.get((a, b), 0.0) + abat
            cere(
                abat <= TOL_V * DT + EPS and self.deriva[a, b] <= TOL_DERIVA + EPS,
                "SINCRON_" + AXE[a] + "_" + AXE[b],
            )

    def drum(self, axa, reper):
        return self.poz[axa] - self.rep[reper]

    def verifica_trecere(self, ochi, permis, distanta, tinta, tol=TOL_MUCHIE):
        """Control pe ambele muchii, cu termen de distanță chiar dacă nu apare nimic."""
        if ochi in self.front or ochi in self.coada:
            cere(permis and abs(distanta - tinta) <= tol, "FEREASTRA_" + ochi)
        else:
            cere(distanta <= tinta + tol, "LIPSA_" + ochi)

    def senzori(self, i, vechi):
        self.front, self.coada = set(), set()
        for k in OCHI:
            if getattr(i, k) != getattr(vechi, k):
                cere(self.treceri[k] < 2, "DUBLU_" + k)
                self.treceri[k] += 1
                (self.front if getattr(i, k) else self.coada).add(k)
        for k, st in zip(
            CONFIRMARI, ("LF_STOP", "PAUZA", "ASEZARE", "ASEZARE", "F1_STOP", "REPER_49", "CAPTURA2")
        ):
            if getattr(i, k) and not getattr(vechi, k):
                cere(self.s == st and k not in self.confirmari, "VECHI_" + k)
                self.confirmari.add(k)
        if not self.r.dubla:
            cere(not (i.p32 or i.pliu2 or i.centru2), "F2_INTERZIS")
        if self.s == "ADMISIE":
            cere(i.gol != i.r17, "OCUPARE_INTRARE")
        elif self.s != "GOLIRE" and self.treceri["aval"] < 2:
            cere(not i.gol, "PIESA_PIERDUTA")
        if self.treceri["aval"] == 0:
            cere(i.liber_aval, "AVAL_OCUPAT")
        if i.aval:
            cere(not i.liber_aval, "AVAL_CONFLICT")
        if "aval" in self.coada:
            cere(not i.liber_aval, "LIBER_PREMATUR")
        self.alimentare(i)
        self.transfer(i)
        self.iesire(i)

    def alimentare(self, i):
        r, s = self.r, self.s
        if "r17" in self.front:
            cere(s == "ADMISIE" and self.delta[0] > 0, "FRONT_R17")
            self.rep["intrare"] = self.poz[0]
        if (s == "LF_AVANS" and self.treceri["r17"] == 1) or "r17" in self.coada:
            d = self.drum(0, "intrare")
            self.verifica_trecere("r17", s == "LF_AVANS", d, r.lungime, 5)
            if "r17" in self.coada:
                self.rep["lungime"] = d
        if s in SUFLARE or i.poz_lf:
            cere(
                i.poz_lf
                and self.oprit
                and abs(i.latime - r.w) <= 5
                and abs(i.y_front - (Y_LF + r.lungime / 2)) <= 5
                and abs(i.y_coada - (Y_LF - r.lungime / 2)) <= 5
                and abs(i.y_front - i.y_coada - self.rep["lungime"]) <= 5,
                "POZ_LF",
            )
        if "pliu_s" in self.confirmari and s in SUFLARE:
            cere(i.pliu_s, "PLIUL_S_PIERDUT")
        if s == "ASEZARE":
            cere(
                all(getattr(i, k) for k in ("pliu_d", "extractie") if k in self.confirmari), "PLIUL_D_PIERDUT"
            )
        cere(not i.extractie or i.pliu_d, "EXTRACTIE")
        if "reluare" not in self.rep:
            cere(not (i.ms or i.md or i.b1 or i.b2), "PREMATUR_LF")
            return
        d = self.drum(1, "reluare")
        for k in ("ms", "md"):
            if self.treceri[k] == 0 or k in self.front:
                self.verifica_trecere(k, s == "F1_AVANS", d, r.front_martor, 40)
            if k in self.coada:
                cere(d >= r.front_martor + r.lungime - 40, "COADA_DEVREME_" + k)
            if "captura" in self.rep and self.drum(1, "captura") >= MARTOR:
                cere(self.treceri[k] == 2 and k not in self.coada, "MARTOR_260_" + k)
        for k, decalaj in B_OCHI.items():
            if self.treceri[k] == 0 or k in self.front:
                self.verifica_trecere(k, s == "F1_AVANS", d, r.front_b(k))
            elif self.treceri[k] == 1 or k in self.coada:
                cere("captura" in self.rep or k not in self.coada, "COADA_" + k)
                if "captura" in self.rep:
                    self.verifica_trecere(k, True, self.drum(1, "captura"), r.lungime / 2 - decalaj)
        if "b2" in self.front:
            cere(i.b1, "ORDINE_B")
            self.rep["b2"] = self.poz[2]
            self.rep["ramas_b"] = self.rep["lungime"] / 2 - B_OCHI["b2"]

    def transfer(self, i):
        s, r = self.s, self.r
        if "canal" in self.front:
            cere(s == "LAMA" and i.lama_jos, "CAPTURA_F1")
            self.rep["captura"] = self.poz[1]
        if "captura" not in self.rep:
            cere(not (i.f1_out or i.contact34 or i.p32), "PREMATUR_F1")
            return
        d = self.drum(1, "captura")
        if (self.treceri["canal"] == 1 or "canal" in self.coada) and "canal" not in self.front:
            self.verifica_trecere("canal", True, d, r.lungime / 2)
        if self.treceri["f1_out"] == 0 or "f1_out" in self.front:
            self.verifica_trecere("f1_out", s == "PREDARE" and i.canal, d, r.canal)
            if "f1_out" in self.front:
                self.rep["iesire_f1"] = self.poz[1]
        elif self.treceri["f1_out"] == 1 or "f1_out" in self.coada:
            self.verifica_trecere(
                "f1_out", s == "IESIRE" and not i.canal, self.drum(1, "iesire_f1"), r.lungime / 2
            )
            if "f1_out" in self.coada:
                self.rep["stop_ab"] = i.t_ms
        if "predare" not in self.rep:
            self.verifica_trecere(
                "contact34",
                s == "PREDARE" and i.f1_out and self.delta[3] * r.sens > 0,
                d,
                r.canal + r.predare,
            )
            if "contact34" in self.front:
                self.rep["predare"] = self.poz[3]
                if not r.dubla:
                    self.rep["iesire"] = self.poz[3]
        elif self.treceri["contact34"] == 1 or "contact34" in self.coada:
            if "iesire" not in self.rep:
                cere(i.contact34, "CONTACT_PIERDUT")
            else:
                self.verifica_trecere("contact34", s == "IESIRE", -self.drum(3, "iesire"), r.lung_finala)
        if r.dubla:
            cere(not i.p32 or "predare" in self.rep, "PREMATUR_32")
            if "predare" in self.rep and "iesire" not in self.rep:
                cere(abs(self.drum(3, "predare") - i.fibra34) <= TOL_POZ, "ALUNECARE_34")
            if "predare" in self.rep and (not self.treceri["p32"] or "p32" in self.front):
                self.verifica_trecere("p32", s in ("PLUS", "FRANA_34"), self.drum(3, "predare"), r.d32)
            if "p32" in self.coada:
                cere(s == "IESIRE" and i.pliu2, "PIERDERE_32")
            if "iesire" in self.rep and (self.treceri["p32"] != 2 or "p32" in self.coada):
                self.verifica_trecere("p32", s == "IESIRE", -self.drum(3, "iesire"), r.lung_finala - D32_49)

    def iesire(self, i):
        r = self.r
        for k, tinta in r.iesire.items():
            if "iesire" not in self.rep:
                cere(not getattr(i, k), "PREMATUR_" + k)
                continue
            if self.treceri[k] == 2 and k not in self.coada:
                continue
            coada = self.treceri[k] > 0 and k not in self.front
            d = -self.drum(3, "iesire")
            self.verifica_trecere(k, self.s == "IESIRE", d, tinta + coada * r.lung_finala)
            if k in self.front:
                self.rep[k] = self.poz[4]
            if k in self.coada:
                cere(abs(-self.drum(4, k) - r.lung_finala) <= TOL_MUCHIE, "LUNGIME_" + k)
        if "e_out" in self.front:
            cere(
                abs(-self.drum(4, "e_in") - (r.iesire["e_out"] - r.iesire["e_in"])) <= TOL_MUCHIE, "DRUM_E50"
            )
        if self.s in ("J40", "CAPTURA2"):
            cere(-self.drum(3, "iesire") <= FEREASTRA_JET, "FEREASTRA_J40")
        if self.s == "IESIRE" and r.dubla and (not self.treceri["p31a"] or "p31a" in self.front):
            cere(i.pliu2, "PLIUL_2_PIERDUT")

    def trec(self, stare):
        if stare != self.s:
            self.inceput = self.ultim.t_ms
        sensuri = OPRITE
        if stare in ("ADMISIE", "LF_AVANS"):
            sensuri = (1, 1, 0, 0, 0)
        elif stare == "F1_AVANS":
            sensuri = (0, 1, 1, 0, 0)
        elif stare in ("SENS", "LAMA", "RETRAGERE", "PREDARE", "PLUS"):
            sensuri = (0, 1, -1, self.r.sens, 0 if self.r.dubla else -1)
        elif stare == "INDEX":
            sensuri = (0, 1, -1, 0, 0)  # urmărire de poziție, nu cerere de viteză
        elif stare in ("INVERS", "J40", "CAPTURA2", "IESIRE"):
            ab = 0 if "stop_ab" in self.rep else 1
            sensuri = (0, ab, -ab, -1, -1)
        jet = {"LF_S": "S", "LF_D": "D", "J40": "J40"}.get(stare, "")
        if jet and self.q.jet != jet:
            cere(self.ultim.rest_ok, "AER_NESTINS")
            if jet == "J40":
                cere(self.r.dubla and not self.j40_dat, "J40_REPETAT")
                self.j40_dat = True
            self.pt_vazut, self.pt_stins, self.jet_anterior = False, False, jet
        lama = {"LAMA": "JOS", "RETRAGERE": "SUS"}.get(stare, "")
        index = stare == "INDEX"
        self.q = Cerere(
            stare,
            sensuri,
            stare == "ADMISIE",
            lama,
            jet,
            index,
            cursa_ab(self.ultim.unghi35) if index else 0.0,
        )
        return self.q

    def avans(self, i):
        s, r, t = self.s, self.r, self.t
        if s == "ADMISIE" and i.r17:
            return self.trec("LF_AVANS")
        if s == "LF_AVANS" and self.drum(0, "intrare") >= r.prag_lf:
            cere(self.treceri["r17"] == 2, "COADA_R17")
            return self.trec("LF_STOP")
        if s == "LF_STOP":
            d = self.drum(0, "intrare")
            cere(d <= r.prag_lf + FRANA + TOL_POZ, "DEPASIRE_LF")
            if self.oprit:
                cere(abs(d - r.prag_lf - FRANA) <= TOL_POZ, "TINTA_LF")
                if i.poz_lf:
                    return self.trec("LF_S")
        if s == "LF_S" and t == S_MS:
            return self.trec("PAUZA")
        if s == "PAUZA" and t >= PAUZA_MS and self.pt_stins and i.pliu_s:
            return self.trec("LF_D")
        if s == "LF_D" and t == D_MS:
            return self.trec("ASEZARE")
        if s == "ASEZARE" and t >= ASEZARE_MS and self.pt_stins and i.pliu_d and i.extractie:
            self.rep["reluare"] = self.poz[1]
            return self.trec("F1_AVANS")
        if s == "F1_AVANS" and "b2" in self.rep and self.drum(2, "b2") >= self.rep["ramas_b"] - FRANA:
            return self.trec("F1_STOP")
        if s == "F1_STOP":
            eroare = self.drum(2, "b2") - self.rep["ramas_b"]
            cere(eroare <= TOL_POZ and (not i.centru1 or self.oprit), "DEPASIRE_F1")
            if self.oprit:
                cere(abs(eroare) <= TOL_POZ and abs(self.drum(1, "reluare") - r.drum_f1) <= 5, "TINTA_F1")
                if i.centru1:
                    self.rep["invers_b"] = self.poz[1]
                    return self.trec("SENS")
        if s == "SENS":
            cere(self.drum(1, "invers_b") <= 12, "PREPLIERE")
            if min(self.delta[1], -self.delta[2], self.delta[3] * r.sens) >= V_CONF * DT:
                return self.trec("LAMA")
        if s == "LAMA":
            cere(not self.jos_vazut or i.lama_jos, "LAMA_OSCILANTA")
            self.jos_vazut |= i.lama_jos
            if i.canal and i.lama_jos:
                return self.trec("RETRAGERE")
        if s == "RETRAGERE" and i.lama_sus:
            return self.trec("PREDARE")
        if s == "PREDARE" and i.contact34:
            cere(self.treceri["ms"] == self.treceri["md"] == 2, "SABLOANE_OCUPATE")
            return self.trec("PLUS" if r.dubla else "IESIRE")
        # Originea este contactul REAL cu 34; nu ieșirea F1 și nici 32.
        if s == "PLUS" and self.drum(3, "predare") >= r.lung_finala - FRANA:
            return self.trec("FRANA_34")
        if s == "FRANA_34":
            eroare = self.drum(3, "predare") - r.lung_finala
            cere(eroare <= TOL_POZ, "DEPASIRE_34")
            if self.oprit:
                cere(abs(eroare) <= TOL_POZ and i.p32 and i.f1_out, "TINTA_34")
                self.rep["index"] = self.poz[1]
                self.unghi = i.unghi35
                self.deblocat = False
                return self.trec("INDEX")
        if s == "INDEX":
            cere(i.unghi35 <= self.unghi + EPS and self.unghi - i.unghi35 <= 5, "SALT_35")
            cere(not i.zavor or self.oprit, "MISCARE_ZAVOR")
            cere(not self.deblocat or not i.p47 or not i.zavor, "REZAVOR_47")
            self.unghi = i.unghi35
            self.deblocat |= not i.zavor
            avans = self.drum(1, "index")
            cere(abs(avans - cursa_ab(i.unghi35)) <= TOL_DERIVA and i.p32 and i.f1_out, "CAMA_35")
            if i.p49 and i.zavor:
                cere(self.deblocat and self.oprit and abs(avans - COMPENSARE) <= TOL_DERIVA, "FINAL_INDEX")
                return self.trec("REPER_49")
        if s == "REPER_49" and i.centru2:
            cere(self.oprit and i.f1_out and i.p32 and i.contact34, "INVERSARE")
            self.rep["iesire"] = self.poz[3]
            return self.trec("INVERS")
        if s == "INVERS" and min(self.delta[1], -self.delta[2], -self.delta[3]) >= V_CONF * DT:
            cere(i.p32 and i.f1_out and 0 < -self.drum(3, "iesire") <= FEREASTRA_JET, "ARM_J40")
            return self.trec("J40")
        if s == "J40" and t == JET_MS:
            return self.trec("CAPTURA2")
        if s == "CAPTURA2" and i.pliu2 and self.pt_stins:
            return self.trec("IESIRE")
        if s == "IESIRE" and "aval" in self.coada:
            cere(
                all(n == (0 if k == "p32" and not r.dubla else 2) for k, n in self.treceri.items())
                and self.j40_dat == r.dubla,
                "EVACUARE_INCOMPLETA",
            )
            return self.trec("GOLIRE")
        if s == "GOLIRE":
            if i.liber() and self.oprit:
                if self.liber_de_la is None:
                    self.liber_de_la = i.t_ms
                if i.t_ms - self.liber_de_la >= CONFIRMARE_MS:
                    self.finalizate += 1
                    self.r = None
                    return self.trec("GOL")
            else:
                self.liber_de_la = None
        return self.trec(s)
