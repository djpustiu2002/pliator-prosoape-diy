# R34 · Pereți, prinderi și reglajul benzilor

## Traverse și pereți

| Modul | Execuție | Montaj |
|---|---|---|
| Alimentare | Opt legături demontabile, flanșe T8 | Două M6×16 cu cap înecat la fiecare capăt. Găurile și degajările se execută din DXF-urile locale. |
| Longitudinal | Obraji individuali la capete | Patru șuruburi în suporturile de pe lonjeroane. Traversele mesei unesc lonjeroanele. |
| F1 | Traversă spate B, RHS 30×30×3, L514, două flanșe T8 68×46 | Patru M8 la fiecare capăt. Flanșele se montează pe fața interioară a obrajilor înainte de reglarea benzilor. |
| Presoare 31/32 | Patru RHS 30×30×2, L466, opt flanșe T6 56×40, R4 | Două M6×12 la fiecare capăt, pas 44 mm. Tabla obrazului are două Ø6,6 per flanșă. Filetează M6 în găurile pilot Ø5. |
| Transportor 34 | Două RHS 45×40×3, L490, patru flanșe 84×84×6 | Patru M8×25 la fiecare capăt. Centre Y2090/3450, Z153 mm. |

1. Asamblează uscat obrajii și flanșele pe șuruburi. Controlează deschiderea între obraji la ambele capete. Prinde flanșele în puncte pe traverse, apoi scoate traversele pentru sudura MIG/MAG în șablon. Planează bavurile din șaibe și fețele de reazem înainte de remontare.
2. Montează pereții T5 ai 31/32 și verifică prinderile la F1. Decupajele pentru cursa brațelor sunt netezite cu R6. Debavurează muchiile de pe ambele fețe după plasmă, în special în jurul decupajelor spre benzi.
3. Prinde portlagărele romboidale în pereții T5 cu câte **două M6 la pas de 72 mm**, în găuri Ø6,6. Fusul și siguranța trec prin Ø30. La 31.2 folosește flanșa cu 55 mm între plane, orientată vertical, pentru degajarea brațului. La 31.5 și 32.1 prinde flanșa pe brațul mobil. Alezajul de rulment este Ø47 H7 în corpul portlagărului demontabil, iar rulmentul este SKF 6204-2RSH. [Vederea lagărelor în 3D](../modules/Presoare/Presoare_lagare_R34.glb) · [Catalog SKF 6204-2RSH](https://www.skf.com/ro/products/rolling-bearings/ball-bearings/deep-groove-ball-bearings/productid-6204-2RSH)
4. La 31.3 și 32.3, strânge portlagărele pe manșoanele Ø10/Ø6,12 × 5,4 mm. Controlează cele două fante de ghidare de 10,3 mm și fanta centrală de trecere de 29,5 mm. Manșoanele separă fețele de strângere cu 0,4 mm peste grosimea tablei, astfel încât flanșa să culiseze liber pe Z la 31 și pe Y la 32. Reține axial fusurile Ø20 cu șaibe și siguranțe. Verifică deplasarea liberă pe toată cursa înainte de a monta curelele.

## Întinzătoare și trecerea textilelor

| Modul | Cursă din proiect | Verificare |
|---|---:|---|
| Alimentare | 20 mm, −10…+10 mm | Fanta ax Ø30 × 50, fante șuruburi Ø11 × 31. Flanșa lagărului A este rotită cu 22°. |
| Longitudinal | 7 mm, −6…+1 mm | Pieptenele fix limitează cursa utilă. La −12 mm golul de transfer crește cu 6 mm. Prelungirea directă a tablei plate intră în anvelopa benzii la +1 mm. |
| F1, tamburii de întindere 19/20/21/22 | 24 mm, −12…+12 mm | Fanta fusului 30 × 54. Fantele de fixare pe latura lagărului 6,6 × 30,6. La 21/22, degajările peretelui urmăresc și cursa verticală a presorului. |
| F2, 31.3/32.3 | 22,07 / 29,94 mm, compensare automată | Cursa geometrică a rolei pe durata ridicării. Se stabilește la banc lungimea relaxată, pretensionarea și forța elementului elastic care încarcă rola. |
| Banda 34, rola 37 | 46 mm, Z325…371 mm | Rezervă geometrică la reglaj de 20,875 mm sub și 19,787 mm peste anvelopa normală a cursei. Fereastra prin care trece fusul ajunge la Z307…388. |

Reglează întâi cele două extremități ale fiecărui tambur cu aceeași deplasare și măsoară interaxul față de tamburul fix pe ambele părți. Strânge lagărele pe suprafața plană, cu șaiba sprijinită pe marginile fantei, apoi verifică urmărirea benzii la viteză mică. Confirmă tensiunea și lungimea de comandă după datele furnizorului.

La 32, axa rolei compensatoare coboară 6 mm față de versiunea anterioară. Lungimea neutră montată este **1.033,257 mm**, iar jocul minim între ramuri este **5,178 mm**. La 31, valorile sunt **1.348,152 mm** și **4,601 mm**. Aceste lungimi sunt măsurate pe model în montaj. Furnizorul stabilește lungimea relaxată și diametrul minim la contraînfășurare. [Auditul secțiunilor](../modules/Presoare/Audit_joc_benzi.json)

Pentru montaj fără compensator, geometria cu rolele terminale ar cere **6,67% la 31** și **10,16% la 32** la repaus ca tensiunea să păstreze 4% întindere la deschiderea maximă. Werner Graf indică pretensionare de montaj 4–6% pentru CRELAST SI schwarz. Se păstrează compensatoarele, iar dispozitivul elastic de încărcare se selectează după proba de tracțiune. [Comparația de geometrie](../modules/Presoare/Audit_numar_role.json) · [Fișă Werner Graf](https://www.grafbelts.ch/downloads/5228/Crelast-e.pdf)

## Axele și articulațiile F1

- Pentru tamburii F1, capetele arborilor Ø20 au canale Ø19 × 1,30 și siguranțe DIN 471. Șaibele de reazem sunt Ø25,8 × 2. Pe dreapta portlagărul asigură ±0,6 mm deplasare axială de montaj a inelului exterior. Verifică distanțele dintre siguranțe și strânge șuruburile portlagărului înainte de a instala banda.
- Montajul levierului 18 are fante finisate la 16,25/24,25 mm, cu manșoane POM-C de Ø16/24 mm, și șaibe axiale t0,8. Mișcarea levierului se verifică manual cu cupla cilindrului scoasă înainte de alimentarea cu aer.
- Consolele posterioare P10/P16 au două urechi T12 cu rulmenți **6001-2RSH, 12×28×8 mm**, distanțiere axiale, siguranțe și două M8 în placa de reazem T22. Finisează coaxial găurile pereche după sudare. Talpa mobilă P10 are o prindere de patru M8 cu capete înecate la nivelul feței. [Dimensiuni SKF 6001-2RSH](https://www.skf.com/at/products/rolling-bearings/ball-bearings/deep-groove-ball-bearings/productid-6001-2RSH)
- Pentru SC32×50 cu ureche AirTAC F-SC32CA și cap sferic F-M10X125U, cota nominală pin–pin retrasă este 242 mm cu o extensie netă de 40 mm și 15 mm angajare de referință. Verifică acest interax pe piesele primite și verifică racordul filetat la sarcina de compresiune. P10 folosește aproximativ 6–34 mm din cursă, iar P16 13,1–41,0 mm. Pentru P16 rămâne de definit sprijinul frontal în două planuri. Cilindrul 35 păstrează articulația de catalog cu bolț Ø14. Placa cilindrului P11 și montajul cilindrului fără tijă LF trebuie închise înainte de debitarea pentru serie. [Accesorii cilindri AirTAC](https://sa-es.airtac.com/upload/SCT---Cilindro-estandar-202304200519090696.PDF#page=6) · [Capete sferice AirTAC](https://eu-fr.airtac.com/upload/F-Joint-202403131110049276.PDF#page=2)

## Verificarea montajului

- Traseul F1 și ciclul F2 sunt evaluate geometric. Regimul din proiect aplică un pliu transversal la 50 × 90 cm și două la 70 × 140 cm, 90 × 180 cm și 100 × 200 cm. [Model F1](../modules/F1/Audit_ciclu_R29.json) · [Model F2](../modules/Presoare/Audit_ciclu_F2_R31.json)
- La recepție trebuie probate transferurile cu tivurile reale, urmărirea benzilor la reversare, compensarea pasivă sub sarcină și acționările pneumatice. [Recepția prototipului](Receptie_prototip.md)

## Standardizarea lagărelor și caseta cu pivot posterior

| Zonă | Lagăr în R34 | Interfață |
|---|---|---|
| Alimentare și longitudinal | SKF FYTB 20 TF | Ax Ø20, flanșă cu două șuruburi, pas 90 mm. |
| F1 și rolele presoarelor 31/32 | SKF 6204-2RSH | Ø20×47×14, lagăr romboidal cu două M6. Pas 58 la F1, 72 la 31/32. |
| Transportor 34 | SKF 6205-2RSH | Ø25×52×15, lagăr oval demontabil cu două M8 la pas 78, inclusiv 35/37 și pivotul 36. |

Montajul urmează același principiu cu două șuruburi, iar dimensiunile flanșelor sunt date de spațiul fiecărui modul. La 34, o carcasă comercială FYTB 25 TF cu bază Ø70 mm s-ar suprapune cu carcasa vecină la interaxul de **66,23 mm**, de aceea folosim corpul compact din desen. La 31/32, ASAHI KFL004 are gabaritul axial 23 mm, față de cei aproximativ 19 mm între obraz și tambur. Portlagărul compact din proiect păstrează poziția rolelor. [SKF FYTB 25 TF](https://www.skf.com/group/products/mounted-bearings/ball-bearing-units/flanged-ball-bearing-units/productid-FYTB%2025%20TF) · [ASAHI KFL004](https://asahiseiko.co.jp/system/download/datasheet/bearings/kfl.pdf#page=1)

Fotografiile mașinii de cearșafuri arată soluția cu două lagăre pe cadru și două pe obrajii casetei. O execuție cu axul tamburului rotativ folosește doi rulmenți exteriori pentru rotația tamburului și doi interiori pentru bascularea casetei. Distanțierele reazemă pe inelele interioare. Fiecare pereche are o poziție fixă axial și o poziție care permite compensarea axială. [Principiul lagăr fix–flotant](https://www.skf.com/se/products/mounted-bearings/roller-bearing-units/pillow-block-units/locating-nonlocating)

- **Presorul 31.** Cu pivotul pe axa 31.1, banda presorului intră în banda 19 la aproximativ **12 mm** ridicare. Cursa cerută este **66 mm**. Păstrăm brațul mobil local și compensatorul în desenele R34.
- **Presorul 32.** Pivotul pe axa 32.4, cu două role, trece verificarea în secțiune la **70 mm** ridicare. Pachetul modelat de 72 mm are rezervă **2,30 mm** în faza de captură. Caseta rigidă ar avea lungime de bandă constantă pe cursă. Pentru integrare se verifică în 3D gabaritul celor patru lagăre, prinderea suportului pe F1-B, forța celor două arcuri și accesul la reglaj. R34 păstrează geometria cu patru role validată în ansamblu. [Calculul celor trei variante](../modules/Presoare/Audit_pivot_posterior_R34.json)
