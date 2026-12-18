# C380 · Reglarea simetrică a șabloanelor

**Propunere de proiectare calculată.** Un motor pentru ambele șabloane, cu prinderea celor două cărucioare pe ramuri opuse ale aceleiași curele dințate. Se poziționează numai pe masa goală. În timpul plierii ambele ghidaje rămân blocate, cu capătul dinspre F1 liber pentru ieșirea prosopului. Tuburile DUO și benzile rămân pe loc. Modelul [C380](ansamblu/C380_700.glb) arată încă puntea manuală. Calculul de aici definește o posibilă înlocuire, fără aprobarea unui motor sau a unei comenzi de piese.

## Dovezi din utilaje

* [Electrolux 1.3 SN14945, pp. 34–35, §5.5–5.6](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN14945_GBFR.pdf?version=1754606585#page=34) descrie reglarea simetrică cu motor, curea dințată și arbore. La [p.111, §8.4.3](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN14945_GBFR.pdf?version=1754606585#page=111) sunt listate ansamblurile 280156-1, 280157-1 și un motor 940080. Parametrii 02 și 08 de la pp.95–97 acoperă lățimea și așteptarea. [Registrul surselor](REGISTRU_SURSE.md) consemnează și mișcarea țevilor din acea mașină. Pasul curelei, raportul, cuplul și detaliile prinderii rămân necunoscute. DUO păstrează țevile fixe.
* [Jensen EP0505318B2, fig. 3](../R39/Jensen.md) sincronizează două șuruburi cu filete opuse, cu numărare și limitatoare. Varianta ar merita reconsiderată dacă este necesar un al doilea portal. Pentru prinderea exclusiv în amonte, [soluția istorică LF](../modules/Longitudinal/README.md) permite reglajul cu o singură curea. Este mai ușor de centrat dacă prinderea de pe o ramură se poate ajusta fin, apoi bloca. Două motoare independente impun supravegherea suplimentară a sincronizării și menținerea ambelor poziții la pierderea alimentării.

## Cote pentru reproiectarea punții

În sistemul mașinii, g este distanța dintre muchiile exterioare de pliere. [Rețeta](geometrie.py) folosește g = W/3 − c, c = 8, 10 sau 14 pentru h = 3, 5 sau 8. Față de X700, centrele celor două platbande de 40 sunt la ±u unde u = g/2 − 20. **PLC folosește muchiile** la 700 ± g/2 în [secvența de modul](control/SECVENTA.md). La conversia din encoderul căruciorului trebuie inclus decalajul de 20 pe parte.

| Prosop, h5 | g | X centru stânga / dreapta | X muchie stânga / dreapta |
|---|---:|---|---|
| 500 × 900 | 156,67 | 641,67 / 758,33 | 621,67 / 778,33 |
| 700 × 1400 | 223,33 | 608,33 / 791,67 | 588,33 / 811,67 |

La schimbarea 50 ↔ 70, cursa pe parte este **33,33 mm** la h constant. Pe toate cele [șase poziții](Sabloane_pozitii.csv) se cer 36,33 mm, u = 56,33…92,67. Opritoare de studiu la u = 53 și 96 dau rezervă de 3,33 la fiecare extremă de lucru. La u = 53, între două plăci de 96 rămân 10 mm înainte de toleranțe și accesorii. Verifică amprenta gresoarelor, șuruburilor și a clemelor în poziția strânsă.

* [Puntea manuală](cad.py) are două perechi de fante cu axele la ±75, capete la ±21 față de mijloc și rază 3,4. Rezerva nominală minimă până la centrul semicercului este 2,33. Păstrează puntea pentru reglaj pe lot și ca reper de poziție. Șuruburile care strâng blocurile nu pot servi simultan drept ghidaje mobile.
* Pentru automatizare, înlocuiește puntea și blocurile cu un portal comun, două șine transversale și câte două patine pe fiecare placă. Referința [LF39](../modules/LF39/LF_Sabloane.scad) are plăci de 96 × 142 și două rânduri de patine la pas 70. Centrează portalul propus la Y−408, cu șine la Y−443 și −373. Pentru [HGR20R/HGW20CC](../modules/F1/README.md) reține H30 și 4 M6 la 40 × 53 pe bloc, orientate cu 40 pe X. Propun L420 centrată pe X700, șapte axe de găurire X520…880 la pas 60. Vechiul cod desenează o lungime 404 și găuri la X519…879. Se refac ambele fețe la aceeași origine. Confirmă planurile de montaj ale producătorului înainte de găurire.
* Prindere în amonte pe toată lățimea platbandei, cu două rânduri de strângere, opritor lateral și reglaj al orientării. Păstrează suprafața de sub nas netedă și muchiile rotunjite. Limita inferioară a pieselor portalului în dreptul textilei trebuie verificată față de nasul la +22 și senzorul propus Y−360. Placa de 142 acoperă Y−479…−337. **Nu trece fasciculul prin placa mobilă sau traversă.** Verifică fereastra centrală la ambele capete de cursă, inclusiv corpul și suportul senzorului.
* Curea închisă HTD 1000-5M-15, două roți 20 dinți, centre X475 și 925. Circumferință primitivă 100, diametru primitiv 31,83. Lungime primitivă 2 × 450 + 100 = 1000. Două cleme dințate reglabile pe ramuri opuse, întinzător la roata liberă. Arborele conducător Ø12 sprijinit independent pe doi 6001-2RS de 12 × 28 × 8, cuplaj după axul reductorului. Verifică sarcinile radiale din pretensionare, diametrul de înfășurare admis, numărul minim de dinți sub clemă, alungirea, jocul și protecția împotriva scamelor. Calculul folosește geometria primitivă ideală.

## Motor, timpi și control

[Calculul](reglaj_sabloane.py) propune pentru comparație un motor pas cu pas cu encoder, 200 pași/rot, comandă la 8 micropăși, reductor 3:1, randament presupus 0,85, menținere la pierderea alimentării prin blocare mecanică. NEMA23 este o familie de flanșe. Nu se transferă găurile suportului motorului vechi la un reductor fără desen. Rezultă 48 impulsuri/mm pe parte și 1600 impulsuri pentru schimbarea h5. Rezoluția teoretică a deschiderii este 0,0417 mm/impuls. Abaterea reală include revenirea din joc și elasticitatea curelei.

Cu v = 40 mm/s și a = 100 mm/s², accelerația durează 0,40 s pe 8 mm. Profilul trapezoidal necesită s/v + v/a. Între formate la h5 rezultă 1,233 s plus 0,150 s pentru observarea stabilizării. Cazul extrem ajunge la 1,458 s cu această observație. Nu sunt incluse deblocarea, zăvorârea, referențierea sau așteptarea evacuării.

La 5 kg echivalenți pe fiecare cărucior și rezistență ipotetică de 20 N pe parte, diferența de tensiuni este 2 × (20 + 5 × 0,1) = 41 N. Cuplul la fulie este 0,653 Nm. Cu factor 2 rezultă **0,512 Nm la motor la 72 rot/min**. Pentru 40 N se cer 1,011 Nm. [Sensibilitatea](Sabloane_miscare.csv) nu include inerția rotorului, a reductorului și a roților. Măsoară rezistența la pornire și în ambele sensuri cu șabloanele pe benzile oprite. Adaugă cuplul inerțial raportat la arbore și verifică curba dinamică la turație, frâna, jocul și driverul. Cuplul static de menținere nu stabilește alegerea. Un motor cu reductor și encoder absolut este alternativă dacă oferă precizie comparabilă la ieșire.

1. Selectarea lotului în gol, fără piesă pe masă sau în transfer. Oprirea transportului confirmată, jeturi inhibate, permis de la lanțul de securitate. Blochează admiterea. Detectarea lățimii unei piese deja trecute sub șablon vine prea târziu pentru repoziționare.
2. Două poziții de referință independente, două limite exterioare și două interioare înaintea opritoarelor. Măsură liniară pe fiecare cărucior pentru verificarea continuă a simetriei. Un encoder la motor nu detectează o clemă deplasată. Pentru doar două poziții fixe se pot folosi came și câte doi detectori pe parte, cu rețete intermediare dezactivate.
3. Confirmă eliberarea blocării, execută profilul, apoi confirmă poziția și blocarea. Ca praguri inițiale de studiu, eroare ≤0,5 mm pe fiecare centru de placă timp de 150 ms, eroarea centrului comun ≤0,5 mm. La dezacord, lățime în afara domeniului, capăt de cursă, lipsă semnal sau depășirea timpului configurat se inhibă admisia. Fără reluare automată. Măsoară și poziția muchiilor la capătul liber.

## Limita care decide dacă soluția este utilizabilă

Șablonul de lucru din CAD are nasul la +22 și corpul la +8. Pentru a testa ce ar face o platbandă simplă, [calculul elastic](Sabloane_flexie.csv) presupune încastrare orizontală la Y−378, lungime liberă L = 2056 până la Y1678, secțiune de 40 × 4 și un pat orizontal continuu la cota p. Este o alternativă de calcul la profilul preformat, fără efectul tivului sau al golurilor dintre benzi. [Materialele de referință](../docs/R37_Sablon.md) includ ipoteza E = 120 GPa pentru carbon UD, care necesită confirmare la încovoiere pe profilul real.

Pentru greutatea liniară q, inerția I = 40 × 4³/12 și consola liberă, qL⁴/(8EI) dă circa 649 mm la inox și 219 mm la carbon. Aceste valori depășesc domeniul liniar util. Contactul cu banda apare mult mai devreme. Pentru contact unilateral continuu, tangenta și momentul la primul contact sunt zero. Rezultă a = [72EI(22−p)/q]^(1/4), Y de prim contact = −378 + a, reacțiunea totală q(L−a) + qa/3.

| Material ipotetic | Prim contact în gol Y | Apăsare pe pat, N/parte | Joc la Y650 în gol | Deplasare laterală la 1 N la vârf |
|---|---:|---:|---:|---:|
| Inox 304 | 1150 | 12,86 | 2,33 | 0,68 |
| Aluminiu | 1154 | 4,39 | 2,36 | 1,97 |
| Carbon UD | 1627 | 1,81 | 6,46 | 1,13 |

La limita de 1 mm transversal pe lungimea liberă, eroarea unghiulară totală admisă ar fi numai 0,028°. Frecarea laterală în timpul reglării poate lăsa capătul în urmă. Două patine pe placă reduc rotația suportului, dar nu corectează încovoierea profilului. Verifică revenirea la ambele lățimi după reglaje în ambele sensuri, cu comparator la bază și reper optic la vârf, apoi efortul la tragere și urmele lăsate pe frotir. Dacă vârful rămâne deplasat, păstrează reglajul pe lot, cu verificare manuală în stare izolată. Nu fixa vârful aval în calea pliului. Modelul nu confirmă menținerea cotei +8 sau plierea reală.

Recalculare cu `python -B proiect/LF-AIR20/reglaj_sabloane.py` din rădăcina proiectului.
