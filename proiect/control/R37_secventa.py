"""Studiu offline R37. Nicio interfață electrică sau funcție de siguranță."""

from dataclasses import dataclass
from enum import Enum
from functools import lru_cache
from math import cos, isfinite, radians, sin
from pathlib import Path
import json

import R36_secventa as base
from R36_secventa import FORMATS, Recipe, HandoffF1, braking, f1


# Secvența de transport și convențiile de sens rămân cele din R36.
Stage = Enum("Stage", [s.name for s in base.Stage] + ["EVACUATED", "STOPPED"])


def measured(*values):
    return all(type(x) in (float, int) and isfinite(x) for x in values)


@lru_cache(maxsize=1)
def geometry():
    """Secțiunile din calculul geometric R37 constituie sursa comună."""
    data = json.loads((Path(__file__).resolve().parents[1] / "docs/R37_Margini.json").read_text("utf-8-sig"))
    z = data["Z_local_mm"]
    if (data["revizie"] != "R37" or abs(z["banda_laterala"] - z["centru"] - 45) > 1e-8
            or data["X_benzi_mm"] != [[478, 503], [897, 922]]):
        raise ValueError("Geometria nu corespunde rampelor fixe H45")
    return data["sectiuni"]


def blade_positions(recipe):
    """X pe stânga, simetrie față de X700. PARK, READY, FOLD."""
    s = geometry()[str(recipe.width)]
    return (s["intrare"]["S"]["X_varf_mm"], s["pregatire"]["S"]["X_varf_mm"],
            700 + recipe.width/6 - 4)


@dataclass(frozen=True)
class Textile:
    width: float
    length: float
    offset: float
    yaw: float
    hem: float

    def reserve(self, recipe):
        """Minim pe ambele flancuri, la intrare și în pregătire, în mm."""
        a = radians(self.yaw)
        span = self.width*cos(a)/2 - recipe.width/6 - self.length*abs(sin(a))/2
        s = geometry()[str(recipe.width)]
        return min(span + sign*self.offset - s[phase][side]["drum_mm"]
                   for side, sign in (("S", -1), ("D", 1)) for phase in ("intrare", "pregatire"))

    def admitted(self, recipe):
        if not measured(*vars(self).values()):
            return False
        # Lungimi nominale din studiul R36. Toleranța longitudinală rămâne de stabilit.
        dx, angle = (5, .25) if recipe.width == 500 else (20, 1)
        return (self.length == recipe.length and abs(self.width-recipe.width) <= 5
                and abs(self.offset) <= dx and abs(self.yaw) <= angle
                and 0 < self.hem <= 8 and self.reserve(recipe) >= 25)


class MechanicalLF:
    """Rampe fixe H45. Poziții țintă X ale vârfurilor, fără comandă de jet."""

    def __init__(self, recipe, textile):
        self.recipe = recipe
        park, ready, fold = blade_positions(recipe)
        self.park = (park, 1400-park)
        self.steps = (
            ("PREPARE", (ready, 1400-ready)),
            ("LEFT", (fold, 1400-ready)),
            ("RETURN_LEFT", (ready, 1400-ready)),
            ("RIGHT", (ready, 1400-fold)),
            ("RETURN_RIGHT", (ready, 1400-ready)),
            ("PARK", self.park))
        self.stage = "IDLE" if isinstance(textile, Textile) and textile.admitted(recipe) else "FAULT"
        self.last = None
        self.index = -1

    def tick(self, time, x_left, x_right, *, belt_stopped, jet_off, template_locked, position_ok):
        """Un apel inițial explicit cu piesa parcată. Toleranță de probă ±0,5 mm."""
        if self.stage in ("FAULT", "COMPLETE"):
            return None
        if (not measured(time, x_left, x_right)
                or not all(v is True for v in (belt_stopped, jet_off, template_locked, position_ok))
                or self.last is not None and (time <= self.last or time-self.since > 2)):
            self.stage = "FAULT"
            return None
        self.last = time
        prev = self.park if self.index <= 0 else self.steps[self.index-1][1]
        goal = self.park if self.index < 0 else self.steps[self.index][1]
        for x, a, b in zip((x_left, x_right), prev, goal):
            if not min(a,b)-.5 <= x <= max(a,b)+.5:
                self.stage = "FAULT"
                return None
        if max(abs(x_left-goal[0]), abs(x_right-goal[1])) <= .5:
            self.index += 1
            self.since = time
            if self.index == len(self.steps):
                self.stage = "COMPLETE"
                return None
            self.stage = self.steps[self.index][0]
        return self.steps[self.index][1]


@dataclass(frozen=True)
class Fixture(base.Fixture):
    """Praguri sintetice de regresie, de înlocuit numai după măsurători."""
    max_dt: float = .025
    encoder_error_mm: float = .25
    speed_error: float = 3
    stop_timeout: float = 1.0
    dwell: float = .12
    index_timeout: float = 1.2
    error37_mm: float = 1
    residual_limit_n: float = 2
    fixed49: bool = False

    def validate(self, r):
        super().validate(r)
        if (type(self.fixed49) is not bool
                or min(self.max_dt, self.encoder_error_mm, self.speed_error, self.dwell,
                self.index_timeout, self.error37_mm, self.residual_limit_n) <= 0
                or self.stop_timeout <= self.dwell + braking(r.speed, self.acceleration, self.latency)[0]
                or self.max_dt * r.speed >= self.edge_tolerance
                or (r.direction > 0 and self.max_dt >= self.jet_seconds)):
            raise ValueError("Praguri de supraveghere incompatibile")


@dataclass(frozen=True)
class Inputs(base.Inputs):
    mechanical_lf_done: bool = False
    lowered32: bool = False  # caseta virtuală coborâtă cu 46 mm
    sensors_ok: bool = False
    blade_up: bool = False
    hold_ok: bool = False  # contact textil independent în timpul indexării
    fraction35: float | None = None  # 0 la 47, 1 la 49
    error37_mm: float | None = None  # abatere față de curba de compensare
    residual_a_n: float | None = None
    residual_b_n: float | None = None


Commands = base.Commands
BOOL_INPUTS = tuple(k for k, v in vars(Inputs(0, 0, 0)).items() if type(v) is bool)


class _Fixed49(base.Cycle34):
    """Ipoteza 32 coborâtă. Fără indexare. Evacuarea comună rămâne cea din R36."""

    def tick(self, i):
        s = base.Stage
        if self.r.direction < 0 or self.stage in (s.REVERSE, s.EXIT, s.FAULT, s.COMPLETE):
            return super().tick(i)
        r, g = self.r, self.g
        if not (i.permission and i.pressure_ok and i.free50 and i.compensator37_ok
                and i.press_travel_ok and i.route35_locked and i.pose35 == 49):
            return self.fail("Interblocare pierdută la recepție în 49")
        if self.stage == s.IDLE:
            if not i.start or i.speed != 0 or i.f1_exit:
                return self.fail("Pornire incorectă în 49")
            self.enter(s.RECEIVE, i)
        if (i.mouth31 or i.output50 or i.tail_clear or i.speed < -g.stop_speed
                or i.time-self.since > g.timeout or self.stage != s.YIELD and i.release_ready):
            return self.fail("Timp, sens sau semnale incompatibile la recepție în 49")
        if self.last and min(i.speed, self.last.speed) >= g.min_motion and i.encoder <= self.last.encoder:
            return self.fail("Encoder blocat la avans în 49")
        self.last = i
        if self.stage == s.RECEIVE:
            ready = i.tracking_ready and i.speed >= g.min_motion
            if (i.eye32 or i.middle_eye or self.admitted and not ready
                    or i.f1_exit and not self.admitted):
                return self.fail("Predare F1 incorectă în 49")
            if not i.f1_exit:
                self.admitted = ready
                return Commands(speed=r.speed, mode=f1.F1Mode.TRACK_34,
                                admit_f1=ready, receiver_ready=ready)
            self.origin = i.encoder
            self.enter(s.POSITION, i)
        travel = i.encoder-self.origin
        target = self.origin+g.travel(r)
        remaining = target-i.encoder
        if not i.f1_exit or remaining < -g.tolerance or i.middle_eye and abs(remaining) > g.tolerance:
            return self.fail("Poziție sau reper F1 incoerent în 49")
        if i.eye32:
            if not self.seen32 and abs(travel-g.eye32) > g.edge_tolerance:
                return self.fail("Apariție 32 în afara ferestrei")
            self.seen32 = True
        elif self.seen32 or travel > g.eye32+g.edge_tolerance:
            return self.fail("Reper 32 pierdut în 49")
        if self.stage == s.POSITION:
            if not i.tracking_ready or remaining+g.tolerance < max(0,i.speed)**2/(2*g.acceleration):
                return self.fail("Urmărire sau frânare neconfirmată în 49")
            if abs(remaining) > g.tolerance or i.speed != 0:
                reserve = braking(r.speed, g.acceleration, g.latency)[1]
                return Commands(target=target, brake_at=target-reserve,
                                mode=f1.F1Mode.TRACK_34, receiver_ready=True)
            self.enter(s.YIELD, i)
        if not i.middle_eye or abs(remaining) > g.tolerance or i.speed != 0:
            return self.fail("Oprire la mijloc pierdută în 49")
        if not i.release_ready:
            return Commands(mode=f1.F1Mode.YIELD, receiver_ready=True)
        self.origin = i.encoder
        self.enter(s.REVERSE, i)
        return Commands(speed=-r.speed, mode=f1.F1Mode.YIELD, receiver_ready=True)


class Cycle34:
    """O singură piesă. O instanță terminată nu poate comanda o nouă mișcare."""

    def __init__(self, recipe, *, simulation=None):
        self.r, self.g = recipe, simulation
        route = _Fixed49 if isinstance(simulation, Fixture) and simulation.fixed49 else base.Cycle34
        self._route = route(recipe, simulation=simulation)
        self.stage = Stage.IDLE
        self.error = self.last = self.zero = self.exit = None
        self.integral_error = 0.0
        self.index_seen = False
        self.middle_encoder = None

    def fail(self, reason):
        self.stage, self.error = Stage.FAULT, reason
        return Commands()

    def tick(self, i):
        if self.stage == Stage.FAULT:
            return Commands()
        g, p = self.g, self.last
        if not isinstance(g, Fixture):
            return self.fail("Lipsește configurația de simulare R37")
        if self.stage == Stage.IDLE and i.start is False:
            return Commands()
        if self.stage == Stage.IDLE and i.mechanical_lf_done is not True:
            return self.fail("Pliere mecanică H45 neconfirmată")
        if (not measured(i.time, i.encoder, i.speed, i.fraction35, i.error37_mm)
                or any(type(getattr(i, k)) is not bool for k in BOOL_INPUTS)
                or not i.sensors_ok):
            return self.fail("Semnal absent sau invalid")
        if abs(i.speed) > self.r.speed + g.speed_error:
            return self.fail("Supraviteză 34")
        if g.fixed49 != i.lowered32 or g.fixed49 and (i.pose35 != 49 or not i.route35_locked):
            return self.fail("Caseta 32 incompatibilă sau poziție 49 fixă deblocată")
        if self.stage in (Stage.IDLE, Stage.YIELD, Stage.INDEX) and i.speed != 0:
            return self.fail("Mișcare în fază staționară")
        if (self.stage in (Stage.YIELD, Stage.INDEX)
                and abs(i.encoder-self.middle_encoder) > g.encoder_error_mm):
            return self.fail("Derivă 34 în timpul cedării sau indexării")
        if p:
            dt = i.time - p.time
            if not 0 < dt <= g.max_dt:
                return self.fail("Interval de eșantionare invalid")
            if abs(i.speed - p.speed) > g.acceleration * dt + g.speed_error:
                return self.fail("Salt de viteză 34")
            error = i.encoder - p.encoder - dt * (p.speed + i.speed) / 2
            # Acumulare semnată cu bandă de incertitudine pentru vitezometru.
            drift = self.integral_error + error
            self.integral_error = drift - max(-g.speed_error * dt, min(drift, g.speed_error * dt))
            if max(abs(error), abs(self.integral_error)) > g.encoder_error_mm:
                return self.fail("Dezacord encoder, viteză și timp")
        if (not 0 <= i.fraction35 <= 1 or abs(i.error37_mm) > g.error37_mm
                or (i.pose35 == 47 and i.fraction35 > .01)
                or (i.pose35 == 49 and i.fraction35 < .99)):
            return self.fail("Dezacord feedback 35/37")
        if self.stage == Stage.INDEX:
            if (i.time - self._route.since > g.index_timeout or i.fraction35 < p.fraction35
                    or (i.pose35 == 49 and not self.index_seen)):
                return self.fail("Indexare expirată, inversă sau fără trecere măsurată")
            self.index_seen |= i.pose35 is None and .01 < i.fraction35 < .99
        if (i.f1_exit or self._route.admitted and self.stage != Stage.RECEIVE) and not i.blade_up:
            return self.fail("Lama F1 neretrasă la predare")
        if i.release_ready and (not measured(i.residual_a_n, i.residual_b_n)
                                or max(abs(i.residual_a_n), abs(i.residual_b_n)) > g.residual_limit_n):
            return self.fail("Cedare F1 fără confirmarea forțelor reziduale")
        if self.stage in (Stage.REVERSE, Stage.EXIT) and not (i.f1_exit or i.tail_clear):
            return self.fail("S-a pierdut reperul cozii F1")
        if self.stage in (Stage.REVERSE, Stage.EXIT):
            travel = self._route.origin - i.encoder
            if (i.tail_clear and travel < self.r.final_mm-g.edge_tolerance
                    or not i.tail_clear and travel > self.r.final_mm+g.edge_tolerance):
                return self.fail("Eliberarea cozii F1 în afara ferestrei")
        if self.r.direction > 0 and self.stage in (Stage.REVERSE, Stage.EXIT):
            clear32 = g.travel(self.r) - g.eye32
            if (not i.eye32 and travel < clear32-g.edge_tolerance
                    or i.eye32 and travel > clear32+g.edge_tolerance):
                return self.fail("Eliberarea lui 32 în afara ferestrei")
            if travel <= g.tolerance and not i.middle_eye or travel > g.edge_tolerance and i.middle_eye:
                return self.fail("Reper de mijloc pierdut sau blocat la inversare")
        self.last = i
        if self.exit:
            return self._stop(i)

        cmd = self._route.tick(i)
        if self.stage == Stage.POSITION and self._route.stage == base.Stage.YIELD:
            if i.speed != 0:
                return self.fail("Cedare solicitată înainte de oprirea la mijloc")
            self.middle_encoder = i.encoder
        if (self.stage in (Stage.YIELD, Stage.INDEX) or self._route.stage == base.Stage.YIELD) and not i.hold_ok:
            return self.fail("Menținere textil neconfirmată")
        self.stage = Stage[self._route.stage.name]
        if self.stage == Stage.FAULT:
            return self.fail(self._route.error)
        if cmd.done:
            self.exit = i
            self.stage = Stage.EVACUATED
            return Commands()
        return cmd

    def _stop(self, i):
        g = self.g
        if (not all((i.permission, i.pressure_ok, i.free50, i.route35_locked, i.pose35 == 49,
                     i.compensator37_ok, i.press_travel_ok, i.tail_clear))
                or any((i.start, i.f1_exit, i.mouth31, i.output50, i.eye32, i.middle_eye))):
            return self.fail("Interblocare pierdută după evacuare")
        if i.speed > g.stop_speed:
            return self.fail("Sens invers la oprire")
        distance = self.exit.encoder - i.encoder
        if not -g.encoder_error_mm <= distance <= braking(-self.exit.speed, g.acceleration, g.latency)[1] + g.tolerance:
            return self.fail("Distanță de oprire depășită")
        if self.stage == Stage.EVACUATED:
            if i.time - self.exit.time > g.stop_timeout:
                return self.fail("Oprire neconfirmată în timp")
            if i.speed != 0:
                self.zero = None
            elif not self.zero:
                self.zero = i
            elif abs(i.encoder - self.zero.encoder) > g.encoder_error_mm:
                self.zero = i
            elif i.time - self.zero.time >= g.dwell:
                self.stage = Stage.STOPPED
            return Commands()
        if i.speed != 0 or abs(i.encoder - self.zero.encoder) > g.encoder_error_mm:
            return self.fail("Repunere în mișcare după oprire")
        self.stage = Stage.COMPLETE
        return Commands(done=True)


@dataclass(frozen=True)
class LFInputs:
    time: float
    start: bool = False
    pressure_ok: bool = False
    bypass_locked: bool = False
    guide_locked: bool = False
    blades_home: bool = False
    belt_stopped: bool = False
    center_held: bool = False
    left_set: bool = False
    right_set: bool = False


class AirLF:
    """Banc W500 separat. O ieșire simbolică unică exclude suprapunerea jeturilor."""

    def __init__(self, recipe, *, pulse_s, timeout_s):
        if recipe.width != 500 or not measured(pulse_s, timeout_s) or not 0 < pulse_s < timeout_s:
            raise ValueError("Rețetă LF pneumatică invalidă")
        self.pulse, self.timeout = pulse_s, timeout_s
        self.stage, self.last = "IDLE", None

    def tick(self, i):
        if self.stage == "FAULT":
            return None
        if self.stage == "IDLE" and i.start is False:
            return None
        if (not measured(i.time) or self.last is not None and not 0 < i.time - self.last <= self.pulse
                or any(type(v) is not bool for k, v in vars(i).items() if k != "time")
                or not all((i.pressure_ok, i.bypass_locked, i.guide_locked,
                            i.blades_home, i.belt_stopped, i.center_held))):
            self.stage = "FAULT"
            return None
        self.last = i.time
        if self.stage == "IDLE":
            self.stage, self.since = "LEFT", i.time
        elapsed = i.time - self.since
        if ((self.stage != "COMPLETE" and elapsed > self.timeout)
                or (self.stage in ("RIGHT", "COMPLETE") and not i.left_set)
                or (self.stage == "COMPLETE" and not i.right_set)
                or (self.stage == "LEFT" and (i.right_set or elapsed < self.pulse and i.left_set))
                or (self.stage == "RIGHT" and elapsed < self.pulse and i.right_set)):
            self.stage = "FAULT"
        elif self.stage in ("LEFT", "RIGHT"):
            if elapsed < self.pulse:
                return self.stage
            if self.stage == "LEFT" and i.left_set:
                self.stage, self.since = "RIGHT", i.time
                return "RIGHT"
            if self.stage == "RIGHT" and i.right_set:
                self.stage = "COMPLETE"
        return None
