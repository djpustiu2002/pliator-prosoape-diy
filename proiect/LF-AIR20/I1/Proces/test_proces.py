"""Regresii fizice și contraexemple. Nu testează un utilaj real."""
import csv
import json
import unittest
from xml.etree import ElementTree as ET
from sectiune import HERE, read_machine, blade, lips, poses, gaps, fit, bridge, MODULES
from capacitate import travel, stop, E
from predare import handoff, ORDER, local_nip


def table(tag):
    with (HERE/(tag+'.csv')).open(encoding='utf-8') as file:
        return list(csv.DictReader(file,delimiter=';'))


class TestProces(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p,cls.meta=read_machine()
        cls.grid=[{k:float(v) for k,v in r.items()} for r in table('B')]

    def test_datum(self):
        self.assertEqual(self.meta['noduri'],1165)
        self.assertAlmostEqual(self.meta['lungime_mm'],4801.524,2)
        self.assertAlmostEqual(self.p['la'].bounds[2],2440,2)
        self.assertAlmostEqual(self.p['lb'].bounds[0],2476,2)
        self.assertLess(blade(self.p,0,10).hausdorff_distance(self.p['blade']),1e-6)
        self.assertAlmostEqual(blade(self.p,-12,-10).bounds[1],882.742,2)
        self.assertAlmostEqual(blade(self.p,0,-10).centroid.x-blade(self.p,-12,-10).centroid.x,6)

    def test_lips_and_clearances(self):
        for v in lips(self.p):
            self.assertGreater(v['tiv_1'],0)
            self.assertLess(v['tiv_2'],0)
            self.assertGreater(v['minim_4_colturi'],1)
        for b,t,clearance in ((-12,7.5,6.034),(0,10.,12.025)):
            g=gaps(self.p,poses(self.p),b)
            self.assertAlmostEqual(g['j_banda_20'],clearance,2)
            self.assertEqual(g['unghi_banda_20'],-10)
            self.assertLess(g['j_buza_A'],g['j_banda_19'])
            self.assertGreater(g['g_min'],2*t)
            self.assertEqual(g['t3_B_max']<t,b==-12)

    def test_window(self):
        self.assertEqual(len(self.grid),57)
        self.assertTrue(all(a['t3_B_max']<b['t3_B_max'] and a['g_min']<b['g_min']
                            for a,b in zip(self.grid,self.grid[1:])))
        for t in (7.5,10,12,15):
            self.assertFalse(fit(self.grid,t,t,2*t,2*t)[1])
        self.assertEqual(fit(self.grid,7.5,7.5,15,30)[2],[-7.5,-7,-6.5,-6,-5.5,-5,-4.5])
        self.assertIn(0,fit(self.grid,10,10,20,36)[2])
        self.assertNotIn(0,fit(self.grid,10,12,20,36)[2])
        self.assertNotIn(0,fit(self.grid,10,10,33,36)[2])
        for invalid in (-1,0,float('inf'),float('nan')):
            with self.assertRaises(ValueError):
                fit(self.grid,7.5,invalid,15,30)

    def test_routes(self):
        for w,b,t in [(500,-12,15),(700,0,20),(700,0,24)]:
            rows,report=handoff(self.p,b,w,t,step=.5)
            self.assertEqual(tuple(s['pozitie'] for s in rows),ORDER if w==700 else (49,))
            self.assertGreater(report['marja_31B'],0)
            if w==500:
                self.assertIsNone(rows[0]['Z32'])
                self.assertAlmostEqual(rows[0]['Y_predare'],2477.78,1)
            else:
                self.assertGreater(min(s['acoperire_32'] for s in rows),50)
                self.assertAlmostEqual(rows[-1]['avans_arc_fix'],57.91,1)
                self.assertAlmostEqual(rows[-1]['avans_fata_fixa'],54.70,1)
                self.assertLess(report['marja_31A'],19)
                self.assertGreater(report['dist_libera_32_31A'],149)
                self.assertTrue(all(a['Z32']>b['Z32'] for a,b in zip(rows,rows[1:])))

    def test_rollers_not_sufficient(self):
        for w,b,t in [(500,-7,15),(700,0,20)]:
            nip=local_nip(self.p,b,w,t)
            self.assertAlmostEqual(nip['g_calc'],t,2)
            arm=handoff(self.p,b,w,t,step=.5)[1]
            self.assertEqual(arm['marja_31A']>nip['dist_pana_la_iesire'],w==500)

    def test_crossing(self):
        rows=list(bridge(self.p,self.grid))
        self.assertAlmostEqual(rows[0]['coborare_aditionala'],10.25,2)
        self.assertTrue(all(a['coborare_aditionala']>b['coborare_aditionala'] and
                            a['rotire_suplimentara_deg']>b['rotire_suplimentara_deg']
                            for a,b in zip(rows,rows[1:])))

    def test_historic_offset(self):
        history=json.loads((MODULES/'F1/Audit_ciclu_R29.json').read_text(encoding='utf-8'))
        old=next(q for q in history['formate'] if q['W_mm']==500)
        change=old['cursa_limba'][-1]['cedare_mm']
        current=handoff(self.p,-12,500,15,step=.5)[0][0]['Y_predare']
        self.assertLess(abs((old['canal'][-1][0]-380)-(current+change/2)),.01)
        self.assertAlmostEqual(old['compresie_B_fara_cedare_mm'],1.465,2)

    def test_presser_clearance(self):
        arms=table('presoare')
        self.assertEqual(len(arms),30)
        self.assertTrue(all(float(r['joc_F1'])>5 and float(r['joc_tub_40'])>17 for r in arms))
        self.assertTrue(all(r['presor']!='32' for r in arms if r['W']=='500'))

    def test_speed(self):
        self.assertAlmostEqual(stop(160,800,.04),22.4)
        self.assertAlmostEqual(travel(32,160,800),.4)
        self.assertGreater(stop(1000/3,800,.04),309.512-260)
        self.assertLess(E['Y_confirmare_aval_propusa'],E['Y_iesire_E50'])
        self.assertTrue(all(float(r['plafon_ideal_h'])<600 for r in table('ritm')))
        self.assertTrue(all(float(r['marja_260'])<0 for r in table('separare') if float(r['ritm_h'])>=600))

    def test_duo(self):
        q=[r for r in table('duo') if r['tau_ms']=='0' and r['tip']=='DUO']
        self.assertEqual(q[0]['aport_L20'],q[1]['aport_L20'])
        self.assertEqual([int(v['axe_acoperite_centrat']) for v in q],[18,30])

    def test_sheet(self):
        root=ET.parse(HERE/'F1.svg').getroot()
        self.assertEqual(root.get('width'),'420mm')
        self.assertIn('6,03',''.join(root.itertext()))


if __name__=='__main__':
    unittest.main()
