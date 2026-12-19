"""Automat de regresie K36. Primește numai dicționare în memorie. Nu conține interfețe de teren."""

from math import isfinite, ceil
from k36 import (
    DT,
    F1,
    LAND,
    INDEX,
    LF,
    OUT,
    PE,
    Y0,
    Z0,
    Z2,
    ZC,
    LEN,
    Speeds,
    frames,
    plan,
    rollers,
    stop,
    travel,
    widths,
    take_up,
)

IDLE_FALSE = (
    "intrare",
    "patinaS",
    "patinaD",
    "punte",
    "canal",
    "contact",
    "iesire",
    "aval55",
    "R31",
    "R32",
    "jos",
    "U",
    "priza",
    "pliu_s",
    "pliu_d",
    "mijloc",
    "fereastra",
    "depus",
)


class Alarm(Exception):
    pass


def need(test, code):
    if not test:
        raise Alarm(code)


def number(t):
    return type(t) in (int, float) and isfinite(t) and abs(t) < 1e9


def prerequisites(s, empty=False):
    for k in ("putere", "siguranta", "protectii", "aer", "aval", "variatoare", "unic", "date"):
        need(s.get(k) is True, "LIPSA_" + k.upper())
    if empty:
        need(all(s.get(k) is False for k in IDLE_FALSE) and s["jet"] is None, "MARTOR_VECHI")
        for k in ("gol", "oprit", "sus", "B_deschis", "fara_jet", "frana", "traversare"):
            need(s.get(k) is True, "GOL_" + k.upper())


def xread(s):
    a, b, u = s["xs"], s["xd"], s["u"]
    need(all(map(number, (a, b, u))), "X_NUMAR")
    need(s.get("limite_ok") is True and 606.8 < a < 643.2 and 756.8 < b < 793.2, "X_LIMITA")
    need(max(abs(625 - a - u), abs(b - 775 - u)) <= 0.15, "X_DECALAJ")
    return u


def xhold(s, w):
    u = xread(s)
    a, b, _ = widths(w)
    need(s.get("frana") is True and s.get("cuplu") is False, "X_FRANA")
    need(s.get("varfuri") is True and s.get("traversare") is True, "X_PROBE")
    need(abs(625 - a - u) <= 0.05 and abs(s["xs"] - a) <= 0.25 and abs(s["xd"] - b) <= 0.25, "X_DERIVA")


def adjust(u0, w):
    """Pași discreți la 10 ms pentru reglaj în gol. None=ZERO, apropiere dinspre închis."""
    points = ([-1, 0] if u0 > -0.5 else [0]) if w is None else [625 - widths(w)[0]]
    move = any(abs(x - u0) > 1e-7 for x in points)
    t = 0

    def mark(dt, name, u, brake, torque):
        nonlocal t
        t += dt
        return t, name, u, brake, torque

    yield mark(0.01, "REVOCARE", u0, True, False)
    if move:
        yield mark(0.04, "CUPLU", u0, True, True)
        yield mark(0.06, "DEBLOCARE", u0, False, True)
        for end in points:
            d = abs(end - u0)
            T = travel(d, 5, 50)
            if T > 8:
                raise Alarm("X_TERMEN")
            n = ceil(T / DT - 1e-9)
            r = min(0.1, T / 2)
            for i in range(1, n + 1):
                ti = i * T / n
                s = (
                    0.5 * ti**2 / r
                    if ti < r
                    else T - r - 0.5 * (T - ti) ** 2 / r if ti > T - r else ti - r / 2
                )
                u = u0 + 0.05 * round((end - u0) * s / (T - r) / 0.05)
                name = ("ZERO" if end == 0 else "RETRAGE") if w is None else "LATIME"
                yield mark(DT, name, u, False, True)
            u0 = end
        yield mark(0.06, "BLOCARE", u0, True, True)
        yield mark(0.04, "DECUPLARE", u0, True, False)
    for _ in range(20):
        yield mark(DT, "STABIL", u0, True, False)
    yield mark(0.65, "PROBA", u0, True, False)


class PLC:
    def __init__(self, near=0, speeds=Speeds()):
        self.near, self.speeds = near, speeds
        self.mode = "BLOCAT"
        self.reason = ""
        self.count = 0
        self.ref = False
        self.width = self.lot = self.request = None
        self.t = 0.0
        self.setup = 0.0
        self.history = []
        self.events = []
        self.edges = {}

    def hmi(self):
        return dict(
            mod=self.mode,
            alarma=self.reason,
            t_s=round(self.t, 5),
            latime=self.width,
            lot=self.lot.w if self.lot else None,
            articole=self.count,
            zero=self.ref,
            cerere=self.request,
            validare_fizica=False,
        )

    def trip(self, code):
        if not self.reason:
            self.reason = code
        self.mode = "BLOCAT"
        self.ref = False
        self.width = self.lot = self.request = None
        return False

    def press(self, cmd, s, arg=None):
        """Eveniment HMI singular; niciun front ținut nu se memorează pentru reluare."""
        try:
            if cmd == "STOP":
                return self.trip("STOP")
            need(cmd in ("RESET", "ZERO", "WIDTH", "SELECT", "START"), "COMANDA")
            need(self.mode in ("BLOCAT", "GOL", "SELECTAT"), "OCUPAT")
            prerequisites(s, True)
            u = xread(s)
            need(s.get("cuplu") is False, "CUPLU_REZIDUAL")
            if cmd == "RESET":
                need(arg is None and self.mode == "BLOCAT", "RESET_REFUZAT")
                self.mode = "GOL"
                self.reason = ""
                self.t = 0.0
                return True
            need(self.mode != "BLOCAT", "RESET_NECESAR")
            if cmd in ("ZERO", "WIDTH"):
                need(self.mode == "GOL", "X_OCUPAT")
                if cmd == "WIDTH":
                    need(self.ref and type(arg) is int and 500 <= arg <= 700, "X_RETETA")
                    xhold(s, self.width if self.width is not None else 600)
                else:
                    need(arg is None, "ZERO_PARAM")
                    self.ref = False
                self.target = arg
                self.width = None
                self.mode = "REGLAJ"
                self.motion = iter(adjust(u, arg))
                self.seen_zero_low = self.seen_zero = False
                self.xnext = next(self.motion)
                self.request = {"X": self.xnext[1]}
                return True
            need(self.ref and self.width in LEN, "X_NEVALID")
            xhold(s, self.width)
            need(s.get("lot_ok") is True, "LOT_NECALIFICAT")
            if cmd == "SELECT":
                need(self.mode == "GOL" and arg.w == self.width and not arg.screen()["respins"], "LOT")
                self.model = plan(arg, self.near, self.speeds)
                self.lot = arg
                self.mode = "SELECTAT"
                return True
            need(self.mode == "SELECTAT" and arg is None, "SELECT_NECESAR")
            self.t = 0.0
            self.edges = {}
            self.events = []
            self.history = []
            self.index0 = self.reverse0 = self.entry0 = None
            self.j40 = False
            self.released = False
            self.scans = 0
            self.stream = iter(frames(self.model))
            self.next = next(self.stream)
            self.issue()
            return True
        except Alarm as ex:
            return self.trip(str(ex))
        except (ValueError, TypeError, KeyError, AttributeError):
            return self.trip("CADRU_COMANDA")

    def issue(self):
        f, t, q, v = self.next
        self.mode = f["phase"]
        # Cereri abstracte, fără cablare sau țintă rigidă de strângere.
        self.request = {
            "v_ABC": [round(v[k], 4) for k in "ABC"],
            "jet": f["jet"],
            "lama": round(v["z"], 4),
            "B": (
                "efort_limitat"
                if self.mode
                in (
                    "PREPRINDERE",
                    "DOVADA",
                    "RETRAGERE",
                    "URMARIRE",
                    "PRINS",
                    "COBORARE",
                    "DIRECT",
                    "INDEX",
                    "FRANA_INDEX",
                    "ZERO_C",
                    "INVERSARE",
                    "JET",
                    "PRELUARE",
                )
                else "urmarire_sau_deschidere"
            ),
        }

    def scan(self, s):
        if self.mode == "BLOCAT":
            return False
        try:
            prerequisites(s)
            if self.mode == "REGLAJ":
                self.setup_tick(s)
            elif self.mode in ("GOL", "SELECTAT"):
                prerequisites(s, True)
                if self.ref:
                    xhold(s, self.width if self.width is not None else 600)
            else:
                self.cycle_tick(s)
            return True
        except Alarm as ex:
            return self.trip(str(ex))
        except (ValueError, TypeError, KeyError, AttributeError):
            return self.trip("CADRU_INVALID")

    def setup_tick(self, s):
        need(all(s.get(k) is False for k in IDLE_FALSE) and s["jet"] is None, "X_TRASEU_OCUPAT")
        for k in ("gol", "oprit", "sus", "B_deschis", "fara_jet", "traversare"):
            need(s.get(k) is True, "REGLAJ_" + k.upper())
        t, name, u, brake, torque = self.xnext
        need(number(s["t"]) and abs(s["t"] - t) < 1e-7, "X_TIMP")
        need(s["frana"] is brake and s["cuplu"] is torque, "X_SECV_ARM")
        need(abs(xread(s) - u) < 0.051, "X_URMARIRE")
        if name == "ZERO":
            if u < -0.15:
                need(not s["ref_s"] and not s["ref_d"], "X_ZERO_VECHI")
                self.seen_zero_low = True
            if abs(u) < 0.026:
                need(self.seen_zero_low and s["ref_s"] and s["ref_d"], "X_ZERO_LIPSA")
                self.seen_zero = True
        if name == "REVOCARE":
            need(s["varfuri"] is False, "X_PROBE_VECHI")
        if name == "PROBA":
            need(self.target is not None or self.seen_zero, "X_ZERO_LIPSA")
            xhold(s, 600 if self.target is None else self.target)
            self.ref = True
            self.width = self.target
            self.mode = "GOL"
            self.request = None
            self.setup += t
        else:
            self.xnext = next(self.motion)
            self.request = {"X": self.xnext[1]}

    def beam(self, name, signal, x, begin, end, slack=7):
        """Front și coadă, în ordine, în ferestre pe encoder, cu scadențe chiar la nivel inert."""
        need(type(signal) is bool, "TIP_" + name)
        n = self.edges.get(name, 0)
        if signal and n == 0:
            need(abs(x - begin) <= slack, "FRONT_" + name)
            self.events.append((self.t, name, "front", x))
            n = 1
        elif not signal and n == 1:
            need(abs(x - end) <= slack, "COADA_" + name)
            self.events.append((self.t, name, "coada", x))
            n = 2
        elif signal and n == 2:
            raise Alarm("DUBLU_" + name)
        if n == 0:
            need(x <= begin + slack, "LIPSA_" + name)
        if n == 1:
            need(x <= end + slack, "BLOCAJ_" + name)
        self.edges[name] = n
        return n

    def cycle_tick(self, s):
        f, t, q, v = self.next
        need(number(s["t"]) and abs(s["t"] - t) < 1e-7 and self.t < t, "TIMP")
        self.t = t
        self.scans += 1
        xhold(s, self.width)
        need(s.get("lot_ok") is True, "LOT_NECALIFICAT")
        name = self.mode
        last = t == f["t1"]
        dt = t - f["t0"]
        for x in ("A", "B", "C", "z", "b", "b_d", "force"):
            need(number(s[x]), "NUMAR_" + x)
        for x in "ABC":
            need(
                number(s["v" + x]) and abs(s["v" + x] - v[x]) < 5 and abs(s[x] - q[x]) < 2,
                "URMARIRE_" + x,
            )
        need(
            abs(s["z"] - q["z"]) < 1 and s["sus"] == (s["z"] >= 1009.9) and s["jos"] == (s["z"] <= 870.1),
            "LAMA",
        )
        need(-1e-6 <= s["b"] <= 24 and abs(s["b"] - s["b_d"]) <= 0.45, "B_INCLINARE")
        need(-1e-6 <= s["force"] <= 1.0, "SUPRASARCINA_B")
        need(abs(s["b"] - q["b"]) <= 1.5, "B_CURSA")
        need(s["z"] >= 950 or s["b"] <= 15 - self.lot.t3 - self.lot.seam + 0.5, "B_LAMA")
        need(s["tractiune"] is True, "ALUNECARE")
        need(s["jet"] in (None, "S", "D", "J40"), "JET_NEVALID")
        if dt >= 0.03 - 1e-8 or last:
            need(s["jet"] == f["jet"], "PRESIUNE_JET")
        if f["jet"] in ("S", "D"):
            need(all(abs(s["v" + x]) <= 1 for x in "ABC"), "LF_IN_MISCARE")
        if s["jet"] == "J40":
            need(self.width == 700 and name in ("JET", "PRELUARE"), "J40_INTERZIS")
        # Numai ramura precedentă poate să mai prezinte presiune reziduală în tranziție.
        if s["jet"] in ("S", "D"):
            anterior = self.model["phases"][len(self.history) - 1]["jet"] if self.history else None
            need(s["jet"] in (anterior, f["jet"]), "PRESIUNE_JET")
        W, L = self.width, self.lot.length
        E = self.lot.screen()
        y31, y32 = rollers(E["final"], E["g_F1"])
        d31, d32 = LAND - y31, y32 - LAND
        pack = L / 2 if W == 500 else L / 4
        A = s["A"]
        draw = A - (F1 + L / 2 - Y0)
        d = take_up(self.lot.t3 + self.lot.seam)
        p = draw * (80 / d) if draw < d else draw + 80 - d
        # Măsurarea și ferestrele de poziție sunt independente de butonul de rețetă.
        e0 = self.edges.get("intrare", 0)
        e = self.beam("intrare", s["intrare"], A, PE - Y0, PE - Y0 + L)
        if e == 1 and e0 == 0:
            self.entry0 = A
        if e == 2 and e0 == 1:
            self.measured = A - self.entry0
            need(abs(self.measured - L) < 7, "LUNGIME")
        for side in ("S", "D"):
            self.beam("patina" + side, s["patina" + side], A, 2020 - Y0, 2020 - Y0 + L)
        self.beam("punte", s["punte"], A, 2900 - Y0, F1 + L / 2 - Y0 + L / 2 - 90)
        self.beam("canal", s["canal"], p, Z0 - Z2, Z0 - Z2 + L / 2)
        if not s["canal"] and self.edges["canal"] == 2:
            self.released = True
        if self.index0 is None:
            need(p <= Z0 - ZC + 3, "NU_ATERIZEAZA")
            if s["contact"]:
                need(abs(p - 400) <= 2 and name == "COBORARE", "CONTACT_FALS")
                self.index0 = s["C"]
                if W == 500:
                    self.reverse0 = s["C"]
        r = 0 if self.reverse0 is None else self.reverse0 - s["C"]
        i = (
            0
            if self.index0 is None or W == 500
            else (s["C"] if self.reverse0 is None else self.reverse0) - self.index0
        )
        if W == 500:
            need(s["vC"] <= 1 and not s["R32"] and f["jet"] != "J40", "F2_INTERZIS")
        else:
            self.beam("R32", s["R32"], i + r, d32, 700 - d32)
        if self.index0 is None:
            need(not s["contact"], "CONTACT_AVANS")
        else:
            self.beam("contact", s["contact"], i + r, 0, L / 2)
        for key, d in (("R31", d31), ("iesire", LAND - OUT[0]), ("aval55", LAND - OUT[1])):
            self.beam(key, s[key], r, d, d + pack, 8)
        if name == "ALIMENTARE" and last:
            need(e == 2 and abs(A - self.entry0 - (LF + L / 2 - PE)) < 7, "POZ_LF")
        if name == "CONFIRMA_LF":
            need(s["centruLF"] is True and s["latime_ok"] is True, "CENTRU_LF")
        if name == "PAUZA" and last:
            need(s["pliu_s"] is True, "PLIERE_S")
        if name == "ASEZARE" and last:
            need(s["pliu_s"] and s["pliu_d"], "PLIERE_D")
        if name == "CENTRARE":
            need(
                all(self.edges[x] == 2 for x in ("patinaS", "patinaD")) and self.edges["punte"] == 1,
                "IESIRE_LF",
            )
            need(s["centruF1"] and s["b"] <= 0.25 and abs(draw) <= 2, "CENTRU_F1")
        if name == "INSERTIE" and last:
            need(s["jos"] and s["U"], "F1_BUCLA")
        if name == "PREPRINDERE":
            need(s["U"] and s["jos"], "F1_BUCLA")
        if name in ("APROPIERE", "CENTRARE"):
            need(not s["U"] and not s["priza"], "PRIZA_VECHE")
        if name in ("DOVADA", "RETRAGERE", "URMARIRE", "PRINS"):
            need(s["U"] and s["priza"] and 0.4 <= s["force"] <= 1.0, "LIPSA_PRIZA")
        if name == "DOVADA":
            need(s["jos"] and s["role_sus"], "PRESOARE_F1")
        if name == "PRINS":
            need(s["sus"] and abs(34 - s["b"] - E["g_F1"]) < 1, "ROST_REAL")
        if (
            name
            in ("COBORARE", "DIRECT", "INDEX", "FRANA_INDEX", "ZERO_C", "INVERSARE", "JET", "PRELUARE")
            and not self.released
        ):
            need(s["priza"] and 0.4 <= s["force"] <= 1.0, "PIERDERE_TRACTIUNE")
        if name == "COBORARE" and last:
            need(self.index0 is not None, "CONTACT_LIPSA")
        if name == "INDEX" and last:
            target = INDEX - stop(self.speeds.nip, self.speeds.acc, self.speeds.tau)
            need(abs(i - target) <= 2, "FRANA_TARZIE")
        if name in ("FRANA_INDEX", "ZERO_C") and last:
            need(abs(i - 350) <= 2 and s["R32"] and s["canal"] and s["mijloc"], "INDEX_GRESIT")
            need(max(abs(s["v" + k]) for k in "ABC") < 1 and s["oprit"], "ZERO_C")
            if name == "ZERO_C":
                self.reverse0 = s["C"]
        if name == "INVERSARE" and last:
            need(
                0 < r < 6 and s["vC"] < 0 and s["vA"] > 0 and s["vB"] < 0 and s["R32"] and s["fereastra"],
                "J40_FEREASTRA",
            )
            need(not self.j40, "J40_DUBLU")
            self.j40 = True
        if s["jet"] == "J40":
            need(self.j40 and r < 25, "J40_PIERDUT")
        if name == "JET":
            need(self.j40 and r < 25 and s["canal"] and s["R32"] and s["fereastra"], "J40_PIERDUT")
        if name in ("DIRECT", "PRELUARE") and last:
            need(s["R31"] and self.released, "FARA_PRELUARE")
        if name == "ELIBEREAZA" and last:
            need(self.edges["contact"] == 2 and s["depus"] and s["R31"], "COADA_IN_AER")
        if name == "EVACUARE" and last:
            need(self.edges["aval55"] == 2, "RECEPTOR")
        if last:
            self.history.append((name, t, self.scans, i, r, round(s["force"], 3), s["jet"]))
            if name == "GOLIRE":
                need(
                    s["oprit"] and s["gol"] and s["sus"] and s["B_deschis"] and s["fara_jet"], "NU_E_GOL"
                )
                need(
                    all(n == 2 for n in self.edges.values()) and self.j40 == (W == 700),
                    "SEMNAL_INCOMPLET",
                )
                self.count += 1
                self.mode = "GOL"
                self.lot = self.request = None
                return
        self.next = next(self.stream)
        self.issue()
