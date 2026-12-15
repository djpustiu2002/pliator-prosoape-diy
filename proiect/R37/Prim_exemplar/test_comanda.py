"""Trasee sintetice. Duratele și reperele din generator nu sunt cote de utilaj."""
import unittest
from dataclasses import replace
from comanda import Ciclu, Masura, Citire, Cerere, Simulare, FORMATE, LF


G = Simulare(.025, 30, .12, .25, 5)


def profil(w):
    l = FORMATE[w]
    i = Citire(0,w,0,0,0,permisie=True,presiune=True,senzori=True,aval=True,
               reglat=True,amonte_oprit=True,liber=True,stanga="PARK",dreapta="PARK",lama="SUS")
    yield i

    def pas(**kw):
        nonlocal i
        v = kw.get("v34",i.v34)
        i = replace(i,t=i.t+.02,e34=i.e34+(v+i.v34)*.01,**kw)
        return i

    yield pas(start=True,masura=Masura(w+5,l,-20,1),liber=False,o_piesa=True)
    yield pas(start=False,masurat_din_nou=True,masura=Masura(w+5,l,-5,.25))
    yield pas(masura=None,masurat_din_nou=False,amonte_oprit=False)
    yield pas(lf_centrat=True,amonte_oprit=True)
    for _,s,d in LF:
        yield pas(stanga=s,dreapta=d)
    yield pas(reper_f1=True,lf_centrat=False,sincron=True,amonte_oprit=False)
    for x in range(2,l//2+1,2):
        yield pas(e_f1=x,amonte_oprit=x==l//2)
    yield pas(lama="CURSA")
    yield pas(lama="JOS",rost=True)
    yield pas(lama="CURSA")
    yield pas(lama="SUS")
    for k in range(l//4+11):
        # Fronturi decalate artificial în număr de citiri.
        yield pas(v34=-100,iesire_f1=1<=k<l//4+1,p31=5<=k<l//4+5,p50=10<=k<l//4+10,
                  rost=k<l//4+1,reper_f1=False,amonte_oprit=k>=l//4+1)
    for _ in range(10):
        yield pas(v34=0,liber=True,o_piesa=False)


class TestPrim(unittest.TestCase):
    def test_formate(self):
        for w,l in FORMATE.items():
            m = Ciclu(w,G)
            cereri = []
            for i in profil(w):
                c = m.pas(i)
                self.assertIsNone(m.eroare)
                self.assertIn(c.v34,(0,-100))
                if i.lama != "SUS":
                    self.assertEqual((c.va,c.vb,c.v34),(0,0,0))
                if c.gata:
                    self.assertTrue(i.liber and i.v34==0)
                cereri.append(c)
            self.assertTrue(cereri[-1].gata)
            self.assertEqual(sum(c.lama=="JOS" and p.lama!="JOS" for p,c in zip(cereri,cereri[1:])),1)
            self.assertEqual(m.tinta,l/2)
            self.assertEqual(m.cozi,{"iesire_f1","p31","p50"})
        with self.assertRaises(ValueError):
            Ciclu(1000,G)

    def test_limite(self):
        for w,l in FORMATE.items():
            for dupa,dx,unghi in ((False,20,1),(True,5,.25)):
                for semn in (-1,1):
                    a = Masura(w+semn*5,l,semn*dx,semn*unghi)
                    self.assertTrue(a.acceptata(w,dupa))
                    for eroare in (dict(latime=w+6),dict(deplasare=dx+.01),dict(unghi=unghi+.01),
                                   dict(lungime=l-1),dict(latime=None),dict(unghi=float("nan"))):
                        self.assertFalse(replace(a,**eroare).acceptata(w,dupa))

    def test_blocare(self):
        for etapa,kw in (("BLOCAT",dict(start=True)),("ASTEPT",dict(o_piesa=False)),
                         ("RECENTRARE",dict(masura=Masura(500,900,20,1))),
                         ("RECENTRARE",dict(masura=None)),("LF",dict(stanga="FOLD")),
                         ("TRANSFER",dict(sincron=False)),("COBOR",dict(presiune=False)),
                         ("RIDIC",dict(rost=False)),("EVACUARE",dict(v34=100)),
                         ("EVACUARE",dict(p50=True)),("EVACUARE",dict(e34=-999)),
                         ("EVACUARE",dict(format_blocat=700)),("EVACUARE",dict(aval=False)),
                         ("EVACUARE",dict(permisie=False)),("EVACUARE",dict(senzori=False)),
                         ("EVACUARE",dict(stop=True)),("OPRIRE",dict(liber=False)),
                         ("GATA",dict(start=True))):
            with self.subTest(etapa=etapa,kw=kw):
                m = Ciclu(500,G)
                for i in profil(500):
                    if m.faza == etapa:
                        self.assertEqual(m.pas(replace(i,**kw)),Cerere())
                        self.assertEqual(m.faza,"DEFECT")
                        self.assertEqual(m.pas(i),Cerere())
                        break
                    m.pas(i)
                else:
                    self.fail("Etapa nu s-a atins")

    def test_coada_prematura(self):
        m = Ciclu(700,G)
        for i in profil(700):
            if i.p31:
                m.pas(replace(i,iesire_f1=False))
                break
            m.pas(i)
        self.assertEqual(m.faza,"DEFECT")

    def test_remasurare(self):
        m = Ciclu(500,G)
        p = profil(500)
        m.pas(next(p))
        m.pas(next(p))
        i = next(p)
        for k in range(10):
            self.assertEqual(m.pas(replace(i,t=i.t+.02*k,masurat_din_nou=False)),Cerere())
            self.assertEqual(m.faza,"RECENTRARE")
        self.assertEqual(m.pas(replace(i,t=i.t+.20)).v28_29,100)


if __name__=="__main__":
    unittest.main()
