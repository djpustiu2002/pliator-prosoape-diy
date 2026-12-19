# C380-I1 · F1, prinderea pliului și predarea la 34

**P01 · 19.12.2026 · studiu numeric, nu instrucțiuni de execuție.** Rezultatele schimbă criteriul de alegere a lui B, nu rețetele [Control](../Control/repere.py). Studiul vizează exclusiv W500 (500 × 900 mm) și W700 (700 × 1400 mm); 1800 mm nu intră în calificare. Pornim de la [C380-M](../../mese/Mese_C380.glb) la revizia `9d49c76`, un singur articol, fără stivuire. Pentru ritm, amprentă și consum vezi [Capacitate și DUO](Capacitate.md).

**Decizie:** nu înghețați opritorul W500 la −12 mm pe baza rostului de 24 mm dintre buze. În secțiunea măsurată, la capătul cursei, între lamă și banda 20 încap doar 6,03 mm. Dacă cele trei straturi cer efectiv 7,50 mm, lipsesc 1,47 mm pe această parte. Deschiderea lui B ajută inserția, dar reduce șansa de a apuca pachetul după retragere. Verificați cele două condiții separat, pe același lot. [Secțiuni și calcul](B.csv)

[![F1, secțiuni de inserție pentru W500 și W700](F1.svg)](F1.svg)

## 1. Ce am măsurat

Secționăm GLB-ul cu mese, nu vechea buclă 19 separată. [Scriptul](sectiune.py) aplică transformarea fiecărui nod, apoi convertește coordonatele glTF în mm prin `(x,−z,y) × 1000`. Planul X677 trece prin toate benzile centrale de interes; X700 trece prin golul de 6 mm al lui 19. Verificăm încă o secțiune a lui 19 la X723. Numele celor 12 noduri secționate, intervalele reale pe X și amprenta SHA-256 a sursei sunt în [referință](referinta.json).

Pentru B deplasăm pe Y buza aval, 20 și 22; presorii din GLB sunt la H21/H22 = −3/+2. Aplicăm la W500 diferențele până la −5/0 din [tabelul de traseu](../../aval/Traseu.csv). Rotim limba din poziția GLB +10° cu `10° − θ` în jurul punctului Y2852,8/Z972, apoi o translatăm cu B/2 pe Y conform [levierului din F1.scad](../../../modules/F1/F1.scad). B rămâne fix pe ciclu; nu credităm nicio cedare pneumatică. Verificăm 57 poziții B (−12…+16, pas 0,5) × 1.001 unghiuri (±10°, pas 0,02°). Nu presupunem că toate aceste poziții au opritor.

| Secțiune · mm | W500, B = −12 | W700, B = 0 |
|---|---:|---:|
| Trei straturi pe fiecare parte, ipoteză | 7,50 | 10,00 |
| Deschidere proiectată Y între buze | 24,00 | 36,00 |
| Minime lamă–buză A / lamă–19 | 7,78 / 10,39 | 13,69 / 16,31 |
| Minime lamă–buză B / lamă–20 | 9,53 / 6,03 | 15,44 / 12,03 |
| Marjă brută A / B după scăderea celor 3 straturi | +0,28 / **−1,47** | +3,69 / **+2,03** |
| Grosimi maxime A / B după rezervele de studiu | 7,21 / 5,46 | 13,12 / 11,45 |
| Rost minim 19–20, fără lamă | 20,86 | 32,82 |
| Lipsă până la contact bilateral dacă grosimea rămâne 15 / 20 | 5,86 | 12,82 |

Date: [jocuri pe toată cursa](B.csv) și [cazuri de grosime](loturi.csv). Minimele coloanelor nu sunt neapărat simultane. Limitările de inserție sunt buza A și banda 20, ambele la −10°; minimul lamă–19 apare mai devreme. O deschidere totală mai mare decât `3 mm lamă + 2 × t₃` nu rezolvă asimetria. La W700 cu t₃ = 12 mm rămân doar 0,025 mm brut spre 20, insuficient în ipoteza de toleranță de mai jos. Niciun calcul nu deduce grosimea din gramaj.

**Buze și tiv la avans și la revenire.** [Rezultatele](buze.csv) disting două mecanisme. Jocurile rigide buză–bandă sunt 1,24 / 1,69 mm; la cele patru combinații de translații Y/Z ±0,15 mm ale buzei, minimul scade la 1,04 / 1,48 mm. În schimb, pentru tivul care continuă pe tangenta superioară a benzii, rezervele verticale pe întreg profilul sunt 1,52 / 1,55 mm. Un tiv lăsat cu 1 mm mai are 0,52 / 0,55 mm; la 2 mm intersectează anvelopa. Dacă urmează rola până în dreptul muchiei trebuie să urce 2,12 / 2,63 mm. Sunt ipoteze alternative, nu deformații măsurate. Confirmați separat frontul pe B, inclusiv la ambele colțuri, înainte de inversare.

**Trecerea de la A spre B.** [Calculele pe 57 de reglaje](traversare.csv) folosesc ultima față dreaptă superioară a lui A, cu capătul la Y2435,36 / Z926,69 și panta de −4,18°. Pentru fiecare vârf `(y,z)` de pe B evaluăm `926,69 + (y − 2435,36) tan(−4,18°) − z`. Minimul este căderea verticală suplimentară care ar consuma rezerva acelei tangente. Separat, unghiul de rotire până la prima atingere rezultă din diferența dintre unghiul feței și cel mai mare unghi al coardelor spre vârfurile lui B. La B−12 / −7 / 0 rezultă 10,25 / 9,89 / 9,37 mm sau, în modelul de rotire, 13,93° / 12,05° / 9,99°. Timpul ideal între fețe la 160 mm/s crește de la 150 la 181 și 225 ms. Nu adunați aceste modele și nu confundați atingerea racordului cu o agățare certă. Filmați trecerea: forma, rigiditatea la încovoiere, viteza reală și revenirea tivului sunt necunoscute.

## 2. Fereastra B pentru un lot

**Patru măsurări, în mm.** Pentru fiecare format, gramaj 500/600 g/m², stare de spălare și umiditate, separați corpul și tivurile. Cu sarcini admisibile stabilite în prealabil de proiectant, determinați maximele `T3A`, `T3B` după comprimarea locală în condiții de inserție, maximul `T6_sarcină` sub sarcina admisibilă în canal și minimul `T6_liber` recuperat după descărcare, la timpul real până la preluare. Înregistrați curbele forță–grosime la încărcare și revenire, lățimea amprentei, timpii și dispersia. Nu substituiți `2 × T3` acestor ultime două măsurări. La ieșire măsurați separat și 12 straturi.

1. Pentru fiecare parte `j = min(distanța la buză, distanța la bandă)` pe toată cursa. Cereți `T3 ≤ j − U − ε`. Ipoteza de lucru `U = 0,50 mm` este **bugetul total pe jocul relativ**, nu toleranță de atelier: includeți jocuri, bătaie, montaj, deformare, eroarea de referință B și incertitudinea măsurării. Dacă suma nefavorabilă depășește 0,50 mm, recalculați cu acea sumă sau respingeți evaluarea. Pasul unghiular adaugă separat `ε = Rmax × 0,01 × π/180 ≈ 0,0705 mm`, limita deplasării până la cel mai apropiat eșantion pentru orice punct al lamei.
2. După retragere, `T6_sarcină ≤ g_min − U` și `T6_liber > g_min + U` testează compatibilitatea locală cu o strângere. Pentru contact mai lung cerem în plus `T6_liber > g_max,segment + U`. Măsurăm de la 19 la cel mai apropiat punct pe 20, pe zona dreaptă Z875…605, pas 0,5. Nu includem în acest criteriu racordurile și ieșirea evazată. Pentru W700 la B0 pragul pe segment este **34,065 mm**, nu 20. Nu se demonstrează forța de tragere, continuitatea contactului sau lipsa cutelor.
3. [Calculul de lot](proces.py) raportează punctele admise și, separat, numai opritoarele −12/0/+16 din [F1](../../../modules/F1/README.md). Cu 7,5 / 7,5 / 15 / 15 sau 10 / 10 / 20 / 20 **niciun B** nu trece simultan inserția și contactul. Exemplu fictiv cu revenire 7,5 / 7,5 / 15 / 30: pe grilă trec −7,5…−4,5 pentru segment; niciun opritor existent. Pentru 10 / 10 / 20 / 36 trec −2,5…+1,5 inclusiv opritorul 0. Aceste exemple testează logica; nu presupun revenirea materialului real.
4. Verificați separat presorii înainte de a interpreta rezultate favorabile: la W500 jocurile 19–21 / 20–22 sunt 6,79 / 6,81 mm; la W700 8,78 / 8,81. Grosimile ilustrative implică reducerea locală cu aproximativ 0,7 / 1,2 mm, respectiv. Dacă sarcina la acea reducere nu este admisibilă, revizuiți reglajul mecanic. Dacă textilul liber este mai subțire decât jocul, presarea nu este asigurată. Nu atribuiți automat întregului pachet grosimea de la presor.

**Propunere W500 pentru dispozitivul de probă:** opritor etalonat la B = −7 mm, montat și confirmat în gol, numai după verificarea lotului. Schimbarea de +5 față de referință duce Y₀ de la 2446,8 la 2449,3 și rostul dintre buze de la 24 la 29; revalidați puntea tivului, axele 20/22, 32, J40, închiderea mecanică, cursa și sincronizarea. Dacă se schimbă mecanica, actualizarea rețetei necesită o revizie nouă în Control. Nu se mută B sub articol și nu se corectează o pierdere de contact prin timp suplimentar.

## 3. Dacă revenirea nu ajunge: prindere locală la Z670

Am calculat o **pereche de role pasive pe dosul ramurilor descendente**, fără un nou motor și fără modificarea GLB. Centrele sunt pe normala la direcția medie a canalului, în jurul punctului de pe axă la Z670. Pentru raze exterioare de rulare `rA = 30,40`, `rB = 30,42` și rost de studiu `g`, interaxul este `rA + rB + g`. Ipoteza folosește mantale Ø58, bandă 1,4 și convenția de modelare +0,02 la B. Calculăm contururile noi din tangentele exterioare la cercuri egale pe fiecare ramură și refacem verificarea de inserție; diferența de lungime rezultă din suma tangentelor noi minus cea veche. [Calcul](predare.py) · [rezultate](role_studiu.csv)

| Variantă, numai pentru probă | Centru A Y/Z | Centru B Y/Z | Rost | Deviere A/B | ΔL A/B | Suprapunere până la 31A |
|---|---|---|---:|---|---|---:|
| W500, B−7 | 2437,46 / 666,50 | 2512,95 / 673,50 | 15 | 5,52 / 5,52 | +0,27 / +0,24 | +31,19 |
| W700, B0 | 2438,47 / 666,27 | 2518,94 / 673,73 | 20 | 6,50 / 6,51 | +0,37 / +0,34 | **−81,63** |

În W500 rămân 7,96 mm calculați pentru t₃ pe B după rezerve. Un rost de 15 egal cu grosimea liberă de 15 **nu produce o forță garantată**: alegeți distanța și o eventuală cedare elastică numai după măsurarea curbei pachetului. Verificați tensiunea fiecărei benzi, poziția fără articol, trecerea tivului, efortul în axe și reazeme, rotirea și retragerea lamei. Perechea este pentru validare, nu un ansamblu construit.

Pentru mantalele X471…929 am măsurat distanța la proiecția YZ a triunghiurilor GLB care intersectează fâșia X, exceptând buclele 19 și 20 de redesenat. După scăderea razei și, conservator, a translației |B|, minimele estimate sunt 9,66 / 16,42 mm față de celelalte suprafețe statice analizate. Nu sunt verificate montajul în obraji, suporții, axele, întregul retur, cursa sub sarcină sau coliziunile în mișcare. Nu este un aviz de montaj.

**Limită importantă:** ultimul punct de presare propus este la circa 100,13 mm de ieșirea convențională F1. Dacă este singura prindere, consumă această lungime din rezerva până la 31A. Poate ajuta la W500; nu asigură singur predarea la W700. Înainte de o revizie pentru W700 este nevoie fie de tracțiune demonstrată după această linie, fie de o altă geometrie de preluare. Verificarea numerică a centrării nu este o dovadă că pachetul a avansat.

## 4. Predarea reală de verificat

Calculul [predare.py](predare.py) reface mediana dintre cele două benzi secționate, cu pas 0,5 mm în Z. Între Z885 și Z570 rezultă 316,40 mm. **Nu este** tangenta de 309,512 mm folosită la frânare. Pentru cele șase poziții ale lui 35 folosim [contururile originale 34](../../../modules/Transport34/R31_Date_traseu34.scad) mutate cu −380 pe Y; la 47 comparăm conturul cu GLB la 0,02 mm. Fibra mediană este frontiera superioară a conturului dilatat cu t/2. Integrăm lungimea `Σ√(ΔY² + ΔZ²)` cu pas Y ≤ 0,25 mm. Presorul este segmentul între axe dilatat cu R32,92, cu pivot și interax din [analiza geometrică a celor trei module scurte](../../aval/simplificare.py). Rezolvăm poziția în care distanța segment–34 este `32,92 + t`. Ridicarea efectivă și reacțiunea arcurilor nu sunt garantate de această soluție.

**Jocul mecanic al presoarelor.** În [cele 30 de poziții de contact analizate](presoare.csv), minimul de la anvelopa de lucru la banda alăturată din F1 este de 5,39 mm (31A–19); față de tubul 40 este de 17,60 mm (32). Pentru tub folosim secțiunea reală `Presoare · jeturi 02` cu centrul Y2575 / Z547, translatată împreună cu B. Distanțele se măsoară de la segmentul axelor la contur, minus raza 32,92. Sunt poziții discrete în plan, nu o verificare a tuturor brațelor, prinderilor sau a cursei continue.

**W500.** 34 blocat în 49, numai −Y; fără 32, indexare, inversare a lui 34 sau J40. B se inversează pentru formarea pliului F1. Pentru B−12 fix, ieșirea calculată este Y2477,78 la Z570. [Tabelul istoric](../../aval/Traseu.csv) folosit de Control indică Y2479,028, adică aproximativ +1,25 mm; în [calculul R29](../../../modules/F1/Audit_ciclu_R29.json) ultimul pas presupune o cedare B de 2,484 mm. [Traseul istoric](../../../modules/F1/simuleaza_ciclu.py) se calculează cu caseta astfel deschisă; jumătate din deplasare explică diferența la 0,01 mm. Nu este o măsurare a cedării. La t₆ = 15, frontul ajunge pe 34 după încă 118,88 mm; mai rămân numai `450 − 316,40 − 118,88 = 14,72 mm` deasupra intrării în canal. Primul contact 31A este la 197,17 mm pe 34. Cu tracțiune efectivă până la Z570 suprapunerea ar fi `450 − 118,88 − 197,17 = 133,95 mm` (133,94 fără rotunjiri). Confirmați plierea spre ieșire, preluarea la 31A **și** 31B și trecerea frontului și cozii prin [E50](../E50/interfata.json), inclusiv eliberarea aval. [Rezultate pe grosimi și B](predare.csv)

**W700.** La B0 și t₆ = 20 poziția 47 dă Y2483,78 la Z570. Căderea până la fibră este 58,76 mm. Măsurați avansul de 350 **de la primul contact cu 34**, spre +Y; 32 este la 298,36 mm, cu 51,64 mm de depășire la oprire. La 160 mm/s, frânarea teoretică începe la 327,6; o altă viteză poate cere frânare înainte ca 32 să fie atins. Oprirea sincronă și confirmarea preluării sunt condiții distincte. [Pozițiile calculate](indexare.csv) dau:

| Poziția lui 35 | 47 | 104 | 103 | 102 | 101 | 49 |
|---|---:|---:|---:|---:|---:|---:|
| Z mobil necesar la 32, mm | 521,45 | 520,69 | 515,60 | 504,68 | 490,00 | 482,56 |
| Avans suplimentar din F1, arc constant, mm | 0 | 3,41 | 15,25 | 31,92 | 49,72 | 57,91 |
| Avans suplimentar din F1, Y front fix, mm | 0 | 3,26 | 14,30 | 29,73 | 46,66 | 54,69 |

Pentru prima ipoteză `ΔL = cădere(p) − cădere(47)`. A doua adaugă variația drumului până la același Y de front; în 49 traseul se scurtează cu 3,22. Nu mediați. [Control](../Control/repere.py) folosește arcul constant; aici poziția ideală a frontului se mută de la Y2830,16 la 2833,38. Verificați corelarea cu poziția reală 35, cursa 37, urmărirea 32 pe aproximativ 38,89 mm și mijlocul marcat. Nu compensați din timp. Cu 34 blocat în poziția 49, inversare −Y și **un singur J40** condiționat de fereastra validă. Nu anticipați J40 pe baza geometriei.

După inversare, 32 ar pierde marginea după aproximativ 65,50 mm în modelul fără alunecare, iar 31A ar prelua după 214,83 mm. Rezultă **149,34 mm între liniile de presare de pe 34** fără acoperire de către aceste două presoare; nu înseamnă că toate celelalte contacte dispar. Din F1 ar mai ieși `700 − 350 − 116,67 = 233,33 mm`. Pentru t₁₂ = 40, rezervele până la 31A, între 31A și 31B, respectiv până la tangenta finală a lui 34 sunt doar **18,50 / 31,91 / 47,10 mm**. La t₆/t₁₂ = 24/48 sunt 18,27 / 34,86 / 47,42; geometria aval mai permisivă nu repară inserția. [Tabel](predare.csv)

**Condiții de respingere la calificare:** tiv agățat, captură neconfirmată pe oricare parte, pierderea reperelor în timpul indexării, ambiguitate la front/coadă ori zonă aval ocupată. Nu echivalați encoderul benzii cu mișcarea textilului. Urmăriți marcajele pe ambele jumătăți la întoarcere, la retragerea lamei, în canal și la 31A, sincron cu pozițiile și efortul de tragere. Comparați forța de rezistență maximă cu tracțiunea minimă măsurată în aceleași condiții și scădeți incertitudinea; dacă nu rămâne rezervă sau repetițiile ies din toleranța convenită, nu acceptați lotul. Nicio probă fizică nu este raportată. Evaluarea riscurilor, apărătorile, izolarea energiilor, opririle și probele cu energie sunt responsabilitatea personalului calificat, înainte de orice punere în funcțiune.

## Reproducere

Din rădăcina depozitului, cu Python și NumPy, Shapely 2, trimesh. Mediul verificat aici: Python 3.13.5, NumPy 2.5.5, Shapely 2.2.0, trimesh 5.2.5. Alte versiuni pot schimba triangularea, ordinea contururilor sau rotunjirile. Fișierele CSV folosesc `;`, punct zecimal; câmp gol = nu se aplică sau nu există candidat. În [B.csv](B.csv), unghiurile sunt în grade și lungimile în mm. Zecimalele sunt pentru regresie, nu toleranțe de realizare.

```sh
# Regenerare locală (omiteți prima comandă pentru verificare fără scriere)
python -B proiect/LF-AIR20/I1/Proces/proces.py
python -B proiect/LF-AIR20/I1/Proces/proces.py --check
python -B proiect/LF-AIR20/I1/Proces/test_proces.py -v
python -B proiect/LF-AIR20/I1/Proces/proces.py --lot 7.5 7.5 15 30
```

[Generatorul](proces.py) fără argumente rescrie doar rezultatele locale și [planșa](plansa.py). `--check` recalculează și compară octet cu octet, fără scriere. `--lot T3A T3B T6_sarcină T6_liber_min` este o preselecție geometrică, fără modificări de fișiere, PLC sau parametri reali. [Testele](test_proces.py) includ rezultate negative, controlul celor două sensuri, comparația cu integrarea la pas de 0,5 mm și refuzul intrărilor nefinite. Nicio variantă cu B intermediar sau role suplimentare nu este aplicată ansamblului de referință.
