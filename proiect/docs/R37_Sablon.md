# R37 · Șabloanele de pliere pe banda LF 29

**Șablonul din compozit cu fibră de carbon UD de 40 × 4 mm se sprijină pe bandă începând de la Y1451,2.**
Fiecare șablon apasă cu 2,39 N pe ultimii 346,8 mm ai săi. La Y770, jocul inițial este de 2,24 mm. Prosopul ridică șablonul în timpul intrării. Capătul dinspre F1 rămâne deschis, fără prindere.

Rigiditatea unei console de carbon de 4 mm este insuficientă pentru a păstra jocul de 14,6 mm sub greutatea proprie. Fără bandă, formula liniară qL⁴/(8EI) dă circa 265 mm la vârf. Aceasta este o estimare de ordin de mărime la deformare mare. Prima atingere a benzii apare deja la aproximativ 5,5% din încărcarea proprie, când deplasarea este încă mică.

## Materiale și ipoteze

- Varianta activă folosește un profil pultrudat cu fibre unidirecționale în lungul șablonului. **Modulul longitudinal la încovoiere de 120 GPa este o ipoteză de verificat pe epruvetă.** [Fișa Zoltek PX35, pagina 1](https://zoltek.com/wp-content/uploads/TDS_PX35_Pultruded_Profiles.pdf#page=1) indică 140 GPa la tracțiune și 1,6 g/cm³ pentru o placă de 3,2 mm. Am folosit densitatea de 1 600 kg/m³ ca reper. Nu este confirmat un cod comercial de 40 × 4 mm.
- Pentru aluminiu am presupus 69 GPa și 2 700 kg/m³. Pentru inox 304, valorile de 200 GPa și 7 900 kg/m³ provin din [fișa Outokumpu Core 304/4301, pagina 10](https://otke-cdn.outokumpu.com/-/media/files/products/core/outokumpu-core-range-datasheet.pdf?modified=20221122121748&revision=f7b9e135-3cda-4a66-a99c-cf9de462e819#page=10).

## Profil pentru CAD

Cele două șabloane au lățimea de 40 mm și grosimea t de 4 mm în varianta de bază. Am calculat și varianta de 3 mm din același compozit.
Stațiile Y sunt argumentele funcției `local_y` din [LF 29](../modules/LF37/LF_29.scad).
Coordonata locală de-a lungul mesei este y = (Y + 545) / cos θ, cu θ = 0,45920°.
Z se măsoară perpendicular pe masă. Stațiile sunt repere nominale pe axa mesei.

1. De la Y−467 până la încastrarea de la Y−358, intradosul rămâne la Z45. Lungimea după încastrare este L = 2156,069 mm până la Y1798.
2. Pentru stratul uniform h, planul de sprijin este la Z = 30,4 + h. Cu x = y − local_y(−358), u = x/a și δ = 14,6 − h, intradosul pe intervalul 0 ≤ x ≤ a este **Z = 45 − δ u²(6 − 8u + 3u²)**.
3. Pe restul lungimii intradosul urmează planul de sprijin. Extradosul se aproximează prin Z + t. [Datele numerice](R37_Sablon.json) includ cele cinci puncte de control Bézier de gradul patru în coordonate locale y, Z pentru fiecare tranziție.

Toate cotele din tabel sunt în mm. **Y intrare** este stația la care marginea ideală de grosime h întâlnește profilul inițial al șablonului pe banda goală. **Y contact** este începutul sprijinului după stabilizarea pe un strat uniform. La h = 0 stațiile coincid.

| t | h | Y intrare | Tranziție a | Y contact | Lungime pe plan | Z pe plan |
|---|---|---|---|---|---|---|
| 4 | 0 | 1451,2 | 1809,3 | 1451,2 | 346,8 | 30,4 |
| 4 | 3 | 687,7 | 1708,2 | 1350,1 | 447,9 | 33,4 |
| 4 | 6 | 434,2 | 1585,0 | 1227,0 | 571,0 | 36,4 |
| 4 | 8 | 290,6 | 1483,5 | 1125,5 | 672,5 | 38,4 |
| 3 | 0 | 1208,8 | 1566,9 | 1208,8 | 589,2 | 30,4 |
| 3 | 3 | 547,6 | 1479,3 | 1121,3 | 676,8 | 33,4 |
| 3 | 6 | 328,1 | 1372,7 | 1014,6 | 783,4 | 36,4 |
| 3 | 8 | 203,7 | 1284,8 | 926,7 | 871,3 | 38,4 |

## Apăsarea și rezistența la alunecare

Forțele sunt în N. P este reacțiunea concentrată la începutul contactului, D este rezultanta distribuită pe zona plană, iar N₁ = P + D pentru un șablon. N₂ este apăsarea perechii. Ultimele trei coloane dau frecarea totală F = μ N₂ în alunecare, pentru coeficienți ipotetici. Interfața este compozit–bandă la h = 0 și compozit–textil la h > 0.

| t mm | h mm | P | D | N₁ | N₂ | F la μ 0,10 | F la μ 0,30 | F la μ 0,50 |
|---|---|---|---|---|---|---|---|---|
| 4 | 0 | 1,51 | 0,87 | 2,39 | 4,77 | 0,48 | 1,43 | 2,39 |
| 4 | 3 | 1,43 | 1,12 | 2,55 | 5,11 | 0,51 | 1,53 | 2,55 |
| 4 | 6 | 1,33 | 1,43 | 2,76 | 5,52 | 0,55 | 1,66 | 2,76 |
| 4 | 8 | 1,24 | 1,69 | 2,93 | 5,86 | 0,59 | 1,76 | 2,93 |
| 3 | 0 | 0,98 | 1,11 | 2,09 | 4,19 | 0,42 | 1,26 | 2,09 |
| 3 | 3 | 0,93 | 1,27 | 2,20 | 4,41 | 0,44 | 1,32 | 2,20 |
| 3 | 6 | 0,86 | 1,48 | 2,34 | 4,67 | 0,47 | 1,40 | 2,34 |
| 3 | 8 | 0,81 | 1,64 | 2,45 | 4,90 | 0,49 | 1,47 | 2,45 |

Profilul de carbon de 3 mm păstrează 42,2% din rigiditatea la încovoiere a celui de 4 mm. Pe banda goală atinge planul cu 242,4 mm mai devreme și reduce apăsarea perechii cu 0,58 N. La ambele grosimi de carbon, tensiunea longitudinală nominală maximă din greutatea proprie pe banda goală este 12,85 MPa. Calculul exclude concentrările locale din prindere și solicitările între straturi.

## Comparația materialelor

EI este rigiditatea la încovoiere în N·m². Y indică primul contact pe banda goală, în mm. N(h) și F(h) sunt apăsarea și frecarea perechii în N, la grosimea h în mm. Am utilizat același μ ipotetic de 0,30 pentru a izola efectul apăsării. La probă se măsoară separat frecarea fiecărui finisaj.

| Material | t mm | EI | Y | N(0) | N(3) | N(6) | N(8) | F(0) | F(8) |
|---|---|---|---|---|---|---|---|---|---|
| Carbon UD | 4 | 25,60 | 1451,2 | 4,77 | 5,11 | 5,52 | 5,86 | 1,43 | 1,76 |
| Carbon UD | 3 | 10,80 | 1208,8 | 4,19 | 4,41 | 4,67 | 4,90 | 1,26 | 1,47 |
| Aluminiu | 4 | 14,72 | 1024,3 | 10,46 | 10,90 | 11,43 | 11,87 | 3,14 | 3,56 |
| Aluminiu | 3 | 6,21 | 839,1 | 8,63 | 8,92 | 9,26 | 9,55 | 2,59 | 2,86 |
| Inox 304 | 4 | 42,67 | 1021,0 | 30,67 | 31,94 | 33,50 | 34,77 | 9,20 | 10,43 |
| Inox 304 | 3 | 18,00 | 836,3 | 25,29 | 26,12 | 27,13 | 27,96 | 7,59 | 8,39 |

## Calcul static și verificări

Calculul Euler–Bernoulli folosește E în N/mm², ρ în kg/m³, g = 9,81 m/s², I = bt³/12 și q = ρgbt × 10⁻⁹ N/mm, cu b și t în mm. Greutatea este aproximată ca normală la masă. Corecția prin cos θ este sub 0,004%. Se neglijează componenta axială, efectul frecării asupra formei și masa accesoriilor.

Pe deschiderea fără contact se integrează EI w⁽⁴⁾ = q cu deplasarea w pozitivă în jos. Încastrarea impune w(0) = w′(0) = 0. Racordul la plan impune w(a) = δ, w′(a) = w″(a) = 0. Rezultă **a = (72 EI δ / q)^(1/4)**. Panta w′ = 12 δ u(1 − u)² / a rămâne pozitivă în interior. Unghiul relativ maxim în cele 24 de cazuri cu sprijin este 1,24°.

Saltul forței tăietoare la x = a dă P = qa/3. Pe zona plană reazemul compensează q, deci D = q(L − a). Încastrarea preia 2qa/3 și un moment de modul qa²/6. Echilibrul include numai porțiunea de după încastrare. Toate cazurile au 0 < a < L și reacțiuni pozitive. Programul verifică bilanțurile de forțe și momente, jocul unilateral și acordul cu soluția prin suprapunere la 101 poziții pe tranziție.

## Limite și probe

- Straturile de 3, 6 și 8 mm reprezintă grosimi uniforme sub sarcină pe toată zona de sprijin. Un prosop centrat la Y770, lung de 900 mm, se termină la Y1220. Chiar și unul de 2 000 mm se termină la Y1770. Frontul, tivul, coada și revenirea pe banda goală schimbă reacțiunile în timpul trecerii.
- Planul rigid produce o reacțiune concentrată ideală. Presiunea de vârf depinde de compresibilitatea textilei, întinderea benzii și suportul ei. Încovoierea transversală, răsucirea și forțele lamelor rămân de măsurat.
- La probă se măsoară profilul pe banda goală și pe cale continue de grosime cunoscută. Se compară intrarea și ieșirea tivului cu și fără șabloane, forța de pornire și cea în mers. Se verifică separat alunecarea bandă–prosop, deplasarea laterală, urmele și uzura. Frecarea estimată aici acoperă numai contactul inferior al șabloanelor.

Din rădăcina depozitului, `python -B proiect/tools/foaie_r37.py` regenerează acest document și fișierul JSON cu biblioteca standard Python.
