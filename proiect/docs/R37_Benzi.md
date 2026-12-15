# R37 · Reglajul manual al benzilor pe primul utilaj

**Configurația simplificată folosește șase tamburi pe 34, cu deplasare numai spre −Y prin 31 la 50.** Se renunță la 32, tamburul 35, pivotul 36, indexare și compensarea automată. Tamburul 34.3, numit anterior 37, se reglează la montaj sau între serii și se blochează mecanic. În funcționare, axa rămâne fixă. Traseul direct păstrează ieșirea după F1. El singur nu realizează al doilea pliu transversal prin inversare.

[Scriptul de calcul](../tools/benzi_r37.py) se rulează cu `python -B proiect/tools/benzi_r37.py`. În [CSV](R37_Benzi.csv) rândurile `direct_34` și cele două grupuri asociate conțin 17 verificări pentru această configurație. Se adaugă 54 de cazuri LF și 60 de comparații istorice marcate `T34_istoric`. Cotele sunt în mm. Fișele susțin selecția preliminară. Montajul și comportamentul sub sarcină rămân de confirmat pe primul exemplar.

## 34 direct · cotele de montaj

Numerotarea păstrează indicii din [traseul 49](../modules/Transport34/R31_Date_traseu34.scad). La 35 retras, banda mergea deja direct între 34.4 și 34.6, conform [calculului de contact](../modules/Transport34/R31_Audit_extensie_34.json). Eliminarea lui 35 nu schimbă tangenta. Păstrăm cele cinci benzi de 80 la pas 94, X inițial 472, 566, 660, 754 și 848, pe fețele X471…929. Rezerva exterioară este de numai 1 mm pe fiecare parte. Urmărirea laterală și alinierea rămân critice.

| Tambur | Y | Z | Ø fizic | Funcție |
|---|---|---|---|---|
| 34.1 | 2043,975 | 561,353 | 57,969 | motor |
| 34.2 | 2501,626 | 436,262 | 54,918 | ghidare |
| 34.3 | 2529,085 | 345,875 nominal | 54,918 | contraîndoire, reglaj vertical manual |
| 34.4 | 2567,223 | 427,109 | 57,969 | capătul dinspre ieșire al ramurii lungi |
| 34.6 | 3559,975 | 379,457 | 57,969 | capătul posterior |
| 34.7 | 2567,223 | 242,523 | 54,918 | retur |

**Păstrăm 34.3** pentru montare fără tensionarea forțată a benzilor și pentru corectarea lungimii libere după relaxare. Blocarea aceluiași jug folosește [ghidajele și opritoarele existente](../modules/Transport34/R25_Modul_34.scad), evită deplasarea ieșirii spre 31 și păstrează geometria suprafeței active. Eliminarea completă a tamburului ar impune alt traseu și alt reglaj.

### Componente comerciale propuse pentru 34

| Cantitate | Reper și fișă | Interfață |
|---|---|---|
| 5 | [Habasit CNB-5E-A1, H800034937](https://tdm.habasit.com/PDS/en-us/Food%20Belts/CNB-5E-A1-en-us.pdf) | 80 × 1,4, îmbinare Flexproof 10×80, diametru minim 20 la înfășurare și 40 la contraîndoire. Validați frecarea pe frotir și îmbinarea pe lățimea 80. |
| 12 | [ASAHI KFL005](https://www.asahiseiko.co.jp/system/download/datasheet/bearings/B01_32_152_153.pdf) | Două unități pe fiecare dintre cei șase tamburi. Alezaj 25, pas flanșă 75, fixare M8. Include cele două lagăre de la 34.3. |
| 2 | [Würth 0959012200](https://www.wurth.es/varilla-rosc-din976-a-8-8-a2k-m12x200) | Tijă filetată DIN 976-1 A, M12 × 200, pas 1,75, clasa 8.8 |
| 12 | [Würth 452850212](https://eshop.wuerth.de/Sechskantmutter-ISO-4032-Stahl-6-8-verzinkt-Dickschicht-passiviert-VZD-MU-6KT-ISO4032-8-SW18-VZD-M12/452850212.sku/de/DE/EUR/) | Piuliță ISO 4032 M12 clasa 8, cheie 18, înălțime 10,8 |
| 8 | [Würth 464100612](https://eshop.wuerth.de/Washer-ISO-7089-steel-200-HV-zinc-plated-thick-film-passivated-with-sealing-ZSM-WSH-ISO7089-200HV-ZSM-12/464100612.sku/en/US/EUR/) | Șaibă ISO 7089, 200 HV, Ø13/24 × 2,5 |

Modulul [locked37](../modules/Transport34/R25_Modul_34.scad) folosește tije verticale fixe la X350 și 1050, Y2529,085, între Z110 și Z310. Prin fiecare consolă fixă Z264…276 și urechea de pe jug Z37−196…Z37−174 trece câte un filet M12 prin Ø13. Se folosește aceeași alcătuire la fiecare traversare. Sub placă se așază o șaibă și o piuliță, deasupra o șaibă, o piuliță și o contrapiuliță. Se elimină tijele și arcurile vechi din această zonă. Piulițele consolei rămân blocate pe durata reglajului jugului. Prevedeți acces pentru două chei de 18, marcaj de control și protecție la scame.

La Z325, piulița cea mai joasă începe la Z115,7, lăsând 5,7 de filet spre capăt. La Z371 rămân 29,6 între pachetele centrale de piulițe. Capătul inferior al tijei are 5 până la baza Z105. Aceste verificări axiale nu acoperă cursa cheilor, solicitarea sudurilor, încovoierea urechilor sau vibrațiile. Cotele corespund unei propuneri de montaj. Strângerea și blocarea se stabilesc pentru ansamblul real, ținând seama de finisajul filetelor.

### Cursa și forțele

Limitele mecanice sunt Z325…371, cursă 46. La coborârea axei cu 1 mm în apropierea cotei nominale, lungimea montată crește cu 1,9075 mm. Calculul folosește lungimea liberă ilustrativă de 3612,918 pe fiecare bandă, din 3627,369 / 1,004. Fișa Habasit la paginile 2–3 recomandă aproximativ 0,3% ca minim inițial. Limita de 0,5% este o alegere de proiect pentru compararea toleranțelor. Lungimea de cumpărare se calculează cu traseul măsurat și cu alungirea convenită cu furnizorul.

| Z37 | Lungime geometrică | Alungire | Tensiune pe bandă, inițială / relaxată | Reacție verticală totală, inițială / relaxată |
|---|---|---|---|---|
| 365,000 | 3591,514 | montare liberă, rezervă 21,404 | 0 / 0 N | 0 / 0 N |
| 353,493 | 3612,918 | 0% | 0 / 0 N | 0 / 0 N |
| 347,771 | 3623,756 | 0,30% | 156 / 120 N | 1484 / 1142 N |
| 345,875 | 3627,369 | 0,40% | 208 / 160 N | 1984 / 1526 N |
| 343,983 | 3630,982 | 0,50% | 260 / 200 N | 2486 / 1912 N |

În ipoteza statică simetrică, la 0,40% fiecare tijă preia aproximativ 992 N inițial și 763 N după relaxare, înainte de efectul greutății, frecării sau dinamicii. Valorile nu dimensionează îmbinarea. La Z325, exemplul ar da 1,51% alungire. Opritorul inferior nu este țintă de tensionare.

Pentru cinci benzi cu lungimi libere cunoscute, cea mai scurtă stabilește Z minim la 0,50%, iar cea mai lungă Z maxim la 0,30%. Se rezervă la ambele capete jumătate din neparalelismul vertical considerat. La diferența de 0,2 între lagăre și erori de lungime ±2 rezultă **Z345,135…346,618**. Cu ±3 rămâne Z345,661…346,091. Cu ±4 nu există reglaj comun în intervalul propus. Se solicită set asortat și se măsoară fiecare bandă. Cu o creștere uniformă a lungimilor libere de 5 și toleranță ±2, intervalul se mută la Z342,507…343,990. Calculul presupune aceeași rigiditate pe toate pistele.

### Montaj și recepție pe primul exemplar

1. Cu energiile izolate, jugul susținut mecanic și accesul pregătit, documentați lotul, lungimile libere și pozițiile ambelor capete ale axului. La Z365 rămâne rezervă pentru montaj. Verificați accesul axial pentru bucle sau îmbinarea locală de către furnizor.
2. Ajustați simetric jugul la cota calculată pentru setul măsurat. În exemplul nominal, de la Z365 la Z345,875 sunt 19,125 mm sau 10,93 rotații de piuliță pe fiecare parte. Un hexagon rotit cu o față modifică Z cu 0,292 și tensiunea relaxată cu circa 6,2 N pe bandă. Controlați cota prin măsurare pe ambele părți. Pe un reper inițial de 1000, exemplul de 0,40% corespunde la 1004.
3. Blocați reglajul și consemnați alungirea fiecărei benzi, paralelismul, bătaia, reperele de blocare și abaterea laterală față de marginea tamburului. Repetați după relaxare și după schimbarea lotului. Orice corecție se face în repaus. Nu se urmărește o curbă de compensare în ciclu.
4. După acceptarea protecțiilor și a procedurii de punere în funcțiune, verificați direct pe utilaj mersul fără material și apoi cu material uscat, umed și cu tiv asimetric. Comparați separat deplasarea periferică a tamburului 34.1, banda, textilele și presorul 31 pe aceleași intervale. Pierderea urmăririi laterale, patinarea sau schimbarea cotei blocate cer remediere înainte de exploatare.

**Aderență.** Pe 34.1 rezultă un unghi de contact β = 164,26°. Pentru μ = 0,15 pe oțel din fișa Habasit, cinci benzi încărcate egal și redistribuire simetrică a preîntinderii T, efortul tangențial maxim ideal este 10 T tanh(μβ/2), β în radiani. La 0,40% relaxat rezultă 339 N, echivalentul a 10,06 Nm la raza neutră. Acesta este un plafon teoretic al transmisiei prin bandă. [Cuplul nominal al reductorului](../modules/Transport34/M34_Montaj.md) nu garantează aderența. Evaluați separat cererea lui 31. Pe deschiderea liberă de aproximativ 994, modelul de fir sub greutatea proprie qL²/(8T), cu masa superficială 1,3 kg/m², dă 0,79 mm la 160 N. Verificați săgeata sub pachet și captura reală F1–31, mai ales în lipsa lui 32.

La μ redus la 0,10, plafonul teoretic coboară la 228 N. În [calculul acționărilor](../R37/Prim_exemplar/Actionari.json), scenariul ridicat W900 cere circa 40 N pentru ramura 34, fără a include ramura separată 31 în acest efort. Rezerva teoretică presupune distribuție egală pe toate cinci benzile. Efortul măsurat la pornire și contaminarea pot schimba rezultatul.

## LF · Două benzi centrale și două laterale

Cursa comună −6…+1 oferă 0,226% între capete. La 0,40% niciuna dintre benzi nu se destinde în acest domeniu. Pentru primul exemplar prevedeți montarea tamburului posterior demontabil cu dispozitiv de apropiere simetric și aliniere temporară, înainte de închiderea lagărelor. Verificați accesul și forțele de montaj pe desen. Nu forțați benzile peste muchii.

Geometria din [LF37](../modules/LF37/LF_29.scad) și [rampe](../modules/LF37/LF_Rampe.scad) a fost verificată numeric față de [calculul nominal](R37_Margini.json). Tabelul folosește L liberă = L montată / (1 + ε), cu ε = 0,004 la Y0.

| Pistă | L la −6 | L la 0 | L la +1 | L liberă ipotetică | Alungire rămasă la −6 | Tensiune pe bandă la 0 |
|---|---|---|---|---|---|---|
| 180 centrală | 6186,08 | 6198,08 | 6200,08 | 6173,39 | 0,206% | 396 N |
| 25 laterală | 6192,70 | 6204,68 | 6206,68 | 6179,96 | 0,206% | 55 N |

[Forbo Siegling Transilon, p. 16](https://www.forbo.com/media/document/d9664ea6-ac93-41ac-9661-1cda0b11dc43#page=16) indică pentru 900103 grosime 1,4, efort relaxat 5,5 N/mm la 1% și limita 24/r3 în condițiile catalogului pentru îmbinare Z. Îl studiem pe ambele lățimi. Forțele sunt extrapolări liniare T ≈ k₁% × lățime × alungire exprimată în procente. La nominal suma tensiunilor celor patru piste este 902 N pe ramură. Verificați reacțiile radiale pe ax și lagăre, îmbinarea la lățimea 25 și uzura pe coturile fixe R20. Fișa nu califică aplicația pe frotir.

Pentru comparația cu [modelul de acționare](../R37/Prim_exemplar/actionari.py), la frecare pe aripă μ = 0,30 și deviere cumulată 16,74°, efortul suplimentar al celor două laterale, 2T × (exp(μβ) − 1), crește de la 5,50 N la 10,08 N când T trece de la 30 la 55 N pe bandă. Cu randament 0,85, factor 1,5 și rază neutră 29,7, diferența de cuplu calculat este 0,24 Nm. Folosiți în ofertare aceeași preîntindere pentru dimensionarea rolelor și acționării.

### Fereastra comună

Pentru fiecare pistă se caută prin bisecție reglajul care menține ε între 0,30% și 0,50% pentru orice lungime liberă din intervalul ipotetic. Eroarea între lagăre ΔY se interpolează liniar. La X, reglajul local este Y mediu + ΔY × (X − 700) / 506. Limităm separat ambele reazeme la −6…+1 și intersectăm cele patru intervale. Deriva este creșterea comună a lungimilor libere.

| Eroare independentă | ΔY | Derivă | Y mediu admis în scenariu |
|---|---|---|---|
| 0 | 0 | 0 | −3,09…+1,00 |
| ±2 | 0 | 0 | −2,08…+1,00 |
| ±2 | 0,5 | 0 | −1,88…+0,75 |
| ±5 | 1 | 0 | −0,17…+0,16 |
| ±6 | 1 | 0 | fără soluție |
| ±2 | 0,5 | 7 | fără soluție |

La ΔY = 1 rezultă 0,113° în plan. Modelul nu prezice migrarea laterală. Verificați paralelismul în ambele plane, bătaia, interaxele și alungirea pe repere marcate individual, înainte și după relaxare. Măsurați deplasarea axială la întoarcere față de cei 2 mm laterali ai glisierei. Dacă intersecția este vidă, studiați sortarea pe lungimi și tensionarea separată. Evitați corecția prin înclinarea intenționată a axului comun.

## Anexă istorică · Rola 37 pe două arcuri, exclusă din configurația directă

Cilindrul poziționează 35. Rola 37 compensează pasiv. Am verificat [axele](../modules/Transport34/R31_Date_traseu34.scad), [contactul lui 35](../modules/Transport34/R31_Audit_extensie_34.json) și [lungimile la opritoare](../modules/Transport34/Audit_reglaj37.json). În 49, 35 iese din contact și se recalculează tangenta directă. Lungimea nominală este 3627,37 în toate posturile. 48 rămâne doar comparație geometrică. Varianta [49 fix cu 32](R37_F2.md) aparține studiului anterior.

| Postură | Z37 nominal | L la Z325 | L la Z371 | Variația absolută dL/dZ la nominal |
|---|---|---|---|---|
| 47 | 350,834 | 3677,03 | 3590,11 | 1,894 |
| 48 | 350,201 | 3675,83 | 3588,91 | 1,896 |
| 49 | 345,875 | 3667,60 | 3580,68 | 1,907 |

[Habasit CNB-5E-A1, p. 2](https://tdm.habasit.com/PDS/en-us/Food%20Belts/CNB-5E-A1-en-us.pdf#page=2) indică 1,40 mm, 6,5 N/mm static și 5,0 N/mm relaxat la 1%, cu Ø40 minim la contraîndoire. Pentru cinci benzi de 80, ε = 0,40% și L liberă 3612,92 rezultă 208 N static sau 160 N relaxat pe bandă. La repaus, cu tensiuni egale pe ramuri, reacția verticală totală în sus este ΣT × |dL/dZ|. În 49 obținem 1984 N static și 1526 N relaxat. La Z nominal −1 / +1, estimarea relaxată devine 1730 / 1323 N. Pragul de 1 mm din [simulare](R37_Control.md) nu este toleranță de acceptare.

În [geometria arcurilor](../modules/Transport34/R25_Modul_34.scad) spațiul axial este 438 − Z37, adică 92,13 în 49. La echilibru, arcurile și greutatea ansamblului mobil contrabalansează reacția benzilor, cu frecare de ghidaj dependentă de sens. Măsurați greutatea, curbele ambelor arcuri și frecarea înainte de alegerea preîncărcării. La Z371 banda din exemplu devine liberă. La Z325 extrapolarea trece de 1% și servește doar ca indicator de depășire. Cursa geometrică nu reprezintă o cursă acceptată sub sarcină.

Funcția `metrics` acceptă deplasarea benzii și a textilei și două forțe la aceeași cotă, pentru analiza comparativă a histerezisului la reglaj. Exemplul sintetic `metrics(-200,-198,40,44)` dă 1% alunecare, 4 N histerezis și 42 N medie. Nicio comandă hardware nu este emisă.
