"""Model discret LF-AIR20 pentru studiu. Fără I/O, fără funcții de protecție."""
import csv
from dataclasses import dataclass, fields
from math import isfinite, radians, sin, tan
from pathlib import Path


CENTRU_Y = 770
IESIRE_Y = 2530
LIMITA_TAMBUR = 2460.64
PAS_MS = 10
BARE = ("S500", "D500", "S700", "D700")


def masuri(*valori):
    return all(type(x) in (float, int) and isfinite(x) for x in valori)


def predare_activa(v1, v2, toleranta, motor1, motor2):
    """Contract F1→F2 la contact în sensul transferului. Nicio comandă către module."""
    return (motor1 is True and motor2 is True and masuri(v1, v2, toleranta)
            and min(v1, v2) > 0 and 0 <= abs(v1 - v2) <= toleranta)


def contact_sincron(esantioane, pas_s, toleranta_v, limita_mm):
    """Eșantioane (v1,v2,m1,m2) în mm/s pe întregul contact. Integrare conservatoare."""
    if not masuri(pas_s, toleranta_v, limita_mm) or pas_s<=0 or min(toleranta_v,limita_mm)<0:
        return False
    drum=0.
    vazut=False
    for v1,v2,m1,m2 in esantioane:
        if not predare_activa(v1,v2,toleranta_v,m1,m2):
            return False
        drum+=abs(v1-v2)*pas_s
        if drum>limita_mm+1e-10:
            return False
        vazut=True
    return vazut


@dataclass(frozen=True)
class Timpi:
    """În ms. Exclusiv date de regresie. Fereastra fiecărei aripi se termină cu ON."""
    on: int = 40
    off: int = 20
    total_s: int = 160
    pauza: int = 150
    total_d: int = 220
    asezare: int = 80

    def __post_init__(self):
        if any(type(t) is not int or not 0 < t <= 5000 or t % PAS_MS for t in vars(self).values()):
            raise ValueError("Timp în afara ferestrei simulate sau nealiniat la pas")
        for durata in (self.total_s, self.total_d):
            if (durata + self.off) % (self.on + self.off):
                raise ValueError("Ultimul impuls trebuie să fie complet")


@dataclass(frozen=True)
class Reteta:
    w: int
    lungime: int
    h: int
    g: float
    timpi: Timpi = Timpi()

    def __post_init__(self):
        if (type(self.w) is not int or self.w not in (500, 700)
                or {500: 900, 700: 1400}[self.w] != self.lungime
                or self.h not in (3, 5, 8) or not masuri(self.g)
                or not 0 < self.g < self.w or not isinstance(self.timpi, Timpi)):
            raise ValueError("Rețetă invalidă")

    @property
    def sabloane(self):
        return (700 - self.g / 2, 700 + self.g / 2)

    @property
    def front(self):
        return CENTRU_Y + self.lungime / 2


def citeste_retete():
    cale = Path(__file__).resolve().parents[2] / "R39" / "Retete.csv"
    with cale.open(encoding="utf-8-sig", newline="") as fisier:
        rezultat = {}
        for rand in csv.DictReader(fisier, delimiter=";"):
            w, l, h = (int(rand[k]) for k in ("W", "L", "h"))
            if w not in (500, 700):
                continue
            r = Reteta(w, l, h, float(rand["g"]))
            if (float(rand["capat_aval"]) != r.front
                    or float(rand["capat_amonte"]) != r.front - l or (w, h) in rezultat):
                raise ValueError("Conflict cu rețetele R39")
            rezultat[w, h] = r
    return rezultat


@dataclass(frozen=True)
class Citire:
    """Un instantaneu coerent. Permisiunile absente blochează ciclul."""
    ms: int
    encoder: float
    permis_extern: bool = False
    presiune_ok: bool = False
    aval_liber: bool = False
    presiune_rest_ok: bool = False
    preluare_activa: bool = False
    oprita: bool = False
    blocaj: bool = False
    al_doilea: bool = False
    intrare: bool = False
    ocupat: bool = False
    iesire: bool = False
    blocare_sabloane: bool = False
    xs: float = None
    xd: float = None
    clasa_h: int = None
    latime: float = None
    dx: float = None
    rotatie: float = None
    front: float = None
    coada: float = None
    aripi_in_camp: bool = False
    stanga_ok: bool = False
    pachet_ok: bool = False
    liber_extragere: bool = False
    gabarit_ok: bool = False
    cuta_estetica: bool = False
    jeturi_masurate: tuple = None

    def gol(self):
        return (self.oprita and not (self.ocupat or self.intrare or self.iesire
                or self.stanga_ok or self.pachet_ok or self.liber_extragere or self.gabarit_ok))


@dataclass(frozen=True)
class Comanda:
    stare: str
    banda: bool = False
    jet: str = ""
    motiv: str = ""


class Secventa:
    def __init__(self):
        self.q = Comanda("BLOCAT", motiv="Inițializare")
        self.reteta = None
        self.ultim = None
        self.finalizate = 0
        self.p2 = 0

    def _trec(self, stare, jet="", motiv=""):
        if stare != self.q.stare:
            self.since = self.ultim.ms
        self.q = Comanda(stare, stare in ("ADMISIE", "AVANS", "EVACUARE"), jet, motiv)
        return self.q

    def defect(self, motiv):
        self.reteta = None
        return self._trec("BLOCAT", motiv=motiv)

    def pozitie(self, i):
        r = self.reteta
        if not masuri(i.front, i.coada, i.latime, i.dx, i.rotatie) or abs(i.rotatie) >= 90:
            return False
        unghi = radians(i.rotatie)
        lung = i.front - i.coada
        margine = i.latime / 2 * abs(sin(unghi))
        # ±20 mm se evaluează prin măsurarea aripilor și a rezultatului, fără veto estetic.
        return (i.aripi_in_camp and abs(lung - r.lungime) <= 5 and abs((i.front + i.coada) / 2 - CENTRU_Y) <= 10
                and abs(i.front - (i.encoder - self.reper)) <= 2
                and abs(i.coada - (i.encoder - self.reper - self.lung_encoder)) <= 2
                and abs(i.latime - r.w) <= 5
                and abs(i.dx) + lung / 2 * abs(tan(unghi)) + r.g / 2 < i.latime / 2
                and i.coada - margine >= r.front - r.lungime - 40
                and i.front + margine <= r.front + 40)

    def pas(self, i, actiune="", reteta=None):
        """Acțiunile sunt evenimente distincte. Un pas corespunde la PAS_MS."""
        vechi, self.ultim = self.ultim, i
        stare = self.q.stare
        if (type(i.ms) is not int or not masuri(i.encoder)
                or any(type(getattr(i, f.name)) is not bool for f in fields(i) if f.type is bool)
                or vechi and (type(vechi.ms) is not int or i.ms - vechi.ms != PAS_MS
                              or not masuri(vechi.encoder))):
            return self.defect("Citire sau ceas invalid")
        if not i.permis_extern or not i.presiune_ok or i.blocaj or i.al_doilea:
            return self.defect("Permisiune pierdută, blocaj sau articol suplimentar")
        asteptat = (self.q.jet,) if self.q.jet else ()
        if i.jeturi_masurate != asteptat:
            return self.defect("Jet lipsă, neașteptat sau persistent")
        delta = i.encoder - vechi.encoder if vechi else 0
        if stare not in ("S", "D", "PAUZA", "VERIFICARE") and not i.presiune_rest_ok:
            return self.defect("Presiune reziduală neconfirmată")
        if stare == "BLOCAT":
            if actiune == "RESET" and reteta is None and i.gol() and not delta:
                return self._trec("GOL")
            return self.q
        if delta < 0 or delta > 20 or (delta and i.oprita):
            return self.defect("Encoder inconsistent")
        if actiune == "SELECT" and stare == "GOL" and i.gol() and isinstance(reteta, Reteta):
            self.reteta = reteta
            return self.q
        if reteta is not None or actiune and (actiune != "START" or stare != "GOL"):
            return self.defect("Acțiune sau schimb de rețetă nepermis")
        if stare == "GOL" and not i.gol():
            return self.defect("Zona nu este goală și oprită")
        if stare == "GOL" and not actiune:
            return self.q
        r = self.reteta
        if (not r or not i.aval_liber or not i.blocare_sabloane or i.clasa_h != r.h
                or not masuri(i.xs, i.xd)
                or max(abs(a - b) for a, b in zip((i.xs, i.xd), r.sabloane)) > 0.25):
            return self.defect("Rețetă, șabloane sau rezervare aval neconfirmate")
        if stare == "GOL":
            return self._trec("ADMISIE")
        t = i.ms - self.since
        if t > 5000 or (stare in ("FRANARE", "ELIBERARE") and t > 500):
            return self.defect("Timp depășit")
        if stare not in ("EVACUARE", "ELIBERARE") and i.iesire:
            return self.defect("Ieșire ocupată prematur")
        if stare in ("ADMISIE", "AVANS", "FRANARE", "S") and i.stanga_ok:
            return self.defect("Confirmare stânga prematură")
        if stare not in ("VERIFICARE", "EVACUARE", "ELIBERARE") and (i.pachet_ok or i.liber_extragere or i.gabarit_ok):
            return self.defect("Confirmare pachet prematură")
        if stare == "ADMISIE":
            if i.ocupat != i.intrare:
                return self.defect("Intrare necorelată")
            if i.intrare:
                self.reper, self.lung_encoder = i.encoder, None
                return self._trec("AVANS")
            return self.q
        if stare == "EVACUARE":
            if i.intrare or not (i.ocupat or self.iesire_vazuta):
                return self.defect("Intrare nouă sau pachet pierdut")
            y = i.encoder - self.reper
            if y >= LIMITA_TAMBUR-20 and not i.preluare_activa:
                return self.defect("Transfer LF lipsă preluare activă")
            if not self.iesire_vazuta and (y > IESIRE_Y+20 or i.iesire and y < IESIRE_Y-20):
                return self.defect("Front la ieșire necorelat cu encoderul")
            self.iesire_vazuta |= i.iesire
            coada = y - self.lung_encoder
            if coada > IESIRE_Y+20 or self.iesire_vazuta and not i.iesire and coada < IESIRE_Y-20:
                return self.defect("Coadă la ieșire necorelată cu encoderul")
            if self.iesire_vazuta and not i.iesire:
                if i.ocupat:
                    return self.defect("Coada nu a eliberat LF")
                return self._trec("ELIBERARE")
            return self.q
        if stare == "ELIBERARE":
            if i.intrare or i.iesire or i.ocupat:
                return self.defect("Zonă reocupată")
            if i.gol():
                self.finalizate += 1
                self.p2 += int(self.cuta_la_verificare)
                return self._trec("GOL")
            return self.q
        if not i.ocupat:
            return self.defect("Articol pierdut")
        if stare == "AVANS":
            drum = i.encoder - self.reper
            if not i.intrare and self.lung_encoder is None:
                self.lung_encoder = drum
            if (self.lung_encoder is not None and (i.intrare or abs(self.lung_encoder-r.lungime) > 5)
                    or drum > r.lungime + 5 and self.lung_encoder is None):
                return self.defect("Lungime sau front suplimentar")
            if drum >= r.front - 20:
                return self._trec("FRANARE")
            return self.q
        if i.intrare:
            return self.defect("Intrare ocupată în timpul pliului")
        if stare == "FRANARE" and not i.oprita:
            return self.q
        if not i.oprita or delta or not self.pozitie(i):
            return self.defect("Poziție sau oprire neconfirmată")
        if stare == "FRANARE":
            return self._trec("S", f"S{r.w}")
        p = r.timpi
        if stare in ("D", "VERIFICARE") and not i.stanga_ok:
            return self.defect("Primul pliu desfăcut")
        if stare in ("S", "D"):
            total = p.total_s if stare == "S" else p.total_d
            if t >= total:
                return self._trec("PAUZA" if stare == "S" else "VERIFICARE")
            return self._trec(stare, f"{stare}{r.w}" if t % (p.on + p.off) < p.on else "")
        if ((stare == "PAUZA" and t >= p.pauza) or (stare == "VERIFICARE" and t >= p.asezare)) and not i.presiune_rest_ok:
            return self.defect("Presiune reziduală după suflare")
        if stare == "PAUZA" and t >= p.pauza:
            if not i.stanga_ok:
                return self.defect("Primul pliu neconfirmat")
            return self._trec("D", f"D{r.w}")
        if stare == "VERIFICARE" and t >= p.asezare:
            if not i.pachet_ok or not i.liber_extragere:
                return self.defect("P0 Pachet neconfirmat sau prins")
            if not i.gabarit_ok:
                return self.defect("P1 Pachet în afara gabaritului")
            self.cuta_la_verificare = i.cuta_estetica
            self.iesire_vazuta = False
            return self._trec("EVACUARE")
        return self.q
