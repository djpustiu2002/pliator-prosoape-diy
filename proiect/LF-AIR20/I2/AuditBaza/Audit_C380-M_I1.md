# ATF‑01 • Ce se păstrează și ce trebuie schimbat după C380‑M și C380‑I1

**Audit al bazei pentru K36 · 19.12.2026 · stare de studiu, fără aprobare de execuție**  
Revizie imobilizată: `1d426d99bc7d5c7c9dfd243643b0bb60fe6959ef`. [Tema integrală](../Cerinte.txt) și [contractul K36](../Contract.md) definesc obiectivele, nu sunt rezultate măsurate. Analiza privește ansamblurile istorice M și I1; nu verifică CAD-ul I2.

**Decizie: nu scurtați utilajul doar prin eliminarea mesei și întoarcerea motorului B.** Chiar excluzând digital R17 și întregul grup motoreductor B, piesele rămase ocupă **4.136,670 mm**, peste limita de 4.000 mm. Sunt necesare modificări ale transportului, cadrului și poziției de pliere, nu numai ale capetelor. [Măsurători de lungime](Lungimi.csv)

**Cele două condiții F1 se opun.** În scenariul ipotetic W500, la inserție lipsesc 1,47 mm pe partea benzii 20; după retragere, dacă grosimea a șase straturi rămâne 15 mm, între pachet și cele două benzi rămân în total cel puțin 5,86 mm. Deschiderea permanentă a canalului îmbunătățește inserția, dar înrăutățește prinderea. Verificați separat deschiderea, preluarea limitată în forță înainte de retragere și continuitatea contactului. [Rezultat 3D și ipoteze](Joc_F1.json)

**Accesul la fixări nu rezultă din coaxialitate.** Toate cele 20 de sonde de tijă Ø8 trec, dar la șase poziții niciuna dintre cele două fețe nu permite gabaritul axial Ø20 × 25 în postura montată. [Sonde și obstacole pe ID](Acces_F1.csv)

## 1. Ce este numărat și cum se compară reviziile

| Statut | Ce se poate afirma | Ce nu rezultă |
|---|---|---|
| Confirmat pe fișiere | Identitatea a 1.150 noduri, limitele XYZ, plasele, rezultatele pe perechi pentru W700 / B0 / poziția 47. [Control](Control3D.json) · [concordanță](Concordanta.json) | Identitatea cu un exemplar fabricat, cu toate filetele și ajustajele reale. |
| Confirmat documentar | Funcția atribuită pieselor de sursele proiectului și exemplele din manualele de la §7. [Registru de achiziții I1](../../I1/Comerciale/Achizitii.csv) | Comandabilitatea, prețul și interschimbabilitatea tuturor reperelor. |
| Calcul | Distanțe pe plase, cursa izolată a limbii F1, proiecții și ocupare cinematică. [Cursă](Cursa_F1.csv) · [acoperire](Proiectii_X.csv) · [ritm](Ritm_comparabil.csv) | Forță de strângere, tracțiune, timpi reali de automat, fiabilitate. |
| Ipoteză | `T3=7,5/10`, `T6=15/20` mm, buget relativ 0,50 mm, `a=800 mm/s²`, latență 40 ms. [Loturi](../../I1/Proces/loturi.csv) · [ritm](../../I1/Proces/Capacitate.md) | Grosime dedusă din gramaj sau toleranță de atelier prescrisă. |
| Necunoscut | Grosime sub sarcină și revenire, frecarea pe tivuri, debite și timpi la duză, rigiditate reală, mersul benzilor, forțele de inversare, siguranța și durata de viață. [Cerințe](../Cerinte.txt) | O probă pe banc ori o omologare. |

### Bilanț pe module

Valorile simple sunt identice între M și I1; `M → I1` indică schimbarea. `N` = noduri cu plasă, `C` = componente cu volum pozitiv după reunirea vârfurilor și separare topologică. `M/Cy` = poziții de motor / actuator liniar pneumatic sau asimilat; `R/B/L` = linii de rolă / bucle de transport sau presare / reazeme rotative inventariate. Lungimile sunt proiecții pe Y, în mm, **nu se adună**. Definițiile complete și ID-urile sunt în [Bilant.csv](Bilant.csv), [Module.csv](Module.csv), [Axe.csv](Axe.csv) și [regulile GROUPS](geometrie.py).

| Modul și frontiera de atribuire | N | C | Y min…max | Lungime | M/Cy | R/B/L | Semnale >0,5 mm³ |
|---|---:|---:|---|---:|---:|---:|---:|
| R17, receptor, reglaje și motor 28 | 90 | 368 | −1.050…−475 | 575 | 1/0 | 4/10/8 | 38 |
| Cadru comun și racorduri | 52 | 102 | −550…3.514 | 4.064 | 0/0 | 0/0/0 | 8 |
| Șabloane, punte → LFM-C | 13 → 141 | 13 → 141 | −467,50…1.677,66 → −531,99…1.677,59 | 2.145,16 → 2.209,57 | 0/0 → 1/0 | 0/0/0 → 0/0/4 | 0 |
| DUO, tuburi și susțineri fixe | 75 | 75 | −265,27…1.564,75 | 1.830,01 | 0/0 | 0/0/0 | 2 |
| A comun, cele 14 bucle, paturi LF, transmisie | 441 | 441 | −594,15…2.469,33 | 3.063,48 | 1/0 | 2/14/4 | 6 |
| Q, devierea celor opt benzi comune | 60 | 60 | 1.900…2.068,29 | 168,29 | 0/0 | 1/0/2 | 0 |
| F1, inclusiv 19–22, B, presori și limbă | 89 | 930 | 2.112,29…3.751,52 | 1.639,23 | 1/3 | 15/15/30 | 32 |
| 34, 35, 37, pivot, suport și motor | 96 | 600 | 1.405,98…3.250 | 1.844,02 | 1/1 | 7/5/16 | 5 |
| 31A, 31B, 32, J40 | 231 | 250 | 1.938,36…2.826,58 | 888,22 | 0/0 | 6/15/18 | 12 |
| Șorț 50 → E50, inclusiv 16 corpuri păstrate | 18 → 102 | 25 → 102 | 1.449,47…1.640 → 1.000…1.644 | 190,53 → 644 | 0/0 → 1/0 | 0/0/0 → 2/1/4 | 0 |
| **Ansamblu** | **1.165 → 1.377** | **2.864 → 3.069** | **−1.050…3.751,524** | **4.801,524** | **4/4 → 6/4** | **35/59/78 → 37/60/86** | **103 → 103** |

- **Nu comparați direct N sau C cu numărul de solide STEP din K36.** Un nod poate agrega mai multe șuruburi, iar o singură unitate de lagăr poate include carcasă, inserție și accesorii; chiar F1 are 89 noduri și 930 componente, fără vreo legătură cu 89 solide din [experimentul separat F12-P1](../../I1/F12/README.md). Comparați în primul rând axele, buclele, lagărele, actuatoarele și gabaritul folosind aceleași frontiere. [Piese M](Corpuri_M.csv) · [piese I1](Corpuri_I1.csv)
- **Diferența netă I1:** rămân 1.150 noduri / 2.842 componente; ies cele 13 noduri `229…241` și `118,702` pentru 50, în total 22 componente. Intră 141 LFM și 86 E50: +212 noduri, +205 componente. Codul `R` din [BOM E50](../../I1/E50/BOM.csv) este de patru **seturi** deja existente, câte un M8, tub, șaibă, piuliță; nu adăugați încă 4 sau 16 la noile 86. Verificare prin [BOM LFM](../../I1/LFM/BOM.csv) și [script comparativ](bilant.py). Nodurile eliminate pot avea același număr ca repere noi cu alt nume.
- **Reazeme:** 76 → 80 la role, plus două la pivotul 36, plus 0 → 4 anvelope la arborii reglajului LFM, din care două sunt conceptual în reductor. Nu sunt incluși rulmenții interni ai tuturor motoarelor, articulațiile și ghidajele liniare. Numărând numai liniile de transport și presare sunt 35 → 37, nu 42 → 44; ultima pereche numără corpurile ax/fus, inclusiv câte două la fiecare dintre cele șapte role 34. [Bilanț pe funcții](Bilant.csv) · [axele reconstituite](Axe.csv) · [LFM-C-10](../../I1/LFM/BOM.csv)

### Cum se alocă lungimea fără a dubla suprapunerile

În ambele scene, X = −125…1.525, Y = −1.050…3.751,524, Z = 0…1.268. Dimensiuni **1.650 × 4.801,524 × 1.268 mm**. La capetele Y apar nodurile `688` și `395`. Chiar și cadrul singur are 4.064 mm, iar lățimea cadrului este deja 1.650 mm: eliminarea grupului R17 nu reduce automat lățimea. [Module](Module.csv) · [noduri I1](Noduri_I1.csv)

| Operație de diagnostic pe listele de noduri, fără editarea geometriei | Limite Y, mm | Lungime, mm | Peste 4.000 |
|---|---|---:|---:|
| Nimic exclus | −1.050…3.751,524 | 4.801,524 | 801,524 |
| Excludere R17 | −594,150 (`146`)…3.751,524 | 4.345,674 | 345,674 |
| Excludere `394,395` (reductor și motor B) | −1.050…3.542,520 (`660`) | 4.592,520 | 592,520 |
| Ambele excluderi | −594,150…3.542,520 | 4.136,670 | 136,670 |

Alocare aditivă a anvelopei: **455,850** exclusiv R17 + **4.136,670** nucleu + **209,004** exclusiv grup B. Nu este o propunere de funcționare fără aceste piese. De economisit față de M/I1: 1.101,524 mm pentru 3.700, 1.151,524 pentru 3.650, 1.301,524 pentru 3.500. La W700 centrat în F1, frontul este deja la `2.452,8 + 700 = 3.152,8`; de la marginea de intrare sunt 4.202,8 mm fără rezerve terminale. [Lungimi](Lungimi.csv) · [auditul geometriei anterioare](../../AUDIT_C380.md)

**Interfață pentru K36, nu măsurare I2:** prin contract, pe Y = 0…3.695 se pot rezerva 0…605 intrării, 605…2.005 articolului întins la LF, 2.005…2.110 trecerii, 2.110…3.510 articolului centrat pe F1 și 3.510…3.695 ieșirii din zona de lucru superioară: `605 + 1.400 + 105 + 1.400 + 185 = 3.695`. Articolul nu ocupă ambele poziții simultan. La capătul patinei Y2.020 rămân doar 90 mm până la coada nominală pe F1; cuantificați abaterile și timpul de eliberare. Măsurați reunirea tuturor modulelor, inclusiv motoare și console, nu numai lungimea lonjeronului; separați receptorul, apărătorile, service-ul și anvelopa în mișcare. [Contract K36](../Contract.md)

## 2. Interferențe: două teste independente, aceeași bază moștenită

[Algoritmul](geometrie.py) verifică ierarhia `world` → noduri unice, indecșii, limitele bufferelor și faptul că **toate** transformările globale sunt identități în aceste două fișiere; o altă ierarhie oprește verificarea, nu este ignorată. Conversia glTF → XYZ mm este `1000 × (x,−z,y)`, determinantul rotației +1. Pentru fiecare nod moștenit se impun același indice, același nume și același SHA-256 al pozițiilor și al indicilor normalizați la uint32. Totalul comun este 1.937.366 triunghiuri. [Control3D](Control3D.json) · [verificare față de metadatele integrării](bilant.py)

| Indicator | C380-M | C380-I1 |
|---|---:|---:|
| Triunghiuri brute | 1.944.870 | 2.286.806 |
| Triunghiuri cu aria zero / noduri ce nu trec `Trimesh.is_volume`, fără procesare | 768 / 475 | 768 / 462 |
| Noduri agregate cu >1 componentă pozitivă | 128 | 127 |
| Perechi de noduri / respinse la limite / trimise la FCL-BVH | 678.030 / 670.025 / 8.005 | 947.376 / 938.756 / 8.620 |
| Perechi cu contact de suprafață raportat de FCL | 1.505 | 1.849 |
| Perechi de componente / candidate / booleene calculate | 4.099.816 / 8.402 / 6.310 | 4.707.846 / 8.927 / 6.780 |
| Distanțe <0,25 mm între componente / semnale de volum >0,5 mm³ | 4.580 / 103 | 4.930 / 103 |

1. **Brut:** toate perechile distincte de noduri trec prin filtrul cutiilor axiale (AABB), cu joc permis 0,25 mm per axă. Toți candidații merg la BVH/FCL pe triunghiurile originale. `dX/dY/dZ` reprezintă suprapunerea semnată a proiecțiilor, nu penetrarea materialului. FCL oprește la prima intersecție a suprafețelor; nu cuantifică un volum și poate rata includerea unei piese în alta. [Perechi M](Perechi_M.csv) · [perechi I1](Perechi_I1.csv) · [pe grupe](Perechi_grupe.csv)
2. **Volum:** Manifold3D, coordonate float32 mm, `Mesh.merge()` apoi `decompose()` în ordine de cutie; `i:j` înseamnă nod glTF `i`, componentă `j` de la zero. Sunt testate și perechi în același nod. Se calculează distanța limitată la 0,26 mm pe candidați; la suprapunere AABB strict pozitivă pe toate axele se calculează intersecția. Sunt raportate volumele **strict peste** 0,5 mm³, nu numai cele trecute de un prefiltru istoric. Volumul mic poate conta la ajustaje; pragul nu este o toleranță. [Semnale M](Semnale_M.csv) · [semnale I1](Semnale_I1.csv)
3. **Concordanță:** 660.675 perechi din cele 1.150 de noduri comune, 7.931 candidate, 1.480 răspunsuri FCL pozitive, identice rând cu rând. Peste pragul volumic toate cele 103 semnale sunt comune; 16 sunt în interiorul câte unui nod. Nu s-a detectat o suprapunere suplimentară de acest ordin introdusă de LFM/E50 în postura testată. Creșterea cu 344 de semnale FCL nu înseamnă 344 defecte noi. [Verificare de echivalență](Concordanta.json)
4. **Topologie:** `52`, `83`, `89` conțin 8, 752 și respectiv 8 triunghiuri de arie zero; două fragmente fără volum din `89` nu participă la booleene, dar nodul intră la FCL. La pragul strict de 0,25 mm rămân separate `60:1` și `60:3` din mecanismul lamei; cele mai apropiate corpuri `58:1/2`, `59:0/1` sunt la 0,2965 și 0,2995 mm. Cele două componente au volum pozitiv; nu sunt cele două fragmente plane. Verificați reținerea bolțurilor și ajustajul. Conectivitatea celorlalte corpuri prin proximitate nu le dovedește fixarea. [Bolturi.json](Bolturi.json) · [Control3D](Control3D.json)

### Ce reprezintă cele 103 semnale

[Clasificarea](Clasificare.csv) reface independent fiecare volum comun al plaselor M și îl confruntă cu rezultatele I1. Abaterile radiale sunt ale vârfurilor volumului de intersecție față de raza nominală aleasă; nu sunt măsurători ale toleranțelor piesei.

| Caz și exemplu de pereche `i:j` | Nr. | mm³/pereche | Decizie |
|---|---:|---:|---|
| R17, M8–pilot `14:4 / 30:0` | 8 | 111,512–111,513 | Razele 3,400…4,000 corespund tijei simplificate în pilotul Ø6,8 al plăcii T8. [R17, PL-R02](../../../modules/Alimentare/R17_Alimentare_atelier.md) specifică filet M8. Nu lărgiți pilotul pe baza GLB; controlați filetul executat, adâncimea și angajarea M8×30. |
| Cadru, `34:2 / 35:2` și `33:29 / 35:2` | 4 + 4 | 33,875–33,924 și 0,756–0,757 | Extensii comune în Z de 0,353 și 0,0156 mm. Verificați suprafața înclinată, calele și flanșa de reazem, nu acceptați automat ca sudură. [Limite XYZ](Semnale_M.csv) |
| R17, gresor–corp `4:2 / 5:2`, interior `5:18 / 5:19` | 8 + 16 | 10,648–10,649 și 1,757–3,275 | Verificați gabaritul montat, portul filetat și accesul pompei la lagărul real, separat de geometria agregată. [Clase](Clasificare.csv) |
| DUO, țeavă–reazem `181:0 / 204:0`, `205:0 / 228:0` | 2 | 1,641–1,642 | Aproape de alimentarea centrală. Confirmați raza șeii și orientarea după strângere; volumul mic nu dovedește libertate la montaj. [Perechi](Semnale_I1.csv) |
| Fus–inserție KFL004, de ex. `438:0 / 493:0` | 44 | 0,634–9,055 | Abatere radială de vârf ≤0,01754 mm la R10. Compatibil cu triangularea unor suprafețe nominal coincidente; nu rezultă un ajustaj garantat. [Măsurări](Clasificare.csv) |
| R17 corp–inserție, pilot motor, fulie–curea | 4 + 1 + 1 | 15,391–17,234; 9,252; 4,469 | Abateri radiale de vârf până la 0,0374 / 0,0555 / 0,0289 mm. Verificați ajustajele, cureaua și linia fuliilor pe geometrie reală. [Măsurări](Clasificare.csv) |
| PAM–IEC `417:0 / 418:0`, reductor–ax `394:0 / 408:0`, fus–butuc `423:0 / 425:0` | 3 + 3 + 5 | 0,765–1,184; 4,633–4,844; 1,635–1,928 | Contacte nominale; verificați centrajul, pana, reținerea axială și reversarea. [Control radial](Clasificare.csv) · [modelul parametrizat](../../piese_c380.py) |

### Acces și montaj, B=0

[Acces_F1.csv](Acces_F1.csv) reia centrele și dimensiunile din [fișierul istoric](../../I1/Comerciale/Acces.csv) și testează pe întreaga scenă I1 câte cinci cilindri cu 128 laturi la fiecare din cele 20 de axe: tijă Ø8, două sonde Ø16 × 10 și două Ø20 × 25, prag 0,01 mm³. Clasificarea liber/ocupat este identică în cele 100 de comparații. **Mai jos sunt numere de poziții blocate**, nu de poziții libere.

| Loc | Tijă Ø8 | Sub / peste, Ø16 × 10 | Sub / peste, Ø20 × 25 | Ambele direcții ocupate la Ø20 × 25 |
|---|---:|---:|---:|---|
| A | 0/8 | 4/8 și 4/8 | 6/8 și 4/8 | X374,5 și 1.025,5 la Y2.420; `33:11` și `38:3` pe stânga. [Sonde A](Acces_F1.csv) |
| B | 0/12 | 10/12 și 4/12 | 10/12 și 4/12 | X420 și 980 la Y2.650 și 3.055, `660:1` și `660:3`; chiar Ø16 × 10 este ocupat bilateral. [Sonde B](Acces_F1.csv) |

O sondă blocată respinge acea cale axială, nu toate metodele de montaj. Cereți acces pentru scula reală, prindere captivă ori o ordine de premontare și o cale de demontare. **Separat**, [studiul istoric al accesului](../../I1/Comerciale/README.md) raportează că la cele 91 de piulițe ale tăvilor LF sonda axială Ø12 × 30 întâlnește benzi; acest din urmă test nu a fost repetat aici.

## 3. Antrenări, pneumatice și reazeme

| Funcție | M → I1, ID de corp în scene | Referință și limită |
|---|---|---|
| Intrare 28 | 1 → 1, `667:0`, rolă `2:1` | BESEL/Cantoni 2SIEK 80‑8B2 B14/2, 0,25 kW, 700 rot/min, fulii Ø50/150, opt SKF FYTB 20 TF nominale. Există o selecție de proiect, nu o confirmare a livrării și variantei de flanșă. [R17, specificații](../../../modules/Alimentare/R17_Alimentare_atelier.md) · [antrenări](../../actionari/README.md) |
| A comun LF–19 | 1 → 1, `356:0`, rolă `427:0` | Tambur la Y−545, contact calculat 180°; nu mutați tracțiunea pe 19.1 (`46:0`, 5,77°). La 10 N utili și μ=0,30, tensiunea minimă pe ramura slabă este 6,38 vs. 326,03 N. [Axe](Axe.csv) · [calcul istoric](../../actionari/README.md) |
| B reversibil | 1 → 1, `395:0`, rolă `46:9` | 181,01°, caseta și motorul se deplasează împreună. A continuă la inserție, B inversează; nu le legați rigid. [Axe](Axe.csv) · [configurație C380](../../AUDIT_C380.md) |
| 34, F2 și evacuare | 1 → 1, `418:0`, rolă `92:0` | 164,26° în 47. Rolă 35 mobilă, 37 compensează, nu sunt două acționări electrice noi. [Axe](Axe.csv) · [R27](../../../modules/Transport34/R27_Montaj_SC50.md) |
| Reglaj motorizat simultan | 0 → 1, `1167:0` | Motor, reductor, frână și codor sunt **anvelope** ale unei acționări. Gates 800‑5M‑15 și P20‑5M‑15 tip 6F sunt candidați, nu întregul mecanism de catalog. [BOM LFM](../../I1/LFM/BOM.csv) · [achiziții](../../I1/Comerciale/Achizitii.csv) |
| E50 activă | 0 → 1, `1311:0`, rolă `1301:0` | Spațiu rezervat unui grup cu reductor și codor; nu există cod final. [BOM E50, 12](../../I1/E50/BOM.csv) |
| B și lamă | 2 → 2, `65:0`, `65:1` | Două AirTAC SC32×50 în proiect; 28 mm diferență între pozițiile extreme B, nu cursa de catalog. [F1, montaj §4–6](../../../modules/F1/README.md) |
| Opritor intermediar B | 1 → 1, `76:0` | În `stop12()` este un gabarit 45 × 45 × 65, știft Ø18, deplasare 20 mm. Este inclus ca actuator de opritor, **nu** drept al treilea SC32×50 confirmat. [F1.scad](../../../modules/F1/F1.scad) |
| Comandă 35 | 1 → 1, `127:0` | AirTAC SC50X75SCB în [R27, pozițiile 47 și 49](../../../modules/Transport34/R27_Montaj_SC50.md); verificați prinderile reale și pierderea de paralelism prin torsiune. |

Trei poziții de cilindru au astfel o familie și o cursă explicită; a patra este opritorul identificat funcțional. Presorii 21/22 și 31/32 nu adaugă alte motoare sau cilindri identificați în acest bilanț. Cu convenția de mai sus: **4 motoare transport + 0 reglaj → 5 transport + 1 reglaj**. Pentru comparația cu [contractul K36](../Contract.md), ipoteza A/B/C plus LFM ar elimina două poziții electrice față de I1, cu condiția ca A să transporte continuu și C să și evacueze. Nu este o numărătoare a CAD-ului K36. [ID-uri M/I1](Bilant.csv)

Pentru A/B/34, [generatorul istoric](../../piese_c380.py) construiește geometric reductor NMRV040 și motor IEC63 B14; nu tratez cilindrii și prismele parametrizate drept fișiere OEM. La 200 mm/s, [calculul istoric](../../actionari/README.md) dă 64,31 rot/min la A/B și 64,34 la 34, cu i=20 orientativ. La forța rezistentă ipotetică de 50 N și μ=0,25, [scenariile de cuplu](../../actionari/Cupluri.csv) dau la tamburi 2,021 / 1,771 / 1,841 Nm pentru A/B0/34 în 47, nu cupluri garantate în șoc, pornire sau blocaj. Recalculați la schimbarea razei, inerției, patului și numărului de benzi.

**Lagărele nu se numără din numărul de semnale KFL.** Cele 54 inserții ale grupurilor A, Q, F1 și 31/32 provin din 24 noduri `_Insert` și 30 corpuri din nodul `49`. La 34 sunt 14 pe role și două la pivotul `101:0`, `101:3`, tipul de proiect KFL005. [Asocieri](Axe.csv) · [F1, KFL004](../../../modules/F1/README.md) · [M34, KFL005](../../../modules/Transport34/M34_Montaj.md)

**Tipuri de reazem și cost.** În domeniul numărat se disting **3 familii nominale în M**: 8 SKF FYTB 20 TF la [R17](../../../modules/Alimentare/R17_Alimentare_atelier.md), 54 KFL004 la [F1](../../../modules/F1/README.md), [A/Q](../../piese_c380.py) și [31/32](../../aval/Simplificare.md), 16 KFL005 la [34/36](../../../modules/Transport34/M34_Montaj.md). Cele 18 poziții 31/32 sunt câte patru la rola de pivot și două la cea liberă, pe trei module. În I1 se adaugă **un gabarit 12 × 28 × 8 la opt poziții**, patru la LFM și patru la E50. Nu înseamnă un singur cod de comandat: [registrul I1](../../I1/Comerciale/Achizitii.csv) cere calificare distinctă și blochează achizițiile. Numărul exact de coduri finale și costul total comparabil sunt necunoscute; nu deduceți diferențe în euro din numărul de componente GLB.

**Două exemple pentru controlul desenelor LFM.** Corpul reductorului are 48 mm în [BOM](../../I1/LFM/BOM.csv), dar anvelopa de 51 mm din [registru](../../I1/Comerciale/Achizitii.csv) include pilotul Ø38 × 3: `H171…222` în [Repere.csv](../../I1/LFM/Repere.csv) și [constructorul `gear`](../../I1/LFM/lfm.py). Nu introduceți încă un distanțier de 3 mm. În schimb, la roata P20, flanșele Ø36 și prinderea M4 din model diferă de Ø34,925 și 8‑32 din fișa de comparație: verificați butucul, alezajul și extragerea curelei pe produsul ales. [BOM, LFM-C-02](../../I1/LFM/BOM.csv)

## 4. Susținerea și transportul textilelor

- **Role și bucle:** pe scena I1, centrele cutiilor mantalelor sunt comparate în YZ cu cele ale fusurilor și inserțiilor (asociere <0,2 mm, folosire unică). Diferențe maxime 0,00497 mm la fusuri și 0,01688 mm la lagăre. S-au racordat 24 poziții la [tabelul arcelor](../../actionari/Role.csv); arcele sunt preluate de acolo, nu măsurate pe toate plasele. Nu este o probă de paralelism în sarcină ori de concentricitate metrologică. [Axe.csv](Axe.csv)
- **225 asocieri rolă–bandă**, 60 bucle cu gen topologic 1. Funcția este atribuită după ID și traseul așteptat în [interfete.py](interfete.py); testul nu descoperă automat toate posibilitățile de antrenare. 100 distanțe minime sunt zero, celelalte între 0,00694 și aproximativ 0,02490 mm. Compatibil cu contact nominal și discretizare. Un minim local nu validează întreaga înfășurare, lungimea de comandă, îmbinarea, pretensionarea, deriva laterală sau schimbarea individuală. [Contacte](Contact_benzi.csv)
- **Presoarele separat:** 21 și 22 însumează 5 role, 10 bucle, 10 reazeme; 31A, 31B și 32 adaugă 6 role, 15 bucle și 18 reazeme. În ambele revizii, 25 din cele 59, respectiv 60 bucle sunt numai pentru presare. O singură rolă liberă pe fiecare dintre cele cinci linii ar elimina 6 axe de rolă și 25 de bucle; lagărele și pivoții brațelor trebuie renumărați separat. Dacă o linie dispare, proba trebuie să arate că articolul este preluat înainte de pierderea apăsării la linia precedentă, inclusiv la inversare. [Axe](Axe.csv) · [presoare scurte](../../aval/Simplificare.md)
- **Alimentare:** R17 are 10 benzi de 95, A are 6 de 45 laterale pe `150:0` și 8 comune spre Q și F1 (6 de 42, 2 de 26). 20 și 34 au fiecare 5 de 80; 21, 22, 31A, 31B și 32 au câte 5 de 60. E50 are un covor de 370. Joc 3D minim între R17 și A: 22,659 mm la `1:1 / 247:0`; nu este lungimea nesusținută a tivului. Standardizarea pe ~51 mm și un transport superior comun ar elimina un schimb de tip și viteză, dar trebuie păstrate spațiul jeturilor și suportul sub benzi. [Limite pe componente](Corpuri_I1.csv) · [jocuri măsurate](Jocuri_statice.csv)
- **Paturi:** [C380-M](../../mese/README.md) păstrează zece plăci și 30 cale la R17, introduce trei tăvi LF de 1,5 mm pe 13 traverse cu 91 prezoane, două culoare de 40 pentru DUO și reazeme F1A, B și 34. Verificați planeitatea sub sarcină, consola de 86 mm la F1A, cea de 145 la 34 și accesul cu bucle montate; simplificarea nu justifică o bandă lungă fără susținere. [Cote](../../mese/Paturi.csv)
- **Patine:** `g=W/3−10` între fețele exterioare dă 156,67 / 223,33 mm și 33,33 mm deplasare a fiecărei patine. În W700, `1220:0`, `1257:0` dau 4,999965 mm spre A pe plasa liberă. [Modelul de contact LF](../../I1/LF/README.md) estimează însă 3,94 N pe patină în gol. Nu creditați acest gol ca joc de trecere; verificați frecarea, trecerea rosturilor, abaterea între capete și frânarea la lipsa alimentării. Păstrați reglajul motorizat numai în gol, cu pozițiile celor două părți confirmate independent. [Jocuri](Jocuri_statice.csv) · [reglaj LFM](../../I1/LFM/README.md)
- **Aer:** pe nodurile `181`/`205` DUO fix, X498/902, se modelează 32 axe virtuale pe bară de 1.580 mm. La centrare, scenariul ideal acoperă 18/32 la W500 și 30/32 la W700, cu aport 11,707 L20/articol, nu consum total de utilaj. Bara scurtă de comparație W500 de 1.080 cu 22 axe acoperă 20/22 cu 10,0745 L20. Este un argument pentru compararea a două perechi selectabile, **nu** o probă de funcționare a unei instalații cu patru bare. Păstrați DUO drept referință mai simplă, alimentarea centrală și impulsurile separate; comparați pe același lot debitul, ridicarea tivului și regularitatea fiecărei laturi înainte de a dubla conductele. [Calcule DUO](../../I1/Proces/duo.csv) · [alimentarea centrală](../../aer/CALCUL_AER.md)

## 5. Captură F1 și predare F2

### Cursa limbii

[interfete.py](interfete.py) deplasează limba reală `63` față de centrul Y2.852,8 / Z972, cu rotație X `10°−θ`, translație `B/2` în Y, `θ=+10°…−10°`. B deplasează 20, 22 și buza `82`; la W500 presorii 21, 22 coboară 2 mm față de W700. Sunt interogate 1.001 poziții pe format × 6 ținte (19, 20, `78`, `82`, 21, 22). Limita geometrică de variație între probă și orice punct din jumătatea pasului este `403,688 × π/180 × 0,01 = 0,07046 mm`; **nu** acoperă eroarea de plasă, de montaj sau de material. Verificarea 3D reproduce independent minimele lamă–20 și 19–20 ale [secțiunii istorice X677](../../I1/Proces/B.csv) în 0,0001 mm, nu la o asemenea precizie fizică. [Cele 2.002 eșantioane](Cursa_F1.csv)

| Joc minim sau rezervă, mm | W500 • B−12 | W700 • B0 |
|---|---:|---:|
| Limbă spre 19 / buză A | 10,3935 / 7,7841 | 16,3147 / 13,6929 |
| Limbă spre 20 / buză B | 6,0335 / 9,5310 | 12,0253 / 15,4398 |
| Rezervă brută spre 20, la T3 = 7,5 / 10 | **−1,4665** | **+2,0253** |
| Rezervă spre 20 după 0,07046 pas + 0,50 buget propus | **−2,0370** | **+1,4549** |
| Presori, 19–21 / 20–22 | 6,7909 / 6,8102 | 8,7825 / 8,8079 |
| 19–20 fără limbă | 20,8648 | 32,8151 |
| Exces al deschiderii la T6 liber = 15 / 20 | **+5,8648** | **+12,8151** |

La W500 `j20=7,5324` la −9,08°, apoi 7,4898 la −9,10°, primul eșantion sub 7,5. În ambele cazuri minimul apare la −10°. La W700, dacă tivul necesită 12 mm pe parte, chiar și rezerva brută spre 20 se reduce la 0,0253 mm. Viteza de recuperare după compresie și sarcina admisibilă trebuie măsurate: un contact geometric la egalitate nu garantează efort de tragere. [Minime și rezerve](Joc_F1.json) · [loturi alternative](../../I1/Proces/loturi.csv)

**Criteriu pentru citirea contractului K36, nu control al unui model I2.** Cu fanta nominală de 34, lamă de 4 și deplasare unilaterală `d` spre A, centrul fantei se mută cu `−d/2`. Dacă lama ar rămâne pe Y2810 în zona dreaptă, spațiile laterale ar fi `15` și `15−d`; la `d = 15` apare contact rigid pe B, fără textile. Centrând lama pe fanta mobilă rămân `(30−d)/2` pe fiecare parte. De pildă, la T3 = 10 mm pe fiecare parte limita ideală este `d = 10` la preluare pe lamă, iar după retragere pentru T6 = 20 mm contactul ideal ar fi la `d = 14`; trebuie dovedită continuitatea preluării între cele două stări. Nu comandați mecanic la capătul de 24 mm indiferent de material. Relații în secțiune ideală, fără raze, deformări și toleranțe; centrul, forța și temporizarea se verifică în integrarea separată. [Contract, F1](../Contract.md) · [grosimi și praguri](../../I1/Proces/README.md)

### Dincolo de inserție

- [Proiecțiile X](Proiectii_X.csv) intersectează intervalele laterale ale benzilor și o lățime ideală `g`, pentru abateri −20, −10, 0, +10, +20 mm. La centrare, în ordinea W500 / W700: 19–21 acoperă bilateral 82,67 / 137,33, 20–22 acoperă 88,67 / 155,33, 19–20 acoperă 122,67 / 177,33, iar 34–31A acoperă 108,67 / 172,00 mm. Rămân goluri pe X de până la 34 mm între zonele suprapuse 19–21. Acestea sunt proiecții, nu presiuni ori contacte simultane. Jocul 3D minim F1–31A este 5,407 mm la `242:0 / 647:0`, nu distanța de predare a prosopului. [Jocuri](Jocuri_statice.csv)
- **W500:** LF, captură F1, 34 în 49 spre −Y, direct la evacuare, fără index 350 și fără J40. **W700:** LF, F1, 34 în 47 spre +Y, se măsoară 350 după aterizare, apoi inversare spre −Y, 49 și o singură asistare J40 în fereastra calibrată. Pentru W700/T6=20 rezerva calculată la 31A, 18,496 mm, presupune menținerea prinderii F1 până la Z570. Cu 5 mm eroare, 1° și 1% alunecare rămân circa 8,05 mm; o pierdere suplimentară de 10 mm o face negativă. [Secvență](../../aval/README.md) · [predare](../../I1/Proces/predare.csv) · [abateri](../../I1/Proces/abateri.csv)
- **E50 în I1:** măsurat `88:0 → 1314:0` 3,648 mm, `1314:0 → 118:0` 3,937, bandă–bandă 3,874 și `88:0 → 1347:0` 3,570. Pe direcția transportului, proiecția totală 63,08 mm include puntea de 20, nu este un rost liber de 63,08. Rezerva după ieșirea din 31B este `450−308,045−63,08 = +78,875` la W500, respectiv `350−302,904−63,08 = −15,984` la W700. Rezultă aproximativ 0,10 s cu risc de pierdere a apăsării de sus la 160 mm/s, nu o pierdere dovedită a tracțiunii inferioare. [Măsurări](Jocuri_statice.csv) · [E50, transfer](../../I1/E50/README.md)
- **Ce se cere la înlocuire:** o singură bandă C elimină puntea și reglarea 35/37, dar nu dovedește predarea către o linie pasivă. În [K36](../Contract.md), Z735→550 reprezintă 185 mm între repere; trebuie refăcute calculele de cădere și coadă, nu copiate rezervele istorice. Din [F12-P1](../../I1/F12/README.md) merită păstrată cerința unei prinderi pozitive și a unei predări timpurii, nu impunerea celor 89 solide. Măsurați jocurile, deplasarea și înclinarea ambelor capete ale rolelor, presiunea pe tiv și alunecarea la retragere pentru fiecare format.

## 6. Productivitate la ipoteze comune

Un singur articol, `a=800 mm/s²`, staționări cumulate 1,06 / 1,71 s (LF 0,61, captură 0,25, eliberare 0,20, plus indexare 0,65 la W700). Pentru tronsoanele nenule analizate `D≥v²/a`, deci `T = Σ(D/v + v/a) + pauze`. [bilant.py](bilant.py) reconstruiește cele două distanțe aval din [timpii M](../../ciclu/Ocupare.csv) la 10 m/min și verifică totalul la 10 și 30 m/min; folosește direct [distanțele I1](../../I1/Proces/ritm.csv) și verifică totalul la 160 mm/s. Nu s-au reexecutat generatoarele istorice. [Tabel de comparație](Ritm_comparabil.csv)

| Format, v=160 mm/s | M, s / buc·h⁻¹ | I1, s / buc·h⁻¹ | Δ timp | Plafon optimist I1, buc/h |
|---|---:|---:|---:|---:|
| 500 × 900 | 36,362 / 99,0 | 39,429 / 91,3 | +3,067 s | 124,8 |
| 700 × 1.400 | 39,973 / 90,1 | 43,047 / 83,6 | +3,074 s | 112,4 |

**Comparația este de ocupare, nu de eficiență intrinsecă a E50.** Segmentul aval modelat în I1 crește cu aproximativ 491/492 mm, cu verificarea cozii la Y950. În M coborârea pe șorțul pasiv rămâne incertă odată pierdut contactul cu 34. La 160, doar LF–F1 cere 11,43 / 11,47 s, peste întregul tact de 6,0 / 4,5 s pentru 600 / 800 buc/h. La 500 mm/s, bugetul de oprire după reperul 260 este deja `309,512−260−500·0,04−500²/1600 = −126,738 mm`; liniile rapide din CSV nu sunt rețete admise. [Traseu M](../../ciclu/README.md) · [limite I1](../../I1/Proces/Capacitate.md) · [control I1](../../I1/Control/README.md)

## 7. Repere industriale, cu limitele transferului

Pagini numărate de la prima foaie PDF, nu după numerotarea tipărită. Pentru cele 11 PDF-uri consultate, [Surse_PDF.csv](Surse_PDF.csv) conservă URL-ul, dimensiunea, numărul de pagini și SHA-256; ancorele de mai jos indică pasajele folosite. Brevetele explică variante tehnice, **nu** identifică obligatoriu configurația unui utilaj vândut. Broșurile nu înlocuiesc manualele. Comparația se completează cu [matricea istorică de 54 repere](../../I1/Comerciale/Matrice.csv).

| Funcție | Dovadă localizată | Ce se poate transfera |
|---|---|---|
| Jensen, reglaj LF | [EP0505318B2, pp. 4–5, §0017–0020](https://data.epo.org/publication-server/rest/v1.2/publication-dates/19990929/patents/EP0505318NWB2/document.pdf#page=4) și [fig. 3 p. 12](https://data.epo.org/publication-server/rest/v1.2/publication-dates/19990929/patents/EP0505318NWB2/document.pdf#page=12): motor reversibil 20, curea 27, arbore filetat 26, curea dințată 28 și arbore filetat 21. | Mișcare simetrică prin filete opuse și sincronizare, nu dovadă a clemelor pe două ramuri din I1. |
| Jensen, canal de pliere | [US5540647A, p. 9, col. 5–6](https://patentimages.storage.googleapis.com/85/f0/ce/decb485109e1a1/US5540647.pdf#page=9) și [p. 10, col. 7–8](https://patentimages.storage.googleapis.com/85/f0/ce/decb485109e1a1/US5540647.pdf#page=10): lamă 16 centrată, acționare 10, opritor cu cilindru 11, lățime variabilă și cedare pneumatică; inversări și jeturi aval. | Deosebiți lățimea de intrare de presiunea după inserție; nu copiați cote din desenul schematic. |
| Jensen, variante de produs | [Jenfold Tematic Pro, p. 3](https://www.tullislaundry.co.za/wp-content/uploads/2020/05/Jenfold_Tematic_Pro_A4_EN.pdf#page=3): lame la LF, la transversal transport reversibil și aer. [Concorde TF, p. 3, „Fast feeding”, „Lateral fold in motion”, „High-precision cross fold”](https://www.jensen-group.com/fileadmin/user_upload/Images_from_Figma/Products/Hospitality/Concorde_TF/Jenfold_Concorde_TF_EN.pdf#page=3): fotocelulă la intrare, clapete și depresiune, lamă între role autoajustabile și transport reversibil. | Alimentare progresivă, presare adaptivă. Ritmul unui LF în mișcare nu este transferabil la un LF oprit. |
| Foltex, lățime programabilă | [FlexFold AT230, DFF17401444, ES, p. 20](https://www.acjsystems.com/images/pdf/docs/manuales/FOLTEX_Manual_Flexfold_AT230.pdf#page=20): reglare automată 140–400 mm; [p. 30](https://www.acjsystems.com/images/pdf/docs/manuales/FOLTEX_Manual_Flexfold_AT230.pdf#page=30): parametrul 250 impulsuri/m pentru șablon; [p. 37](https://www.acjsystems.com/images/pdf/docs/manuales/FOLTEX_Manual_Flexfold_AT230.pdf#page=37): verificarea lunară a curelei. | Se justifică acționarea și verificarea poziției, nu rezoluția reală la muchie, configurația clemelor sau alegerea motorului. |
| Foltex, jeturi | [AT230, pp. 26–27](https://www.acjsystems.com/images/pdf/docs/manuales/FOLTEX_Manual_Flexfold_AT230.pdf#page=26): timp de suflare stânga/dreapta, impuls și pauză; momentul transversal depinde de material. | Parametri separați pe lot și pe fază, nu rețetă pneumatică pentru C380. |
| Kannegiesser, jet LF | [EP2853633A2, p. 7 §0044–0045](https://patentimages.storage.googleapis.com/7e/74/6e/14d325d984d835/EP2853633A2.pdf): la tuburile 25/26 se reglează durata în funcție de lungime, preferabil și lățime/material, inclusiv frotir. | Comparați energie, ridicarea tivului și detectarea finalului; nu justifică automat patru bare la ambele formate. |
| Kannegiesser, trasee reversibile | [EP3702517A1, p. 5 §0029–0030](https://patentimages.storage.googleapis.com/65/e7/c3/d1bde3c4ba3f18/EP3702517A1.pdf): transportoare cooperante 28/29 și ramuri alăturate; 28 și 34 preferabil reversibile. | Mențineți controlul materialului prin transfer; numerotarea brevetului nu este cea din ATF. |
| Kannegiesser, produse | [TFM, „Specialties and functions”](https://www.kannegiesser.com/global/en/products/detail/products/flatwork/tfm.html): pliuri primare cu palete, evacuări flexibile, principiu rolă–bandă, înălțime de alimentare reglabilă. [CFM-S, „Precise article handling”, „Secure article guidance”, „Complete article control”](https://www.kannegiesser.com/global/en/products/detail/products/flatwork/cfm-s/technologies.html): lamă și bandă reversibilă, adaptare la grosime, roți de măsură și fotocelule. | CFM-S este alt produs. Nu am putut verifica un manual de service cotat TFM ori o listă de piese TFM; nu atribui soluția CFM-S sau brevetele automat modelului TFM. |
| Electrolux TF 1.3, SN14945 | [p. 35, §5.6](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN14945_GBFR.pdf?version=1754606585#page=35): arbore sincron 5 și limitatoare 7; [p. 137, I/O](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN14945_GBFR.pdf?version=1754606585#page=137): codor M103 A/B și proximități. [p. 112, §8.3](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN14945_GBFR.pdf?version=1754606585#page=112): 4 FLCTE15 912613, 3 arbori LF, 12 rulmenți liniari KH25 922932. | Ghidare și feedback distincte de transmisie; lista este pe secțiune, nu exclusiv pe reglaj. |
| Electrolux, transmisie | [p. 115, §8.5, poz. 1–11](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN14945_GBFR.pdf?version=1754606585#page=115): 6 role cu fulie 950838, 5 motoare de 0,25 kW / 680 rot/min 950367, curele plate de 40 mm și 5 role de tensionare. [p. 117, §8.8, poz. 2](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN14945_GBFR.pdf?version=1754606585#page=117): tambur motor RL512, 950697. | Comparați transmisie laterală cu acces și tambur motorizat compact; puterea, diametrul, termica și reversările trebuie recalculate. |
| B&C PF | [p. 39, tab. 10.1 și §10.6](https://bandctech.com/Manuals/PF-Commercial-Small-Piece-Folder-Manual.pdf#page=39): opt poziții 200–410 și parametri lamă/jet. [p. 50, „Drive Motors Right Enclosure”](https://bandctech.com/Manuals/PF-Commercial-Small-Piece-Folder-Manual.pdf#page=50): curele de 40 mm 280‑197/280‑180, motor 220‑100. | Lățimea de ghidare W500 propusă este sub prima treaptă dacă definițiile coincid; nu importați scala. |
| Texprofin | [Broșură, p. 3, „longfold by airblast” / „longfold by blades”](https://www.texprofin.com/_files/ugd/f44636_955c1a4ab37a403d9839ea73ae28a8df.pdf#page=3): două rânduri de conducte cu duze, variantă mecanică și masă cu aspirație. | Două rânduri nu specifică numărul exact de tuburi, orificiile sau presiunile pentru C380. |
| Cercetare independentă | [Blanco‑Mulero și colab., *Benchmarking the Sim-to-Real Gap in Cloth Manipulation*, pp. 6–7, fig. 4–5](https://arxiv.org/pdf/2310.09543): diferențe între simulatoare și observații, sensibilitate la frecvența de calcul. | Este o analogie metodologică, nu cercetare pe acest pliator. Cereți identificarea proprietăților textilelor și lot separat de verificare. |

## 8. Acoperire, reproducere și limite

- **Inventariere integrală a reviziei**, prin `git --no-optional-locks ls-tree -rlz` și verificarea identificatorului de blob; dacă fișierul local diferă se citește `git cat-file blob`. [Inventar.csv](Inventar.csv): 1.304 fișiere, 1.158.233.338 octeți, inclusiv 115 Markdown, 170 Python, 42 SCAD, 157 CSV, 131 JSON, 78 GLB, 214 STEP, 322 DXF și 19 fișiere de arhivă sau segmente. [Acoperire](Acoperire.json)
- **Suplimentar**, [Continut.csv](Continut.csv) identifică 22 membri din ZIP, 7z multipart și XZ (14 STEP, 1 GLB, 7 JSON). Cele 665 texte și 160.744 linii din [Teme.csv](Teme.csv) includ cele 7 JSON extrase. [Legaturi.csv](Legaturi.csv) indexează prin expresie regulată 969 apariții și 622 șiruri URL distincte, inclusiv ancore și versiuni; nu sunt 622 manuale verificate. Niciun PDF nu este stocat direct în arborele fixat. [Distribuție](Acoperire.json)
- **Adâncime:** [inventar.py](inventar.py) parcurge textele UTF‑8, sintaxa Python/JSON, structurile CSV și SVG, declarațiile SCAD/JS, antetele PNG, entitățile DXF, structura binară și metadatele GLB și tokenurile STEP. Numerele STEP sunt lexicale, nu validează solide OCC. Nu s-a făcut citire semantică exhaustivă a fiecărei linii, execuție a codului istoric, verificare vizuală a fiecărui desen sau verificarea tuturor URL-urilor. Au fost aprofundate modulele relevante, cele două scene întregi și publicațiile identificate mai sus.
- **Date primare:** [Mese_C380.glb](../../mese/Mese_C380.glb), SHA‑256 `50d70f36d88744fb8c5febb2cd76cfd58bfb76b87026e9af7415f8ee75247b99`; `Integrare/C380-I1.glb` din [manifestul cu hash-uri XZ](../../I1/Modele/manifest.json), SHA‑256 `ea52549545d4d53ed5004f03ed78d657eb4ce8a3f449200e66fd87ae67ec3b2d`. STEP-ul I1 este **parțial**, numai cele 227 solide noi LFM700 și E50, nu întregul ansamblu. [Domeniul integrării I1](../../I1/Integrare/README.md)

Reluare din acest director, cu revizia disponibilă local, Linux x86-64, Python 3.13.5, Git și [versiunile folosite](requirements.txt). În audit, `py7zr` a fost instalat temporar, nu este inclus în pachet. `inventar.py` restrânge afinitatea procesului și a descendenților la un singur CPU pe Linux:

```sh
# Instalarea se face o singură dată într-un mediu virtual separat.
python -m pip install -r requirements.txt
# După instalare, testul rulează offline. Nu folosiți opțiunea -O.
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B verifica.py
sha256sum -c Rezultate.sha256
```

[verifica.py](verifica.py) rescrie numai rezultatele locale ale auditului; descompactarea temporară a arhivelor mari necesită spațiu liber. [Manifestul](Rezultate.sha256) acoperă **29 de fișiere regenerate**, comparate octet cu octet la reluare. Lista de PDF-uri și raportul nu sunt rezultate ale acestei rulări offline. Alt compilator ori altă versiune a bibliotecilor geometrice poate modifica ultimele zecimale sau ordinea componentelor; investigați diferența înainte de a schimba referința.

**Limita avizului:** au fost verificate toate perechile statice ale celor două scene în poziția de referință, nu toate combinațiile de mișcare. A fost eșantionată cursa limbii față de șase grupuri, nu întregul mecanism cu caseta în mișcare, tijele, cablurile, apărătorile, căile de demontare și prosopul deformabil. Nu s-au validat fizic prinderea, șocul, durata de viață, cadența, comanda sau siguranța. Prioritățile pentru K36 sunt **captura F1 înainte de retragere, transferul W700 fără pierdere de control și accesul real la fixări**. [Obiectivele integrării](../Contract.md) · [cerințele de probă](../Cerinte.txt)
