"""Primul exemplar. Model offline cu un singur prosop, fără adaptor de utilaj."""
from dataclasses import dataclass, fields
from math import isfinite


FORMATE = {500: 900, 700: 1400, 900: 1800}
V = 100  # mm/s


def numere(*valori):
    return all(type(x) in (int, float) and isfinite(x) for x in valori)


@dataclass(frozen=True)
class Masura:
    latime: float
    lungime: float
    deplasare: float
    unghi: float

    def acceptata(self, w, dupa):
        return (numere(*vars(self).values()) and self.lungime == FORMATE[w]
                and abs(self.latime-w) <= 5 and abs(self.deplasare) <= (5 if dupa else 20)
                and abs(self.unghi) <= (.25 if dupa else 1))


@dataclass(frozen=True)
class Simulare:
    """Praguri obligatorii furnizate de scenariul sintetic, fără valori de utilaj."""
    dt_max: float
    termen: float
    stabil: float
    eroare_mm: float
    front_mm: float

    def __post_init__(self):
        if (not numere(*vars(self).values()) or min(vars(self).values()) <= 0
                or not self.stabil < self.termen or self.dt_max*V > self.front_mm):
            raise ValueError("Praguri sintetice incompatibile")


@dataclass(frozen=True)
class Citire:
    t: float
    format_blocat: int
    e_f1: float
    e34: float
    v34: float
    masura: Masura | None = None
    masurat_din_nou: bool = False
    start: bool = False
    stop: bool = False
    permisie: bool = False
    presiune: bool = False
    senzori: bool = False
    aval: bool = False
    o_piesa: bool = False
    reglat: bool = False
    amonte_oprit: bool = False
    sincron: bool = False
    liber: bool = False
    lf_centrat: bool = False
    stanga: str = "?"
    dreapta: str = "?"
    lama: str = "?"
    reper_f1: bool = False
    rost: bool = False
    iesire_f1: bool = False
    p31: bool = False
    p50: bool = False


@dataclass(frozen=True)
class Cerere:
    """Numai intenții simbolice. Vitezele sunt pe suprafețele de transport."""
    lf: str = ""
    lama: str = ""
    v28_29: int = 0
    va: int = 0
    vb: int = 0
    v34: int = 0
    tinta_f1: float | None = None
    gata: bool = False


# Fiecare lamă parcurge PARK → READY → FOLD → READY → PARK.
# O singură lamă poate plia. Pozițiile se confirmă pentru formatul blocat.
LF = (("PREGATIRE", "READY", "READY"),
      ("STANGA", "FOLD", "READY"), ("RETRAG_S", "READY", "READY"),
      ("DREAPTA", "READY", "FOLD"), ("RETRAG_D", "READY", "READY"),
      ("PARCARE", "PARK", "PARK"))
BOOL = tuple(f.name for f in fields(Citire) if f.type is bool)


class Ciclu:
    def __init__(self, latime, simulare):
        if latime not in FORMATE or not isinstance(simulare, Simulare):
            raise ValueError("Format sau simulare lipsă")
        self.w, self.g = latime, simulare
        self.jumatate = FORMATE[latime]/2
        self.faza = "BLOCAT"
        self.ultim = self.eroare = self.zero = self.tinta = None
        self.fronturi = {}
        self.cozi = set()
        self.k = 0

    def defect(self, mesaj):
        self.eroare = self.faza + " · " + mesaj
        self.faza = "DEFECT"
        return Cerere()

    def trec(self, faza, i):
        self.faza, self.inceput = faza, i.t

    def pas(self, i):
        if self.faza == "DEFECT":
            return Cerere()
        p, g = self.ultim, self.g
        if (not numere(i.t,i.e34,i.v34,i.e_f1)
                or any(type(getattr(i,n)) is not bool for n in BOOL)
                or not all((i.permisie,i.presiune,i.senzori,i.aval,i.reglat))
                or i.stop or i.format_blocat != self.w or not -V <= i.v34 <= 0):
            return self.defect("Permisii, format, valori sau sens")
        if p:
            dt = i.t-p.t
            if not 0 < dt <= g.dt_max:
                return self.defect("Citire întârziată sau repetată")
            delta = i.e34-p.e34
            if (delta > g.eroare_mm or abs(delta-dt*(i.v34+p.v34)/2) > g.eroare_mm
                    or (p.v34 == i.v34 == -V and delta >= 0)):
                return self.defect("Encoder 34 incoerent")
            if self.faza not in ("ASTEPT", "GATA") and i.t-self.inceput > g.termen:
                return self.defect("Timp depășit")
        self.ultim = i
        if i.o_piesa and i.liber:
            return self.defect("Linie liberă și piesă prezente simultan")
        if i.start and self.faza != "ASTEPT":
            return self.defect("Start menținut sau repetat")
        iesire = self.faza == "EVACUARE"
        if not iesire and (i.iesire_f1 or i.p31 or i.p50):
            return self.defect("Traseu ocupat în afara evacuării")
        if self.faza not in ("EVACUARE","OPRIRE") and i.v34 != 0:
            return self.defect("34 trebuie să stea")
        if self.faza not in ("COBOR","RIDIC","EVACUARE") and i.rost:
            return self.defect("Rost ocupat")
        if self.faza not in ("COBOR","RIDIC") and i.lama != "SUS":
            return self.defect("Lama F1 nu este retrasă")
        if self.faza not in ("LF",) and (i.stanga,i.dreapta) != ("PARK","PARK"):
            return self.defect("Lamele LF nu sunt parcate")
        if self.faza not in ("ALIMENTARE","TRANSFER","EVACUARE") and not i.amonte_oprit:
            return self.defect("Mișcare amonte")
        if self.faza in ("BLOCAT","ASTEPT","RECENTRARE","ALIMENTARE","LF") and i.reper_f1:
            return self.defect("Front F1 prematur")
        if self.faza == "BLOCAT":
            if i.start or not i.liber:
                return self.defect("La inițializare se cer traseu liber și Start eliberat")
            self.trec("ASTEPT",i)
            return Cerere()
        if self.faza == "ASTEPT" and not i.start:
            return Cerere()
        if self.faza in ("ASTEPT","RECENTRARE"):
            if self.faza == "RECENTRARE" and not i.masurat_din_nou:
                if not i.o_piesa or i.lf_centrat:
                    return self.defect("Piesă pierdută sau avans prematur")
                return Cerere()
            if (not i.o_piesa or not isinstance(i.masura,Masura)
                    or not i.masura.acceptata(self.w,self.faza=="RECENTRARE")):
                return self.defect("Încărcare sau recentrare neacceptată")
            if self.faza == "ASTEPT":
                self.trec("RECENTRARE",i)
                return Cerere()
            if i.lf_centrat:
                return self.defect("LF ocupat")
            self.trec("ALIMENTARE",i)
            return Cerere(v28_29=V)
        if self.faza not in ("OPRIRE","GATA") and not i.o_piesa:
            return self.defect("Piesă pierdută sau suplimentară")
        if self.faza == "ALIMENTARE":
            if not i.lf_centrat:
                return Cerere(v28_29=V)
            if not i.amonte_oprit:
                return Cerere()
            self.trec("LF",i)
            return Cerere(lf=LF[0][0])
        if self.faza == "LF":
            nom, s, d = LF[self.k]
            prev = LF[self.k-1][1:] if self.k else ("PARK","PARK")
            for x,a,b in zip((i.stanga,i.dreapta),prev,(s,d)):
                if not i.lf_centrat or x not in ((a,b,"CURSA") if a != b else (a,)):
                    return self.defect("Poziții LF incompatibile")
            if (i.stanga,i.dreapta) != (s,d):
                return Cerere(lf=nom)
            self.k += 1
            if self.k < len(LF):
                self.trec("LF",i)
                return Cerere(lf=LF[self.k][0])
            self.trec("TRANSFER",i)
            return Cerere(v28_29=V,va=V,vb=V)
        if self.faza == "TRANSFER":
            if not i.sincron:
                return self.defect("A/B și LF nesincronizate")
            if self.tinta is None and i.reper_f1:
                self.tinta = i.e_f1+self.jumatate
            if self.tinta is None:
                return Cerere(v28_29=V,va=V,vb=V)
            if (not i.reper_f1 or i.e_f1 > self.tinta+g.eroare_mm
                    or not -g.eroare_mm <= i.e_f1-p.e_f1 <= V*dt+g.eroare_mm):
                return self.defect("Poziționare F1")
            if not i.amonte_oprit or abs(i.e_f1-self.tinta)>g.eroare_mm:
                return Cerere(tinta_f1=self.tinta)
            self.trec("COBOR",i)
            return Cerere(lama="JOS")
        if self.faza in ("COBOR","RIDIC"):
            if i.lama not in ("SUS","JOS","CURSA") or abs(i.e_f1-self.tinta)>g.eroare_mm:
                return self.defect("Mișcare sau reper F1 neconfirmat")
            if self.faza == "COBOR":
                if i.lama != "JOS" or not i.rost:
                    return Cerere(lama="JOS")
                self.trec("RIDIC",i)
            if not i.rost:
                return self.defect("Captură pierdută")
            if i.lama != "SUS":
                return Cerere(lama="SUS")
            self.trec("EVACUARE",i)
            return Cerere(va=V,vb=-V,v34=-V)
        if iesire:
            if not i.sincron:
                return self.defect("Predare nesincronizată")
            ochi = ("iesire_f1","p31","p50")
            for j,nume in enumerate(ochi):
                activ = getattr(i,nume)
                if activ and nume not in self.fronturi:
                    if i.v34 >= 0 or (j and (ochi[j-1] not in self.fronturi
                                          or self.fronturi[ochi[j-1]] <= i.e34)):
                        return self.defect("Front fără mișcare sau neordonat")
                    self.fronturi[nume] = i.e34
                if nume not in self.fronturi:
                    continue
                e = self.fronturi[nume]-i.e34-self.jumatate
                if activ and (nume in self.cozi or e > g.front_mm):
                    return self.defect("Reapariție sau senzor blocat")
                if not activ and nume not in self.cozi:
                    if abs(e)>g.front_mm or (j and ochi[j-1] not in self.cozi):
                        return self.defect("Lungime ori ordine cozi")
                    self.cozi.add(nume)
            if "p50" in self.cozi:
                if i.rost or i.reper_f1:
                    return self.defect("F1 ocupat după evacuare")
                self.trec("OPRIRE",i)
                return Cerere()
            trag = 0 if "iesire_f1" in self.cozi else V
            return Cerere(va=trag,vb=-trag,v34=-V)
        if not i.liber or i.reper_f1 or i.start or i.o_piesa:
            return self.defect("Eliberare incompletă sau repornire")
        if i.v34:
            self.zero = None
        elif self.zero is None:
            self.zero = i
        elif abs(i.e34-self.zero.e34) > g.eroare_mm:
            return self.defect("Derivă la oprire")
        elif i.t-self.zero.t >= g.stabil:
            self.faza = "GATA"
        return Cerere(gata=self.faza=="GATA")
