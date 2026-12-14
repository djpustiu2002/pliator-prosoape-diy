"""Model offline R36. Fără adaptor de utilaj, cu indexare 35 simulată, fără comenzi de siguranță."""

from dataclasses import dataclass, replace
from enum import Enum, auto
from math import isfinite

import F1_secventa as f1


FORMATS = {500: 900, 700: 1400, 900: 1800, 1000: 2000}


def braking(speed, acceleration, latency):
    """mm/s, mm/s², s -> s până la oprire, mm de la cererea de frânare."""
    if not all(map(isfinite, (speed, acceleration, latency))) or min(speed, latency) < 0 or acceleration <= 0:
        raise ValueError("Parametri de frânare invalizi")
    return latency + speed / acceleration, speed * latency + speed**2 / (2 * acceleration)


@dataclass(frozen=True)
class Recipe:
    width: int
    length: int
    speed: float

    def __post_init__(self):
        if self.width not in FORMATS or FORMATS[self.width] != self.length or self.speed not in (180, 250, 300):
            raise ValueError("Format sau viteză în afara studiului R36")

    @property
    def direction(self):
        return -1 if self.width == 500 else 1

    @property
    def final_mm(self):
        return self.length / (2 if self.direction < 0 else 4)


class HandoffF1(f1.CycleF1):
    """Păstrează F1 R35. Convertește viteza măsurată în convenția de intrare F1."""

    def __init__(self, recipe):
        super().__init__(recipe)
        if recipe.length_mm not in FORMATS.values():
            raise ValueError("Lungime F1 în afara studiului")

    def tick(self, i):
        double = self.recipe.length_mm != 900
        if self.stage == f1.Stage.FAULT:
            return f1.Commands()
        if self.stage != f1.Stage.COMPLETE and (i.start or self.stage != f1.Stage.IDLE):
            expected = f1.F1Mode.TRACK_34 if double else f1.F1Mode.RECEIVE
            yielding = double and self.stage == f1.Stage.DISCHARGE and i.handoff_mode == f1.F1Mode.YIELD
            if not yielding and (i.handoff_mode != expected or self.release_requested):
                return self._fail("Mod de predare F1 incompatibil")
            if i.release_applied and not (yielding and self.release_requested):
                return self._fail("Confirmare de cedare F1 prematură")
        # F1 A/B trag în rost la modulul vitezei de preluare. În YIELD
        # nu urmează viteza benzii care se îndreaptă deja spre 31.
        return super().tick(replace(i, receiver_speed_mm_s=(-1 if double else 1) * i.receiver_speed_mm_s))


@dataclass(frozen=True)
class Fixture:
    """Exclusiv date de simulare. Distanțe de encoder, în mm de la reperul fazei."""
    mouth31: float
    output50: float
    eye32: float
    jet_window: float
    jet_seconds: float
    acceleration: float
    latency: float
    fall_correction: float = 0
    slip_correction: float = 0
    tolerance: float = 2
    edge_tolerance: float = 10
    min_motion: float = 40
    stop_speed: float = 4
    timeout: float = 24

    def validate(self, r):
        if (not all(map(isfinite, vars(self).values()))
                or not 0 <= self.stop_speed < self.min_motion <= r.speed
                or min(self.timeout, self.tolerance, self.edge_tolerance) <= 0
                or self.mouth31 <= self.edge_tolerance
                or self.output50 - self.mouth31 <= 2 * self.edge_tolerance
                or 2 * self.edge_tolerance >= r.final_mm):
            raise ValueError("Reperi sau praguri invalide")
        _, reserve = braking(r.speed, self.acceleration, self.latency)
        if r.direction > 0 and (
                not 0 < self.jet_window < self.mouth31 - self.edge_tolerance
                or self.jet_seconds <= 0 or self.eye32 <= self.edge_tolerance
                or self.travel(r) <= max(reserve, self.eye32 + self.edge_tolerance) + self.tolerance):
            raise ValueError("Fereastră J40, senzor sau cursă de frânare imposibilă")

    def travel(self, r):
        return r.length / 4 + self.fall_correction + self.slip_correction


class Stage(Enum):
    IDLE = auto()
    RECEIVE = auto()
    POSITION = auto()
    YIELD = auto()
    INDEX = auto()
    REVERSE = auto()
    EXIT = auto()
    COMPLETE = auto()
    FAULT = auto()


@dataclass(frozen=True)
class Inputs:
    time: float
    encoder: float
    speed: float
    start: bool = False
    permission: bool = False
    pressure_ok: bool = False
    free50: bool = False  # accept aval distinct de la fotocelula 50
    route35_locked: bool = False
    pose35: int | None = None
    compensator37_ok: bool = False
    press_travel_ok: bool = False
    tracking_ready: bool = False
    release_ready: bool = False
    f1_exit: bool = False
    tail_clear: bool = False
    eye32: bool = False
    middle_eye: bool = False
    mouth31: bool = False
    output50: bool = False


@dataclass(frozen=True)
class Commands:
    speed: float = 0
    target: float | None = None
    brake_at: float | None = None
    jet40: bool = False
    request49: bool = False
    mode: f1.F1Mode | None = None
    receiver_ready: bool = False
    admit_f1: bool = False
    done: bool = False


class Cycle34:
    def __init__(self, recipe, *, simulation=None):
        self.r = recipe
        self.g = simulation
        if simulation is not None:
            simulation.validate(recipe)
        self.stage = Stage.IDLE
        self.error = self.last = self.jet_start = None
        self.admitted = self.tail = self.seen32 = self.left32 = False
        self.edges = {"mouth31": 0, "output50": 0}

    def enter(self, stage, i):
        self.stage, self.since = stage, i.time

    def fail(self, reason):
        self.error, self.stage = reason, Stage.FAULT
        return Commands()

    def tick(self, i):
        if self.stage in (Stage.COMPLETE, Stage.FAULT):
            return Commands(done=self.stage == Stage.COMPLETE)
        r, g = self.r, self.g
        double = r.direction > 0
        if g is None:
            return self.fail("Hardware blocat. Lipsesc validarea traseului și calibrarea pe banc")
        if (not all(map(isfinite, (i.time, i.encoder, i.speed)))
                or (self.last and i.time <= self.last.time)):
            return self.fail("Măsurare invalidă")
        stopped = abs(i.speed) <= g.stop_speed
        if self.stage == Stage.IDLE:
            if not i.start:
                return Commands()
            if not stopped or any((i.f1_exit, i.tail_clear, i.eye32, i.middle_eye, i.mouth31, i.output50)):
                return self.fail("Traseu ocupat sau în mișcare la pornire")
            self.enter(Stage.RECEIVE, i)
        if not all((i.permission, i.pressure_ok, i.free50,
                    i.compensator37_ok, i.press_travel_ok)):
            return self.fail("Permisie, presiune, aval sau traseu mecanic pierdut")
        if self.stage != Stage.INDEX:
            expected35 = 47 if double and self.stage in (Stage.RECEIVE, Stage.POSITION, Stage.YIELD) else 49
            if not i.route35_locked or i.pose35 != expected35:
                return self.fail("Poziție 35 incorectă sau neconfirmată")
        elif i.pose35 not in (47,49,None) or (i.pose35 is None and i.route35_locked):
            return self.fail("Senzori 35 contradictorii")
        if i.time - self.since > g.timeout:
            return self.fail("Timp depășit în " + self.stage.name)
        direction = -1 if self.stage in (Stage.REVERSE, Stage.EXIT) else r.direction
        if i.speed * direction < -g.stop_speed:
            return self.fail("Sens 34 incorect")
        if self.last:
            delta = direction * (i.encoder - self.last.encoder)
            if delta < -g.tolerance or (delta <= 0 and min(direction * i.speed, direction * self.last.speed) >= g.min_motion):
                return self.fail("Encoder 34 blocat sau în sens opus")
        self.last = i
        if self.stage not in (Stage.YIELD, Stage.INDEX, Stage.REVERSE, Stage.EXIT) and i.release_ready:
            return self.fail("Cedare F1 înainte de cerere")
        if self.stage != Stage.EXIT and (i.mouth31 or i.output50):
            return self.fail("31 sau 50 ocupat prematur")
        if not double and (i.eye32 or i.middle_eye or i.release_ready):
            return self.fail("Rețeta directă a intrat în F2")
        if i.f1_exit and i.tail_clear:
            return self.fail("Confirmări F1 contradictorii")
        if self.stage == Stage.RECEIVE:
            ready = r.direction * i.speed >= g.min_motion and (not double or i.tracking_ready)
            if i.eye32 or i.middle_eye or i.tail_clear or (self.admitted and not ready):
                return self.fail("Predare F1 neconfirmată")
            if not i.f1_exit:
                self.admitted = ready
                return Commands(speed=r.direction * r.speed, admit_f1=ready, receiver_ready=ready,
                                mode=f1.F1Mode.TRACK_34 if double else f1.F1Mode.RECEIVE)
            if not self.admitted:
                return self.fail("Sosire F1 fără rezervare")
            self.origin = i.encoder
            self.enter(Stage.POSITION if double else Stage.EXIT, i)

        if self.stage in (Stage.POSITION, Stage.YIELD, Stage.INDEX):
            if not i.f1_exit or i.tail_clear:
                return self.fail("Coada a părăsit F1 prea devreme")
            target = self.origin + g.travel(r)
            remaining = target - i.encoder
            travel = i.encoder - self.origin
            if remaining < -g.tolerance:
                return self.fail("Depășire mijloc")
            if not self.seen32:
                if i.eye32 and abs(travel - g.eye32) <= g.edge_tolerance:
                    self.seen32 = True
                elif i.eye32 or travel > g.eye32 + g.edge_tolerance:
                    return self.fail("Reper 32 absent sau deplasat")
            elif not i.eye32:
                return self.fail("Pierdere sub 32")
            if i.middle_eye and abs(remaining) > g.tolerance:
                return self.fail("Reper optic mijloc în dezacord cu encoderul")
            hold = Commands(mode=f1.F1Mode.YIELD, receiver_ready=True)
            if self.stage == Stage.POSITION:
                if not i.tracking_ready:
                    return self.fail("Urmărire F1 pierdută")
                if remaining + g.tolerance < braking(i.speed if i.speed > 0 else 0, g.acceleration, 0)[1]:
                    return self.fail("Frânare insuficientă la viteza măsurată")
                if not stopped or abs(remaining) > g.tolerance:
                    reserve = braking(r.speed, g.acceleration, g.latency)[1]
                    return Commands(target=target, brake_at=target - reserve,
                                    mode=f1.F1Mode.TRACK_34, receiver_ready=True)
                self.enter(Stage.YIELD, i)
            if not stopped or abs(remaining) > g.tolerance or not i.middle_eye:
                return self.fail("Oprire la mijloc neconfirmată")
            if self.stage == Stage.YIELD:
                if not i.release_ready:
                    return hold
                self.enter(Stage.INDEX, i)
                return replace(hold, request49=True)
            if not i.release_ready:
                return self.fail("Cedare F1 pierdută la indexare")
            if i.pose35 != 49 or not i.route35_locked:
                return replace(hold, request49=True)
            self.origin = i.encoder
            self.enter(Stage.REVERSE, i)
            return replace(hold, speed=-r.speed)

        if self.tail and not i.tail_clear:
            return self.fail("Coada a reapărut în F1")
        self.tail = i.tail_clear
        if double:
            if not (self.tail or i.release_ready):
                return self.fail("Cedare F1 pierdută")
            if self.left32 and i.eye32:
                return self.fail("Reapariție la 32")
            self.left32 |= not i.eye32
        travel = self.origin - i.encoder
        outgoing = Commands(speed=-r.speed, receiver_ready=not self.tail,
                            mode=None if self.tail else (f1.F1Mode.YIELD if double else f1.F1Mode.RECEIVE))
        if self.stage == Stage.REVERSE:
            if travel > g.jet_window or self.tail or not i.f1_exit or not i.eye32:
                return self.fail("Fereastra de inversare J40 pierdută")
            if -i.speed < g.min_motion or travel <= 0:
                return outgoing
            self.jet_start = i.time
            self.enter(Stage.EXIT, i)
        if -i.speed < g.min_motion:
            return self.fail("Mișcare spre 31 pierdută")
        jet = double and i.time - self.jet_start < g.jet_seconds
        if jet and travel > g.jet_window:
            return self.fail("Impuls J40 în afara ferestrei")
        for name, position in (("mouth31", g.mouth31), ("output50", g.output50)):
            edge = self.edges[name]
            active = getattr(i, name)
            expected = position + (r.final_mm if edge == 1 else 0)
            if active != (edge == 1):
                if edge == 2 or abs(travel - expected) > g.edge_tolerance:
                    return self.fail("Front optic incorect " + name)
                self.edges[name] += 1
            elif edge < 2 and travel > expected + g.edge_tolerance:
                return self.fail("Front optic absent " + name)
        if self.edges["output50"] == 2:
            if self.edges["mouth31"] != 2 or not self.tail or i.eye32 or i.middle_eye:
                return self.fail("Eliberare incompletă după evacuare")
            self.enter(Stage.COMPLETE, i)
            return Commands(done=True)
        return replace(outgoing, jet40=jet)
