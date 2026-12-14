> **Referință istorică.** Verifică [modificările R36](../../docs/R36_Audit.md) înainte de utilizare. Pentru F2 contează [sensurile și J40](../../docs/R36_Control.md).

# Antrenarea M34 și prinderea pe perete

Motorreductor candidat **Motovario NMRV040, i25, 0,25 kW, TH71A4**, ieșire tubulară Ø18 și pană 6. Catalogul indică aproximativ 56 rot/min și 32 Nm la configurația de referință. Pe tamburul de ø57,97 și banda de 1,4, viteza neutră calculată este aproximativ 0,174 m/s. Regimul reversibil trebuie ofertat la cuplul și numărul de porniri măsurate la utilaj. Cuplajul elastic este **KTR ROTEX 24**, varianta 18/25, Ø55 × 78, cu butuci de 30 mm și distanță nominală 18 între ei. Selecția de duritate și lungimile finale ale fusurilor se confirmă după sarcina de pornire. [Motovario, tabel NMRV](https://arve.ru/storage/files/kat/motovario/nmrv-ser.pdf#page=55) · [Desenul 040](https://www.qnisz.pl/pdf/pl/przekladnie-slimakowe-kat/NMRV040.pdf#page=1) · [KTR ROTEX](https://www.ktr.com/dam/jcr%3A22b8068d-4901-4097-9dc9-d0846782cc7a/Cross_Section_2023_EN_WEB.pdf#page=16)

## Desene și îmbinări

| Reper | Cote și montaj |
|---|---|
| M34-PLACA-RED | S235JR T10, 4×Ø6,6 pe cerc de pas Ø75 la 45°, gol Ø62. Corpul Motovario are fața și axele filetate modelate din catalog. Profilul drept al motorului din GLB reprezintă anvelopa, inclusiv accesul la bornă. |
| M34-PLACA-TAMBUR | S235JR T10, dreptunghi 108 × 108, 4×Ø9 la 90 × 66. Fereastra cu colțuri racordate are 63 × 98 mm și degajează corpul ASAHI KFL005 pe peretele TR34-OBRAZ-M. |
| M34-NERVURA | Două plăci 106 × 52 × 6, sudate între fețe. Patru găuri pilot Ø4,2 pe fiecare nervură pentru filet M5. Prezintă ansamblul la portlagăr și la carcasa reductorului înainte de sudura continuă. |
| M34-CAPAC-PLAN și M34-CAPAC-LAT | Două semicapace sudate din câte o placă de 89 × 104 × 2 și două flancuri de 89 × 41,75 × 2. Axa celor două Ø5,5 este la 19,75 mm de linia mediană a flancului, cu pas de 62 mm pe X. Montează cu distanțiere de 1 mm între flanc și nervură. Gabaritul X333–422 lasă loc pentru capetele șuruburilor consolei. Verifică protecția la acces pe utilajul montat. |
| Fus tambur | C45, lungime nominală 97, Ø25, canal de 8 × 4 × 22 la cuplaj. Fus Ø25 h7 în ASAHI KFL005. Poziția axială se verifică împreună cu capetele reale ale țevii și cuplajul. |
| Fus reductor | Semifabricat Ø18 cu lățime de pană 6, ales pentru ieșirea NMRV și angajarea ambilor butuci. Lungimea utilă și retenția axială se cotează la subansamblul oferit. |

Axa comună Y2043,975 / Z561,353. Montează carcasa și portlagărul la aceeași cotă, aliniază cu comparator, apoi cuplează motorul. Măsoară jocul axial al butucilor înainte de fixare. Fantele și accesul la șuruburile lagărului sunt verificate prin model în cele trei poziții ale buclei 34. Motorul este în exteriorul peretelui, iar cuplajul se protejează local.

## Traversele casetei 34

Montează două traverse RHS 45 × 40 × 3, lungime tăiată 490 mm, cu centrele Y2090 și Y3450 la Z153. Sudează câte o flanșă 84 × 84 × 6 pe fiecare capăt în același dispozitiv. Cota de control este 502 mm între fețele de contact ale flanșelor. Sudura perimetrală MIG/MAG se execută simetric pentru a limita deformarea, cu fețele de contact ferite de stropi.

Prinde fiecare flanșă în cei patru Ø9 ai obrazului, pe pătratul 60 × 60, cu M8 × 25, șaibe și piulițe autoblocante. Introdu șuruburile dinspre exterior și strânge în cruce după ce toate cele patru intră liber. Verifică paralelismul obrajilor înainte de montarea rolelor. [Flanșa 1:1](T34_Flansa_traversa_T6.dxf) · [Obraz liber](R31_Perete34_5mm_prototip.dxf) · [Obraz cu motor](M34-perete-motor.dxf)

## Cursa de montaj a rolei 37

Rola 37 culisează pe cele patru coloane Ø16 între opritoarele de la Z325 și Z371, cu o cursă totală de 46 mm. Pozițiile de lucru calculate pentru banda nominală sunt Z345,875–351,213. Rezerva de montaj și reglare este de 20,88 mm sub cursa de lucru și 19,79 mm deasupra. Pentru montaj adu rola sus cu un dispozitiv de ridicare care o ține paralel cu celelalte axe. Acolo conturul neutru este mai scurt cu 86,93 mm față de capătul inferior la aceeași poziție a rolei 35. Eliberează dispozitivul treptat după ce toate benzile sunt așezate pe tamburi.

În fiecare obraz, fereastra fusului Ø25 are 85 × 81 și începe la Z307. Fereastra traversei mobile are 85 × 96 și începe la Z123. Cota de sprijin a coloanelor este Z105, talpa se termină la Z122, iar opritoarele păstrează bucșele în interiorul tijelor. Accesul la șuruburile opritoarelor superioare se face de pe partea exterioară a fiecărui grup de coloane. Confirmă paralelismul după strângere și reglează arcurile simetric. Lungimea geometrică disponibilă pentru fiecare arc este 67–113 mm pe cursa totală. Confirmă lungimea la bloc și forța de revenire pentru arcurile cumpărate înainte de probă. [Verificarea curselor și a jocurilor la capete](Audit_reglaj37.json) · [Script de verificare](verifica_reglaj37.py)

Decupajul rolei mobile 35 are muchiile exterioare racordate cu R6 la întâlnirea cu panta obrazului. Verificarea DXF-urilor pe cele 362 de poziții ale axului arată un joc minim de 9,89 mm pentru fusul Ø25. [Pozițiile rolei 35](R25_Cursa_34.csv)

## Lagărele transportorului 34

Folosește **16 unități ASAHI KFL005** pentru cele șapte tamburi și cele două capete ale pivotului 36. Unitatea cuprinde flanșa romboidală 95 × 60, inserția K005 cu alezaj Ø25 și două șuruburi de fixare M5 × 0,5 pe inelul interior prelungit. CAD-ul folosește solidele din STEP-ul producătorului. Centrele găurilor de montaj sunt la pas 75 mm, iar flanșa se fixează cu M8 și șaibe. [Catalogul ASAHI Silver](https://www.asahiseiko.co.jp/english/img/cata01_silber.pdf#page=5) · [Model oficial STEP/DXF](https://www.asahiseiko.co.jp/product/bearings/index/kfl.html)

La tamburii fixați de pereții casetei trec șuruburi M8 × 25 cu piulițe și șaibe la interior, prin Ø9. La brațele rolei 35, obrajii rolei 37 și montanții pivotului 36, filetează M8 în piloții Ø6,8 și introdu M8 × 20 din exterior. Lagărele și șuruburile se montează pe suprafețe plane. Măsoară coaxialitatea înainte de blocarea fusului. ASAHI indică 2,94 N·m pentru șuruburile de fixare de pe inel și 6,9–11 N·m pentru șuruburile M8 ale flanșei. [Montajul ASAHI](https://www.asahiseiko.co.jp/system/download/technote/bearings/manual_silver_tomeneji_e.pdf#page=4) · [Brațul 35](T34_Brat_rola35_T21.dxf) · [Obrazul mobil 37](T34_Obraz_rola37_T22.dxf) · [Montantul 36](T34_Montant_pivot36_T15.dxf)

Taie toate cele șapte țevi de tambur la 458 mm. Fețele tamburului sunt X471 și X929, iar benzile acoperă între X472 și X928. La rolele fixe, cel mai apropiat capăt de șurub ajunge până la X459,4 în stânga, cu imagine în oglindă în dreapta. Jocul nominal minim până la tambur este **11,60 mm**. Fața lagărului rămâne la X444, cu **27 mm** până la tambur. În stânga, fusurile rolelor 35 și 37 încep la X385, respectiv X370, și intră în capacele de 10 mm până la X481. Centrele lor Y/Z se păstrează.

Coloanele Ø16 ale rolei 37 se termină la Z243 și păstrează pozițiile opritoarelor la cursa de 46 mm. Axul și prinderile accesibile se verifică în pozițiile 47, 48, 49 și la capetele cursei de montaj a benzii. [Auditul rolei 37](Audit_reglaj37.json)

[Model editabil](M34_Actionare.scad) · [Montaj la 47](Transport34_47_montat.glb) · [Audit numeric](Audit_34_integrat.json) · [Piese de atelier](../../Atelier/Control_1la1.json)
