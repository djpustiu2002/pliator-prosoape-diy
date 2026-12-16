# LF39-C · Desprinderea de pe lamele portante

[Monitor interactiv offline](Monitor.html) · [120 de secțiuni](Cazuri.csv) · [72 variații](Limite.csv) · [Rafinări](Rafinare.csv) · [Reacția centrului](Reactii.csv)

**Secțiunea cu sprijin direct pe lame merită păstrată pentru studiu.** Cu centrul reținut ideal, la abatere 0 sau ±3 mm, modelul permite revenirea liberă la toate cele patru formate. O intrare cu ±20 mm necesită recentrare sau oprire. Acest calcul începe cu prosopul deja ajuns pe lame. Nu demonstrează transportul longitudinal, aranjarea după ieșirea de pe șablon sau comportarea reală.

## Condiții și rezultate

Fiecare rând reprezintă o singură aripă. Pentru deplasare transversală a unui prosop, o aripă se lungește și cealaltă se scurtează. Cele 120 de rânduri sunt 4 formate × 3 grosimi × 5 abateri × 2 laturi. Rezultatele au fost obținute cu coeficient ipotetic 0,20 la lamă și viteză de calcul 170 mm/s.

| Abatere aripă | Secțiuni | Contact la sfârșitul avansului | Contact după 0,30 s | Retur permis și fără recontact | Retur liber și eroare ≤10 mm |
|---|---:|---:|---:|---:|---:|
| 0 mm | 24 | 0 | 0 | 24 | 24 |
| ±3 mm | 48 | 0 | 0 | 48 | 48 |
| ±20 mm | 48 | 12 | 1 | 42 | 0 |

- Maximele absolute ale erorilor calculate după relaxare sunt 5,91 mm la centru și 8,97 mm la ±3 mm. La h = 5 mm și centru, maximul este 2,60 mm. Distanța laterală minimă dintre material și lama opusă aflată în așteptare este 24,88 mm la ±3, respectiv 8,13 mm la ±20. Distanța privește aripa izolată, fără interacțiunea cu cealaltă aripă.
- La ±20 mm, 5 reveniri au fost oprite în model și o aripă a reatins lama. Cazul 100 × 200 cm, aripă cu 20 mm mai lungă, h = 5 mm, este instructiv. După rafinare, în stânga materialul reatinge lama la retur, iar în dreapta rămân două noduri la vârf după 0,30 s. Monitorul folosește aici rezultatele rafinate, nu valorile din primul calcul. Diferența mare de poziție după o recapturare face rezultatul neadecvat pentru precizie dimensională.
- La începutul secțiunilor, chiar și la ±20, proiecția materialului dincolo de muchia activă este de minimum 88,05 mm și minimum 19 noduri sunt în contact posibil deasupra. Aceasta este o verificare de așezare după intrare. Frecarea în lungul lamei poate împiedica atingerea acestei poziții.

## Cote pentru studiu

Z este măsurat de la fața activă a benzii centrale până la partea de sus a lamei. Grosimea lamelor este 2,5 mm. Cotele provin din scenariul șablonului modificat, cu fața inferioară între h și h + 5 mm și grosimea de 4 mm. Se rezervă loc pentru un strat suplimentar sub stânga, respectiv două sub dreapta. La ridicarea suplimentară de 5 mm rămân în ambele cazuri 5,5 mm înainte de săgeată, vibrații și toleranțe. Condiția trebuie îndeplinită pe întreaga suprafață acoperită, inclusiv în dreptul nasului. Simplul reglaj al lamei pe șablonul R38 neadaptat poate încălca această condiție.

| h mm | Sus S mm | Sus D mm | Corecția c încercată, mm | Unghi nominal S / D la b = 36 mm |
|---:|---:|---:|---:|---:|
| 3 | 23 | 26 | 8 | 32,6° / 35,8° |
| 5 | 27 | 32 | 10 | 36,9° / 41,6° |
| 8 | 33 | 41 | 14 | 42,5° / 48,7° |

Deschiderea șabloanelor este g = W/3 − c. Pentru ambele părți se investighează b = 36 mm. Vârful pleacă de la −36 și se oprește la g − 4, rezultând o cursă g + 32 mm. S-au testat din nou corecțiile R38 pentru aceste înălțimi. Ele rămân ipoteze de reglaj. La grosime 5 mm cursele sunt 188,67 / 255,33 / 322,00 / 355,33 mm în ordinea crescătoare a formatelor. Pentru h = 8 mm se cere mai mult loc decât în configurația R38. Un reglaj unic la 27/32 nu acoperă întreaga gamă. Înălțimile vechi din Limite.csv sunt aplicate pe lame fără benzi laterale, cu vechi doar parametrul de înălțime.

## Ce verifică solverul

[Modelul](sectiune.js) adaptează [secțiunea R38](../../R38/textil.js). Originea pe X este muchia șablonului de pe partea analizată și sensul pozitiv merge spre interior. Fiecare aripă are lungimea W/3 + c/2 + δ și este discretizată cu pas maxim min(3,9 mm, 0,9h). Integrarea Verlet include gravitație de 9 810 mm/s², amortizare exp(−9 Δt), proiecții succesive ale lungimilor segmentelor și regularizarea discretă a curburii. Din corecția normală se estimează frecarea printr-o limită tangențială μ ori corecția normală, inclusiv efectul deplasării lamei. Se ia μ = 0,18 la șablon și 0,35 între straturi. Parametrii materiali nu sunt calibrați.

Un nod cu raza h/2 aflat la cel mult 0,1 mm de lamă se numără ca posibil contact. Se separă fața superioară, vârful și dedesubtul. A este sfârșitul avansului și B este după staționare. Pentru retur se cer simultan joc vertical pozitiv, 50 ms fără contact și tiv coborât sub nivelul de repaus teoretic de pe șablon plus 1 mm. Criteriul singur poate accepta și un tiv căzut prea departe, deci se verifică separat eroarea după revenire. Orice nou contact invalidează întoarcerea liberă. În absența revenirii, X_final coincide cu X_B. Deficit este g − X_final. Valorile finale cu revenire blocată sau recontact nu caracterizează precizia.

Pasul inițial este 2 ms și 24 iterații, cu 1,5 ms și 32 iterații la h = 3 pentru 900 și 1000. Se exclud rezultatele cu eroare de lungime totală peste 5%, locală peste 20% sau pătrundere peste 0,5 mm. Aceste praguri numerice sunt orientative. Din 72 de variații, 5 necesitau recalcul la 1 ms și 48 iterații. Recalculul le trece filtrul, inclusiv μ = 0,40 la lățimile mari și șablonul ridicat cu 5 mm la dreapta de 700 × 1400 × 3 mm. Fără descentrare, la șablon ridicat, eroarea maximă calculată este 7,82 mm după înlocuirea cazului invalid. Două recalculări suplimentare arată instabilitatea tivului de +20 mm descrisă mai sus.

**Limita ipotezei de reținere.** Linia centrală a aripii la marginea șablonului este ținută printr-o constrângere ideală. Pentru a o justifica fizic este nevoie de presare și de frecare transversală suficiente pe material. În Reactii.csv se estimează ordinul de mărime al reacției orizontale impuse, pentru gramaj ipotetic 600 g/m² și h = 5. Suma corecțiilor X refuzate de nodul blocat pe pas este înmulțită cu masa unui segment pe 1 m longitudinal și împărțită la Δt². Media valorii absolute pe blocuri de aproximativ 50 ms are maxim 1,78 N/m la pasul inițial și 2,59 N/m la rafinare. Variația exclude dimensionarea presorului din aceste cifre. Măsurarea sau un model cu centrul liber și contact calibrat este necesară, inclusiv când șablonul este ridicat.

Primul strat din calculul drept este plan și imobil. Suportul central sub material este compactat la o suprafață echivalentă de 316 mm lățime, ignorând rostul de 12 mm. Nu se includ deformarea locală a tivurilor, autocoliziunea completă, tragerea tridimensională, rigiditatea reală a frotirului sau cuplarea secțiunilor. Nu se autorizează fabricația sau pornirea.

## Reproducere în acest director

```powershell
node --preserve-symlinks --preserve-symlinks-main loturi.js Cazuri
node --preserve-symlinks --preserve-symlinks-main loturi.js Limite
node --preserve-symlinks --preserve-symlinks-main loturi.js Reactii
node --preserve-symlinks --preserve-symlinks-main loturi.js Rafinare
python rezumat.py
python monitor.py
```
