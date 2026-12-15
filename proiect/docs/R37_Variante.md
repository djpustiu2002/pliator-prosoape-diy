# R37 · Alegerea rampelor LF pentru prosopul 500 × 900

**Propunere pentru banc**. Păstrăm rampele fixe H45 G386 cu centrare în amonte. La extremele ±20 mm și ±1° rămân 9,32 mm de material pe banda laterală de 25 mm în pregătire. Cu ±5 mm și ±0,25°, chiar pentru W real 495 la rețeta 500, calculul dă 34,95 mm rezervă la intrare și 27,75 mm la pregătire, suficient geometric pentru acoperirea celor 25 mm. Obiectivul de centrare include eroarea de măsurare. Rămân de măsurat tracțiunea, devierea benzii și calitatea pliului.

Am folosit denumirile din AUDIT_R36_RECOMANDARI_R37_2026-12-14.md. A înseamnă aer, B înseamnă casete mobile. În AUDIT_R36_PENTRU_R37_2026-12-14.md acestea sunt B și C, iar rampele joase sunt A. [CAD LF37](../modules/LF37/LF_29.scad) · [profil](../modules/LF37/LF_Rampe.scad) · [matrice CSV](R37_Variante.csv) · [secțiuni](R37_Margini.svg) · [calcul](../tools/variante_lf37.py).

## Verificarea celor două audituri

Pe fiecare parte, material disponibil în mm = W real × cos α / 2 − W rețetă / 6 − |decentrare| − L × |sin α| / 2. Scădem cel mai scurt drum peste vârful lamei și muchia aripii până la marginea interioară a benzii. Alegem separat cazul nefavorabil pe fiecare parte și fază. Rezerva semnată se plafonează la lățimea benzii pentru contact. Modelul fără grosime și fără alungire exclude deformarea tivurilor.

R36 H97,5 G376, X402…502. Pentru W500, proiecția pe aripă este 62 mm centrat, dar rezervele sunt doar 14,58 / 8,51 mm la intrare / pregătire. La extreme obținem −13,31 / −19,39 mm. Limita H61,61 din [R36](R36_Margini.json) presupune lama complet degajată. Cu lama dreaptă R36 păstrată la Z88, pregătirea ar da −9,88 mm în modelul firului, iar tabla coborâtă ar interfera cu ansamblul existent. La G300, linia pliului W1000 ar intra cu 16,67 mm sub fiecare aripă.

| W | R36 intrare | R36 pregătire | G mobil | X capăt interior bandă B | Suprapunere B cu centrala | R37 intrare | R37 pregătire |
|---|---|---|---|---|---|---|---|
| 500 | −13,31 | −19,39 | 206,67 | 586,67 | 72,67 | 16,52 | 9,32 |
| 700 | 71,42 | 70,14 | 273,33 | 553,33 | 39,33 | 108,92 | 104,49 |
| 900 | 150,94 | 150,94 | 340,00 | 520,00 | 6,00 | 198,64 | 198,64 |
| 1000 | 187,43 | 187,43 | 373,33 | 503,33 | 0,00 | 240,63 | 240,63 |

## Ce permit rampele joase

Rezervă W500 în mm la ±20 mm și ±1°, intrare / pregătire. Coloana W1000 este distanța pe fiecare parte de la linia de pliu nominală până la aripă. Jocurile X sunt față de banda centrală X514 și montantul X509 din retur. Valorile negative indică suprapunere în proiecție. La tambur comun și în retur pe același nivel, benzile nu pot ocupa simultan același X.

| G | W1000 | Joc centrală | Joc montant | H35 | H45 | H55 | H60 |
|---|---|---|---|---|---|---|---|
| 340 | 3,33 | −12,00 | −17,00 | 41,59 / 32,98 | 37,52 / 32,06 | 32,63 / 29,53 | 29,92 / 27,70 |
| 350 | 8,33 | −7,00 | −12,00 | 36,91 / 27,98 | 33,03 / 27,14 | 28,35 / 24,79 | 25,74 / 23,10 |
| 360 | 13,33 | −2,00 | −7,00 | 32,08 / 22,98 | 28,49 / 22,20 | 24,00 / 20,01 | 21,50 / 18,43 |
| 376 | 21,33 | 6,00 | 1,00 | 24,10 / 14,98 | 21,15 / 14,28 | 16,94 / 12,31 | 14,58 / 10,88 |
| 386 | 26,33 | 11,00 | 6,00 | 19,10 / 9,98 | 16,52 / 9,32 | 12,47 / 7,47 | 10,20 / 6,12 |

Menținem banda de 25 la 4 mm de muchie, lamele la Z61,5 / 65 și tabla de 3. La H35 intradosul plat este Z61, deci lama D intră cu 4 mm în anvelopa aripii. La H45 rămân 6 mm nominal pe platou. H55 și H60 cresc drumul și înclinarea fără a îmbunătăți capturarea W500. Sunt necesare verificări distincte la racorduri, cu săgeată, tiv și toleranțe. G340…360 cer reproiectarea centrului. G376 lasă 1 mm până la montant și depășește suportul fix al returului.

### Reglaj lateral ipotetic, ambele părți deplasate simetric

| Spre centru | G | Joc centrală | Joc montant | Rezervă pe suport X476…505 | Intrare | Pregătire |
|---|---|---|---|---|---|---|
| -2 | 390 | 13 | 8 | 0 | 14,66 | 7,34 |
| 0 | 386 | 11 | 6 | 2 | 16,52 | 9,32 |
| 2 | 382 | 9 | 4 | 0 | 18,38 | 11,30 |
| 4 | 378 | 7 | 2 | -2 | 20,23 | 13,29 |
| 5 | 376 | 6 | 1 | -3 | 21,15 | 14,28 |

Suportul X476…505 se află la Z−32,6, cu 2,2 mm sub fața inferioară a returului întins. O deplasare de 2 mm spre centru consumă integral rezerva laterală de proiecție pe acest suport. Migrarea reală și toleranțele reduc și ele cei 2 mm. Chiar și +5 mm lasă acoperire parțială. Evităm un reglaj prin deplasarea liberă a benzii pe tambur. Măsurăm cele două margini în două secțiuni înainte de rampă, estimăm centrul și rotația, corectăm poziția pe alimentare și verificăm din nou. Oprim alimentarea ori respingem înainte de captură dacă eroarea reziduală depășește fereastra probată. Interaxul de 355 al alimentării 28 nu permite observarea completă a unui prosop de 900 înainte de rampă fără extinderea zonei de măsurare.

## Trecerea peste tamburi comuni

Tamburi Ø58 cu fețe X249…1151 și X471…929, bandă stângă X478…503, centru X514…694. La posterior rezerva exterioară este 7 mm. Tamburul R36 X502…898 ar acoperi numai 1 mm. Returul este drept, cu reglaj Y comun. Cele două coturi R20 sunt suprafețe fixe. Urcarea absolută este 12,78°, coborârea −3,95°. La Y−527 și Y2410 indicăm diferențele de nivel între fețele active laterale și centru, în coordonate locale. La Y−340 și Y1878 diferența este 45 mm. Între stații se folosesc tangente și arce.

| Reglaj Y | ΔZ la −527 | ΔZ la 2410 | Drum suplimentar urcare | Drum suplimentar coborâre | Buclă laterală |
|---|---|---|---|---|---|
| -6 | 4,65 | 3,57 | 4,87 | 1,75 | 6192,70 |
| 0 | 4,65 | 4,00 | 4,87 | 1,73 | 6204,68 |
| 1 | 4,65 | 4,07 | 4,87 | 1,73 | 6206,68 |

La nominal bucla centrală are 6198,08 mm. Diferența de 6,60 mm pe fibra neutră corespunde la 36,7 ms la 180 mm/s între reperele omoloage. Vitezele periferice egale permit un decalaj longitudinal între margine și centru pe pantă. Măsurăm deplasarea marcajelor transversale la intrare, platou și predare. Schimbarea tensiunii comune nu compensează independent diferențele de fabricație ale celor patru bucle. Verificăm pretensionarea, frecarea bandă–tablă la R20, încălzirea și mersul lateral sub sarcină.

## Tracțiune și frecare

Exemplu de sensibilitate pe platou la W500 uscat 270 g, accelerație ipotetică 0,7 m/s². [Modelul șabloanelor](R37_Sablon.md) dă N = 5,52 N pentru strat uniform de 6 mm. Pentru un prosop finit de 900 mm contactul poate fi mult diferit. F = μ șablon × N + m(a + g sin θ). Pragul estimat al coeficientului bandă–textil este F / [f × (N + mg cos θ)], unde f este fracția ipotetică de sarcină normală preluată de benzile active. Fracția de sarcină nu rezultă din lățimea acoperită. Frecarea pe tabla fixă, îndoirea și urcarea locală ar adăuga rezistențe.

| μ șablon | f | F în N | μ minim bandă |
|---|---|---|---|
| 0,10 | 1,00 | 0,76 | 0,09 |
| 0,10 | 0,50 | 0,76 | 0,19 |
| 0,30 | 1,00 | 1,87 | 0,23 |
| 0,30 | 0,50 | 1,87 | 0,46 |
| 0,50 | 1,00 | 2,97 | 0,36 |
| 0,50 | 0,50 | 2,97 | 0,73 |

Pe panta frontală, un element liber apăsat pe bandă numai de greutatea proprie ar necesita μ ≥ 0,30 la aceeași accelerație tangențială. Măsurăm separat tracțiunea disponibilă înainte de patinare și forța de tragere prin ansamblu, uscat și umed, cu tiv unilateral. Comparăm la aceeași sarcină și viteză.

## Alegerea arhitecturii

**A · Aer W500.** La intrare W500 centrat acoperă integral X478…503. La extrema nefavorabilă tivul începe la X477,89, deci banda ascendentă îi interceptează încă traseul. O clapă plană ar ocupa X450…616,67 la Z30,4 și apoi s-ar roti spre centru prin aripa X108…507. Pentru bypass trebuie eliberate atât zona de captură cât și volumul de rotație. Pe banc separat propunem punte plană permeabilă cu degajarea rampelor, retenție centrală, grilă superioară și bare independente pe 900 mm. Oprire, ridicare stânga, confirmare așezare, dreapta, confirmare, evacuare. W700…1000 rămân mecanice. La 500…600 g/m² o clapă uscată de 75…90 g cântărește 0,74…0,88 N. Forța distribuită, porozitatea și rigiditatea tivului trebuie măsurate înainte de dimensionarea pneumaticii.

**B · Casete mobile.** G = W/3 + 40 și bandă de 100 la 10 de muchie dau cursa de 83,33 mm pe parte și suprapunerile din tabel. Pentru W500 chiar cu banda R37 de 25 la 4 de muchie, X567,67…592,67 cade integral pe banda centrală. Ar fi necesare zone centrale reproiectate, casete cu retur propriu, ghidaje pereche și blocare confirmată la schimbare fără material. Comparăm transmisia canelată cu lagăre pe casetă și motoare locale sincronizate. Prima cere verificarea culisării sub contaminare, celelalte cer măsurarea vitezei fiecărei benzi.

| Variantă | Piese, cost și montaj relativ | Consum și ritm | Mod de eșec prioritar |
|---|---|---|---|
| Fixă joasă | Cel mai mic adaos mecanic, centrare de integrat | Frecare pe aripi, fără reglaj X pe ciclu | Patinare, migrare, tiv răsucit |
| A | Punte, degajare, grilă și două zone de aer, montaj suplimentar | Două impulsuri și confirmări la W500 | Clapă incompletă, centru deplasat |
| B | Cele mai multe componente și alinieri | Reglaj între formate, acționări suplimentare | Blocare, neparalelism, suprapunere |

Estimările sunt comparative. Pe banc se înregistrează ambele erori de pliu, deplasarea centrului, alunecarea, opririle, timpul, energia și aerul pe ciclu pentru fiecare format, drept și oblic. Se repetă cu material nemarcat. Analiza geometrică nu validează fabricația sau probele motorizate.
