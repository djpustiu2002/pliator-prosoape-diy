# R35 · Jocuri axiale la tamburi

**39 de tamburi și 82 de lagăre pe 76 de capete.** Cele două capete interioare ale rampelor sunt libere. Jocul minim până la corpul lagărului sau guler este **12 mm**. Cu plăcile și șuruburile incluse, minimul de **11,6 mm** respectă pragul nominal de 10 mm.

[Măsurătorile pe fiecare capăt, în mm](Jocuri_R35.csv) includ pozițiile X, lungimile tuburilor și rezerva de sprijin a benzilor. S este capătul cu X mai mic, D cel cu X mai mare. Tabelul reține minimul pe fiecare grup de tamburi.

| Tamburi | Număr | Lungime tub | Lagăr cu guler | Placă | Fixări | Joc minim | Margine bandă |
|---|---:|---:|---:|---:|---:|---:|---:|
| MO A, B, C | 3 | 1370 | 30 | 25 | 13 | 13 | 138 |
| MO D | 1 | 1295 | 67,5 | 62,5 | 50,5 | 50,5 | 100,5 |
| LF intrare | 1 | 902 | 13 | 36 | 18 | 13 | 141 |
| LF ieșire | 1 | 396 | 27 | 50 | 32 | 27 | 12 |
| LF rampe | 2 | 116 | 13 | 36 | 15,6 | 13 | 6 |
| F1 19 și 20 | 10 | 458 | 13 | 36 | 19 | 13 | 1 |
| F1 21 și 22 | 5 | 444 | 12 | 35 | 18 | 12 | 4 |
| F2 31.1, 31.2, 32.2 | 3 | 386 | 23 | 46 | 26 | 23 | 3 |
| F2 31.3, 32.3 | 2 | 386 | 21,8 | 46 | 23,8 | 21,8 | 3 |
| F2 31.4, 31.5, 32.1, 32.4 | 4 | 386 | 13 | 36 | 17 | 13 | 3 |
| T34 fixe | 5 | 458 | 27 | 22 | 11,6 | 11,6 | 1 |
| T34 3 (rola 37) | 1 | 458 | 73 | 22 | 62,6 | 22 | 1 |
| T34 5 (rola 35) | 1 | 458 | 58 | 22 | 47,6 | 22 | 1 |

## Ce trebuie măsurat la recepție

- **Joc axial.** La cele cinci role fixe T34, verifică mai întâi vârful M8. Abaterile însumate care reduc jocul pot consuma cel mult 1,6 mm la capătul cel mai strâns. Adună deplasarea axială, jumătate din supralungimea tubului centrat, abaterea feței de reazem și ieșirea suplimentară a șurubului sau a gulerului. Verifică ambele capete după strângere.
- **Sprijinul benzii.** F1 19/20 și T34 au numai 1 mm între muchia benzii exterioare și capătul tubului. Măsoară abaterea laterală la mers și la inversare. La consumarea acestei margini, banda ajunge la muchia tamburului.
- **Rampe LF.** Cele două lagăre KFL004 ale fiecărui arbore în consolă sunt pe partea exterioară. La capătul liber se măsoară doar marginea benzii. Câmpurile de joc rămân goale în CSV. La intrarea LF sunt incluse ambele benzi de rampă și ambele benzi centrale.

Aceste rezerve sunt limite geometrice nominale. Toleranțele reale cumulate și mersul lateral al benzilor se confirmă pe prototip.

## Metodă și reproducere

La stânga, jocul este X al feței tubului minus X maxim al piesei. La dreapta, este X minim al piesei minus X al feței tubului. Se includ șuruburile, șaibele și piulițele chiar dacă se află radial în afara tubului. La 35 și 37 se păstrează conservator planul peretelui inclusiv în dreptul ferestrei. La 31.4 și 32.4 se măsoară ambele lagăre de la fiecare capăt. În CSV, `joc_lagar_secundar` indică distanța până la lagărul mai îndepărtat. Verificarea se limitează la montajul axial al tamburilor. Interferențele între module se verifică separat.

- Pentru MO, F1 și T34 se citesc cele patru poziții din `Ansamblu`.
- Pentru LF se folosește `modules/Longitudinal/LF_500_feed.glb`.
- Pentru F2 se compară modelele locale `modules/Presoare/R35_Coaxial_*.glb` la 0 și 66 mm pentru 31, respectiv 0 și 70 mm pentru 32.

Comanda se rulează după exportul modelelor, din directorul care conține `proiect`.

```powershell
python proiect/tools/audit_axial_r35.py
```
