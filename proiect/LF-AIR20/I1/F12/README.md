# F12-P1 · Prindere pozitivă la F1 și preluare anticipată la F2

**Prototip separat, 19.12.2026.** La B = 0, înlocuim levierul lamei transversale cu o culisă înclinată. Patru role pe sănii cu arcuri apropie benzile 19 și 20 dinspre dosul lor; o rolă nouă, 31P, preia pliul dublu înainte de 31A. Sunt schimbări de hardware, nu modificări de temporizare. Se păstrează B reversibil, A comun cu LF, R17, 34, 32, 31A/B și tubul J40. **Nu se include în [I1](../Integrare) și nu are rețetă în [Control](../Control/README.md).** La W500 și poziția lui B este diferită de cea din Control. Nu există probă cu material, aprobare de execuție, validare de siguranță sau promisiune de cadență.

[STEP • 89 de solide](F12.step) · [Secțiuni cotate A3](F12.svg) · [Vedere mecanism](Mecanism.png) · [GLB de înlocuire](overlay.glb) · [Manifest de înlocuire](overlay.json) · [Piese și limite](Piese.csv)

[![Limbă, role de contrapresiune și preluarea 31P](Mecanism.png)](Mecanism.png)

## Decizia pentru banc

**Începeți cu W700, caz de calcul 10 / 20 / 40 mm pentru 3 / 6 / 12 straturi.** Acesta are cea mai bună combinație dintre rezerva de inserție și suprapunerea la predare dacă se impune și o recentrare incertă de 1 mm. La întoarcere, frontul ar ajunge la 31P după **53,53 mm**, cu **11,97 mm înainte** de pierderea lui 32, în loc de **149,34 mm fără acoperire** între 32 și 31A în [P01](../Proces/predare.csv). Efectul este geometric: 31P presează, 34 trage. Cu erorile de studiu de mai jos mai rămân doar **1,43 mm**. Nu presupuneți că un senzor văzut o singură dată sau o comandă de ridicare dovedește prinderea.

**W500, caz 7,5 / 15 mm:** merită un banc separat, cu 31P parcat și 34 blocat în 49, fără indexare, fără +Y pe 34 și fără J40. Înlocuirea B−12 cu B0 eliberează inserția; **nu** rezolvă automat alimentarea. La înălțimile W700 din GLB, jocurile 19/21 și 20/22 de circa 8,8 mm pot lăsa liber un pliu de 7,5. Calificați separat 21/22 și trecerea tivului peste cei 36 mm dintre buze. Reglajul W500 al presoarelor nu este reprezentat în export. [P01: buze, presori și recuperarea grosimii](../Proces/README.md)

**Reper comercial:** broșura [JENSEN, Jenfold Concorde TF, p. 3, „High-precision cross fold”](https://www.jensen-group.com/fileadmin/user_upload/Images_from_Figma/Products/Hospitality/Concorde_TF/Jenfold_Concorde_TF_EN.pdf) descrie o lamă între role, transportor reversibil și reglarea automată a distanței după grosime. Este o confirmare a principiului, nu un manual de reglaj al P1. Geometria de mai jos, arcurile, cursa, senzorii și distanțele sunt ale proiectului, nu cote JENSEN. [Comerciale](../Comerciale/Prindere.csv) găsește, pe lățimile de calcul 156,67 / 223,33, numai 122,67 / 177,33 mm cu suprapunere laterală 19/20. P1 păstrează benzile pe X; o rolă lată nu umple spațiile dintre ele.

[![Secțiuni F1 și 31P în două faze distincte](F12.svg)](F12.svg)

## 1 · Ce se montează și ce se elimină

- **L01…06.** Doi montanți 32×32×3 pe traversele lui A la Z654, două axe ghidate înclinate la 5,298° față de verticală și traversă comună. Limba lată de 420, lungă de 298 și groasă de 3 are o față finală de 0,90. Vârful se deplasează din Y2451,801 / Z960 la Y2465,711 / Z810: cursă **150,644**. Centrul liniei de pliere la planul de calcul Z925 devine Y2455,047. Nu este axa de rotație din P01. Traversarea pe verticală a unui tiv cu vârful ridicat trebuie verificată în sarcină; nu e simulată.
- **C01…09.** Patru mantale Ø42/32×458 pe axe fixe Ø15. Fiecare pereche de aceeași parte are două sănii laterale comune. Ghidajele cu umăr Ø10, fantele orizontale și câte un arc pe sanie permit variația rostului normal `g` între 12 și 28, adică **8,034 mm cursă Y pe parte**. Fiecare arc are un taler 16×16 și un pilot, lungime montată teoretică între 27,98 și 36,02. Nu se prescriu caracteristica, preîncărcarea, jocul efectiv sau lungimea blocată. Săniile celor două părți sunt independente; simetria folosită în calcul nu este automată. Deriva, înclinarea transversală și blocarea impun măsurare bilaterală și eventual egalizare mecanică.
- **T19 / T20.** Înlocuim integral 8 + 5 bucle, grosime 1,4. Rolele apasă pe dos; ambele fețe active trebuie să transporte în jos, fără frecare pe saboți. Nu mutăm axele inițiale sau paturile. La `g = 20`, centrele A sus/jos sunt Y2432,615 / Z816,008 și Y2448,286 / Z647,008; B sus/jos Y2497,138 / Z821,992 și Y2512,809 / Z652,992. Interax pe fiecare parte 169,725, proiecție verticală 169. În gol, la g12, A se mută cu +4,017 pe Y, B cu −4,017.
- **P01…10, denumirea funcțională 31P.** O singură rolă pasivă Ø26/22×376, în locul unei noi bucle care ar ocupa zona de retur. Balansierele din X492…498 și X902…908 se articulează prin bucșe pe axul Ø20 al lui 31A la Y2379,268 / Z557,792, independent de orientarea lui 31A. Brațele au 79 spre rolă și 57 spre actuator, prinderea superioară este Y2364 / Z775. Pentru −15°…−65° rezultă interax 206,33…165,78, cursă necesară **40,55**, braț efectiv minim 26,80. La t₁₂ = 40 contactul ideal se obține la −48,23°, interax 176,16. Actuatoarele trebuie să permită cedare și revenire controlate; nu sunt alese. Arbitrați încărcarea nouă în axul 31A, deflexia celor două axe, reținerea axială și sincronizarea stânga/dreapta.

**Reper de schimb.** [Mese_C380.glb](../../mese/Mese_C380.glb) este baza unică; SHA-256 în [manifest](overlay.json). Într-o **copie separată** eliminați exact cele 20 de noduri din `remove_nodes`: 11 ale lamei și acționării vechi, 8 benzi comune, plus nodul celor cinci benzi 20. Adăugați cele 89 de noduri `F12_P1_*` din `add_nodes`, fără translații. STEP folosește `(X,Y,Z)` mm; GLB, `(X,Z,−Y)` metri în poziție globală. W700 / B0 / 47, fără articol, Z960, g12, 31P la −15°. Nu suprapuneți peste vechile benzi sau peste vechiul levier. STEP conține numai înlocuirile; obrajii, axul comun, 34 și motoarele existente rămân în bază. Perspectiva ascunde benzile, nu le elimină din STEP. [Piese.csv](Piese.csv) dă intervalele și volumul CAD, **nu** mase sau coduri de achiziție.

## 2 · Inserția și continuitatea benzilor

[Calcul geometric](baza.py) · [Bucle.csv](Bucle.csv) · [Canal.csv](Canal.csv) · [Repere.json](Repere.json)

Am refăcut bucla comună extinsă 19 și bucla 20 la B0 cu [tangentele cu semn din F1](../../../modules/F1/geometrie.py). Înainte de introducerea rolelor, abaterile Hausdorff ale contururilor reconstruite față de secțiunile GLB la X677 sunt 0,0005 / 0,0143 mm. Se păstrează convenția de **0,02 mm numai la rolele vechi ale lui 20**; fără ea, apare o suprapunere artificială cu patul B. Modelul are tangență nominală la rolele noi. La 33 de deschideri cu pas 0,5 am verificat ambele inele, tangentele, distanța la alte role și anvelopa translației complete a limbii. Schimbarea de rost nu necesită deplasarea lui B în timpul ciclului.

`L = Σ lungimi tangente + Σ |r_neutru × arc_rad|`. Pentru g12 → g28, suplimentul față de 6745,656 mm pe 19 scade de la 1,664 la 0,099 mm; față de 2977,836 pe 20 de la 1,684 la 0,103. Pentru lungimea neutră inițială, deplasările teoretice ale întinzătoarelor la g12 sunt −1,269 și −1,232, ambele în intervalul geometric ±12. **Nu înseamnă compensare dinamică existentă:** între capete trebuie absorbiți 1,565 / 1,582 mm prin elasticitate măsurată sau dispozitiv compliant. Extrema pe 20 raportată la lungimea inițială este 0,057%. Nu se comandă ajustarea pe ciclu. Verificați diametrul minim admis, aderența și urmărirea pe rolele Ø42: înfășurarea minimă calculată este doar 1,89°.

La tensiune egală `T` pe ramuri reacția unei benzi pe o rolă este `2 T sin(|β|/2)`. La g12, suma scalară pe 19 pentru opt benzi și două role, împărțită între capete, este `8 × (0,12414 + 0,18863) T / 2 ≈ 1,25 T` per sanie la încărcare simetrică; pe 20, circa `0,79 T`. Aceasta este o limită orientativă a reacției benzilor la tensiuni egale, nu forța de prindere. Arcul trebuie să învingă componentele care deschid canalul și frecarea ghidajelor, dar să nu deterioreze tivul. Măsurați forța și momentul de dezechilibru la intrare și la ieșire; săniile comune se pot înclina. La forță excesivă sau insuficientă soluția nu se califică.

**Criterii de lot, nu poziții impuse.** În [Grosimi.csv](Grosimi.csv), `t₃=t₆/2` și, numai pentru W700, `t₁₂=2t₆` sunt scenarii, nu legi de comprimare. Se măsoară separat stânga/dreapta, corp/tiv, liber/încărcat, la gramaje de 500 și 600 g/m². Cu bugetul relativ de studiu `U=0,50` pe față, deschiderea geometrică necesară este `3 + 2(max(T3A,T3B)+U+|decentrare|)`. La T3=10 și fără abatere rezultă g24: 10,5 pe fiecare parte, exact bugetul cerut. Cursa până la g28 mai admite 2 mm pe față; la T3=12 nu mai rămâne rezervă. Față de buze, minimele sunt 13,77 / 17,33. O deschidere calculată nu demonstrează că arcurile și materialul vor ajunge acolo.

După retragere, dacă `T6_liber ≤ 12 + U`, nu se poate conta pe prinderea prin închidere. Trebuie să existe un punct de echilibru măsurat între opritoare, sub sarcina acceptabilă și cu tracțiune netă pozitivă. P1 poate strânge nominal 15 sau 20, spre deosebire de rosturile fixe P01 20,86 / 32,82. Vârful trece complet de linia superioară cu cel puțin 7,61 mm după teșirea de 1,05. La pătrunderea limbii se deschide și perechea de jos: **nu credităm două linii simultane** cât timp limba nu s-a retras. Testați dacă materialul rămâne prins sus la revenire, apoi la linia inferioară. Spațiul dintre role nu oferă reazem rigid continuu.

## 3 · Predarea pe 34 și mecanismele respinse

[Rezultate pe grosimi](Grosimi.csv) · [Cursa 35](Cursa35.csv) · [Balansier](Balansier.csv) · [Traiectorii indexate](Index.csv)

Folosim [metoda P01](../Proces/predare.py): intersecții la fiecare 0,5 mm în Z pentru mediana dintre noile benzi, apoi fibra la t/2 peste conturul lui 34, cu pas de cel mult 0,25 mm în Y. Unghiul lui 31P se obține prin bisecție din `d(centru rolă, 34) = 13 + t₁₂`. Măsurăm distanța pe fibră, nu diferența de Y. La W700 drumul de întoarcere începe la inversare; la W500, la contactul cu 34. Distanța de la ultima presare Z650 la ieșirea convențională Z570 este **80,34** în exemplul W700, nu zero.

| W700 · t₆ / t₁₂ | Până la 31P | 32 mai ține până la | Suprapunere 32 → 31P | După erori | Rezervă F1 de la Z650 până la 31P |
|---|---:|---:|---:|---:|---:|
| 14 / 28 | 69,55 | 68,75 | −0,81 | −11,34 | 80,45 |
| 15 / 30 | 66,24 | 68,18 | 1,94 | −8,60 | 84,26 |
| 16 / 32 | 63,25 | 67,63 | 4,38 | −6,16 | 87,75 |
| 18 / 36 | 58,01 | 66,54 | 8,53 | −2,00 | 93,99 |
| **20 / 40** | **53,53** | **65,49** | **11,97** | **1,43** | **99,46** |
| 22 / 44 | 49,64 | 64,48 | 14,84 | 4,31 | 104,35 |
| 24 / 48 | 46,23 | 63,50 | 17,27 | 6,73 | 108,75 |

Pentru t₆=20, `350 − 116,67 cădere − 80,34 − 53,53 = 99,46`. Până la 31A, **fără 31P**, ar fi `350 − 116,67 − 80,34 − 214,83 = −61,84` față de +18,50 dacă am presupune tracțiune până la Z570. 31A și 31B rămân necesare: front la 214,83 și 532,92, cu rezerve 31P→31A de 188,70 și 31A→31B de 31,91. Pentru W500 cu t₆=15 și B0: `450 − 119,17 − 80,32 − 203,18 = 47,33` până la 31A și 116,38 între 31A și 31B. P01 la B−12, fără rolă și cu tracțiune ipotetică până la Z570, dădea 133,94; **nu sunt aceeași origine și aceeași condiție de tracțiune**.

Scenariul de pierdere pentru preluare adună `5 mm fazare + (W/6) sin(1°) + 1% × 350 mm` = 10,54 mm la W700; 350 este drumul de studiu comun. Nu este un worst-case certificat. Sub 20 mm în grila W700 nu suntem acoperiți după aceste erori; la 22 și 24, recentrarea suplimentară de 1 mm consumă sau depășește rezerva de la limbă. La 20, cei 1,43 mm valorează sub 9 ms la 160 mm/s, **mai puțin decât o scanare de 10 ms**. Nu bazați preluarea pe reacția după eliberarea lui 32. Cei 53,53 mm reprezintă 0,335 s la viteză constantă, nu timp disponibil garantat. Verificați pe banc poziționarea anticipată în zona liberă după zăvorârea în 49, trecerea frontului sub rola compliantă și atingerea forței înainte de eliberare. Dacă timpul, efortul, alunecarea sau pragul detectabil nu se încadrează, respingeți soluția pentru lotul respectiv.

**Respingeri concrete:**

1. [O singură pereche la Z670](../Proces/role_studiu.csv) lăsa la W700 −81,63 până la 31A. Perechea inferioară din P1 reduce lipsa, nu o elimină. De aici 31P.
2. Limba pivotantă prelungită cu 66, vârf decalat −4 la B0: minim 1,49 până la buza A și contact cu banda 20 la g12. Am respins-o după 1.001 poziții, nu mutăm limba veche în noul canal. [Diagnostic numeric](Repere.json)
3. **31P coborât la 47, interzis:** în poziția t₁₂=40 ar intra în 34, indicator geometric −7,74 mm. Pentru toate pozițiile de indexare rămâne sus, inclusiv la revenirea în gol. În cele 249 de eșantioane construite din [R25](../../../modules/Transport34/R25_Cursa_34.csv) și [R31](../../../modules/Transport34/R31_Date_traseu34.scad) rezultă parcat minimum 26,91 până la 34 și 49,49 până la rola 35. La t₆=24 rămân numai 2,91 spre 34 și 3,20 spre coloana verticală ideală. Nu s-a simulat curbura de aterizare sau o buclă răsfrântă. Calculul reconstruiește ramura superioară; nu recalifică întinzătorul 37.
4. La 49, pe 201 unghiuri, rola 31P păstrează cel puțin 13,60 față de 19, 24,71 față de anvelopa 31A, 129,97 față de 32, 100,81 față de tubul J40 și 49,38 față de dreapta de studiu la 43°. Nu rezultă lățimea jetului sau eficacitatea aerului. La −65° rămân 26,42 până la 34; sub această grosime 31P nu ajunge la material. **Nu servește la W500.**

## 4 · Condiții pentru o viitoare revizie a comenzilor

**Interfață de probă, nu logică implementată.** [Semnalele actuale](../Control/I_O.csv) rămân neschimbate. Un singur articol; staționarea reală, poziția zăvorului și controlul eliberării sunt condiții distincte. Neconcordanța sau pierderea confirmărilor trebuie să invalideze proba.

| Fază | Ce trebuie măsurat sau adăugat | Reper de verificat, nu comandă |
|---|---|---|
| Alimentare | B0 confirmat în gol; `b1`, `b2`, `centru1`, marcaje tiv și cele două jumătăți | La Z925, Y2455,05; ochii virtuali +100/+175 ar ajunge la Y2555,05/2630,05. Linia se mută +8,25 față de W500 B−12 și +2,25 față de W700 B0 din P01. |
| F1 | Pe lângă `lama_sus/jos`: pozițiile ambelor culise, diferența S/D, efort, g pe ambele capete, forță de prindere și trecere material la Z819 și Z650 | Corelați retragerea cu materialul care rămâne în canal. Nu deduceți captura din poziția lamei sau a benzilor. Măsurați deflexia limbii, urmărirea benzilor și absența urmelor. |
| Eliberare ghidaje | `ms/md` la Y1713, memorii separate și drum real de la o captură măsurată | [Martori.csv](Martori.csv): la Z810 ca origine și t₆=20, mai sunt 241,03 până la ieșire, 160,69 până la presarea de jos. `D = 0,04v + v²/1600 + 0,010v`; la 160, D=24. Pragul vechi 260 ar avea **−42,97** până la ieșire. Ca probă offline, 125 lasă 11,69 până la presarea de jos, dar −5,56 la 220. Nu transferați 260 sau 125 în PLC. |
| W500 | 49 blocat, 31P sus, `contact34`, `p31a/b` | t₆=15: Y2483,77; 203,18 și 536,79 pe 34. Fără 32 activ, index sau J40. |
| W700 înainte | `contact34`, `fibra34`, confirmarea 32 și viteză material | La t₆=20: Y2483,77, 32 la 298,37, țintă 350 după contact; 327,60 este începutul frânării ideale fără pas de scanare la 160. |
| Indexare | `p47/p49`, `zavor`, `unghi35`, `cursa37_ok`, poziția 32, 31P parcat pe ambele părți | La t₆=20, pentru 47/104/103/102/101/49, avansul pe A/−B la arc fix este **0 / 3,41 / 15,25 / 31,91 / 49,72 / 57,90**. Z mobil 32 scade 521,45→482,56. La Y fix ar fi 54,69 total; nu mediați. [Index.csv](Index.csv) |
| Întoarcere W700 | Actuare 31P separată, poziție și efort S/D, zonă liberă, `pliu2`, front/coadă înainte și după 31P | Exclusiv după 49 confirmat. Un singur J40 condiționat de mișcare și fereastra sa, fără a-l avansa pentru 31P. Urmăriți achiziția la 53,53 înainte de pierderea 32 la 65,49. Confirmare revenire 31P după coadă, înaintea reindexării. |
| Evacuare | Confirmări independente `p31a/b`, E50, aval liber | Verificați separat frontul și coada; nu preluați timpii de ciclu ai I1. |

Pe fiecare lot și stare de umiditate sunt necesare curbe forță–grosime încărcare/revenire, tracțiune și rezistență sincronizate cu măsurarea deplasării reale și cu filmarea ambelor colțuri. Calificarea cere tracțiune minimă peste rezistența maximă plus incertitudine, fără agățare, pierderea contactului sau depășirea abaterii convenite a pliului. Dacă presiunea necesară depășește sarcina acceptată pe tiv, se respinge mecanismul pentru lot. Evaluarea riscurilor, accesul la punctele de strivire, protecțiile, izolarea energiilor și testele în mișcare revin personalului calificat înainte de probe.

## 5 · Verificări și reproducere

[Verificarea CAD](verificare.py) recitește 89 de solide STEP valide și toate transformările GLB; diferența maximă între limitele pieselor este sub 0,001 mm la STEP și 0,0058 mm la GLB. Verificarea volumică OpenCascade pe perechi la `(g, Z_vârf, unghi 31P)` = `(12,960,−15°)`, `(20,810,−48,23°)` și `(28,810,−65°)` nu a găsit intersecții interne peste 10⁻⁵ mm³. Ultimele două sunt teste de combinații geometrice limită, nu o secvență. În baza statică au fost acceptate numai interfețele declarate ale reazemelor, bucșei și benzilor cu tamburii. Pentru 31P activ verificăm separat 51 poziții față de geometria fixă și contururile mobile în plan; nu există verificare continuă sub sarcină sau audit general al coliziunilor interne vechi.

Pe secțiunile obrajilor X434,5 și X965,5, 14 amprente noi se află pe material, minimum 10,05 mm până la contur ori găuri. La Z653,95 cele două baze de montant au câte 348 mm² de reazem. Aceste verificări nu dimensionează suduri, filete, rulmenți, jocuri, opritoare, lubrifiere, cilindri, ghidaje, arcuri sau rezistența pieselor. Axele și corpurile de actuator sunt anvelope, iar punctele de prindere și retențiile necesită proiect de detaliu. Nu sunt modelate cablarea, furtunurile, protecțiile sau dinamica textilelor. Niciun rezultat nu certifică siguranța.

Din rădăcina depozitului, cu Python 3.13, NumPy 2.5.5, Shapely 2.2.0, trimesh 5.2.5, build123d 0.13.0 și python-fcl 0.7.0.11. Pentru perspectiva opțională: VTK 9.7.2, Pillow 13 și fonturi DejaVu Sans. Fișierele CSV au `;`, separator zecimal punct și câmp gol dacă reperul nu se aplică.

```sh
P=proiect/LF-AIR20/I1/F12
# Verificare fără rescriere; nu folosiți -O (dezactivează aserțiunile).
python -B "$P/calcule.py" --check
python -B "$P/desen.py" --check
python -B "$P/verificare.py"
# Regenerare locală, exclusiv în F12; rulați apoi verificările.
python -B "$P/mecanica.py"
python -B "$P/calcule.py"
python -B "$P/desen.py"
python -B "$P/vedere.py"
```

[Parametri](baza.py) · [Model](mecanica.py) · [Calcule și aserțiuni](calcule.py) · [Planșă](desen.py) · [Vedere CAD](vedere.py). Generatorul `make(g,h,a)` ia deschiderea normală, cota vârfului și unghiul lui 31P. Parametrii impliciți reprezintă poziția de schimb în gol, nu un produs calificat.
