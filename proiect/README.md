# Pliator de prosoape • dosarul de lucru

Utilaj cu alimentare înclinată și două pliuri longitudinale în treimi. Prosopul de 50 × 90 cm are un singur pliu transversal, cu lama F1. Rețetele de 70 × 140, 90 × 180 și 100 × 200 cm trec și prin F2. Ambele trasee predau către aceeași evacuare.

- [Proiectarea pe etape cu vederi 3D cumulate](docs/Etape_de_proiectare.md)
- [Ansamblul complet în poziție de pliere](Ansamblu/Utilaj_Pliere.glb) și [auditul de interferențe](Ansamblu/Audit_interfete.json)
- [Instrucțiuni de execuție și montaj](docs/Executie_si_montaj.md) și [benzi și aprovizionare](docs/Benzi_si_aprovizionare.md). Folosește [BOM R35](Atelier/BOM_R35.csv) și [registrul de reimport](Atelier/Control_1la1.json).
- [Fișa de recepție a prototipului](docs/Receptie_prototip.md)
- [Auditul traseului, tracțiunii și protecțiilor](docs/Audit_functional_si_siguranta.md)
- [Prinderile R35](docs/R35_Pivoti_coaxiali.md) și [jocurile măsurate](docs/Jocuri_R35.md)

| Ansamblu | Document și sursă |
|---|---|
| Alimentare 28 | [Alimentare](modules/Alimentare/R17_Alimentare_atelier.md), [montaj editabil](modules/Alimentare/R17_Alimentare.scad) |
| Măsurarea lățimii | [Stație LAT cu profilometru și teste de măsurare](modules/Latime/README.md) |
| Longitudinal 29 | [Ansamblu editabil](modules/Longitudinal/LF_29.scad) |
| F1, transportoare 5 și 6, limbă 16, levier 18 | [Montaj și cote](modules/F1/README.md), [ansamblu editabil](modules/F1/F1.scad), [secvență](docs/F1_Secventa.md), [montajul și auditul R29](docs/F1_Ciclu_R29.md) |
| Presoare 31/32 și evacuare 50 | [Montajul actual](modules/Presoare/README.md), [studiu număr de role și tracțiune](docs/Presoare_numar_role_si_tractiune.md), [ansamblu editabil](modules/Presoare/R35_Pivot_coaxial.scad), [secvență offline](control/R31_secventa_F2.py) |
| Rola 35, compensator 37, bucla 34 | [Montaj R27, SC50 și opritoare](modules/Transport34/R27_Montaj_SC50.md), [bucla 34 editabilă](modules/Transport34/R25_Modul_34.scad), [antrenare M34](modules/Transport34/M34_Actionare.scad) |
| Acționări și automatizare de probă | [Montaj pneumatic](docs/Montaj_pneumatic.md), [secvență](control/R25_secventa_transversala.py), [indexare](control/R25_indexare35.py) |

Datum comun în milimetri. X700 este axa textilelor, Y crește în sensul alimentării, Z măsoară înălțimea față de pardoseală. Formatul GLB utilizează metri. Profilele DXF de atelier se exportă în milimetri la scară 1:1. Pentru componentele comerciale nou selectate, folosește modelul CAD al producătorului sau reconstruiește interfețele după desenul modelului exact. Verifică în ansamblu gabaritul, găurile, fețele și piesele de fixare. Notează sursa, codul și dimensiunile folosite înaintea debitării pieselor conjugate. [Starea actuală](../STATUS.md)

Modul de pliere și traseele 19, 20, 21, 22, 31, 32 și 34 sunt ancorate în schițele Jensen. Exemplarul Tematic Pro cu lame este reper pentru masa longitudinală. Brevetul publică desene schematice; coordonatele, diametrele și lungimile rezultate din digitizare sunt cote de proiect. Dimensiunile pieselor cumpărate provin din fișele indicate în dosarele de modul. [Jensen US5540647A, fig. 1–5](https://patents.google.com/patent/US5540647A/en#description)

## Regenerarea fișierelor

De la rădăcina depozitului, cu Python 3.12 și OpenSCAD disponibil în PATH sau instalat la calea implicită Windows, rulează în ordine.

```powershell
python -m pip install -r proiect/requirements.txt
python proiect/tools/genereaza_catalog_asahi.py --descarca
python proiect/modules/Longitudinal/verifica_rampe.py
python proiect/modules/Longitudinal/verifica_montaj_lf.py
python proiect/modules/F1/verifica_cad.py --lagare
python proiect/modules/F1/verifica_transfer.py
python proiect/modules/F1/verifica_lama_R35.py
python proiect/modules/Presoare/genereaza_coaxial.py
python proiect/modules/Presoare/verifica_coaxial.py
python proiect/tools/asambleaza.py --coaxial
python proiect/tools/vederi_r35.py
python proiect/tools/audit_axial_r35.py
python proiect/tools/debitare.py --coaxial
python proiect/tools/lista_atelier.py
python proiect/control/F1_secventa.py
python proiect/control/R31_secventa_F2.py
```

Exportul STEP al ansamblului este fațetat, pentru vizualizare. Necesită spațiu de lucru suplimentar și mai multă memorie la reimport. Pentru contururi folosește STEP individual și DXF din Atelier. Opțiunea de mai jos verifică numărul de solide declarate și închiderea fișierului, fără reimport integral.

```powershell
python proiect/tools/export_ansamblu_step.py proiect/Ansamblu/Audit_interfete.json R35_Ansamblu_Maini.step --fara-reimport
```
