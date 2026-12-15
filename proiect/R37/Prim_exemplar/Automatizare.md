# Primul exemplar A1 · Comandă și protecții

**Studiu offline, separat de variantele R37.** Un prosop, viteza nominală 100 mm/s, reglaj manual între loturi, două pliuri longitudinale succesive și un singur pliu transversal cu lama 16. Traseul după F1 este 34 → 31 → 50, exclusiv spre −Y. Nu există F2, 32, jeturi J39/J40 sau comenzi de indexare și compensare mobilă 35/37. Documentul nu autorizează achiziția, cablarea, fabricația sau pornirea utilajului.

## Secvența propusă

| Rețetă nominală în mm | Lățime măsurată în mm | Avans ideal de la frontul în dreptul pliului, mm | Pachet ideal în mm |
|---|---|---:|---|
| 500 × 900 | 495…505 | 450 | 166,7 × 450 |
| 700 × 1 400 | 695…705 | 700 | 233,3 × 700 |
| 900 × 1 800 | 895…905 | 900 | 300 × 900 |

1. **Schimbare de lot.** Cu linia goală și energiile gestionate conform procedurii de intervenție, se reglează manual ghidajele, șabloanele, opritoarele lamelor și rostul F1. Confirmarea blocării trebuie asociată rețetei. O schimbare în ciclu produce defect. Toleranța lungimii rămâne deschisă, modelul folosește valoarea nominală.
2. **Încărcare.** Pornirea cere întâi o citire cu Start eliberat și linie liberă. La Start se acceptă o piesă în limita ±20 mm și ±1°. Recentrăm înainte de LF și măsurăm din nou. Se permite alimentarea doar în limita ±5 mm și ±0,25° la toate formatele. Cele două citiri trebuie să confirme lățimea și lungimea. O măsurătoare lipsă sau în afara ferestrei blochează piesa. Pentru recentrare manuală se cere o zonă separată de mișcările periculoase, fără acces la role.
3. **LF.** Banda se oprește în poziția de pliere. Ambele lame ajung din PARK în READY. Stânga pliază și revine. După reconfirmare, dreapta pliază și revine. Se confirmă apoi ambele în PARK. Poziția unei lame nu dovedește așezarea tivului.
4. **F1.** LF, A și B transferă sincron spre +Y. La frontul materialului în planul pliului se memorează E₀. Ținta este E₀ + L/2. Dacă E₀ este memorat la un ochi situat în amonte la distanța d > 0, pentru encoder exprimat în mm și crescător cu avansul, poziția finală țintă devine E₀ + d + L/2. Comanda de oprire se emite mai devreme, scăzând din această țintă avansul măsurat pe durata întârzierii și frânării. Profilul real de frânare este deschis. După oprire se solicită coborârea lamei și se verifică prezența în rost. Retragerea trebuie confirmată înainte de tragere. **Rămâne de demonstrat că rostul păstrează captura cu A/B oprite la retragerea lamei.**
5. **Evacuare.** După lama sus, A și B trag în rost în sensuri opuse, 34 preia spre −Y. După coada F1, A/B se opresc. Se verifică prezența și eliberarea în ordinea F1, 31, 50. La fiecare ochi, deplasarea lui 34 între front și coadă se compară cu L/2. Se presupune transfer fără alunecare. Se solicită apoi oprirea și se așteaptă zona liberă, amonte oprit, 34 la zero și encoder stabil. O instanță logică deservește o singură piesă.

## Schema electrică funcțională

~~~text
Alimentare atelier, caracteristici de confirmat
 └─ separare generală blocabilă și protecții coordonate
     ├─ putere → protecții și acționări 28/29, A, B, 34 → motoare
     └─ sursă izolată 24 V c.c. → ramuri protejate individual
          ├─ control de siguranță și supraveghere elemente finale
          ├─ PLC de proces, extensii, senzori și interfață locală
          └─ interfețe de ieșire și bobine, cu inhibare independentă

E-stop, acces și rearmare → control de siguranță → funcții de oprire
                                   ↑               electrică și pneumatică
                                   └── confirmări ale elementelor finale
                                   └── stare de permisie spre PLC

Conductor PE → bară de protecție → tablou, mase, cadru și carcase aplicabile
~~~

**Deschis electric.** Verificarea alimentării atelierului, a curentului de scurtcircuit disponibil, a sarcinilor simultane, curenților de pornire și căderilor de tensiune precede alegerea secțiunilor, protecțiilor, acționărilor și schemei de legare. Pentru fiecare ramură de 24 V se verifică inclusiv dacă sursa limitată în curent poate declanșa protecția suficient de rapid. Se documentează separat PE, referința 0 V a circuitului PELV, continuitatea echipotențială și ecranele. Se separă traseele de semnal și putere. Se verifică mediul cu scame și umezeală, protecția tabloului și comportamentul ieșirilor la alimentare. Repere de proiectare în [IEC 60204-1, ediția 6.1](https://webstore.iec.ch/en/publication/71256) și [manualul Siemens S7-1200 G2](https://support.industry.siemens.com/cs/attachments/109972011/S71200_G2_system_manual_en-US.pdf).

## Schema pneumatică funcțională

~~~text
Aer → izolare blocabilă cu descărcare verificabilă → filtrare, reglaj și manometru
    → funcție de punere lentă sub presiune și evacuare monitorizată, de evaluat
    → măsurare presiune în aval → distribuitor comun
        ├─ ramura LF stânga  → comandă cursă → actuator și opritoare de format
        ├─ ramura LF dreapta → comandă cursă → actuator și opritoare de format
        └─ ramura F1 → comandă cursă → actuator lamă 16, retenție de evaluat
Retur informații → poziții PARK/READY/FOLD, lamă sus/jos, presiune, diagnostic
~~~

**Deschis pneumatic.** Fiecare actuator necesită verificarea forței pe cursă, debitului de vârf, vitezei, amortizării, pierderilor de presiune și evacuării. O valvă 5/2 realizează comutarea între două poziții. Pentru READY intermediar la LF trebuie demonstrată o oprire mecanică selectabilă sau o altă soluție cu poziție confirmată. Se studiază prevenirea căderii lamei F1 și presiunile captive înainte de a alege reacția la pierderea aerului. Evacuarea comună poate lăsa energie în ramuri sau poate elibera o sarcină suspendată. Vezi [Festo MS-SV, secțiunea MS6-SV-E](https://ftp.festo.com/Public/PNEUMATIC/SOFTWARE_SERVICE/Documentation/2026/EN/MS-SV_EN.PDF#page=32) și [HSE, intervenții la utilaje](https://www.hse.gov.uk/work-equipment-machinery/maintenance.htm).

## Semnale, interfață și protecții

| Zonă | Intrări de studiu | Ieșiri logice sau decizii |
|---|---|---|
| Post local | Start, Stop normal, format blocat, reglaj confirmat, permisie, presiune, senzori valizi, aval liber | Stare, prima cauză, refuz, piesă terminată |
| Alimentare | O singură piesă, două măsurători ale conturului, LF centrat, amonte oprit | Admitere 28/29 sau blocare înainte de LF |
| LF | Câte o poziție confirmată separat pentru fiecare lamă, plus stare în mișcare | Pregătire, stânga, revenire, dreapta, revenire, parcare |
| F1 | Front la pliu, encoder, sincronism A/B, lamă sus și jos, prezență în rost, ieșire | Țintă de poziție, coborâre, ridicare, tragere A/B |
| 34, 31, 50 | Encoder semnat, viteză măsurată independent, ochi 31 și 50, linie liberă | 34 spre −Y sau oprit, control front/coadă și eliberare |

Pentru măsurarea conturului se propun două secțiuni transversale distanțate sau inspecție optică a întregii piese. Rezoluția, erorile de centrare și incertitudinea unghiului trebuie verificate pe textile reale. Fotocelulele de prezență singure nu măsoară acest contur. La 100 mm/s, o citire la 20 ms înseamnă 2 mm. Se studiază captura contorului la front și se calibrează mm/impuls sub sarcină. Ecranul local trebuie să distingă piesa evacuată de cea acceptată la inspecție. Se păstrează jurnalul stării, pozițiilor, fronturilor, timpilor și cauzei defectului.

**Oprirea de urgență și interblocările** trebuie proiectate independent de logica de proces. Se evaluează zonele de antrenare 28/29 și 31/34, lamele LF și F1, rostul și transmisiile. Dacă pericolul persistă până la deschiderea accesului, se evaluează blocarea protectorului până la dispariția pericolului. E-stop rămâne accesibil în orice mod. Deblocarea, restabilirea alimentării, rearmarea și resetarea nu pornesc mișcări. După eliminarea cauzei se verifică zona, pozițiile și starea energiilor, se rearmează separat și se cere un nou Start. La intervenții se prevăd izolare, blocare și controlul energiilor reziduale. Referințe în [ISO 13850](https://www.iso.org/standard/59970.html), [ISO 14118](https://www.iso.org/standard/66460.html), [HSE privind protecțiile](https://www.hse.gov.uk/work-equipment-machinery/introduction.htm) și [Directiva 2006/42/CE, anexa I, §1.2.3–1.2.4](https://eur-lex.europa.eu/legal-content/RO/ALL/?uri=celex%3A32006L0042).

## Componente comerciale candidate

Codurile identifică referințele consultate. Alegerea finală, cantitățile, accesoriile, disponibilitatea și compatibilitatea depind de schema detaliată și de evaluarea riscurilor.

| Funcție | Candidat și fișă primară | De verificat |
|---|---|---|
| Oprire de urgență | [Schneider Harmony XB5AS8444](https://www.se.com/us/en/product/XB5AS8444/emergency-stop-switching-off-harmony-xb5-plastic-red-mushroom-40mm-22mm-trigger-latching-turn-to-release-2nc/), două contacte NC, deblocare prin rotire | Amplasare, identificare, acces la alimentare și evacuare |
| Poziția protectorului | [Pilz PSEN cs5.1n, 542003](https://www.pilz.com/en-INT/eshop/product/542003), set codat cu actuator și două ieșiri OSSD | Monitorizează poziția. Necesitatea unei încuietori se stabilește separat |
| Control de siguranță | [Pilz PNOZ m B0, 772100](https://www.pilz.com/download/open/PNOZ_m_B0_Operating_Manual_1002660-EN-13.pdf#page=52), 20 intrări și 4 ieșiri de siguranță | Arhitectura, supravegherea și numărul elementelor finale, timpi, extensii |
| PLC de proces | [Siemens S7-1200 G2 CPU 1214C DC/DC/DC, 6ES7214-1AH50-0XB0](https://support.industry.siemens.com/cs/attachments/109972011/S71200_G2_system_manual_en-US.pdf#page=262) | Alocare contoare rapide, intrări suplimentare, sarcini de ieșire și interfețe |
| Alimentare | [Phoenix Contact TRIO 2903144](https://www.phoenixcontact.com/en-nl/products/power-supply-unit-trio-ps-2g-1ac-24dc-5-bd-2903144), 24 V c.c., 5 A, PELV indicat în fișă | Bilanț real la temperatură și curenți de apel. Cei 5 A sunt date de catalog |
| Ramuri de 24 V | [Phoenix Contact UKK 5-HESILED 24, 3026654](https://www.phoenixcontact.com/en-pc/products/fuse-modular-terminal-block-ukk-5-hesiled-24-5x20-3026654?type=pdf), [Schurter SPT 5×20](https://www.schurter.com/en/datasheet/typ_spt_5x20.pdf) | Calibrul, puterea disipată, timpul de declanșare și întreruperea în c.c. pe codul exact rămân deschise |
| Bornă PE | [Phoenix Contact PT 2,5-PE, 3209536](https://www.phoenixcontact.com/en-us/products/ground-terminal-block-pt-25-pe-3209536?type=pdf) | Capacitatea șinei, secțiunile și continuitatea protecției |
| Poziții metalice | [ifm IF5349](https://media.ifm.com/dam/1c5a8bc1-2e3d-4b3b-a12f-bbf40d24cc2f/Original/IF5349-00_EN-GB.pdf), inductiv PNP normal închis | Ținte metalice și diagnostic fir rupt. Fără utilizare ca senzor de protecție |
| Prezență | [ifm O5S500 și O5E500](https://www.ifm.com/ifmweb/downcont.nsf/files/ifm-processes-in-the-automotive-industry-gb/%24file/ifm-processes-in-the-automotive-industry-gb.pdf#page=97), emițător și receptor PNP | Optică pe tiv, contaminare cu scame, culori și transparență |
| Poziție transport | [ifm RB3100](https://media.ifm.com/dam/e1613f72-8fe3-4c36-aa60-5150b717e094/Original/RB3100-01_DE-DE.pdf), encoder incremental configurabil | Tip semnal HTL/TTL, contor, rezoluție, patinare |
| Presiune | [Festo SDE5, 567467](https://ftp.festo.com/public/pneumatic/SOFTWARE_SERVICE/Documentation/2023/EN/SDE5_EN.PDF#page=11), ieșire PNP | Confirmă un prag. Curba dinamică necesită instrumentație suplimentară |
| Distribuitor de proces | [Festo VUVG 8164327](https://ftp.festo.com/public/PNEUMATIC/SOFTWARE_SERVICE/DataSheet/EN_GB/8164327.pdf), 5/2 monostabil, 24 V c.c. | Debitul de catalog 190 l/min și IP40 cer verificare. Starea la căderea tensiunii rămâne de analizat |

## Reproducere și limite

Din rădăcina proiectului, cu Python 3.10 sau ulterior, se rulează `python -B proiect/R37/Prim_exemplar/test_comanda.py -v`. [Testele sintetice](test_comanda.py) urmăresc toate formatele, valorile limită, schimbarea rețetei, stopul, permisii pierdute, encoderul, fronturile, coada prematură și pornirea menținută. Pragurile din `G` și decalajele simulate ale fotocelulelor servesc exclusiv regresiei software.

[Modelul](comanda.py) nu are ieșiri hardware. Stopul sau defectul memorează blocajul și elimină cererile simbolice. Oprirea efectivă a motoarelor, reținerea sarcinilor, măsurarea conturului, identificarea suprapunerii a două prosoape, sincronismul și rearmarea nu sunt implementate fizic. Înainte de orice probă motorizată rămân de proiectat și verificat independent funcțiile de siguranță, puterea electrică, pneumatica, protecțiile și procedura de recuperare.
