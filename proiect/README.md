# C380-M · 19.12.2026 · după auditul din 18 decembrie

[Audit și decizii](LF-AIR20/AUDIT_C380.md) · [105 repere OEM](LF-AIR20/oem/README.md) · [Mese și secțiuni](LF-AIR20/mese/README.md) · [Transmisii și BOM](LF-AIR20/transmisii/README.md) · [Cicluri 50 × 90 și 70 × 140](LF-AIR20/ciclu/README.md)

[GLB cu mese](LF-AIR20/mese/Mese_C380.glb) · [Montaj de referință și STEP pe module](LF-AIR20/ansamblu/README.md) · [Presoare F2](LF-AIR20/aval/Simplificare.md) · [Șabloane](LF-AIR20/SABLOANE_REGLAJ.md)

**Studiu, fără aprobare de execuție sau achiziție.** Joc calculat flanșă–34 de 5,42 mm. Lungimea actuală este 4.802 mm. Transmisia externă A se studiază separat. Rămân de rezolvat compactarea, aderența, fixările, protecțiile și semnalele din scanarea integrală. Rezultatele sunt digitale.

# LF-AIR20 · transport comun și reglaje · 17.12.2026

**[Dosar activ](LF-AIR20/README.md)** · [Variante cu 2 și 4 țevi rotunde](LF-AIR20/COMPARATIE_VARIANTE.md) · [Compactare și PLC](LF-AIR20/COMPACT.md) · [Mișcare locală](LF-AIR20/Miscare.html) · [Audit](LF-AIR20/AUDIT_TEHNIC.md)

Pliere longitudinală pneumatică la oprire. Modele LF independente pentru 50 × 90 și 70 × 140 cm. Lungimea maximă solicitată de 1800 mm intră în studiul C380. Coada poate ieși în mers în ipoteza transportului controlat. F1 păstrează lama transversală. F1 și F2 alimentează sincron. Cutele strict estetice se înregistrează separat. Fără aprobare pentru execuție, achiziții sau probe sub presiune.

## Istoric

Toate direcțiile anterioare de mai jos se citesc în contextul reviziei lor. [Promptul de referință](LF-AIR20/../R39/PROMPT_CODEX_AUDIT_INDUSTRIAL.md) este completat de studiul noilor cerințe de compactare.

---

# Dosarul tehnic · R39-C · 16 decembrie 2026

**Etapa activă este [plierea longitudinală fără role presoare](R39/README.md).** Șase benzi centrale, două racorduri scurte, două lame portante și șabloane libere la ieșire. F1 și F2 rămân suspendate. Nu se debitează și nu se comandă piese după această revizie.

[Secțiuni interactive](R39/Sectiuni.html) · [GLB pentru 50 × 90](modules/LF39/LF39C_500_feed.glb) · [STEP comprimat](R39/R39C_LF_500_STEP.zip) · [Tracțiune](R39/tractiune/Schiuri.md) · [Service](R39/Service_Girbau.md) · [Pregătire atelier](R39/atelier/Atelier.md)

Prioritatea este măsurarea aderenței pe ambele mese, a frecării sub șabloane și a forței necesare susținerii cozii. La 50 × 90 cm rezerva calculată este mică. La ±20 mm abatere modelul nu atinge precizia cerută. Înregistrările de mai jos sunt istorice.

---

# Dosarul tehnic · R38 · 15 decembrie 2026

**Etapa activă este exclusiv plierea longitudinală. F1 și F2 rămân suspendate.** Nu este o versiune pentru execuție. Nu folosiți listele de debitare din reviziile precedente pentru acest modul.

[Decizia și rezultatele](R38/README.md) · [Simulare HTML de descărcat](R38/Simulare_LF38.html) · [GLB 50 × 90](modules/LF38/LF38_500_feed.glb) · [STEP comprimat](R38/R38_LF_500_STEP.zip) · [Cote pe formate](R38/Retete.csv) · [Surse](R38/Surse_LF.md) · [Riscuri](R38/Riscuri.md)

Două poziții manuale ale rampelor la 33 mm distanță, lame pregătite înainte de alimentare și ghidaje reglabile. Cele patru formate au fost studiate în secțiune. Rămân de rezolvat centrarea robustă la ±20 mm, păstrarea tivului, rigiditatea și eliberarea după cele două mișcări. Rezultatele sunt digitale. [Metoda și limitele](R38/Metoda.md)

[Arhiva R37 A1](R37/Prim_exemplar/README.md) separă configurația simplificată de vechiul studiu cu F2. Nu se construiește un banc separat.

---

## Istoric R36 · instrucțiuni depășite

### Dosarul R36

[Audit și limite](docs/R36_Audit.md) · [Poziție suplimentară la încărcare](Ansamblu/Utilaj_Intrare.glb) · [Calcul trecere sub șablon](docs/R36_Margini.csv) · [Stare proiect](../STATUS.md)

Utilaj cu alimentare înclinată și două pliuri longitudinale în treimi. Prosopul de 50 × 90 cm are un singur pliu transversal, cu lama F1. Rețetele de 70 × 140, 90 × 180 și 100 × 200 cm trec și prin F2. Ambele trasee predau către aceeași evacuare.

- [Proiectarea pe etape cu vederi 3D cumulate](docs/Etape_de_proiectare.md)
- [Ansamblul complet în poziție de pliere](Ansamblu/Utilaj_Pliere.glb) și [auditul de interferențe](Ansamblu/Audit_interfete.json)
- [Instrucțiuni de execuție și montaj](docs/Executie_si_montaj.md) și [benzi și aprovizionare](docs/Benzi_si_aprovizionare.md). Folosește [BOM R36](Atelier/BOM_R36.csv) și [registrul de reimport](Atelier/Control_1la1.json).
- [Fișa de recepție a prototipului](docs/Receptie_prototip.md)
- [Auditul traseului, tracțiunii și protecțiilor](docs/Audit_functional_si_siguranta.md)
- [Prinderile R35](docs/R35_Pivoti_coaxiali.md) și [jocurile măsurate](docs/Jocuri_R36.md)

| Ansamblu | Document și sursă |
|---|---|
| Alimentare 28 | [Alimentare](modules/Alimentare/R17_Alimentare_atelier.md), [montaj editabil](modules/Alimentare/R17_Alimentare.scad) |
| Măsurarea lățimii | [Stație LAT cu profilometru și teste de măsurare](modules/Latime/README.md) |
| Longitudinal 29 | [Ansamblu editabil](modules/Longitudinal/LF_29.scad) |
| F1, transportoare 5 și 6, limbă 16, levier 18 | [Montaj și cote](modules/F1/README.md), [ansamblu editabil](modules/F1/F1.scad), [secvență](docs/F1_Secventa.md), [montajul și auditul R29](docs/F1_Ciclu_R29.md) |
| Presoare 31/32 și evacuare 50 | [Montajul actual](modules/Presoare/README.md), [studiu număr de role și tracțiune](docs/Presoare_numar_role_si_tractiune.md), [ansamblu editabil](modules/Presoare/R35_Pivot_coaxial.scad), [secvență offline](control/R36_secventa.py) |
| Rola 35, compensator 37, bucla 34 | [Montaj R27, SC50 și opritoare](modules/Transport34/R27_Montaj_SC50.md), [bucla 34 editabilă](modules/Transport34/R25_Modul_34.scad), [antrenare M34](modules/Transport34/M34_Actionare.scad) |
| Acționări și automatizare de probă | [Montaj pneumatic](docs/Montaj_pneumatic.md), [secvență offline](docs/R36_Control.md), [geometria J40](docs/R36_J40.json) |

Datum comun în milimetri. X700 este axa textilelor, Y crește în sensul alimentării, Z măsoară înălțimea față de pardoseală. Formatul GLB utilizează metri. Profilele DXF de atelier se exportă în milimetri la scară 1:1. Pentru componentele comerciale nou selectate, folosește modelul CAD al producătorului sau reconstruiește interfețele după desenul modelului exact. Verifică în ansamblu gabaritul, găurile, fețele și piesele de fixare. Notează sursa, codul și dimensiunile folosite înaintea debitării pieselor conjugate. [Starea actuală](../STATUS.md)

Modul de pliere și traseele 19, 20, 21, 22, 31, 32 și 34 sunt ancorate în schițele Jensen. Exemplarul Tematic Pro cu lame este reper pentru masa longitudinală. Brevetul publică desene schematice; coordonatele, diametrele și lungimile rezultate din digitizare sunt cote de proiect. Dimensiunile pieselor cumpărate provin din fișele indicate în dosarele de modul. [Jensen US5540647A, fig. 1–5](https://patents.google.com/patent/US5540647A/en#description)


## Reproducerea R36

Python 3.12 și OpenSCAD în PATH sau la calea implicită Windows. Rulează din rădăcină într-o copie de lucru. Exportul rescrie rezultatele locale. Fișierele CAD din Catalog există deja. Scripturile istorice genereaza_coaxial și verifica_coaxial pot rescrie configurația veche a presoarelor. Folosește sursele de modul din acest commit.

```powershell
python -m pip install -r proiect/requirements.txt
python -B -X utf8 proiect/modules/Longitudinal/verifica_rampe.py
python -B -X utf8 proiect/control/R36_intrare.py
python -B -X utf8 proiect/modules/Longitudinal/verifica_montaj_lf.py
python -B -X utf8 proiect/modules/Presoare/verifica_j40_r36.py
python -B -X utf8 proiect/tools/asambleaza.py --coaxial
python -B -X utf8 proiect/tools/asambleaza.py --intrare
python -B -X utf8 proiect/tools/vederi_r35.py
python -B -X utf8 proiect/tools/interfete_r36.py
python -B -X utf8 proiect/tools/audit_axial_r35.py
python -B -X utf8 proiect/tools/debitare.py --coaxial
python -B -X utf8 proiect/tools/lista_atelier.py
python -B -X utf8 proiect/tools/registru_r36.py --check
python -B -X utf8 proiect/tools/tabla_r36.py
python -B -X utf8 proiect/control/test_R36.py -v
python -B -X utf8 proiect/control/R36_cronograma.py
python -B -X utf8 proiect/tools/export_ansamblu_step.py proiect/Ansamblu/Audit_interfete.json R36_Ansamblu_J40.step --fara-reimport
python -B -X utf8 proiect/tools/recitire_step.py R36_Ansamblu_J40.step
```

[Registre](Atelier/) actualizate prin registru_r36.py fără opțiunea --check. [STEP](docs/R36_STEP.json) fațetat de ansamblu pentru vizualizare. Pentru piese folosește solidele individuale și DXF, cu restricțiile din audit.
