"""Offline control reference for the 47/49 actuator and existing textile cycle."""

from dataclasses import dataclass
from math import isfinite

from R25_secventa_transversala import Cycle, Inputs as CycleInputs


ANGLES = {47: 76.935777251, 49: 2.589874826}


@dataclass(frozen=True)
class Inputs35:
    time: float
    axis_deg: float
    speed34: float
    stop47: bool
    stop49: bool
    pressure_ok: bool
    permission: bool


@dataclass(frozen=True)
class Outputs35:
    turn: int = 0
    confirmed: int | None = None


class Positions35:
    def __init__(self):
        self.target = None
        self.started = None
        self.arrived = None
        self.last = None
        self.confirmed = None
        self.fault = None

    def _fail(self, reason):
        self.fault = reason
        self.confirmed = None
        return Outputs35()

    def tick(self, i, request):
        if self.fault:
            return Outputs35()
        if not i.pressure_ok or not i.permission:
            return self._fail("Presiune sau permisie pierdută")
        if (not all(isfinite(x) for x in (i.time, i.axis_deg, i.speed34))
                or (self.last is not None and i.time < self.last)):
            return self._fail("Măsurare invalidă")
        if i.stop47 and i.stop49:
            return self._fail("Opritoare simultane")
        if request is not None and request not in ANGLES:
            return self._fail("Poziție în afara rețetei 47/49")
        self.last = i.time
        if self.target is None and request is None:
            return Outputs35()
        if request is not None and request != self.target:
            if self.target is not None and self.target != self.confirmed:
                return self._fail("Poziția comandată s-a schimbat în cursă")
            if abs(i.speed34) > 4:
                return self._fail("Banda 34 nu este oprită")
            self.target = request
            self.started = i.time
            self.arrived = None
            self.confirmed = None

        target_switch = i.stop47 if self.target == 47 else i.stop49
        confirmed_switch = target_switch and abs(i.axis_deg - ANGLES[self.target]) <= 0.3
        direction = 1 if self.target == 47 else -1
        if self.confirmed is not None:
            if not confirmed_switch:
                return self._fail("Poziția în opritor s-a pierdut")
            return Outputs35(direction, self.confirmed)
        if abs(i.speed34) > 4:
            return self._fail("Banda 34 s-a mișcat înainte de confirmare")
        if i.time - self.started > 8:
            return self._fail("Opritor neconfirmat în timpul stabilit")
        if target_switch and not confirmed_switch:
            return self._fail("Senzorul de opritor contrazice poziția arborelui")
        if not confirmed_switch:
            self.arrived = None
            return Outputs35(direction)
        if self.arrived is None:
            self.arrived = i.time
        if i.time - self.arrived >= 0.1:
            self.confirmed = self.target
        return Outputs35(direction, self.confirmed)


def verify():
    def read(t, angle, stop=None, pressure=True, speed=0.0):
        return Inputs35(t, angle, speed, stop == 47, stop == 49, pressure, True)

    for length in (900, 1400, 1800, 2000):
        cycle = Cycle(length, 0)
        station = cycle.tick(CycleInputs(0, 0, None, lock35_confirmed=False)).position35
        assert station == (49 if length in (900, 1400) else 47)
        axis = Positions35()
        assert axis.tick(read(0, 10), station).confirmed is None
        assert axis.tick(read(1, ANGLES[station], station), station).confirmed is None
        accepted = axis.tick(read(1.2, ANGLES[station], station), station)
        assert accepted.confirmed == station
        cycle.tick(CycleInputs(1.2, 0, station, lock35_confirmed=True))
        assert cycle.tick(CycleInputs(2, 0, station, -180)).admit_f1
        assert axis.tick(read(2, ANGLES[station], station, pressure=False), station) == Outputs35()
        assert axis.fault

    axis = Positions35()
    axis.tick(read(0, ANGLES[47], 47), 47)
    assert axis.tick(read(1, ANGLES[47], 47), 47).confirmed == 47
    assert axis.tick(read(2, ANGLES[47], 47, speed=100), 49) == Outputs35()
    assert axis.fault
    axis = Positions35()
    assert axis.tick(read(0, ANGLES[47], 47), 49).turn == -1
    assert axis.tick(read(1, 45), 49).confirmed is None
    axis.tick(read(2, ANGLES[49], 49), 49)
    assert axis.tick(read(2.2, ANGLES[49], 49), 49).confirmed == 49
    assert axis.tick(read(2.4, ANGLES[49] + 0.6, 49), 49) == Outputs35()
    axis = Positions35()
    assert axis.tick(read(0, ANGLES[49], 49), 48) == Outputs35() and axis.fault
    axis = Positions35()
    axis.tick(read(0, 60), 49)
    assert axis.tick(read(8.1, 60), 49) == Outputs35() and axis.fault
    print("R27: 47/49, patru retete, confirmare, pierdere presiune, timp si blocare la banda in miscare")


if __name__ == "__main__":
    verify()
