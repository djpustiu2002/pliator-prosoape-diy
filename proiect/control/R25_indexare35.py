"""Offline reference for positive pneumatic indexing of the R25 rocker shaft."""

from dataclasses import dataclass
from enum import Enum, auto
from math import isfinite


ANGLES = {47: 76.935777251, 48: 112.591512749, 49: 2.589874826}


class Stage(Enum):
    STILL = auto()
    RELEASE = auto()
    TURN = auto()
    LOCK = auto()
    COMPLETE = auto()
    FAULT = auto()


@dataclass(frozen=True)
class Inputs:
    time: float
    axis_deg: float
    speed34: float
    pin_out: bool
    pin_in: bool
    permission: bool


@dataclass(frozen=True)
class Outputs:
    pin_extend: bool | None = None
    turn: int = 0
    confirmed: int | None = None


class Indexer:
    def __init__(self,target):
        self.target=target
        self.angle=ANGLES[target]
        self.stage=Stage.STILL
        self.started=None
        self.last=None

    def tick(self,i):
        if self.stage==Stage.FAULT:
            return Outputs()
        if (not i.permission or (i.pin_out and i.pin_in)
                or not all(isfinite(x) for x in (i.time,i.axis_deg,i.speed34))
                or (self.last is not None and i.time<self.last)):
            self.stage=Stage.FAULT
            return Outputs()
        if self.started is None:
            self.started=i.time
        self.last=i.time
        error=self.angle-i.axis_deg
        at_target=abs(error)<=.15
        if self.stage==Stage.COMPLETE:
            if not (i.pin_in and at_target):
                self.stage=Stage.FAULT
                return Outputs()
            return Outputs(True,confirmed=self.target)
        if i.time-self.started>8.:
            self.stage=Stage.FAULT
            return Outputs()
        if abs(i.speed34)>4.:
            if self.stage!=Stage.STILL:
                self.stage=Stage.FAULT
            return Outputs()
        if self.stage==Stage.STILL:
            if at_target and i.pin_in:
                self.stage=Stage.COMPLETE
                return Outputs(True,confirmed=self.target)
            self.stage=Stage.RELEASE
        if self.stage==Stage.RELEASE:
            if i.pin_out:
                self.stage=Stage.TURN
            return Outputs(False)
        if self.stage==Stage.TURN:
            if not i.pin_out:
                self.stage=Stage.FAULT
                return Outputs()
            if at_target:
                self.stage=Stage.LOCK
                return Outputs(True)
            return Outputs(False,turn=1 if error>0 else -1)
        if self.stage==Stage.LOCK:
            if not at_target:
                self.stage=Stage.FAULT
                return Outputs()
            if i.pin_in:
                self.stage=Stage.COMPLETE
                return Outputs(True,confirmed=self.target)
            return Outputs(True)
        raise AssertionError(self.stage)


def verify():
    axis=Indexer(47)
    assert axis.tick(Inputs(0,ANGLES[49],30,False,True,True))==Outputs()
    assert axis.tick(Inputs(1,ANGLES[49],0,False,True,True))==Outputs(False)
    assert axis.tick(Inputs(2,ANGLES[49],0,True,False,True))==Outputs(False)
    assert axis.tick(Inputs(3,ANGLES[49],0,True,False,True)).turn==1
    assert axis.tick(Inputs(4,ANGLES[47],0,True,False,True))==Outputs(True)
    assert axis.tick(Inputs(5,ANGLES[47],0,False,True,True)).confirmed==47
    assert axis.tick(Inputs(6,ANGLES[47],-180,False,True,True)).confirmed==47
    assert axis.tick(Inputs(7,ANGLES[47],-180,False,False,True))==Outputs()
    assert axis.stage==Stage.FAULT
    other=Indexer(48)
    other.tick(Inputs(0,ANGLES[49],0,True,False,True))
    assert other.tick(Inputs(1,ANGLES[49],0,False,False,True))==Outputs()
    assert other.stage==Stage.FAULT
    print("Indexare offline OK - blocare, deblocare si pierdere confirmare")


if __name__=="__main__":
    verify()
