# R38 · Pliul longitudinal al prosoapelor

**15 decembrie 2026 · Studiu digital. F1 și F2 suspendate. Fără debitare, comenzi sau exploatare.**

[Simulare interactivă offline](Simulare_LF38.html) · [Model 3D la 50 × 90](../modules/LF38/LF38_500_feed.glb) · [STEP comprimat](R38_LF_500_STEP.zip) · [Reglaje calculate](Retete.csv) · [Surse](Surse_LF.md) · [Audit și reproducere](Metoda.md)

Pentru vizualizare, descărcați HTML-ul și deschideți-l în browser. Selectați dimensiunea, apoi **Pornește**. Butoanele **Stânga** și **Dreapta** separă cele două faze. Cursorul de jos calculează separat influența centrării.

## Decizie

Păstrăm două lame orizontale succesive și șabloanele cu ieșire liberă. Am făcut rampele laterale reglabile între loturi, cu două poziții, și am mutat pregătirea lamelor înainte de intrarea prosopului. Nu este necesar un jet direct asupra frotirului în această variantă. Cilindrii lamelor au în continuare nevoie de aer. [Jensen EP0505318B1, fig. 1–4](https://patents.google.com/patent/EP0505318B1/en#description) documentează principiul. [Alternativa pneumatică pe masă plană](https://patents.google.com/patent/US3502322A/en#description) implică și fixarea centrului și întoarcerea curentului. Nu dispunem de măsurători privind desprinderea tivului prin suflare.

**Încă nu putem garanta pliul la o intrare necorectată de ±20 mm.** Există suficient material pentru a acoperi banda în calculul firului întins. Într-o secțiune flexibilă de 50 × 90, cu mai multe abateri combinate, capătul ajunge doar cu 20,78 mm dincolo de marginea interioară a benzii de 25. Niciuna dintre metode nu măsoară forța de aderență. O rampă care susține materialul nu îl și centrează.

## Ce arată simulările

Am testat 4 formate, straturi ipotetice de 3, 5 și 8 mm și reglajul de referință fără corecție. La lățime reală variabilă, abatere de poziție ±20 mm și rotire ±1°, modelul geometric indică aceeași problemă la toate formatele. Un tiv ajunge prea departe, celălalt prea puțin. Pentru prima variantă, condiția propusă este eroare laterală reziduală de cel mult **3 mm pe fiecare muchie**, incluzând incertitudinea de măsurare. Reperarea se face înainte de pliu. [Control offline](reperare.py)

| Format cm | Deschidere rampe mm | Între liniile de pliu la strat de 5 mm | Cursa activă a fiecărei lame | Abatere maximă la centru* | La ±3 mm* | La extreme combinate* |
|---|---:|---:|---:|---:|---:|---:|
| 50 × 90 | 326 | 156,67 | 192,67 | 5,89 | 8,97 | 36,89 |
| 70 × 140 | 392 | 223,33 | 251,33 | 5,89 | 8,94 | 40,95 |
| 90 × 180 | 392 | 290,00 | 318,00 | 5,76 | 8,77 | 44,94 |
| 100 × 200 | 392 | 323,33 | 351,33 | 5,68 | 8,70 | 46,92 |

\* Abateri absolute în mm în secțiunea calculată, față de șablonul opus, cu lame pregătite, μ lamă = 0,20 și corecții de grosime. Maximele acoperă cele trei grosimi, nu numai 5 mm. Extremele înseamnă o singură aripă scurtată sau prelungită cu 31, 35, 39 sau 41 mm, în funcție de format. Includ rotirea, abaterea de lățime și descentrarea. Nu sunt toleranțe garantate ale produsului la evacuare.

**Pragul de studiu ales este 10 mm.** Modelul cu un singur strat pe fiecare clapă și cu centru fix trece acest filtru pe secțiunile centrate și la ±3 mm. Rezultatul după ieșirea de pe șabloane, schimbarea frecării pe tivuri și variația pe lungime rămân necunoscute. Un pachet corect după eliberare nu a fost demonstrat. Nu avansăm la F1 sau F2.

## Ce am schimbat în mecanică

1. **Cele două aripi** se repoziționează cu câte 33 mm spre centru la 50 × 90. Pe stânga muchia trece de la X504 la X537. Două poziții de filetare M6 în talpa de indexare și găurile aripii fixează lotul. Câte șase puncte de fixare și două reazeme de capăt pe fiecare parte. Reglajul se face cu masa goală și energiile izolate.
2. **Benzi laterale continue** de 25 mm pe toată lungimea utilă. Aceiași tamburi Ø58 ca la centru. Pozițiile X475…500 și X508…533 impun mutarea efectivă a benzii pe ambii tamburi și pe retur, după detensionare. Lărgirea tălpii de retur la 62 mm și îngustarea centralelor la 152 mm evită suprapunerea la tamburi. Banda nu urmărește automat deplasarea tablei. Accesul pentru destindere și ghidajele finale închise sunt cerințe încă deschise.
3. **Intrare deasupra lamei** printr-un ghidaj de 132 mm lățime, din tablă de 1,5, cu două fante pentru reglaj pe X. Vârful său interior depășește poziția de așteptare a lamei cu 2 mm. Ultimii 9 mm ai ghidajului se suprapun în Y cu zona rotunjită a lamei. Rampa lui începe la Y−378, ajunge sus la Y−325 și se termină la Y−256. Sunt necesare muchii finisate și capete înecate la suprafață. Verificați [calele interschimbabile](Cale.csv) și jocurile reale.
4. **Șabloane 40 × 4 mm** reglabile simetric în jurul X700. Dacă W este lățimea nominală în mm, distanța între muchiile exterioare este g = W/3 − corecție. Pentru h = 3, 5 și 8 mm, corecția încercată este 8, 10 și 14 mm. Este o reducere totală pe ambele părți. Rândul h = 0 este referința geometrică. Înălțimea de 50 mm este diferența de nivel dintre fețele active ale benzilor. Cotele provin din proiect.
5. **Lamele** au fața inferioară la Z59 și 67,5 în sistemul local, pe o masă cu fața activă centrală la Z30,4. Pe stânga, linia este X = 700 − g/2. Pornirea are loc la X − b, cu b = 40 pentru 500 și 32 pentru celelalte lățimi. Oprirea este la 4 mm înainte de linia opusă. Dreapta este oglindită. Rotunjirea conturului original al lamei este R8, diametrul de 16 mm. Lățimea 377 mm a fost recitită din DXF. Nu există o eroare de 8 mm de compensat.

## Succesiune și condiții de oprire

- Pregătiți lotul fără textile, cu marcaje egale la ambele capete. Confirmați pozițiile aripilor, benzilor, ghidajelor, șabloanelor și ambelor lame. **feed** este poziția dorită la intrare. Fișierul **intrare** arată parcarea retrasă doar pentru comparație.
- Verificați poziția ambelor margini pe toată lungimea disponibilă și înainte de rabatare. La incertitudine, lipsă semnal, pliu preexistent sau abatere mai mare decât bugetul, blocați cursa. Realiniați și măsurați din nou numai în condiții de acces sigur. Algoritmul offline nu comandă un mecanism de centrare.
- Aduceți întregul prosop în stație cu centrul longitudinal la Y770. Cereți confirmarea opririi benzii. Stânga avansează, depune, se retrage complet în poziția de pregătire. Verificați depunerea înaintea avansului din dreapta. Dreapta depune și se retrage. Ambele lame trebuie confirmate acasă înaintea transportului. Orice neconcordanță sau depășire de timp blochează continuarea.
- Materialul trebuie să alunece de pe capetele libere, fără deplasarea șabloanelor. Până la demonstrarea acestei ieșiri, lucrarea se oprește la LF. Dispozitivele de măsurare, opritoarele ambelor curse, siguranța și mecanica de reglare a benzilor nu sunt finalizate.

## Modele și urme de calcul

[500 înainte de pliere](../modules/LF38/LF38_500_feed.glb) · [500 stânga avansată](../modules/LF38/LF38_500_left.glb) · [700](../modules/LF38/LF38_700_feed.glb) · [900](../modules/LF38/LF38_900_feed.glb) · [1000 dreapta avansată](../modules/LF38/LF38_1000_right.glb) · [OpenSCAD](../modules/LF38/LF_29.scad) · [11 DXF de studiu](../modules/LF38/Debitare) · [Recitire STEP](Control_STEP.json) · [Riscuri](Riscuri.md)

Modelele GLB și STEP folosesc corecția 10 mm și cala de referință 2,5 mm. Reprezintă doar modulul longitudinal neîncărcat, cu unele componente comerciale redate prin gabarite. Fișierele anterioare R37/A1 descriu o configurație suspendată și nu se combină direct cu aceste piese.
