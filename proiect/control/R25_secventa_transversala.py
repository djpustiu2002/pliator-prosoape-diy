"""Reference cycle to bench-test the Jensen transport direction and 35 indexing."""

from dataclasses import dataclass
from enum import Enum, auto
from math import isfinite


class Stage(Enum):
    INDEX = auto()
    WAIT_NOSE = auto()
    LOCATE_FOLD = auto()
    REVERSE = auto()
    CAPTURE = auto()
    OPEN_EXIT = auto()
    DISCHARGE = auto()
    COMPLETE = auto()
    FAULT = auto()


@dataclass(frozen=True)
class Inputs:
    time: float
    encoder34_mm: float
    position35: int | None
    speed34_mm_s: float = 0.
    f1_exit_eye: bool = False
    jaw32_eye: bool = False
    output50_eye: bool = False
    permissive: bool = True
    lock35_confirmed: bool = True


@dataclass(frozen=True)
class Commands:
    position35: int | None = None
    velocity34: float = 0.
    admit_f1: bool = False
    jet39: bool = False


class Cycle:
    def __init__(self,length_mm,reference_to_fold_mm,velocity_mm_s=180.,jet_s=.12):
        if not 400<=length_mm<=2000:
            raise ValueError("Measured length outside the bench domain")
        for value in (reference_to_fold_mm,velocity_mm_s,jet_s):
            if not isfinite(value):
                raise ValueError("Bench calibration must use finite values")
        if velocity_mm_s<=0 or jet_s<=0:
            raise ValueError("Velocity and valve pulse must be positive")
        self.folds=1 if length_mm<=1420 else 2
        self.distance=length_mm/4+reference_to_fold_mm
        if self.distance<=0:
            raise ValueError("Negative F2 trigger distance")
        self.final_length=length_mm / (2**self.folds)
        self.velocity=velocity_mm_s
        self.jet_s=jet_s
        self.stage=Stage.INDEX
        self.error=None
        self.start=None
        self.last=None
        self.reference=None
        self.exit_seen=False
        self.capture_seen=False
        self.jet_start=None

    def _enter(self,stage,t):
        self.stage=stage
        self.start=t

    def _fail(self,message,t):
        self._enter(Stage.FAULT,t)
        self.error=message
        return Commands()

    def tick(self,i):
        if self.stage in (Stage.COMPLETE,Stage.FAULT):
            return Commands()
        if (not i.permissive or not all(isfinite(x) for x in (i.time,i.encoder34_mm,i.speed34_mm_s))
                or (self.last is not None and i.time<self.last)):
            return self._fail("Procesul a pierdut permisiunea sau măsurarea",i.time)
        self.last=i.time
        if self.start is None:
            self.start=i.time
        expected=49 if self.folds==1 else 47
        elapsed=i.time-self.start
        if elapsed>24.:
            return self._fail("Etapa a depășit timpul alocat",i.time)
        if self.stage==Stage.INDEX:
            if i.position35==expected and i.lock35_confirmed:
                if i.f1_exit_eye or i.jaw32_eye or i.output50_eye:
                    return self._fail("Culoarul nu este liber înainte de alimentare",i.time)
                self._enter(Stage.WAIT_NOSE,i.time)
            return Commands(position35=expected)
        if self.stage not in (Stage.OPEN_EXIT,) and (
            i.position35!=(49 if self.stage==Stage.DISCHARGE else expected) or not i.lock35_confirmed
        ):
            return self._fail("Poziția confirmată a rolei 35 s-a pierdut",i.time)
        if self.stage==Stage.WAIT_NOSE:
            if i.f1_exit_eye:
                self.reference=i.encoder34_mm
                self._enter(Stage.DISCHARGE if self.folds==1 else Stage.LOCATE_FOLD,i.time)
            return Commands(expected,-self.velocity,
                            admit_f1=self.stage==Stage.WAIT_NOSE and i.speed34_mm_s<=-.8*self.velocity)
        if self.stage==Stage.LOCATE_FOLD:
            if self.reference-i.encoder34_mm>=self.distance:
                self._enter(Stage.REVERSE,i.time)
                return Commands(47,self.velocity)
            return Commands(47,-self.velocity)
        if self.stage==Stage.REVERSE:
            if i.speed34_mm_s>0:
                self._enter(Stage.CAPTURE,i.time)
                self.jet_start=i.time
                self.capture_seen=i.jaw32_eye
                return Commands(47,self.velocity,jet39=True)
            return Commands(47,self.velocity)
        if self.stage==Stage.CAPTURE:
            if i.jaw32_eye:
                self.capture_seen=True
            if self.capture_seen and not i.jaw32_eye and i.time-self.jet_start>=self.jet_s:
                self._enter(Stage.OPEN_EXIT,i.time)
                return Commands(47)
            return Commands(47,self.velocity,jet39=i.time-self.jet_start<self.jet_s)
        if self.stage==Stage.OPEN_EXIT:
            if abs(i.speed34_mm_s)>4.:
                return Commands(47 if i.position35==47 else None)
            if i.position35==49 and i.lock35_confirmed:
                self._enter(Stage.DISCHARGE,i.time)
            return Commands(49)
        if self.stage==Stage.DISCHARGE:
            if i.output50_eye:
                self.exit_seen=True
            if self.exit_seen and not i.output50_eye:
                self._enter(Stage.COMPLETE,i.time)
                return Commands()
            return Commands(49,-self.velocity)
        raise AssertionError(self.stage)


def verify():
    cases=[]
    for L,folds,final in ((900,1,450),(1400,1,700),(1800,2,450),(2000,2,500)):
        cycle=Cycle(L,0)
        first=49 if folds==1 else 47
        assert cycle.tick(Inputs(0,0,None)).position35==first
        assert not cycle.tick(Inputs(1,0,first)).jet39
        assert not cycle.tick(Inputs(1.5,0,first,-20)).admit_f1
        assert cycle.tick(Inputs(2,0,first,-180)).admit_f1
        assert not cycle.tick(Inputs(3,0,first,f1_exit_eye=True)).admit_f1
        if folds==2:
            assert cycle.tick(Inputs(4,-L/4,47)).velocity34>0
            assert not cycle.tick(Inputs(4.05,-L/4,47,-50)).jet39
            assert cycle.tick(Inputs(4.1,-L/4,47,10)).jet39
            assert not cycle.tick(Inputs(4.4,-L/4+25,47,100,jaw32_eye=True)).jet39
            assert cycle.tick(Inputs(5,-L/4+100,47,100)).velocity34==0
            assert cycle.tick(Inputs(5.1,-L/4+100,47,40)).position35==47
            assert cycle.tick(Inputs(5.2,-L/4+100,47)).position35==49
            assert cycle.tick(Inputs(5.5,-L/4+100,49)).velocity34==0
        assert cycle.tick(Inputs(8,-600,49,-180,output50_eye=True)).velocity34<0
        assert cycle.tick(Inputs(12,-1000,49,-180)).velocity34==0
        assert cycle.stage==Stage.COMPLETE and cycle.final_length==final
        cases.append(str(L))
    for test in ("permisie","pozitie","obstructie","timp"):
        trial=Cycle(2000,0)
        trial.tick(Inputs(0,0,47,output50_eye=test=="obstructie"))
        if test=="permisie":
            trial.tick(Inputs(1,0,47,permissive=False))
        if test=="pozitie":
            trial.tick(Inputs(1,0,48))
        if test=="timp":
            trial.tick(Inputs(25,0,47))
        assert trial.stage==Stage.FAULT
        cases.append(test)
    print("Probe offline",", ".join(cases))


if __name__=="__main__":
    verify()
