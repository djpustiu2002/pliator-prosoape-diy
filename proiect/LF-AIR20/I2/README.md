# ATF-01 · C380-I2 · proiect în lucru

Bază: [C380-M](../README.md) și [I1](../I1/README.md). [Cerințele integrale](Cerinte.txt) sunt obiective, nu rezultate. W500: 500 × 900, numai F1. W700: 700 × 1400, F1 apoi F2. Lungime fixă maximă 4 m. Exclusiv verificări offline; nu se comandă piese și nu se pune în funcțiune.

**Punct de recuperare 01.** [Generatorul reglajului](LFM/model_i2.py), [cotele de interfață](LFM/interfata.json) și [registrul CAD](LFM/Repere.csv) fixează baza mecanică în coordonatele vechi. Acesta nu este încă utilajul compact. În directorul LFM: `python -B model_i2.py` cu build123d, numpy și trimesh; sursele din I1 trebuie păstrate.

Modelul [HGH15CA](LFM/OEM/LiMo_HGH15CA.step) provine de la [LiMo Bearing, bibliotecă și condiții de utilizare](https://limobearing.com/3d-step-files). Două tronsoane de 280 mm, capete 20/20, patru cărucioare. [Configurarea comercială](https://limobearing.com/hgh15ca-hgw15cc-precision-linear-bearing) trebuie confirmată prin ofertă. LiMo păstrează drepturile asupra modelului și nu avizează acest proiect.

**Punct de recuperare 02.** [Interfețe K36](Contract.md) pentru integrarea compactă. [Palier X875](Palier/README.md), [secțiune](Palier/Sectiune.svg), [STEP local în coordonate I1, comprimat XZ](Palier/Palier_700.step.xz) și [verificări locale](Palier/Verificari.json). Decomprimare: `xz -dk Palier/Palier_700.step.xz`. [Studiul motorului cu frână](Antrenare/README.md) rămâne separat: calibrul nu este o piesă OEM și înlocuirea directă a fost respinsă. Până la integrare, aceste rezultate nu certifică întregul utilaj.

**Punct de recuperare 03.** Surse și exporturi de lucru: [A/B de bază, înaintea canalelor DUO](Transport/AB.step.xz), [portal și lamă F1](F1/F1.step.xz), [F2 și retur C](F2/C.step.xz). STEP cu compresie XZ; extrageți individual înainte de import. [Trase temporale offline](Control/Timpi.csv), [semnale](Control/io.csv), [diferențe geometrice M și I1](AuditBaza/Module.csv). Nu montați direct cele 15 benzi A peste DUO. Modelul compact integrat va avea propriul export distinct.
