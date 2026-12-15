"""Regresii R37 cu mișcare integrată sintetic. Fără hardware."""
import unittest
from dataclasses import replace
from R37_cronograma import mixed
from R37_secventa import AirLF, LFInputs, Commands, Cycle34, Fixture, FORMATS, Inputs, Recipe, Stage
from R37_secventa import MechanicalLF, Textile

G = Fixture(140, 800, 120, 45, .1, 700, .04)
LF_OK = dict(belt_stopped=True, jet_off=True, template_locked=True, position_ok=True)
READY = Inputs(0, 0, 0, start=True, permission=True, pressure_ok=True, free50=True,
               route35_locked=True, compensator37_ok=True, press_travel_ok=True,
               tracking_ready=True, sensors_ok=True, blade_up=True, hold_ok=True,
               error37_mm=0, residual_a_n=.5, residual_b_n=.5)


def samples(r, *, fixed49=False):
    """Eșantionare la 20 ms, cu pași scurtați la schimbarea profilului."""
    d, v = r.direction, r.speed
    lf = MechanicalLF(r, Textile(r.width, r.length, 0, 0, 6))
    x = lf.park
    for k in range(7):
        x = lf.tick(k*.6, *x, **LF_OK)
    indexed = d > 0 and not fixed49
    i = replace(READY, mechanical_lf_done=lf.stage == "COMPLETE", lowered32=fixed49,
                pose35=47 if indexed else 49, fraction35=0 if indexed else 1)
    yield i

    def step(speed, dt=.02, **kwargs):
        nonlocal i
        i = replace(i, time=i.time+dt, encoder=i.encoder+(i.speed+speed)*dt/2,
                    speed=speed, start=False, **kwargs)
        return i

    while abs(i.speed) < v:
        yield step(d*min(v, abs(i.speed)+14))
    yield step(d*v, f1_exit=True)
    origin = i.encoder
    if d > 0:
        target = origin + r.final_mm
        brake = target - v**2/1400
        while brake-i.encoder > 1e-8:
            dt = min(.02, (brake-i.encoder)/v)
            yield step(v, dt, eye32=i.encoder+v*dt-origin >= G.eye32)
        while i.speed > 0:
            dt = min(.02, i.speed/700)
            yield step(max(0, i.speed-14), dt, middle_eye=i.speed <= 14)
        yield step(0, release_ready=True)
        if indexed:
            for k in range(1, 11):
                yield step(0, fraction35=k/10, pose35=None if k < 10 else 49, route35_locked=k==10)
        origin = i.encoder
    while origin-i.encoder < G.output50+r.final_mm:
        speed = max(-v, i.speed-14)
        x = origin-i.encoder-(speed+i.speed)*.01
        tail = x >= r.final_mm
        yield step(speed, f1_exit=not tail, tail_clear=tail, release_ready=d>0 and not tail,
                   middle_eye=d>0 and x<=G.tolerance, eye32=d>0 and x<r.final_mm-G.eye32,
                   mouth31=G.mouth31<=x<G.mouth31+r.final_mm,
                   output50=G.output50<=x<G.output50+r.final_mm)
    for _ in range(2):
        yield step(-v)
    while i.speed < 0:
        yield step(min(0, i.speed+14), min(.02, -i.speed/700))
    for _ in range(12):
        yield step(0)


class Tests(unittest.TestCase):
    def test_h45_limits(self):
        r = Recipe(500,900,180)
        t = Textile(495,900,-5,.25,8)
        self.assertAlmostEqual(t.reserve(r),27.75,places=2)
        for width in (495,505):
            for dx in (-5,5):
                for yaw in (-.25,.25):
                    self.assertTrue(Textile(width,900,dx,yaw,8).admitted(r))
        for field in vars(t):
            for missing in (None,float("nan"),False):
                self.assertFalse(replace(t,**{field:missing}).admitted(r))
        for change in (dict(width=494),dict(width=506),dict(yaw=.26),dict(offset=-5.01),
                       dict(offset=20),dict(hem=0),dict(hem=8.01)):
            self.assertEqual(MechanicalLF(r, replace(t,**change)).stage,"FAULT")
        c = Cycle34(r,simulation=G)
        self.assertEqual(c.tick(replace(READY,pose35=49,fraction35=1)),Commands())
        self.assertEqual(c.stage,Stage.FAULT)

    def test_h45_sequence(self):
        r = Recipe(500,900,180)
        t = Textile(500,900,0,0,6)
        m = MechanicalLF(r,t)
        self.assertEqual(m.park,(520,880))
        x = m.park
        ready, fold = 584+2/3, 779+1/3
        for k, expected in enumerate(((ready,1400-ready),(fold,1400-ready),
                                      (ready,1400-ready),(ready,1400-fold),
                                      (ready,1400-ready),m.park)):
            x = m.tick(k*.6,*x,**LF_OK)
            for a,b in zip(x,expected):
                self.assertAlmostEqual(a,b)
        self.assertIsNone(m.tick(3.6,*x,**LF_OK))
        self.assertEqual(m.stage,"COMPLETE")
        for flag in LF_OK:
            m = MechanicalLF(r,t)
            self.assertIsNone(m.tick(0,*m.park,**{**LF_OK,flag:False}))
            self.assertEqual(m.stage,"FAULT")
        for time,x,y in ((.1,fold,1400-ready),(.1,None,880),(2.01,520,880)):
            m = MechanicalLF(r,t)
            m.tick(0,*m.park,**LF_OK)
            self.assertIsNone(m.tick(time,x,y,**LF_OK))
            self.assertEqual(m.stage,"FAULT")

    def test_mix(self):
        for v in (180,250,300):
            batch = [Recipe(w,FORMATS[w],v) for w in (500,1000,700,700,900,500)]
            rows = mixed(batch,setup_s=15,settle_s=.16)
            self.assertAlmostEqual(rows[0]["lf_cycle_s"],2.79863,places=5)
            self.assertEqual(rows[1]["preposition_s"],0)
            self.assertEqual([x["change"] for x in rows],[False,True,True,False,True,True])
            for a,b in zip(rows, rows[1:]):
                self.assertGreaterEqual(b["release"]-a["free34"],15 if b["change"] else .449)
            self.assertEqual(mixed(batch,setup_s=15,settle_s=.16,permit=lambda n,r,t:n<3),rows[:2])
            fixed = mixed(batch,setup_s=15,settle_s=.16,fixed49=True)
            self.assertAlmostEqual(rows[-1]["free34"]-fixed[-1]["free34"], 5*.45)

    def test_routes(self):
        for fixed in (False,True):
            self.check_routes(fixed)

    def check_routes(self,fixed):
        for v in (180,250,300):
            for w,l in FORMATS.items():
                with self.subTest(v=v,w=w,fixed=fixed):
                    r = Recipe(w,l,v)
                    c = Cycle34(r, simulation=replace(G,fixed49=fixed))
                    states, moves, jets = [], [], []
                    for i in samples(r,fixed49=fixed):
                        cmd = c.tick(i)
                        if fixed:
                            self.assertFalse(cmd.request49)
                            self.assertNotEqual(c.stage,Stage.INDEX)
                        self.assertIsNone(c.error, (i,c.error))
                        self.assertEqual(cmd.done,c.stage == Stage.COMPLETE)
                        if cmd.done:
                            self.assertEqual(i.speed,0)
                        if c.stage == Stage.EVACUATED:
                            self.assertEqual(cmd, Commands())
                        if not states or states[-1] != c.stage:
                            states.append(c.stage)
                        if cmd.speed:
                            moves.append(cmd.speed)
                        if cmd.jet40:
                            self.assertLess(i.speed,0)
                        jets.append(cmd.jet40)
                    self.assertEqual(states[-3:], [Stage.EVACUATED,Stage.STOPPED,Stage.COMPLETE])
                    self.assertEqual(sum(a*b<0 for a,b in zip(moves,moves[1:])), int(w!=500))
                    self.assertEqual(sum(not a and b for a,b in zip(jets,jets[1:])), int(w!=500))

    def test_false_complete(self):
        r = Recipe(700,1400,180)
        for fixed in (False,True):
            for fault in ("early32","earlytail","drift","configuration"):
                with self.subTest(fixed=fixed,fault=fault):
                    c = Cycle34(r,simulation=replace(G,fixed49=fixed))
                    for i in samples(r,fixed49=fixed):
                        if fault == "configuration" and c.stage == Stage.POSITION:
                            i = replace(i,lowered32=not fixed)
                        if fault == "early32" and c.stage == Stage.EXIT:
                            i = replace(i,eye32=False)
                        if fault == "earlytail" and c.stage == Stage.EXIT:
                            i = replace(i,tail_clear=True,f1_exit=False,release_ready=False)
                        if fault == "drift" and i.tail_clear and i.speed == 0:
                            i = replace(i,speed=-2)
                        self.assertFalse(c.tick(i).done)
                    if fault == "drift":
                        for k in range(1,55):
                            self.assertFalse(c.tick(replace(i,time=i.time+k*.02)).done)
                    self.assertEqual(c.stage,Stage.FAULT)

    def test_failures(self):
        r = Recipe(700,1400,180)
        for stage, change in (
                (Stage.RECEIVE, dict(encoder=8)), (Stage.RECEIVE, dict(speed=160)),
                (Stage.RECEIVE, dict(time=.1)), (Stage.RECEIVE, dict(output50=None)),
                (Stage.POSITION, dict(sensors_ok=False)), (Stage.POSITION, dict(error37_mm=2)),
                (Stage.POSITION, dict(blade_up=False)), (Stage.YIELD, dict(residual_b_n=4)),
                (Stage.YIELD, dict(residual_a_n=None)), (Stage.INDEX, dict(hold_ok=False)),
                (Stage.INDEX, dict(pose35=49, fraction35=1, route35_locked=True)),
                (Stage.REVERSE, dict(middle_eye=False)), (Stage.EXIT, dict(f1_exit=False)),
                (Stage.EVACUATED, dict(output50=True)), (Stage.EVACUATED, dict(free50=False)),
                (Stage.STOPPED, dict(speed=-10)), (Stage.COMPLETE, dict(start=True))):
            with self.subTest(stage=stage,change=change):
                c = Cycle34(r, simulation=G)
                for i in samples(r):
                    if c.stage == stage:
                        self.assertEqual(c.tick(replace(i,**change)), Commands())
                        self.assertEqual(c.stage,Stage.FAULT)
                        self.assertEqual(c.tick(i), Commands())
                        break
                    c.tick(i)
                else:
                    self.fail("Stare neatinsă")

    def test_timeout(self):
        r = Recipe(500,900,180)
        c = Cycle34(r, simulation=replace(G, latency=.08))
        for i in samples(r):
            c.tick(i)
            if c.stage == Stage.EVACUATED and i.speed == -12:
                break
        for _ in range(55):
            i = replace(i,time=i.time+.02,speed=-5,encoder=i.encoder-.1)
            c.tick(i)
        self.assertEqual(c.error, "Oprire neconfirmată în timp")

    def test_lf(self):
        first = LFInputs(0,True,True,True,True,True,True,True)
        for fault in ({},dict(left_set=False),dict(blades_home=False),dict(belt_stopped=False),
                      dict(bypass_locked=False),dict(guide_locked=False),dict(pressure_ok=False)):
            a = AirLF(Recipe(500,900,180),pulse_s=.1,timeout_s=.5)
            self.assertEqual(a.tick(first),"LEFT")
            self.assertIsNone(a.tick(replace(first,time=.1,start=False)))
            j = replace(first,time=.15,start=False,left_set=True)
            self.assertEqual(a.tick(j),"RIGHT")
            self.assertIsNone(a.tick(replace(j,time=.25,right_set=True,**fault)))
            self.assertEqual(a.stage,"FAULT" if fault else "COMPLETE")

    def test_locked(self):
        c = Cycle34(Recipe(500,900,180))
        self.assertEqual(c.tick(READY),Commands())
        self.assertEqual(c.stage,Stage.FAULT)


if __name__ == "__main__":
    unittest.main()

