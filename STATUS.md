# Stadiu · R39-C · 16 decembrie 2026

**Etapa activă este [plierea longitudinală fără role presoare](proiect/R39/README.md).** Șase benzi centrale, două racorduri scurte, două lame portante și șabloane libere la ieșire. F1 și F2 rămân suspendate. Nu se debitează și nu se comandă piese după această revizie.

[Secțiuni interactive](proiect/R39/Sectiuni.html) · [GLB pentru 50 × 90](proiect/modules/LF39/LF39C_500_feed.glb) · [STEP comprimat](proiect/R39/R39C_LF_500_STEP.zip) · [Tracțiune](proiect/R39/tractiune/Schiuri.md) · [Service](proiect/R39/Service_Girbau.md) · [Pregătire atelier](proiect/R39/atelier/Atelier.md)

Prioritatea este măsurarea aderenței pe ambele mese, a frecării sub șabloane și a forței necesare susținerii cozii. La 50 × 90 cm rezerva calculată este mică. La ±20 mm abatere modelul nu atinge precizia cerută. Înregistrările de mai jos sunt istorice.

---

# Stadiu · R38 · 15 decembrie 2026

**Etapa activă este exclusiv plierea longitudinală. F1 și F2 rămân suspendate.** Nu este o versiune pentru execuție. Nu folosiți listele de debitare din reviziile precedente pentru acest modul.

[Decizia și rezultatele](proiect/R38/README.md) · [Simulare HTML de descărcat](proiect/R38/Simulare_LF38.html) · [GLB 50 × 90](proiect/modules/LF38/LF38_500_feed.glb) · [STEP comprimat](proiect/R38/R38_LF_500_STEP.zip) · [Cote pe formate](proiect/R38/Retete.csv) · [Surse](proiect/R38/Surse_LF.md) · [Riscuri](proiect/R38/Riscuri.md)

Două poziții manuale ale rampelor la 33 mm distanță, lame pregătite înainte de alimentare și ghidaje reglabile. Cele patru formate au fost studiate în secțiune. Rămân de rezolvat centrarea robustă la ±20 mm, păstrarea tivului, rigiditatea și eliberarea după cele două mișcări. Rezultatele sunt digitale. [Metoda și limitele](proiect/R38/Metoda.md)

[Arhiva R37 A1](proiect/R37/Prim_exemplar/README.md) separă configurația simplificată de vechiul studiu cu F2. Nu se construiește un banc separat.

---

## Istoric R36 · instrucțiuni depășite

### Stadiu R36 · 14 decembrie 2026

**Prototip pentru revizuire.** Baza a fost 516c2b51, auditul primit este în d0d047a2. [Raportul R36](proiect/docs/R36_Audit.md) prevalează asupra documentelor vechi de modul.

- Două benzi laterale continue, cu tamburul comun în față, șase role scurte cu ax fix, suporturi de retur, portal ridicat și fante de reglaj. La 50 × 90 există risc de pierdere a marginii la ±20 mm.
- F1 cu lamă. F2 cu J40 pe B și o singură inversare pentru formatele mari. La varianta 47 → 49, baza se deplasează vertical cu până la 59,36 mm sub pachet. Urmărește poziția tivului și preluarea cu 31 înaintea oricărei acceptări.
- [Patru poziții CAD](proiect/Ansamblu/Audit_interfete.json), [86 de capete](proiect/docs/Jocuri_R36.csv), [control de atelier](proiect/Atelier/Control_1la1.json) și [recitire STEP](proiect/docs/R36_STEP.json). Rezultatele se aplică numai pieselor modelate și combinațiilor testate.
- Varianta T3 pentru pereții 34 economisește estimativ 9,51 kg cu ranforsările propuse. T5 rămâne activ până la validarea rigidității, accesului și a cotelor de reazem.
- Logica de control este offline. Înainte de construcție rămân de închis fixările și toleranțele, selecția componentelor, protecțiile, proiectarea electrică și pneumatică și probele cu textile. Nu extrapola testele software la utilizarea de către operator.
