"""Teste de evenimente sintetice R36. Valorile nu sunt reglaje de utilaj."""

import unittest
from dataclasses import replace

from R36_secventa import FORMATS, Commands, Cycle34, Fixture, HandoffF1, Inputs, Recipe, Stage, braking, f1
from R36_cronograma import Scenario, lot


FIXTURE = Fixture(mouth31=140, output50=800, eye32=120, jet_window=45,
                  jet_seconds=.1, acceleration=700, latency=.04,
                  fall_correction=5, slip_correction=-2)
READY = Inputs(0, 0, 0, start=True, permission=True, pressure_ok=True, free50=True,
               route35_locked=True, compensator37_ok=True, press_travel_ok=True)


class Sequence(unittest.TestCase):
    def test_schedule(self):
        r, s = Recipe(1000, 2000, 180), Scenario()
        flags = dict.fromkeys("left_home right_home zone_clear position_ok reserved_f1 reserved_34 free50".split(), True)
        for key in flags:
            self.assertEqual(len(lot(r, s, permits=lambda n, t: {**flags, key: n < 3})), 2)
        for v in (180, 250, 300):
            for w, length in FORMATS.items():
                r = Recipe(w, length, v)
                rows = lot(r, s)
                t = rows[2]["release"]
                delayed = lot(r, s, blocks=((t, t + 5),))
                self.assertAlmostEqual(delayed[-1]["release"] - rows[-1]["release"], 5)
                for prev, curr in zip(delayed, delayed[1:]):
                    self.assertGreaterEqual(curr["release"], max(prev["next_lf"], prev["free34"]))
        self.assertEqual(lot(r, replace(s, blades_s=(3, 3, 3, 3)))[0]["limit"], "LF")
        self.assertAlmostEqual(braking(300, 700, .04)[1], 76.285714, places=5)

    def run_case(self, width=1000, speed=180, fault=None):
        r = Recipe(width, FORMATS[width], speed)
        c = Cycle34(r, simulation=FIXTURE)
        i = replace(READY, pose35=47 if r.direction>0 else 49)
        commands = []

        def scan(dt=.1, **values):
            nonlocal i
            i = replace(i, time=i.time + dt, **values)
            commands.append(c.tick(i))
            return commands[-1]

        def rejected(**values):
            self.assertEqual(scan(**values), Commands())
            self.assertEqual(c.stage, Stage.FAULT)
            self.assertTrue(c.error)
            self.assertEqual(c.tick(READY), Commands())

        inbound = r.direction * speed
        self.assertEqual(scan().speed, inbound)
        if fault == "late":
            return rejected(dt=25)
        if fault == "early":
            return rejected(f1_exit=True)
        self.assertTrue(scan(start=False, speed=inbound, encoder=inbound / 20, tracking_ready=True).admit_f1)
        if fault == "encoder":
            return rejected()
        if fault == "wrong":
            return rejected(speed=-inbound)
        if fault == "direct32":
            return rejected(eye32=True, encoder=-30)
        origin = inbound * .15
        cmd = scan(f1_exit=True, encoder=origin)
        if r.direction > 0:
            target = origin + r.length / 4 + 3
            self.assertAlmostEqual(cmd.target, target)
            self.assertAlmostEqual(cmd.brake_at, target - braking(speed, 700, .04)[1])
            if fault == "missing32":
                return rejected(encoder=origin + 132)
            scan(120/speed, encoder=origin + 120, eye32=True)
            defects = {
                "tail": dict(f1_exit=False, tail_clear=True),
                "track": dict(tracking_ready=False), "release": dict(release_ready=True),
                "photo": dict(middle_eye=True), "press": dict(press_travel_ok=False),
                "35": dict(route35_locked=False), "37": dict(compensator37_ok=False),
                "50": dict(free50=False), "air": dict(pressure_ok=False),
                "permission": dict(permission=False)
            }
            if fault in defects:
                return rejected(encoder=origin + 138, **defects[fault])
            if fault == "brake":
                return rejected(encoder=target - 10)
            if fault == "overshoot":
                return rejected(encoder=target + 3, speed=0)
            if fault == "blind":
                return rejected(encoder=target, speed=0)
            cmd = scan(3, encoder=target, speed=0, middle_eye=True)
            self.assertEqual(cmd.mode, f1.F1Mode.YIELD)
            self.assertEqual(scan().speed, 0)
            if fault == "drift":
                return rejected(encoder=target - 4, release_ready=True)
            self.assertTrue(scan(release_ready=True).request49)
            self.assertTrue(scan(pose35=None, route35_locked=False).request49)
            if fault == "index_drift":
                return rejected(encoder=target+5)
            if fault == "index_lost":
                return rejected(release_ready=False)
            if fault == "index_timeout":
                return rejected(dt=25)
            if fault == "index_invalid":
                return rejected(pose35=48,route35_locked=True)
            cmd = scan(pose35=49,route35_locked=True)
            self.assertEqual(cmd.speed, -speed)
            self.assertFalse(cmd.jet40)
            if fault == "jet":
                return rejected(encoder=target - 46, speed=-80)
            self.assertTrue(scan(speed=-70, encoder=target - 3.5, middle_eye=False).jet40)
            if fault == "lost":
                return rejected(release_ready=False, encoder=target - 10)
            if fault == "stall":
                return rejected(speed=0, encoder=target - 5)
            if fault == "jetlong":
                return rejected(dt=.05, encoder=target - 50, speed=-speed)
            self.assertFalse(scan(.2, speed=-speed, encoder=target - 32).jet40)
            origin = target
        if fault == "mouth":
            return rejected(encoder=origin - 151)
        if fault == "false50":
            return rejected(encoder=origin - 140, mouth31=True, output50=True)
        scan(.8, encoder=origin - 140, mouth31=True)
        if fault == "short":
            return rejected(encoder=origin - 180, mouth31=False)
        scan(3, encoder=origin - 140 - r.final_mm, eye32=False, mouth31=False,
             f1_exit=False, tail_clear=True, release_ready=False)
        if fault == "out":
            return rejected(encoder=origin - 812)
        scan(2, encoder=origin - 800, output50=True)
        if fault == "stuck":
            return rejected(encoder=origin - 800 - r.final_mm - 15)
        self.assertTrue(scan(3, encoder=origin - 800 - r.final_mm, output50=False).done, c.error)
        moves = [x.speed for x in commands if x.speed]
        self.assertEqual(sum(a*b < 0 for a,b in zip(moves, moves[1:])), int(r.direction > 0))
        self.assertEqual(sum(x.jet40 for x in commands), int(r.direction > 0))

    def test_routes(self):
        for width in FORMATS:
            for speed in (180, 250, 300):
                with self.subTest(width=width, speed=speed):
                    self.run_case(width, speed)

    def test_faults(self):
        for fault in ("late early encoder wrong direct32 missing32 tail track release photo press "
                      "35 37 50 air permission brake overshoot blind drift jet lost stall jetlong "
                      "mouth false50 short out stuck index_drift index_lost index_timeout index_invalid").split():
            with self.subTest(fault=fault):
                self.run_case(500 if fault == "direct32" else 1000, fault=fault)

    def test_locked(self):
        r = Recipe(1000, 2000, 300)
        c = Cycle34(r)
        self.assertEqual(c.tick(READY), Commands())
        self.assertEqual(c.stage, Stage.FAULT)
        with self.assertRaises(ValueError):
            Cycle34(r, simulation=replace(FIXTURE, latency=2))
        with self.assertRaises(ValueError):
            Recipe(500, 1400, 180)

    def test_f1(self):
        for width, length in FORMATS.items():
            r = Recipe(width, length, 180)
            a = HandoffF1(f1.Recipe(length, 0, 175))
            c = Cycle34(r, simulation=FIXTURE)
            i = replace(READY, pose35=47 if r.direction>0 else 49)
            j = f1.Inputs(0, 0, 0, 0, permission=True, pressure_ok=True, b_secured=True,
                          blade_up=True, head_clearance_ok=True, tracking_armed=True)
            feedback = f1.Commands()

            def step(speed, encoder, optics=None, **values):
                nonlocal i, j, feedback
                i = replace(i, time=i.time + .2, speed=speed, encoder=encoder,
                            tracking_ready=feedback.tracking_ready, release_ready=feedback.release_ready,
                            f1_exit=values.get("f1_exit_eye", j.f1_exit_eye), **(optics or {}))
                cmd = c.tick(i)
                j = replace(j, time=i.time, handoff_mode=cmd.mode, receiver_speed_mm_s=speed,
                            receiver_ready=cmd.receiver_ready, admit_f1=cmd.admit_f1, **values)
                feedback = a.tick(j)
                self.assertIsNone(a.error)
                self.assertIsNone(c.error)
                return cmd

            v = r.direction * 180
            step(0, 0)
            step(v, v/10, start=True)
            step(v, v*.3, start=False, takeover_eye=True, speed_a_mm_s=180, speed_b_mm_s=180)
            step(v, v*.5, register_eye=True)
            step(v, v*.7, encoder_a_mm=feedback.target_a_mm, encoder_b_mm=feedback.target_b_mm,
                 speed_a_mm_s=0, speed_b_mm_s=0)
            step(v, v*.9, speed_a_mm_s=90, speed_b_mm_s=-90)
            step(v, v*1.1, blade_up=False, blade_down=True, throat_eye=True)
            cmd = step(v, v*1.3, blade_up=True, blade_down=False, f1_exit_eye=True)
            self.assertEqual((feedback.velocity_a_mm_s, feedback.velocity_b_mm_s), (180, -180))
            if r.direction > 0:
                step(v, v*1.3+120, {"eye32": True})
                t = cmd.target
                step(0, t, {"middle_eye": True}, speed_a_mm_s=0, speed_b_mm_s=0)
                self.assertTrue(feedback.release_drives)
                self.assertEqual(step(0, t, release_applied=True).speed, 0)
                self.assertTrue(feedback.release_ready)
                self.assertTrue(step(0,t).request49)
                self.assertEqual(step(0, t, {"pose35":49}).speed, -180)
                self.assertTrue(step(-70, t-4, {"middle_eye": False}).jet40)
                self.assertEqual(feedback.velocity_a_mm_s, 0)


if __name__ == "__main__":
    unittest.main()
