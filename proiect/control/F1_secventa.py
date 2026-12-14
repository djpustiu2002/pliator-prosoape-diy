"""Offline process reference for the first crossfold with a folding blade."""

from dataclasses import dataclass, replace
from enum import Enum, auto
from math import isfinite


class Stage(Enum):
    IDLE = auto()
    PREPARE = auto()
    TAKEOVER = auto()
    REGISTER = auto()
    POSITION = auto()
    REVERSE = auto()
    INSERT = auto()
    DISCHARGE = auto()
    COMPLETE = auto()
    FAULT = auto()


class F1Mode(Enum):
    RECEIVE = auto()
    TRACK_34 = auto()
    YIELD = auto()


B_MIN_MM, B_MAX_MM = -12.0, 16.0
ABOVE = {Stage.TAKEOVER, Stage.REGISTER, Stage.POSITION, Stage.REVERSE}
FOLDING = {Stage.INSERT, Stage.DISCHARGE}


@dataclass(frozen=True)
class Recipe:
    length_mm: float
    initial_b_mm: float
    register_from_crease_mm: float
    passive_relief_mm: float = 0.0
    speed_mm_s: float = 180.0
    stop_speed_mm_s: float = 4.0
    gap_tolerance_mm: float = 0.5
    register_tolerance_mm: float = 2.0
    inward_speed_tolerance_mm_s: float = 20.0
    max_inward_before_insert_mm: float = 12.0
    stage_timeout_s: float = 12.0

    @property
    def register_travel_mm(self):
        return self.length_mm / 2 - self.register_from_crease_mm

    def __post_init__(self):
        if not all(isfinite(x) for x in vars(self).values()):
            raise ValueError("Valori de rețetă nefinite")
        if not 400 <= self.length_mm <= 2000:
            raise ValueError("Lungime în afara domeniului de probă")
        if not B_MIN_MM <= self.initial_b_mm <= self.initial_b_mm + self.passive_relief_mm <= B_MAX_MM:
            raise ValueError("Poziția B sau rezerva pasivă iese din cursa verificată")
        if self.register_from_crease_mm <= 0 or self.register_travel_mm <= self.register_tolerance_mm:
            raise ValueError("Fotocelula de reper trebuie să fie înainte de jumătatea prosopului")
        if (not 0 <= self.stop_speed_mm_s < self.speed_mm_s
                or min(self.gap_tolerance_mm, self.register_tolerance_mm,
                       self.inward_speed_tolerance_mm_s, self.max_inward_before_insert_mm,
                       self.stage_timeout_s) <= 0):
            raise ValueError("Parametri de probă invalizi")


@dataclass(frozen=True)
class Inputs:
    time: float
    encoder_a_mm: float
    encoder_b_mm: float
    b_mm: float
    speed_a_mm_s: float = 0.0
    speed_b_mm_s: float = 0.0
    start: bool = False
    permission: bool = False
    pressure_ok: bool = False
    admit_f1: bool = False
    receiver_ready: bool = False
    b_secured: bool = False
    blade_up: bool = False
    blade_down: bool = False
    relief_range_valid: bool = False
    head_clearance_ok: bool = False
    takeover_eye: bool = False
    register_eye: bool = False
    throat_eye: bool = False
    f1_exit_eye: bool = False
    handoff_mode: F1Mode | None = None
    receiver_speed_mm_s: float = 0.0
    tracking_armed: bool = False
    release_applied: bool = False


@dataclass(frozen=True)
class Commands:
    velocity_a_mm_s: float = 0.0
    velocity_b_mm_s: float = 0.0
    target_a_mm: float | None = None
    target_b_mm: float | None = None
    cassette_target_mm: float | None = None
    blade_raise: bool | None = None
    done: bool = False
    arm_tracking: bool = False
    release_drives: bool = False
    tracking_ready: bool = False
    release_ready: bool = False


class CycleF1:
    def __init__(self, recipe: Recipe):
        self.recipe = recipe
        self.stage = Stage.IDLE
        self.since = 0.0
        self.last = None
        self.error = None
        self.registration = None
        self.inward_origin = None
        self.exit_seen = False
        self.release_requested = False

    def _enter(self, stage, inputs):
        self.stage = stage
        self.since = inputs.time

    def _fail(self, reason):
        self.stage = Stage.FAULT
        self.error = reason
        return Commands()

    def _stopped(self, inputs):
        return max(abs(inputs.speed_a_mm_s), abs(inputs.speed_b_mm_s)) <= self.recipe.stop_speed_mm_s

    def _at_initial_b(self, inputs):
        return inputs.b_secured and abs(inputs.b_mm - self.recipe.initial_b_mm) <= self.recipe.gap_tolerance_mm

    def _b_valid(self, inputs):
        r = self.recipe
        if self.stage not in FOLDING or r.passive_relief_mm == 0:
            return self._at_initial_b(inputs)
        opening = inputs.b_mm - r.initial_b_mm
        return (-r.gap_tolerance_mm <= opening <= r.passive_relief_mm + r.gap_tolerance_mm
                and not (inputs.b_secured and opening > r.gap_tolerance_mm))

    @staticmethod
    def _clear(inputs):
        return not any((inputs.takeover_eye, inputs.register_eye, inputs.throat_eye, inputs.f1_exit_eye))

    def reset(self, inputs):
        """Acknowledge after the real machine has been cleared and homed."""
        if (self.stage not in (Stage.COMPLETE, Stage.FAULT)
                or not inputs.permission or not inputs.pressure_ok or inputs.start
                or not inputs.blade_up or inputs.blade_down
                or not self._stopped(inputs) or not self._clear(inputs)):
            return False
        self.__init__(self.recipe)
        return True

    def tick(self, i: Inputs):
        answer = self._step(i)
        if self.stage == Stage.FAULT:
            return answer
        if i.handoff_mode == F1Mode.TRACK_34:
            return replace(answer, arm_tracking=True, tracking_ready=i.tracking_armed)
        return answer

    def _step(self, i: Inputs):
        if self.stage == Stage.FAULT:
            return Commands()
        if self.stage == Stage.COMPLETE:
            return Commands(done=True)
        if (not all(isfinite(value) for value in (i.time, i.encoder_a_mm, i.encoder_b_mm, i.b_mm,
                                                  i.speed_a_mm_s, i.speed_b_mm_s, i.receiver_speed_mm_s))
                or (self.last is not None and i.time < self.last)):
            return self._fail("Măsurare invalidă")
        if i.blade_up and i.blade_down:
            return self._fail("Senzorii lamei se contrazic")
        self.last = i.time
        if self.stage == Stage.IDLE:
            if not (i.start and i.permission and i.pressure_ok and i.admit_f1 and i.receiver_ready):
                return Commands()
            if not self._clear(i) or not self._stopped(i):
                return self._fail("F1 ocupat sau în mișcare la pornire")
            self._enter(Stage.PREPARE, i)

        r = self.recipe
        if not (i.permission and i.pressure_ok and i.receiver_ready):
            return self._fail("Permisie, presiune sau preluare 34 pierdută")
        if not B_MIN_MM - r.gap_tolerance_mm <= i.b_mm <= B_MAX_MM + r.gap_tolerance_mm:
            return self._fail("Caseta B a ieșit din domeniul verificat")
        if r.passive_relief_mm and not i.relief_range_valid:
            return self._fail("Rezerva pasivă a casetei B nu este confirmată")
        if i.time - self.since > r.stage_timeout_s:
            return self._fail(f"Timp depășit în {self.stage.name}")
        if self.stage in ABOVE and not i.blade_up:
            return self._fail("Poziția ridicată a lamei s-a pierdut")
        if not i.head_clearance_ok:
            return self._fail("Configurația buzelor și cursa lamei nu au confirmare")
        if self.stage not in FOLDING and (i.throat_eye or i.f1_exit_eye):
            return self._fail("Textilul a ajuns prematur sub rost")
        if self.stage != Stage.PREPARE and not self._b_valid(i):
            return self._fail("Caseta B a pierdut opritorul sau a depășit rezerva pasivă")

        forward = Commands(velocity_a_mm_s=r.speed_mm_s, velocity_b_mm_s=r.speed_mm_s,
                           blade_raise=True)
        hold = Commands(blade_raise=True)
        draw_down = Commands(velocity_a_mm_s=r.speed_mm_s, velocity_b_mm_s=-r.speed_mm_s,
                             blade_raise=True)
        inward_synced = (min(i.speed_a_mm_s, -i.speed_b_mm_s) > r.stop_speed_mm_s
                         and abs(i.speed_a_mm_s + i.speed_b_mm_s) <= r.inward_speed_tolerance_mm_s)

        if self.stage == Stage.PREPARE:
            if not self._clear(i) or not self._stopped(i):
                return self._fail("Traseul s-a ocupat în pregătire")
            if not i.blade_up:
                return hold
            if not self._at_initial_b(i):
                return replace(hold, cassette_target_mm=r.initial_b_mm)
            self._enter(Stage.TAKEOVER, i)
            return forward

        if self.stage == Stage.TAKEOVER:
            if i.register_eye:
                return self._fail("Reperul de înregistrare a apărut înainte de confirmarea preluării")
            if i.takeover_eye:
                self._enter(Stage.REGISTER, i)
            return forward

        if self.stage == Stage.REGISTER:
            if not i.takeover_eye:
                return self._fail("Marginea din față a părăsit banda B înainte de înregistrare")
            if not i.register_eye:
                return forward
            if min(i.speed_a_mm_s, i.speed_b_mm_s) <= r.stop_speed_mm_s:
                return self._fail("Reper detectat fără confirmarea alimentării în sensul +Y")
            self.registration = (i.encoder_a_mm, i.encoder_b_mm)
            self._enter(Stage.POSITION, i)

        if self.stage == Stage.POSITION:
            a, b = self.registration
            da, db = i.encoder_a_mm - a, i.encoder_b_mm - b
            travel, eps = r.register_travel_mm, r.register_tolerance_mm
            if not (i.takeover_eye and i.register_eye):
                return self._fail("Preluarea nu s-a menținut până la poziția de pliere")
            if (min(da, db) < -eps or max(da, db) > travel + eps or abs(da - db) > eps):
                return self._fail("Depășire sau desincronizare la măsurarea jumătății")
            if max(abs(da - travel), abs(db - travel)) <= eps and self._stopped(i):
                self.inward_origin = (i.encoder_a_mm, i.encoder_b_mm)
                self._enter(Stage.REVERSE, i)
                return draw_down
            # The drive adapter executes a synchronized position move and decelerates at target.
            return replace(hold, target_a_mm=a + travel, target_b_mm=b + travel)

        if self.stage == Stage.REVERSE:
            a, b = self.inward_origin
            da, db = i.encoder_a_mm - a, b - i.encoder_b_mm
            if (min(da, db) < -r.register_tolerance_mm
                    or max(da, db) > r.max_inward_before_insert_mm
                    or abs(da - db) > r.register_tolerance_mm):
                return self._fail("Semiplile nu au ajuns sincron la comandarea lamei")
            if inward_synced:
                self._enter(Stage.INSERT, i)
                return replace(draw_down, blade_raise=False)
            return draw_down

        if self.stage == Stage.INSERT:
            if not inward_synced:
                return self._fail("Benzile au pierdut tragerea sincronă în rost")
            if i.blade_down and i.throat_eye:
                self.exit_seen = i.f1_exit_eye
                self._enter(Stage.DISCHARGE, i)
                return draw_down
            if i.f1_exit_eye:
                return self._fail("Ieșire semnalată fără confirmarea capturii")
            return replace(draw_down, blade_raise=False)

        if self.stage == Stage.DISCHARGE:
            self.exit_seen |= i.f1_exit_eye
            if self.exit_seen and not i.f1_exit_eye and not i.throat_eye and i.blade_up:
                self._enter(Stage.COMPLETE, i)
                return Commands(done=True)
            if i.handoff_mode == F1Mode.YIELD:
                # The adapter must implement a low-drag mode independent of the
                # zero-velocity command. Release is allowed after a real stop.
                confirmed = i.release_applied and self.release_requested
                if not i.blade_up:
                    return hold
                self.release_requested = self.release_requested or self._stopped(i)
                return replace(hold, release_drives=self.release_requested, release_ready=confirmed)
            if i.handoff_mode in (F1Mode.RECEIVE, F1Mode.TRACK_34):
                if i.handoff_mode == F1Mode.TRACK_34 and not i.tracking_armed:
                    return self._fail("Urmărirea 34 nu este confirmată de acționări")
                if i.receiver_speed_mm_s > r.stop_speed_mm_s:
                    return self._fail("Banda 34 a inversat înainte de cedarea F1")
                draw_speed = min(r.speed_mm_s, max(0.0, -i.receiver_speed_mm_s))
                return replace(draw_down, velocity_a_mm_s=draw_speed, velocity_b_mm_s=-draw_speed)
            return draw_down

        raise AssertionError(self.stage)


def verify():
    def normal(length, initial_b, relief=0, fault=None):
        recipe = Recipe(length, initial_b, 175.0, passive_relief_mm=relief)
        f1 = CycleF1(recipe)
        i = Inputs(0, 0, 0, initial_b, permission=True, pressure_ok=True, start=True,
                   admit_f1=True, receiver_ready=True, b_secured=True, blade_up=True,
                   head_clearance_ok=True, relief_range_valid=relief > 0)

        def scan(**updates):
            nonlocal i
            i = replace(i, time=i.time + .04, **updates)
            return f1.tick(i)

        assert scan().velocity_b_mm_s > 0
        assert scan(start=False, takeover_eye=True, speed_a_mm_s=180, speed_b_mm_s=180).velocity_b_mm_s > 0
        if fault == "early_relief":
            assert scan(b_secured=False, b_mm=initial_b + relief) == Commands()
            return f1.stage
        cmd = scan(register_eye=True, encoder_a_mm=500, encoder_b_mm=510,
                   speed_a_mm_s=180, speed_b_mm_s=180)
        assert abs(cmd.target_a_mm - (500 + length / 2 - 175)) < 1e-6
        cmd = scan(encoder_a_mm=cmd.target_a_mm, encoder_b_mm=cmd.target_b_mm,
                   speed_a_mm_s=0, speed_b_mm_s=0)
        assert cmd.velocity_b_mm_s < 0 and cmd.blade_raise
        assert scan(speed_a_mm_s=60, speed_b_mm_s=60).blade_raise is True
        assert scan(speed_a_mm_s=120, speed_b_mm_s=-50).blade_raise is True
        cmd = scan(speed_a_mm_s=90, speed_b_mm_s=-90)
        assert not cmd.blade_raise and cmd.cassette_target_mm is None
        assert not scan(blade_up=False, throat_eye=True).blade_raise
        assert f1.stage == Stage.INSERT
        if fault == "no_capture":
            assert f1.tick(replace(i, time=i.time + recipe.stage_timeout_s + 0.01,
                                   blade_down=True, throat_eye=False)) == Commands()
            return f1.stage
        assert not scan(blade_down=True, throat_eye=False).blade_raise
        if fault == "excess_relief":
            assert scan(b_secured=False, b_mm=initial_b + relief + 1) == Commands()
            return f1.stage
        if relief:
            cmd = scan(b_secured=False, b_mm=initial_b + relief)
            assert not cmd.blade_raise and cmd.cassette_target_mm is None
        assert scan(blade_up=False, blade_down=True, throat_eye=True).blade_raise
        assert not scan(admit_f1=False, f1_exit_eye=True).done
        assert scan(blade_up=True, blade_down=False, throat_eye=False, f1_exit_eye=False).done
        assert not f1.reset(i)
        assert f1.reset(replace(i, takeover_eye=False, register_eye=False, speed_a_mm_s=0, speed_b_mm_s=0))
        return recipe.register_travel_mm

    assert normal(900, -12) == 275
    assert normal(1400, 0) == 525
    assert normal(1800, 0, relief=4) == 725
    assert normal(2000, 16) == 825
    assert normal(900, -12, relief=3, fault="early_relief") == Stage.FAULT
    assert normal(1800, 0, relief=4, fault="excess_relief") == Stage.FAULT
    assert normal(900, -12, fault="no_capture") == Stage.FAULT
    assert normal(2000, 16, fault="no_capture") == Stage.FAULT

    ready = Inputs(0, 0, 0, 0, start=True, permission=True, pressure_ok=True,
                   admit_f1=True, receiver_ready=True, b_secured=True,
                   blade_up=True, head_clearance_ok=True)

    for conditions in ({"throat_eye": True}, {"pressure_ok": False}, {"receiver_ready": False},
                       {"head_clearance_ok": False}, {"blade_down": True}):
        trial = CycleF1(Recipe(900, 0, 175))
        trial.tick(ready)
        assert trial.tick(replace(ready, time=1, **conditions)) == Commands()
        assert trial.stage == Stage.FAULT

    trial = CycleF1(Recipe(900, 0, 175))
    trial.tick(ready)
    assert trial.tick(replace(ready, time=1, register_eye=True)) == Commands()
    assert trial.stage == Stage.FAULT

    trial = CycleF1(Recipe(900, -12, 175))
    assert trial.tick(ready).cassette_target_mm == -12
    assert trial.tick(replace(ready, time=1, b_mm=-12, b_secured=False)).velocity_a_mm_s == 0
    assert trial.tick(replace(ready, time=2, b_mm=-12)).velocity_a_mm_s > 0
    trial = CycleF1(Recipe(2000, 0, 175, passive_relief_mm=4))
    assert trial.tick(ready) == Commands()
    assert trial.stage == Stage.FAULT
    print("F1 offline OK | 50x90, 70x140, 90x180, 100x200 | lama inox, captura, degajare pasiva si defecte")


if __name__ == "__main__":
    verify()
