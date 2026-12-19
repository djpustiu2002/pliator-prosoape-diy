# LF-I1 · Patine preformate, schimbabile pe aceeași punte

**Nu există un joc permanent sub patine.** Cele două șabloane longitudinale lucrează prin contact cu banda sau cu textilul. Modelul estimează în gol **3,94 N pe patină**, cu primul contact în jurul stației 454 mm. Este o ipoteză de proiectare, nu o forță măsurată sau o reglare de impus. Pliul se formează în continuare cu cele două tuburi DUO fixe. Nu se introduc lame longitudinale, transportor suplimentar sau un reazem în calea ieșirii.

[STEP W500](LF_500.step) · [STEP W700](LF_700.step) · [Piese și scule](BOM.csv) · [Planșa cotată](Patine.svg) · [GLB W700 de inserat](overlay.glb) · [Manifest](overlay.json) · [Verificări CAD](verificari.json)

[![Planșă LF: deschideri, intrare, indexare și profil sub greutate](Patine.svg)](Patine.svg)

## 1. Interfața cu C380-M

Baza este [Mese_C380.glb](../../mese/Mese_C380.glb), cu [tăvi sub benzi](../../mese/README.md). STEP: X transversal, +Y spre F1, Z în sus, mm. GLB: `(X,Z,−Y)/1000`, metri, fără transformare suplimentară la inserare. [Manifestul](overlay.json) scoate exact 13 noduri vechi (puntea, două șabloane, blocuri și șuruburi) și introduce 19 noduri `LF_I1_`. Cu această singură modificare rezultă 1.171 de noduri. W500 și W700 sunt **poziții alternative**, nu două seturi de montat împreună.

În [profil.py](profil.py) și pe desen, `s` este stația măsurată pe panta lui A și `H` este înălțimea normală față de fața de lucru. La α = 0,51203165°, `Y = −0,293433 + s cos α − H sin α`, `Z = 933,981399 + s sin α + H cos α`. De exemplu, la s = 650 și H = 0 rezultă Y ≈ 649,68. Reperul de proces rămâne **Y650**, nu se mută senzorii pentru această aproximație. Coordonatele X nu se schimbă.

| Lot de referință | Centre X stânga / dreapta | Muchii exterioare X | g exterior | Între fețele interioare | Separare în X până la tubul Ø20 |
|---|---:|---:|---:|---:|---:|
| W500 · 500 × 900 | 641,67 / 758,33 | 621,67 / 778,33 | 156,67 | 76,67 | 113,67 |
| W700 · 700 × 1400 | 608,33 / 791,67 | 588,33 / 811,67 | 223,33 | 143,33 | 80,33 |

Sunt păstrate cele două [poziții h5](../../Sabloane_pozitii.csv): `g = W/3 − 10`, `Xc = 700 ± (g/2 − 20)`. Alegerea de lot nu este dedusă din gramaj. Trecerea între poziții cere 33,33 mm pe parte. Sunt excluse indexuri automate, reglaje continue și extrapolarea la 1800 mm. DUO rămâne la X498/902, cu deschiderile, suporturile și alimentările din referință. Distanța din tabel privește cilindrul, nu anvelopa tuturor fitingurilor.

## 2. Ce se schimbă mecanic

- **Punte.** Placă 870 × 74 × 10 la H68…78, centru s −408, pe cei doi stâlpi existenți. În locul fantelor lungi: două grupuri distincte pe fiecare parte, marcate la montaj 500/700. La fiecare Xc, găuri Ø6,6 pentru M6 la s −429 și −387. La `Xc + 11`, aceleași stații, două găuri Ø5,02 pentru tije temporare Ø5. În bloc, prima gaură de centrare este rotundă; a doua, 5,02 × 6,02, este alungită pe s pentru a nu impune două cote rigide de pas. Marcarea lotului și tijele sunt exterioare modelului. Amprentele existente 5 × 74 sunt păstrate; îmbinările stâlp–punte și stâlp–obraz, deformarea la fixare și rigiditatea punții rămân de dimensionat. Contactul CAD nu este o îmbinare.
- **Cartuș.** Două M6 × 25 de sus fixează fiecare bloc 40 × 60 × 37,5; 15 mm de angajare nominală în anvelopa de filet de 18. Patina este strânsă pe toată lățimea între bloc și talpa 40 × 60 × 8, cu patru M4 × 35 la `Xc ± 11`, `s = −408 ± 11`. Capetele intră în locașuri Ø8,5 adânci de 10, sub punte. Patina și blocul au treceri Ø4,5. La H58 sub cap, vârful șurubului ajunge la H23, adică 5 mm în talpă. Alezajele oarbe de 6,5 lasă **1,5 mm la fund**: necesită fund plat și filet util verificat, nu burghiu conic trecut prin talpă. Verificați smulgerea, slăbirea, compatibilitatea metalelor și curățarea. Niciun cap de șurub nu privește spre prosop.
- **Intrare.** Patina 40 × 2,5 are colțuri R8 în plan și muchii R1 pe ambele fețe. Nasul ridicat trece de la H40 la H28 între s −508 și −444; porțiune dreaptă până la −358, cu strângere de la −438 până la −378. Talpa rotunjită R3 dedesubt coboară la **H20**. Aceasta este restricția de sub cartuș, nu H40: pentru un tiv ipotetic de 14 rămân 6 mm geometric, înainte de bătăi, cute și toleranțe. Controlați în special treapta de la talpă și jocul de la îmbinarea cu patina.
- **Coborâre și ieșire.** De la s −358 la +110, o curbă în S ajunge la H5 în forma liberă; corpul continuă până la s 1678, Y maxim ≈ 1677,59. Fără întoarcere verticală, șurub sau sprijin aval care să prindă pliul. La fiecare tranziție, două arce tangente egale pe fibra medie, `R = (l² + d²)/(4d)` pentru lungimea proiectată l și căderea d. Rezultă R88,33 pentru 64/12 și R2386,45 pentru 468/23. Grosimea se măsoară normal pe profil. Lungimea proiectată 2186 nu este desfășurata de debitare. Verificați pe epruvetă revenirea elastică, fisurarea la nas, torsiunea, rotunjirile și profilul după formare. Finisajul trebuie încercat pe ambele fețe; nu se presupune o acoperire cu frecare garantată.

### Reglare și înlocuire, fără articol

Procedură de proiectat și validat de personal calificat, cu energii izolate, presiune reziduală eliminată și componentele lungi sprijinite. Nu se face reglaj pe benzi în mișcare. Se introduce cartușul susținut, se aduc tijele de centrare dinspre partea superioară, se strâng cele două M6 conform unui proces de fixare calificat, apoi se scot și se inventariază tijele. Se repetă la partea opusă. Se măsoară muchiile în amonte, la Y650 și aproape de vârf; nu se validează poziția după șuruburi. Numai jocul nominal Ø5/5,02 la ambele piese poate permite, în caz extrem, `0,04/42 × 2056 ≈ 1,96 mm` la capăt. Se cer aliniere în dispozitiv pe toată lungimea la strângerea M4, control după strângerea M6 și verificare după remontare. Dacă nu se reproduce poziția, se revizuiesc ghidarea și indexul, nu se compensează din aer.

Pentru înlocuire se demontează întâi M6, nu M4. [Verificarea](verifica.py) consideră cartușul **susținut în forma liberă**, coborât 1 mm, extras cu 150 mm pe +s și ridicat cu 110 mm normal pe bandă. După translație, nasul depășește puntea cu 13 mm. Pe sub punte rămâne 1 mm la bloc. După extragere sunt accesibile M4; se poate schimba numai patina, refolosind talpa și blocul. Fără dispozitiv de susținere patina se lasă pe bandă: traseul rigid nu dovedește că operația este posibilă cu patina nesusținută. Verificați accesul operatorului, sculele, spațiul de sprijin și apărătorile reale.

## 3. De ce jocul din CAD nu este jocul de trecere

[Calculul de contact](contact.py) folosește preforma și secțiunea rotunjită din [profil.py](profil.py). Pentru comparație se păstrează [ipoteza de aliaj ușor](../../reglaj_sabloane.py), E = 69.000 N/mm², ρ = 2700 kg/m³. Volumul STEP 216.621,64 mm³ dă **0,585 kg/patină**, fără bloc și prinderi. Nu este selectat un aliaj sau tratament. Scăzând cele patru colțuri rotunjite din dreptunghi rezultă A = 99,142 mm², I = 51,148 mm⁴. Greutatea normală `q = A ρ 10⁻⁹ 9,81 cos α = 0,002626 N/mm`. La L = 1678 − (−378) = 2056 mm, `qL⁴/(8EI) = 1662 mm` ar fi săgeata liniară fără sprijin. Valoarea este în afara domeniului liniar și **nu** prezice forma reală; arată de ce trebuie rezolvat contactul.

Pe grila longitudinală se ia `x = s − (−378)` și `H₀` din profilul liber. Patul unilateral `p` este 0 în gol, respectiv grosimea locală pe porțiunea ocupată. Se adaugă separat tivul pe primii și ultimii 24 mm. Lățimea de 24, grosimile și treapta rigidă sunt scenarii, nu măsurători. La staționare, s este aproximat prin Y pentru poziția articolului: 200…1100 sau −50…1350. Pentru fiecare nod i se impun:

```text
Hᵢ = H₀ᵢ − q xᵢ² (6L² − 4Lxᵢ + xᵢ²)/(24EI) + Σⱼ Mᵢⱼ Fⱼ
Mᵢⱼ = a² (3b − a)/(6EI),  a = min(xᵢ,xⱼ),  b = max(xᵢ,xⱼ)
Hᵢ − pᵢ ≥ 0,    Fᵢ ≥ 0,    Fᵢ (Hᵢ − pᵢ) = 0
```

`M` este flexibilitatea consolei în mm/N, `F` reacțiunile normale unilaterale în N. [Rezultate pe o singură patină](contact.csv), pas 4 mm:

| Caz static | Prim contact s | Pe textil, N | Direct pe bandă, N | H la s650 | H la vârf |
|---|---:|---:|---:|---:|---:|
| Gol | 454 | 0 | 3,94 | 0 | 0 |
| W500 · 5 mm | 202 | 4,15 | 0,44 | 5,01 | 0 |
| W700 · 5 mm | 110 | 4,72 | 0 | 5,00 | 2,91 |
| W500 · 8 mm + 6 mm la tiv | 202 | 5,42 | 0,26 | 15,97 | 0 |
| W700 · 8 mm + 6 mm la tiv | −30 | 7,86 | 0 | 8,01 | 16,37 |

**Compromisul ales.** Pentru W700 gros cu tiv, coborârea mai scurtă la H2/s10 dă 10,98 N, față de 7,86 N la H5/s110. O coborâre mai lungă la H5/s190 dă 5,18 N, dar la W700 de 5 mm lasă 8,58 mm deasupra cozii (s −50), față de 5,25 mm la varianta aleasă. Un spațiu mai mare poate lăsa coada neghidată în timpul plierii; proba decide. Nu este demonstrat un optim.

- La W700 gros cu tiv, E = 55…83 GPa dă 7,32…8,39 N. La E nominal, t = 2…3 schimbă reacțiunea la 5,38…11,25 N, menținând fața de sus la H30,5 la prindere. Variantele necesită reverificarea tălpii și șuruburilor. Lateral, cu `I_lateral = 12.998 mm⁴`, flexibilitatea la vârf `L³/(3 E I_lateral) ≈ 3,23 mm/N` nu include ajutorul frecării. Verificați abaterea sub sarcină.
- [Trecerea tivurilor](tiv.csv): 266 poziții statice cu pas de front 24 mm. Maximele **eșantionate** pe textil sunt 6,54 N la s898 (W500) și 8,02 N la s1378 (W700). Nu sunt limite dinamice sau forțe de tracțiune.
- [Convergență](pas.csv): la W700 gros cu tiv, pasul 8/4/2 mm dă 7,80/7,86/7,89 N. Între 4 și 2 mm, diferența reacțiunii totale rămâne sub 0,1 N în cele cinci cazuri din tabel. Se testează și soluția `P = 3 EI δ/L³` pentru δ = 1 mm la vârf, fără greutate.
- **Limite:** model Euler–Bernoulli liniarizat în jurul preformei, lungime proiectată, grosime verticală aproximată prin t, secțiune constantă până la vârf. Din cei 40 mm de lățime doar 34 sunt peste benzi; restul traversează o fantă de 6. Nu se modelează torsiunea, flexibilitatea punții, îmbinările, compresibilitatea frotirului, aripile peste patină, jeturile, aderența sau viteza. Contactul poate ridica vârful și schimba sensul reacțiunii în prindere. Nu dovedește nici blocarea, nici extragerea.

## 4. Plan de probe în utilaj

**Fără probe fizice deocamdată.** Plan pentru personal calificat, după analiza riscurilor și validarea protecțiilor. Pentru fiecare combinație format × 500/600 g/m² consemnați lotul, umiditatea, fețele, sensul tivurilor și grosimea liberă/sub sarcină. Stabiliți în avans limitele de aspect, toleranțele de pliere și incertitudinile instrumentelor.

1. **Repetabilitate.** Cântăriți cartușele și patinele. Măsurați profilul liber, rigiditatea pe epruvetă, săgeata punții și poziția muchiilor sub greutate la s −50, 110, 454, 650, 1350 și 1660. Repetați 500 → 700 → 500 din ambele sensuri. Nu confirmați `fixari_ok` din [semnalele I1](../Control/Semnale.md) dacă pozițiile nu sunt repetabile și blocate.
2. **Rezistență la înaintare.** În stare izolată, cu dispozitiv de tragere instrumentat, comparați forțele de pornire și de mers fără patină, sub patină, cu tiv și cu aripi deja pliate. Corelați dinamometrul, deplasarea optică și reacțiunea normală. Măsurați separat tracțiunea disponibilă la limita alunecării. Cereți ca limita inferioară observată să depășească rezistența maximă plus incertitudinea și rezerva definite în planul de calificare. Verificați buclele textile, urmele, uzura, scamele și încălzirea la contact direct cu banda.
3. **Pliu și ieșire.** Evaluați întâi W500, apoi W700 separat. Un singur articol în mașină. Filmați sincron intrarea tivului sub talpă, trecerea sub curbă, coada W700 la −50, plierea S/D și ieșirea. Măsurați la tuburi răspunsul fiecărei ramuri și întârzierile, fără a prelua timpi sau presiuni neverificate. Corelați marcajele de pe frotir cu encoderul A comun LF/19. Verificați pe ambele părți eliberarea la Y1713 înainte de controlul la 260 mm după captură, conform [secvenței I1](../Control/README.md). Cei 309,512 mm de referință nu reprezintă un permis de avans suplimentar.
4. **Decizie.** Planificați serii documentate (de exemplu 100 de articole pe combinație după stabilizarea configurației), cu evaluare individuală a pliului și a evacuării. Oprire și analiză la blocaj, deteriorare, deplasare de cartuș sau lipsa confirmării de ieșire. Nu extrapolați dintr-un lot reușit la toate textilele, la alte viteze ori la validarea F1/F2.

## 5. Reproducere și control geometric

Din rădăcina depozitului; mediu verificat Python 3.13.5, build123d 0.13.0, trimesh 5.2.5, NumPy 2.5.5 și SciPy 1.18.1. Nu folosiți `-O`: testele utilizează aserțiuni. Prima serie verifică livrarea existentă, a doua regenerează fișierele.

```sh
p=proiect/LF-AIR20/I1/LF
python -B "$p/verifica.py" --check
python -B "$p/contact.py" --check

python -B "$p/model.py"
python -B "$p/contact.py"
python -B "$p/desen.py"
python -B "$p/verifica.py"
```

[Generator STEP/GLB](model.py) · [Generator planșă](desen.py) · [Parametri și repere](profil.py). Cele două verificări `--check` nu rescriu fișiere. [BOM](BOM.csv) și această fișă se revizuiesc manual la schimbări de parametri. Reproducerea este geometrică, nu o promisiune de identitate binară STEP.

La fiecare format [verificarea](verificari.json) recitește STEP, controlează 19 solide, cele 171 de perechi interne cu filtrare spațială și intersecții exacte la candidați, 30 de contacte de montaj, fără suprapuneri nedorite peste 0,0001 mm³. Controlează razele, găurile, indexurile, jocul radial de 0,25 la patină/M4, deschiderile și poziția față de DUO. Fișierul GLB W700 se compară cu STEP după transformare, toleranță 0,02 mm pe limite și 0,3% pe volumele discretizate.

Față de baza păstrată, fiecare dintre cele **21.888 de perechi pe format** se verifică prin limite în X, s și H ale geometriei transformate. Toate sunt separate pe cel puțin o axă, cu excepția celor două contacte punte–stâlp la toleranță numerică 0,001 mm. Anvelopa de service, fără punte sau M6, păstrează minimum 4 mm până la piesele moștenite, în ipoteza susținerii descrise. Nu se reverifică perechi vechi între ele, cursele mecanismelor aval sau coliziuni cu alte modificări I1. Pozițiile sunt nominale, fără toleranțe de fabricație; contactul sub greutate se tratează separat la §3. **Documentație de studiu, nu acord de fabricație, achiziție sau exploatare.**
