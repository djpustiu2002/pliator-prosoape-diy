"""Referință offline F2 pentru traseul 47 → 32 → 49 → 31 → 50.

Semnul vitezelor indică direcția feței active a benzii în Y. Encoderul 34
se convertește în mm de bandă. Adaptorul de acționare execută deplasarea
benzii 34 la țintă cu decelerare și transmite măsurători și niveluri
optice filtrate. Benzile 31/32 sunt antrenate prin contactul cu 34 sau
cu prosopul și preluarea se confirmă optic. Confirmările `travel_ok`
vin de la verificarea montajului și a limitei mecanice, eventual cu
supraveghere în funcționare.

F1 confirmă urmărirea sau cedarea după aplicarea modului în acționare.
`receiver_ready` rezervă culoarul inclusiv la oprirea sincronă. F1
confirmă coada liberă după trecerea articolului; la inversarea pentru
al doilea pliu, articolul încă ocupă ieșirea din F1.
"""

from dataclasses import dataclass, replace
from enum import Enum, auto
from math import isfinite

from F1_secventa import F1Mode

SMALL_TOWEL_MAX_LENGTH_MM = 1000.0


class Stage(Enum):
    PREPARE = auto()
    WAIT_NOSE = auto()
    LOCATE = auto()
    WAIT_YIELD = auto()
    REVERSE = auto()
    CAPTURE = auto()
    STOP_PARK = auto()
    INDEX_EXIT = auto()
    DISCHARGE = auto()
    COMPLETE = auto()
    FAULT = auto()


@dataclass(frozen=True)
class CaptureGeometry:
    """Distanțe calibrate de-a lungul benzii 34, exprimate în mm de encoder."""

    mouth_from_reversal_mm: float
    park_eye_after_mouth_mm: float
    support_after_mouth_mm: float
    stop_reserve_mm: float
    edge_tolerance_mm: float
    jet_window_mm: float


@dataclass(frozen=True)
class Recipe:
    length_mm: float
    speed_mm_s: float
    jet_s: float
    capture: CaptureGeometry | None = None
    register_correction_mm: float = 0.0
    register_tolerance_mm: float = 2.0
    minimum_speed_mm_s: float = 40.0
    stop_speed_mm_s: float = 4.0
    stage_timeout_s: float = 24.0

    @property
    def double_fold(self):
        return self.length_mm > SMALL_TOWEL_MAX_LENGTH_MM

    @property
    def final_length_mm(self):
        return self.length_mm / (4 if self.double_fold else 2)

    @property
    def register_travel_mm(self):
        return self.length_mm / 4 + self.register_correction_mm

    def __post_init__(self):
        scalars = (
            self.length_mm, self.speed_mm_s, self.jet_s, self.register_correction_mm,
            self.register_tolerance_mm, self.minimum_speed_mm_s, self.stop_speed_mm_s,
            self.stage_timeout_s,
        )
        if not all(isfinite(x) for x in scalars):
            raise ValueError("Măsurare de rețetă invalidă")
        if (not 400 <= self.length_mm <= 2000
                or not 0 <= self.stop_speed_mm_s < self.minimum_speed_mm_s <= self.speed_mm_s
                or min(self.jet_s, self.register_tolerance_mm, self.stage_timeout_s) <= 0):
            raise ValueError("Parametri de deplasare invalizi")
        if not self.double_fold:
            return
        g = self.capture
        if (g is None or not all(isfinite(x) and x > 0 for x in vars(g).values())
                or self.register_travel_mm <= self.register_tolerance_mm):
            raise ValueError("Lipsește geometria măsurată pentru F2")
        if (g.support_after_mouth_mm < self.final_length_mm + g.edge_tolerance_mm + g.stop_reserve_mm
                or not g.stop_reserve_mm + g.edge_tolerance_mm < g.park_eye_after_mouth_mm
                < self.final_length_mm - g.edge_tolerance_mm
                or g.jet_window_mm >= g.mouth_from_reversal_mm - g.edge_tolerance_mm):
            raise ValueError("Suport, senzor sau fereastră de jet incompatibile cu pachetul")


@dataclass(frozen=True)
class Inputs:
    time: float
    encoder34_mm: float
    position35: int | None
    lock35_confirmed: bool
    press31_travel_ok: bool
    press32_travel_ok: bool
    speed34_mm_s: float = 0.0
    f1_exit_eye: bool = False
    mouth32_eye: bool = False
    park32_eye: bool = False
    output50_eye: bool = False
    f1_track_ready: bool = False
    f1_yield_ready: bool = False
    f1_tail_clear: bool = False
    permissive: bool = False
    pressure_ok: bool = False


@dataclass(frozen=True)
class Commands:
    position35: int | None = None
    speed34_mm_s: float = 0.0
    target34_mm: float | None = None
    f1_mode: F1Mode | None = None
    admit_f1: bool = False
    receiver_ready: bool = False
    jet39: bool = False
    done: bool = False


class CycleF2:
    def __init__(self, recipe: Recipe):
        self.recipe = recipe
        self.stage = Stage.PREPARE
        self.start_position = 47 if recipe.double_fold else 49
        self.last = None
        self.since = None
        self.error = None
        self.admitted = False
        self.reference = None
        self.reversal = None
        self.jet_start = None
        self.capture_motion_mm = 0.0
        self.mouth_entry = None
        self.mouth_clear = None
        self.park_seen = False
        self.parked_encoder = None
        self.output_seen = False

    def _enter(self, stage, i):
        self.stage = stage
        self.since = i.time

    def _fail(self, reason):
        self.stage = Stage.FAULT
        self.error = reason
        return Commands()

    def _stopped(self, i):
        return abs(i.speed34_mm_s) <= self.recipe.stop_speed_mm_s

    def _moving(self, i, direction):
        return direction * i.speed34_mm_s >= self.recipe.minimum_speed_mm_s

    def _forward(self, i):
        r = self.recipe
        return Commands(position35=49, speed34_mm_s=-r.speed_mm_s,
                        receiver_ready=not i.f1_tail_clear,
                        f1_mode=None if i.f1_tail_clear else F1Mode.RECEIVE)

    def _reverse(self, i):
        r = self.recipe
        return Commands(position35=47, speed34_mm_s=r.speed_mm_s,
                        f1_mode=None if i.f1_tail_clear else F1Mode.YIELD,
                        receiver_ready=not i.f1_tail_clear)

    def tick(self, i: Inputs):
        if self.stage == Stage.FAULT:
            return Commands()
        if self.stage == Stage.COMPLETE:
            return Commands(done=True)
        r = self.recipe
        if (not i.permissive or not i.pressure_ok
                or not all(isfinite(x) for x in (i.time, i.encoder34_mm, i.speed34_mm_s))
                or (self.last is not None and i.time < self.last)):
            return self._fail("Permisie, presiune sau măsurare pierdută")
        self.last = i.time
        if self.since is None:
            self.since = i.time
        if i.time - self.since > r.stage_timeout_s:
            return self._fail(f"Timp depășit în {self.stage.name}")
        presses_ok = i.press31_travel_ok and i.press32_travel_ok

        if self.stage == Stage.PREPARE:
            if not self._stopped(i) or any((i.f1_exit_eye, i.mouth32_eye, i.park32_eye, i.output50_eye)):
                return self._fail("Traseul nu este oprit și liber la pregătire")
            if not presses_ok:
                return Commands()
            if i.position35 == self.start_position and i.lock35_confirmed:
                self._enter(Stage.WAIT_NOSE, i)
            return Commands(position35=self.start_position)
        if not presses_ok:
            return self._fail("Cursa liberă a presorului nu mai este confirmată")

        if self.stage != Stage.INDEX_EXIT:
            expected = 49 if self.stage == Stage.DISCHARGE else self.start_position
            if i.position35 != expected or not i.lock35_confirmed:
                return self._fail("Poziția confirmată a rolei 35 s-a pierdut")
        if self.stage != Stage.DISCHARGE and i.output50_eye:
            return self._fail("Ieșirea 50 este ocupată prematur")
        if self.stage in (Stage.WAIT_NOSE, Stage.LOCATE, Stage.WAIT_YIELD, Stage.REVERSE):
            if i.mouth32_eye or i.park32_eye:
                return self._fail("Traseul 32 este ocupat înainte de jet")
        if (r.double_fold and self.stage in (Stage.LOCATE, Stage.WAIT_YIELD, Stage.REVERSE)
                and (i.f1_tail_clear or not i.f1_exit_eye)):
            return self._fail("F1 a eliberat prematur textilul înainte de al doilea pliu")

        if self.stage == Stage.WAIT_NOSE:
            moving_in = self._moving(i, -1)
            ready = moving_in and (not r.double_fold or i.f1_track_ready)
            if i.f1_exit_eye:
                if not self.admitted or not ready:
                    return self._fail("F1 a sosit fără accept sau fără urmărire sincronă")
                self.reference = i.encoder34_mm
                self._enter(Stage.LOCATE if r.double_fold else Stage.DISCHARGE, i)
            else:
                if self.admitted and not ready:
                    return self._fail("S-a pierdut confirmarea la predarea din F1")
                self.admitted |= ready
                return Commands(position35=self.start_position, speed34_mm_s=-r.speed_mm_s,
                                receiver_ready=ready, admit_f1=ready,
                                f1_mode=F1Mode.TRACK_34 if r.double_fold else F1Mode.RECEIVE)

        if self.stage == Stage.LOCATE:
            target = self.reference - r.register_travel_mm
            hold = Commands(position35=47, f1_mode=F1Mode.TRACK_34, receiver_ready=True)
            if not i.f1_track_ready:
                return self._fail("F1 a pierdut confirmarea urmăririi la poziționare")
            if i.encoder34_mm > self.reference + r.register_tolerance_mm or i.encoder34_mm < target - r.register_tolerance_mm:
                return self._fail("Depășire la poziționarea pe mijloc")
            if abs(i.encoder34_mm - target) <= r.register_tolerance_mm and self._stopped(i):
                self.reversal = i.encoder34_mm
                self._enter(Stage.WAIT_YIELD, i)
                return replace(hold, f1_mode=F1Mode.YIELD)
            return replace(hold, target34_mm=target)

        if self.stage == Stage.WAIT_YIELD:
            if not self._stopped(i) or abs(i.encoder34_mm - self.reversal) > r.register_tolerance_mm:
                return self._fail("Banda a părăsit reperul înainte de inversare")
            if i.f1_yield_ready:
                self._enter(Stage.REVERSE, i)
                return self._reverse(i)
            return Commands(47, f1_mode=F1Mode.YIELD, receiver_ready=True)

        if self.stage in (Stage.REVERSE, Stage.CAPTURE):
            if not (i.f1_tail_clear or i.f1_yield_ready):
                return self._fail("F1 a pierdut confirmarea cedării")
            if self.stage == Stage.REVERSE:
                travel = i.encoder34_mm - self.reversal
                if not -r.register_tolerance_mm <= travel <= r.capture.jet_window_mm:
                    return self._fail("Viteza pentru jet s-a confirmat în afara ferestrei de pliere")
                if self._moving(i, 1):
                    self._enter(Stage.CAPTURE, i)
                    self.jet_start = i.time
                    return replace(self._reverse(i), jet39=True)
                return self._reverse(i)
            return self._capture(i)

        if self.stage == Stage.STOP_PARK:
            if not self._park_position_valid(i):
                return self._fail("Pachetul a părăsit zona măsurată de parcare în frânare")
            if not (i.f1_tail_clear or i.f1_yield_ready):
                return self._fail("F1 a pierdut confirmarea cedării la frânare")
            if self._stopped(i) and i.f1_tail_clear and not i.f1_exit_eye:
                self.parked_encoder = i.encoder34_mm
                self._enter(Stage.INDEX_EXIT, i)
                return Commands(position35=49)
            return self._stop_park(i)

        if self.stage == Stage.INDEX_EXIT:
            if (not self._stopped(i) or not self._park_position_valid(i) or not i.f1_tail_clear or i.f1_exit_eye
                    or abs(i.encoder34_mm - self.parked_encoder) > r.register_tolerance_mm):
                return self._fail("Pachetul sau benzile s-au mișcat necontrolat la indexare")
            if i.position35 == 49 and i.lock35_confirmed:
                self._enter(Stage.DISCHARGE, i)
                return self._forward(i)
            return Commands(49)

        if self.stage == Stage.DISCHARGE:
            if not r.double_fold and (i.mouth32_eye or i.park32_eye):
                return self._fail("Prosopul cu un singur pliu a intrat spre 32")
            if i.output50_eye:
                if not self._moving(i, -1):
                    return self._fail("Ieșire detectată fără confirmarea sensului de evacuare")
                self.output_seen = True
            elif self.output_seen and i.f1_tail_clear and not any((i.f1_exit_eye, i.mouth32_eye, i.park32_eye)):
                self._enter(Stage.COMPLETE, i)
                return Commands(done=True)
            return self._forward(i)

        raise AssertionError(self.stage)

    def _capture(self, i):
        r = self.recipe
        g = r.capture
        travel = i.encoder34_mm - self.reversal
        tol = g.edge_tolerance_mm
        if not self._moving(i, 1):
            return self._fail("Banda 34 a pierdut viteza sau sensul spre 32")
        if travel < self.capture_motion_mm - r.register_tolerance_mm:
            return self._fail("Encoderul contrazice sensul benzii 34")
        self.capture_motion_mm = max(travel, self.capture_motion_mm)
        if self.mouth_entry is None:
            if i.mouth32_eye:
                if abs(travel - g.mouth_from_reversal_mm) > tol:
                    return self._fail("Intrare la 32 în afara ferestrei măsurate")
                self.mouth_entry = i.encoder34_mm
            elif travel > g.mouth_from_reversal_mm + tol:
                return self._fail("Gura 32 nu a detectat cuta")
        if self.mouth_entry is None:
            if i.park32_eye:
                return self._fail("Parcare detectată înainte de intrarea la 32")
        else:
            from_mouth = i.encoder34_mm - self.mouth_entry
            if from_mouth > g.support_after_mouth_mm - g.stop_reserve_mm:
                return self._fail("Pachetul a depășit limita de începere a frânării")
            if not self.park_seen:
                if i.park32_eye and abs(from_mouth - g.park_eye_after_mouth_mm) <= tol:
                    self.park_seen = True
                elif i.park32_eye or from_mouth > g.park_eye_after_mouth_mm + tol:
                    return self._fail("Reperul de parcare nu corespunde deplasării")
            elif not i.park32_eye:
                return self._fail("Pachetul s-a pierdut după senzorul de parcare")
            if not i.mouth32_eye and self.mouth_clear is None:
                if not self.park_seen or abs(from_mouth - r.final_length_mm) > tol:
                    return self._fail("Lungimea pachetului nu corespunde trecerii prin gura 32")
                self.mouth_clear = i.encoder34_mm
            elif self.mouth_clear is not None and i.mouth32_eye:
                return self._fail("A reapărut material în gura 32 înainte de evacuare")
        jet_active = i.time - self.jet_start < r.jet_s
        if jet_active and travel > g.jet_window_mm:
            return self._fail("Impulsul de aer a depășit fereastra măsurată")
        if self.mouth_clear is not None and not jet_active:
            self._enter(Stage.STOP_PARK, i)
            return self._stop_park(i)
        return replace(self._reverse(i), jet39=jet_active)

    @staticmethod
    def _stop_park(i):
        return Commands(position35=47,
                        f1_mode=None if i.f1_tail_clear else F1Mode.YIELD,
                        receiver_ready=not i.f1_tail_clear)

    def _park_position_valid(self, i):
        travel = i.encoder34_mm - self.mouth_entry
        return (i.park32_eye and not i.mouth32_eye
                and i.encoder34_mm >= self.mouth_clear - self.recipe.register_tolerance_mm
                and travel <= self.recipe.capture.support_after_mouth_mm)


def verify():
    # Synthetic proof of the sequence and interlocks. Dimensions and speeds
    # here are fixture inputs and are not commissioning values.
    fixture = CaptureGeometry(mouth_from_reversal_mm=128.0, park_eye_after_mouth_mm=85.0,
                              support_after_mouth_mm=620.0, stop_reserve_mm=45.0,
                              edge_tolerance_mm=20.0, jet_window_mm=38.0)
    initial = Inputs(0.0, 0.0, None, False, True, True, permissive=True, pressure_ok=True)

    def run(length, fault=None):
        cycle = CycleF2(Recipe(length, 180.0, 0.12, fixture))
        i = initial

        def scan(dt=0.1, **updates):
            nonlocal i
            i = replace(i, time=i.time + dt, **updates)
            return cycle.tick(i)

        def expect_fault(stage_reason, **updates):
            assert scan(**updates) == Commands()
            assert cycle.stage == Stage.FAULT and stage_reason in cycle.error, cycle.error

        pos = {900: 49, 1400: 47, 1800: 47, 2000: 47}[length]
        assert scan(press32_travel_ok=False) == Commands()
        assert scan(press32_travel_ok=True).position35 == pos
        assert scan(position35=pos, lock35_confirmed=True).position35 == pos
        assert not scan(speed34_mm_s=-20).admit_f1
        cmd = scan(speed34_mm_s=-180, f1_track_ready=True)
        assert cmd.admit_f1 and cmd.receiver_ready
        if fault == "press":
            return expect_fault("Cursa liberă", press32_travel_ok=False)
        cmd = scan(f1_exit_eye=True, encoder34_mm=400)
        assert not cmd.admit_f1 and cmd.receiver_ready

        if pos == 47:
            target = 400 - length / 4
            assert cmd.target34_mm == target
            if fault == "overrun":
                return expect_fault("Depășire", encoder34_mm=target - 4.0)
            if fault == "track":
                return expect_fault("urmăririi", f1_track_ready=False)
            if fault == "early_tail":
                return expect_fault("eliberat prematur", f1_exit_eye=False, f1_tail_clear=True)
            cmd = scan(dt=3.0, encoder34_mm=target, speed34_mm_s=0)
            assert cmd.f1_mode == F1Mode.YIELD and cmd.receiver_ready and cmd.speed34_mm_s == 0
            assert scan().speed34_mm_s == 0
            cmd = scan(f1_yield_ready=True)
            assert cmd.speed34_mm_s > 0 and not cmd.jet39
            assert not scan(encoder34_mm=target + 2, speed34_mm_s=-70).jet39
            assert not scan(encoder34_mm=target + 5, speed34_mm_s=20).jet39
            if fault == "late_speed":
                return expect_fault("ferestrei", encoder34_mm=target + 45)
            assert scan(encoder34_mm=target + 8, speed34_mm_s=85).jet39
            if fault == "stall34":
                return expect_fault("Banda 34 a pierdut", speed34_mm_s=0)
            assert scan(dt=0.05, encoder34_mm=target + 13, speed34_mm_s=120).jet39
            if fault == "yield":
                return expect_fault("cedării", f1_yield_ready=False)
            assert not scan(dt=0.1, encoder34_mm=target + 29, speed34_mm_s=180).jet39
            mouth = target + fixture.mouth_from_reversal_mm
            park = mouth + fixture.park_eye_after_mouth_mm
            if fault == "mouth":
                return expect_fault("nu a detectat cuta", encoder34_mm=mouth + 25)
            assert scan(dt=0.55, encoder34_mm=mouth, mouth32_eye=True).speed34_mm_s == 180
            assert scan(dt=fixture.park_eye_after_mouth_mm / 180.0,
                        encoder34_mm=park, park32_eye=True).speed34_mm_s == 180
            if fault == "missing_package":
                return expect_fault("s-a pierdut", encoder34_mm=park + 20, park32_eye=False)
            cleared = mouth + length / 4
            cmd = scan(dt=(length / 4 - fixture.park_eye_after_mouth_mm) / 180.0,
                       encoder34_mm=cleared, mouth32_eye=False)
            assert cmd.position35 == 47 and cmd.receiver_ready and cmd.speed34_mm_s == 0
            cmd = scan(encoder34_mm=cleared + 10, f1_exit_eye=False, f1_tail_clear=True)
            assert cmd.position35 == 47 and cmd.speed34_mm_s == 0 and cycle.stage == Stage.STOP_PARK
            if fault == "brake":
                return expect_fault("frânare", encoder34_mm=mouth + fixture.support_after_mouth_mm + 1)
            assert scan(encoder34_mm=cleared + 20, speed34_mm_s=20).position35 == 47
            assert scan(speed34_mm_s=0).position35 == 49
            if fault == "drift":
                return expect_fault("indexare", encoder34_mm=cleared + 25)
            assert scan(position35=None, lock35_confirmed=False).speed34_mm_s == 0
            assert scan(position35=49, lock35_confirmed=True).speed34_mm_s < 0

        cmd = scan(dt=1.2, f1_exit_eye=False, f1_tail_clear=True, park32_eye=False,
                   speed34_mm_s=-180, output50_eye=True)
        assert cmd.position35 == 49 and cmd.speed34_mm_s < 0 and not cmd.jet39
        assert scan(dt=2.8, output50_eye=False).done
        assert cycle.stage == Stage.COMPLETE and cycle.error is None

    for length in (900, 1400, 1800, 2000):
        run(length)
    for fault in ("press", "overrun", "track", "yield", "mouth", "late_speed",
                  "missing_package", "brake", "drift", "stall34", "early_tail"):
        run(2000, fault)
    for geometry in (None, replace(fixture, support_after_mouth_mm=351),
                     replace(fixture, park_eye_after_mouth_mm=510)):
        try:
            Recipe(2000, 180.0, 0.12, geometry)
        except ValueError:
            continue
        raise AssertionError("Rețetă acceptată cu suport sau senzori imposibili")
    print("R31 F2: 4 cicluri, 11 interblocari si 3 geometrii respinse")


if __name__ == "__main__":
    verify()
