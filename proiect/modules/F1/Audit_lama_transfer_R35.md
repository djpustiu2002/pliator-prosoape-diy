# R35 · Verificarea lamei 16 și a transferului F1

Toate cotele sunt în mm. Calcul nominal din [F1.scad](F1.scad), [F1_Transfer.scad](F1_Transfer.scad) și [geometrie.py](geometrie.py). Verificarea tratează piese rigide, fără prosop. Confirmarea preluării și a forței de pliere cere probă pe material.

[Auditul 3D](Audit_CAD.json) cuprinde 24 de stări cu câte 921 de corpuri. După refacerea degajării lagărului 20.1 pe glisorul 22, primele șase stări au fost recalculate. Toate cele 24 de stări trec pragul de verificare de 0,5 mm³, cu cele 30 de contacte nominale fus–lagăr raportate separat. [Controlul transferului](Audit_Transfer.json) verifică 60 de combinații și include cele patru profile DXF.

## Poziția prinderilor față de suprafața de transport

Înainte de corecție, suporturile ieșeau cu 9,45 pe A și 27,59 pe B deasupra tangentelor superioare prelungite ale benzilor 19 și 20. Valorile de mai jos arată cu cât rămân **sub tangente** piesele R35, în poziție nominală. La deplasarea casetei B, tangenta și prinderile ei se deplasează împreună.

| Reper | A | B | Poziție transversală la stânga |
|---|---:|---:|---|
| Buza de inox | 1,536 | 1,554 | X469 până la X931 |
| Suport T8 complet, inclusiv zona sudurii cu buza | 1,536 | 1,554 | X461–469 |
| Distanțier Ø12 | 11,219 | 5,631 | X435–461 |
| Tija M6 | 14,230 | 8,631 | X427–467 |
| Cap M6 Ø10 | 12,223 | 6,631 | X421–427 |

Suporturile sunt oglindite față de X700. Fețele interioare X469 și X931 lasă 2 mm față de capetele tamburilor și 3 mm față de benzile inferioare. Centrele Y/Z sunt (2722,912) și (2750,917) pe A, respectiv (2925+B,907) și (2953+B,908) pe B. Cele opt M6×40 se reazemă direct pe obraji, intră 40 − 8 − 26 = 6 în suport și rămân retrase 2 față de fața interioară. Zona circulară Ø16 din jurul găurilor rămâne nominal sub tangente cu cel puțin 9,206 pe A și 3,621 pe B. Glisorul 22 păstrează o degajare separată pentru flanșa lagărului 20.1.

Rulează `python verifica_lama_R35.py` din acest director pentru a reproduce [rezultatele](Audit_lama_transfer_R35.json). Scriptul verifică toate cele 30 de corpuri din transfer, inclusiv cele oglindite. Calculează minimul diferenței tangent_z(bandă,Y) − Z pe vârfurile CAD. Distanța buză–bandă proprie la întindere −12, 0 și +12 este de minimum 1,225 pe A și 1,688 pe B. Pragul de 1,5 sub tangentă este **nominal**. La abateri simultane de ±0,15 pe Y și Z, [auditul transferului](Audit_Transfer.json) dă 1,372 pe A și 1,397 pe B. Verifică poziția și planeitatea după sudură, inclusiv cordonul care nu este modelat.

## Cursa, interfețele și jocurile

| B | Rost buze | Interax P16 sus / jos | Y nas sus / jos | Limbă–buză A / B min. | Portlamă–suport A / B min. |
|---:|---:|---:|---:|---:|---:|
| −12 | 24 | 282,98 / 255,21 | 2829,40 / 2836,35 | 7,78 / 9,53 | 20,06 / 39,52 |
| 0 | 36 | 282,89 / 255,11 | 2835,40 / 2842,35 | 13,69 / 15,44 | 20,49 / 41,20 |
| +16 | 52 | 282,97 / 255,20 | 2843,40 / 2850,35 | 21,57 / 23,32 | 21,97 / 44,49 |

Pentru unghiul a de la +10° sus la −10° jos, pivotul p17 este (3232,8+B/2,972). Centrul muchiei nasului este p17 + (−400 cos a − 20 sin a, 400 sin a − 20 cos a). Nasul coboară de la Z1021,76 la Z882,84, deci **138,92 mm** pe verticală, și avansează net cu 6,95 pe Y. Coborârea se face la retragerea cilindrului. Interaxul este distanța de la (3312,8,1241) la p17 + (80 cos a, −80 sin a). Pentru interaxul retras presupus de 242 și cursa 50, rezervele minime sunt 13,11 la retragere și 9,02 la extensie. Confirmă interaxul cu accesoriile reale.

Minimele din tabel sunt distanțe în secțiunea YZ la 81 de unghiuri pe poziție, pas 0,25°. Se reproduc prin distanța Shapely dintre `head_shapes(B,a)` și `section("A")` sau `section("B")` din [verifica_transfer.py](verifica_transfer.py), ultima translatată pe Y cu B. Pentru suport se ia învelișul convex al buzei și al discurilor de rază 8 din `tf_mounts`. Toate minimele din tabel apar la −10°. Cele cinci capete M5, modelate prin dreptunghiul local Y4,55–13,05 și Z42–45 rotit cu −a și translatat la `blade_position(B,a)`, rămân la minimum 22,49 de buze. Vezi și [stările 3D verificate](Audit_lagare_KFL004.json).

**Bolț frontal P16 R35.** Tija Ø10 × 42 ocupă X342–384, cu cap Ø16 × 3 la X339–342. Pe tijă se succed brațul exterior de 8, distanțierul Ø14/10,1 × 3, inelul interior de 14, distanțierul Ø14/10,1 × 6 și levierul de 8. Pachetul are 39 mm. Canalul de probă Ø9,3 × 1,1 începe la 39,2 sub cap. Inelul de reținere de 1 mm este reprezentat prin anvelopa sa. Confirmă canalul cu producătorul inelului ales, toleranțele stivei, accesul pentru montaj și libertatea capului sferic înainte de execuție.

La levierul 18, creșterea maximă a interaxului este √(240²+16²) − 240 = 0,533. Fantele longitudinale permit ±2 sus și ±1 la mijloc, suficiente geometric pentru 0,533 și 0,266. Fanta mediană permite însă și joc longitudinal. Verifică poziția reală a pivotului sub sarcină și reținerea bolțurilor Ø12/Ø6 ale capului. Centrarea la B/2 este poziția nominală impusă de model.
