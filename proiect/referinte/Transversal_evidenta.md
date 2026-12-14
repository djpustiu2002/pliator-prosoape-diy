# R24 · Verificarea plierii transversale și a reperului 36

## Ce arată brevetul Jensen

În figura 5, **36 este legătura articulată dintre rolele 35 și 37**. Rola 35 schimbă traseul benzii 34 sub ieșirea din primul pliu transversal. Rola 37 schimbă lungimea disponibilă pe ramura de retur, astfel încât benzile să rămână tensionate. Mișcările se coordonează în pozițiile 47, 48, 49 și între acestea. Tensiunea inițială se reglează la montaj. Textul brevetului descrie barele ca reprezentate simbolic și menționează acționarea lor cu cilindri pneumatici. Planșa oferă pozițiile și traseele funcționale, iar geometria pivotului, ghidajele și cotele OEM rămân de determinat. [Jensen US5540647A, fig. 5 și descriere](https://patents.google.com/patent/US5540647A/en#description)

| Poziția benzii 34 | Funcția documentată | Interax 35–37 în reconstrucție | Schimbare de lungime cu 37 blocată în 47 |
|---|---|---:|---:|
| 47 | Al doilea pliu transversal, marginea de intrare la exterior | 394,16 mm | 0 mm |
| 48 | Al doilea pliu transversal, marginea de intrare la interior | 374,03 mm | −1,78 mm |
| 49 | Coboară ramura activă și deschide intrarea în V spre evacuare | 388,29 mm | −11,09 mm |

La traseul neutru de 3.173,51 mm, o întindere inițială de 0,3% reprezintă aproximativ 9,5 mm. Cu rola 37 blocată, pierderea de 11,1 mm în 49 poate consuma întreaga pretensionare. Domeniul 0,3–0,5% este o ipoteză de dimensionare pentru Habasit CNB-5E-A1. La montaj, tensiunea se măsoară pe toate cele cinci benzi și se verifică sub sarcină. [Fișa Habasit](https://tdm.habasit.com/PDS/en-us/Food%20Belts/CNB-5E-A1-en-us.pdf)

### Testul cu o bielă rigidă

O piesă monobloc cu două axe și pivot comun păstrează interaxul constant. Cotele reconstruite dau o diferență de 20,13 mm între stațiile 47 și 48, iar interaxul variază cu 36,40 mm pe întreaga traiectorie R24. Am testat și o bielă rigidă la 380 mm, cu 37 forțată pe un ghidaj calculat. În 362 de poziții, calculele închid lungimea benzii și păstrează minimum 12,24 mm între rola 37 și celelalte role. Ghidajul rezultat are însă o întoarcere foarte strânsă, de circa 0,5 mm rază locală în geometria discretizată, iar proiecția forței bielei în tangenta ghidajului își schimbă semnul. Ar apărea un punct mort și o cerință incompatibilă cu un ghidaj de rolă normal.

Pentru montajul de lucru păstrăm pivoții laterali la 35 și căruciorul ghidat la 37. O bielă articulată cu culisă sau o legătură cu balansier trebuie să permită aproximativ 37 mm variație utilă de interax în geometria actuală. Trebuie închis separat cum aplică 37 preîncărcarea, cum se ajustează cele cinci benzi și cum rămâne în poziție la lipsa aerului. Desenul la 380 mm arată varianta calculată și explică mișcarea. [Diagramă](R24_Biela36_vedere.png) · [Rezultate numerice](R24_Verificare_brevet.json)

## Traseul prosopului

1. Alimentarea înclinată predă prosopul întins. Lamelele longitudinale fac stânga peste treimea centrală și dreapta peste primul strat. Pentru lățimea de 500 mm, R23 verifică secțiunea rigidă și găsește circa 75 mm sprijin nominal pe fiecare aripă. Rămâne proba cu prosopul moale pe toată lungimea și la ieșirea de sub șabloane. [Verificarea longitudinală R23](Longitudinal_evidenta.md)
2. În F1, prosopul cu trei straturi trece peste benzile 19 și 20. Când linia de la jumătate ajunge peste rostul 7, lama 16 inițiază pliul, iar 20 inversează sensul. Rostul se reglează în funcție de grosimea măsurată. Am calculat aproximativ 20,9 / 32,9 / 48,8 mm pentru trei stații de studiu. Forma camei lamei, presiunea de captare și limitele de plutire trebuie închise la montajul F1.
3. La **50 × 90 cm** și **70 × 140 cm**, lucrăm cu un singur pliu transversal. Pachetul de șase straturi trece prin deschiderea de evacuare în configurația 49 și se deplasează către ieșirea 50. Dimensiunile teoretice sunt **16,7 × 45 cm** și **23,3 × 70 cm**.
4. La **90 × 180 cm** și **100 × 200 cm**, lucrăm cu două pliuri transversale. În configurația 47, banda 34 duce întâi prosopul spre 31. Pliul F2 se declanșează cu jetul 39 la inversarea lui 34 și pachetul intră între 32 și 34. După confirmarea capturii, 34 își inversează din nou sensul și 49 deschide traseul către aceeași ieșire 50. La data de poziționare a F2, distanța de urmărit este jumătate din pachetul de după F1, adică **450 mm** și **500 mm** plus decalajul de calibrare dintre senzor și linia jetului. Dimensiunile teoretice de ieșire sunt **30 × 45 cm** și **33,3 × 50 cm**. [Jensen, fig. 1 și secvența 31–34–39–50](https://patents.google.com/patent/US5540647A/en#description)

### Rosturile care decid dacă materialul trece

- În geometria R23 cu presoarele rigide, rostul efectiv dintre 32 și 34 în 47 este de aproximativ **9,0 mm**. Ieșirea dintre 31 și 34 în 49 are un minim de aproximativ **20,9 mm**. Aceste valori sunt prea mici pentru a garanta capturarea și evacuarea unui prosop de piscină în 12 straturi.
- Am verificat în secțiune o rezervă de cursă oblică pentru 31 spre evacuare și pentru 32 în aval, ambele în sus. La deplasări de câte 40 mm pe fiecare axă, rostul la 32 în F2 ajunge la aproximativ **56,0 mm** cu modulul 20 în poziția nominală, iar rostul la ieșire sub 31 ajunge la aproximativ **56,3 mm**. Sunt anvelope geometrice pentru proiectarea articulațiilor cu presiune controlată. Ghidajele și prinderile presoarelor nu au fost evaluate în 3D în această revizie. Presoarele trebuie să țină materialul când ajunge în rost și să cedeze cât cere grosimea.
- La prosopul de 500 mm centrat, fâșia rezultată de 166,7 mm acoperă în proiecție banda centrală și intră aproximativ 19,3 mm pe fiecare dintre următoarele benzi ale presoarelor. La un decalaj de 10 mm rămân circa 9,3 mm de suprapunere pe marginea defavorizată. Verificarea pe utilaj presupune și prosoape cu tiv ridicat, cute și intrare decalată. [Calculul rosturilor](R24_Rosturi_F1_F2.csv)

## Montajul 3D încercat în R24

Modelul 34 conține role din țeavă cu dopuri, fusuri și rulmenți, pereți de 5 mm cu ferestre și găuri de montaj, doi pivoți laterali pentru 35 și un cărucior pentru 37. Între axa pivotului 35 și bandă rămâneau doar circa 5,7 mm în cazul defavorabil. Mutarea sprijinului la pivoți laterali elimină intersectarea benzii de către un arbore continuu. Perechea de cremaliere rotește pivoții printr-o traversă acționată pneumatic pe sub cadru. Cele cinci benzi transportoare rămân active.

Am dimensionat acționarea 35 cu rază de pas de 30 mm, unghi de 172,36° și cursă utilă de aproximativ 90,25 mm. Modelul de studiu folosește anvelopa cilindrului **Festo DSBC-80-100-PPVA-N3**, cod **1383337**, cu găurile suportului la 72 × 72 mm. Fișa dă 3.016 N la avans și 2.721 N la retragere, la 6 bar. Calculul static pentru 35 dă o limită orientativă de 24,6 Nm din întinderea benzilor, echivalentă cu circa 820 N la cremalieră. Dantura, opritorul verificat la stația 47, fixarea axială și cursa în regim dinamic trebuie definitivate. Rulmenții sunt modelați la diametrele și lățimea **SKF 6205-2RSH, 25 × 52 × 15 mm**. [Festo DSBC, fișa reperului](https://ftp.festo.com/Public/PNEUMATIC/SOFTWARE_SERVICE/Datasheet/EN_GB/1383337.pdf) · [Catalog Festo, dimensiuni](https://media.festo.com/media/202904_documentation.pdf#page=21) · [SKF 6205-2RSH](https://www.skf.com/fr/products/rolling-bearings/ball-bearings/deep-groove-ball-bearings/productid-6205-2RSH)

Auditul a rulat pe **362 de poziții în secțiune** și **10 poziții ale modelului 3D**. În aceste poziții, corpurile incluse în modelul 3D au zero interferențe peste 0,5 mm³. Jocul minim calculat între role este 9,79 mm. Ferestrele din pereți păstrează cel puțin 4,42 mm nominal la fusuri sau la traversa mobilă, în funcție de muchia verificată. Toate aceste valori sunt cote de proiect, înainte de abateri de execuție, deformări și sarcină. DXF-ul are 29 de contururi închise și este cotat în planul Y–Z al mașinii. Este un reper de prototip până la alegerea legăturii 36 și a suporturilor finale ale presoarelor.

[Modulul transversal actual](../modules/Transport34/Transport34_47_montat.glb) · [Audit curent](../modules/Transport34/Audit_34_integrat.json)

Validarea funcțională pe banc include măsurarea grosimii comprimate la șase și 12 straturi, verificarea tensiunii celor cinci benzi între toate stațiile, apoi F1 singular și F1+F2 cu aceleași textile până la aceeași ieșire. Pentru o probă repetabilă se înregistrează lățimea, decalajul, grosimea tivului, semnalele fotocelulelor, pozițiile actuatoarelor și abaterea pliului. Modelul geometric stabilește traseul și arată unde trebuie dată rezervă pentru material. Comportarea prosopului și ritmul de producție se confirmă prin probe fizice.
