# LFM-C · montajul ghidajelor LiMo pe C380-M

**Rezultat: cele patru blocuri se montează direct sub sănii. Nu se adaugă cale între bloc și placă.** Am ridicat sania cu 5 mm și am mărit numai distanțierul cartușului de la 35 la 40 mm. Cureaua, poziția de atac și vârfurile șabloanelor rămân pe cotele de bază. Studiu de integrare în reperul I1, distinct de [utilajul compact K36](../Contract.md). Nu se autorizează comanda, execuția sau pornirea.

[W500 STEP](LFM_500.step) · [W700 STEP](LFM_700.step) · [Secțiuni A3](Sectiuni.svg) · [BOM, 47 poziții](BOM.csv) · [141 repere](piese.csv) · [Cote și volume W700](Repere.csv) · [Rezultate](Verificari.json) · [Ansamblu W700 cu E50](../Integrare/README.md)

![A–A: bloc–placă, B–B: șină–traversă. Secțiuni reale din STEP W500.](Sectiuni.svg)

## Ce se cere furnizorului

- **LiMo Bearing**: două șine HGR15, fiecare cu două blocuri **HGH15CA** potrivite șinei. Cerem L280, capete 20/20, fără placare, preîncărcare ușoară **Z0 explicit**, nu ZA implicită. Configurarea lungimii, capetelor și preîncărcării este prevăzută de [LiMo](https://limobearing.com/hgh15ca-hgw15cc-precision-linear-bearing). Cerem confirmare pentru setul pereche, inclusiv orientarea gresoarelor. Nu este o selecție HIWIN și nu s-a atribuit un cod neverificat variantei 2/280.
- [Modelul original](OEM/LiMo_HGH15CA.step) este al [LiMo Bearing](https://limobearing.com/3d-step-files); `HGH15CA1R500Z0C` identifică sursa de 500 cu **un** bloc, nu ansamblul propus. Păstrați [atribuirea și licența](OEM/README.md) la redistribuire. LiMo nu avizează proiectul.
- La ofertă cerem desenul variantei exacte, toleranțele de înălțime și paralelism ale celor două șine, momentul admis în toate axele, rigiditatea, sarcinile, jocul, rezistența la deplasare, lungimea filetată utilă, condițiile de strângere și ungerea. **Ø3,30 × 5 indică gaura cilindrică măsurată, nu 5 mm de filet eficace garantați.**

## Geometrie și prinderi

Toate cotele sunt în mm. X este transversal, `t = s + 408` în sensul benzii A, H normal pe bandă, nu Z global. Reperul, cartușul și acționarea provin din [LFM-C I1](../../I1/LFM/lfm.py). [Generatorul I2](model_i2.py) folosește direct cele două solide din STEP-ul LiMo. Distanța originală între bloc și șină este **0**, fără intersecție volumică detectată. Acesta este contactul modelului furnizorului, nu o măsură a preîncărcării.

| Interfață | Montaj I2 și control geometric |
|---|---|
| Șine | Doar tronsonul Y110…390 din profilul original, X560…840 după rotație. Axe t = −57 și +57, pas transversal 114. Câte cinci găuri la X580, 640, 700, 760 și 820. Bază H80 pe traversă H68…80. |
| Blocuri | Poziționare după centrul celor patru găuri, X0/Y70,701 în sursă, **nu** după mijlocul gabaritului de 69,562 cu gresor. Blocul drept este rotit, nu oglindit. Lățime 34, H84,3…108. Șina se termină la H95. |
| Sănii | 74 × 192 × 10 la H108…118. Distanțier 40 × 60 × 40 la H68…108. Fălci scurtate la 44, bază H118, sus H162. Geometria dinților și axele laterale H124/155 nu s-au deplasat. Cureaua la H132…147 are 14 până la placă, câte 0,75 până la flanșe. |
| Semnalizare și oprire | Soclu de riglă 23, cititor H105…118, țintă H105…108. Joc cititor–riglă și țintă–reper: câte 1. Opritoare Ø14 × 40 până la H120, pe toată înălțimea saniei. La oprire sania atinge bucșa, nu șurubul; minim până la capul lui 2,828. |

**Bilanț nominal:** pătrundere = lungimea sub cap minus pachetul strâns. Rezerva se măsoară până la fundul cilindric sau fața de ieșire, fără conul de burghiu. Valorile de mai jos corespund axelor și cotelor recitite din ambele STEP-uri în [verificare.py](verificare.py).

| Fixare | Cantitate | Șurub | Pachet strâns | Pătrundere | Rezervă |
|---|---:|---|---:|---:|---:|
| Șină → traversă | 10 | M4×16 | 9,7 | 6,3 | 3,7 |
| Sanie → bloc | 16 | M4×8 | 4 | 4 | 1 |
| Sanie și distanțier → cartuș | 4 | M6×60 | 10 + 40 | 10 | 8 |
| Falcă și șaibă → sanie | 8 | M4×55 | 44 + 2 | 9 | 1 până la ieșire |
| Opritor → traversă | 4 | M6×50 | 40 | 10 | 1 |

Placa are treceri Ø4,5 cu lamaj Ø8 adânc de 6; capul Ø7 × 4 stă la 2 sub față. Cu 4 material sub cap, un M4×12 ar pătrunde 8 în loc de 4 și ar depăși fundul cilindric cu 3. Păstrând M4×60 la fălci, șurubul ar ieși cu 4 sub placă; de aceea l-am redus la 55. Pentru bucșele de oprire am trecut de la M6×45 la M6×50 pentru a păstra pătrunderea de 10.

La M4×8, segmentul din bloc este reprezentat convențional la Ø3,30 pentru a respecta fișierul LiMo. Tija liberă este Ø4. **Nu se strunjește tija.** La filetele proprii, diametrele sunt nominale, fără spirală. Joc radial la trecere: 0,25 la M4, 0,30 la M6. Nu sunt selectate clasele de șurub, toleranțele, materialele finale sau cuplurile; confirmați inclusiv disponibilitatea lungimilor și pătrunderea după teșiri și toleranțe.

## Ordinea de montaj și ungerea

1. Pe banc izolat și cu blocurile asigurate conform instrucțiunilor furnizorului, montați șinele înaintea săniilor. **Dopurile apar solidare cu șina în STEP-ul LiMo.** Prin axa fiecărei găuri se măsoară discul H94,49…94,99. Sub dop rămân 0,79 până la capul șurubului la H93,70. Introduceți fiecare șurub **înainte** de instalarea dopului, apoi verificați la nivel să nu iasă în calea blocului. Nu presupuneți că retragerea CAD de 0,01 acoperă variațiile reale. Testul nu decupează dopul: verifică cele două porțiuni libere, poziția discului și Ø7,5 față de sonda Ø7,2.
2. Așezați blocurile cu gresoarele spre exterior. Montați săniile și toate cele 16 șuruburi **înaintea curelei și fălcilor**. La ambele lățimi rămân accesibile axial numai cele opt pe șina t = −57; pe t = +57 interferează cureaua sau clemele. Cele patru fixări de cartuș, cele opt de fază și cele patru tije ale opritoarelor au acces de sus în modelul LFM montat. [Rezultatele](Verificari.json) listează obstacolele pentru sonde Ø7,2/10,2 pe 75 deasupra capului. Nu s-au modelat mâna, cheile reale sau cablajul.
3. La cartuș, două tije provizorii Ø5 pe fiecare sanie, la Xc + 11 și t = ±21, trec de sus prin placă și distanțier până în bloc. În bloc prima gaură este rotundă, a doua este o fantă 5,02 × 6,02. Joc radial minim măsurat: **0,01** la toate patru. Sunt scule de aliniere, nu indexuri. Scoateți-le după fixarea cartușului și controlați separat vârfurile.
4. Pentru gresare, sonde axiale Ø8 × 20 ajung în fața tuturor celor patru porturi. Pe t = −57 este liberă și lungimea 150. Pe t = +57 aceasta întâlnește piedestalul la stânga și grupul întinzător la dreapta. La W500 rămâne liber lateral un volum de 35 × 100 × 8 pe fiecare parte la H96,05…104,05 pentru o sondă cotită. Verificați cu racordul real; testul nu confirmă cuplarea sau etanșarea.

**Scoaterea cartușului:** cu ansamblul izolat și susținut independent, după extragerea M6 și cu distanțierul reținut separat, traseul rigid H−1, t+215, H+110 păstrează 1 sub traversă la translație, 15 după traversă la ridicare și minimum 4 față de baza C380-M. Verificare prin învelișuri geometrice, nu probă fizică; nu include sculele, deformarea din greutatea proprie sau E50.

## Mișcare, origini și vârfuri

Legile rămân `g = W/3 − 10`, `Xs = 700 − (g/2 − 20)`, `Xd = 700 + (g/2 − 20)`. Reglajul motorizat se face numai în gol și cu transportul oprit. Mișcarea rămâne inhibată până la proba fizică de trecere peste rosturi. Nu există ridicător sau indexare manuală. Se păstrează [interfața](interfata.json) și [logica de frânare și control I1](../../I1/Control/Latime.md), fără comenzi electrice reale.

| Caz | X stânga | X dreapta | g exterior | Între fețe | Sprijin proiectat pe benzi |
|---|---:|---:|---:|---:|---:|
| W500 × 900 | 641,667 | 758,333 | 156,667 | 76,667 | 34 din 40 |
| W600, numai origine în gol | 625 | 775 | 190 | 110 | 38 din 40 |
| W700 × 1400 | 608,333 | 791,667 | 223,333 | 143,333 | 34 din 40 |

- **Poziții:** 33,333 cursă pe parte; centrul rămâne X700. În modelul rigid, cititorul, centrul feței de intrare la t−100 și centrul feței terminale la t2086 au același X. La t2083, talpa liberă este la H5; pe fața finală rotunjită centrul este la H6,25. Pentru W600 s-au translatat grupurile rigide din STEP până la reperele de zero; nu s-a generat angrenarea dinților în poziția intermediară.
- **Limite:** repere S606,8/643,2 și D756,8/793,2. Oprire mecanică la centre S605/645 și D755/795. De la poziția de lucru extremă rămân 3,333 până la opritor, dar de la semnal doar 1,8. Se cere măsurarea opririi reale și a toleranțelor. Zero se caută la trecere, nu prin lovire.
- **Cursă:** secțiunea neperforată din șină a fost extrudată pe 280 pentru a controla profilul continuu. Înlocuind capetele șuruburilor pentru test cu o prismă plină de lățime 7 până la H93,7, distanța conservatoare la bloc este 1,27. Până la extremitățile șinelor rămân cel puțin 7,810 cu gresorul inclus, între plăci 36, iar în fereastra traversei 4. Față de C380-M: 162.432 comparații de cutii în X/t/H, singurele contacte fiind cele două reazeme ale traversei. Sprijinul pe benzile reale variază între 34 și 40, verificat și la W540, 576, 588 și 624. Aceasta este proiecție, nu contact textil în sarcină.
- **Poziții complete:** pentru fiecare STEP, 141 solide valide, 9.870 perechi filtrate prin cutii, 276 intersecții exacte încercate la W700 și 272 la W500. Rezultat în ambele poziții: 226 contacte, nicio suprapunere de la 0,0001 mm³, nicio piesă izolată. Controlul independent `inspect interference` a confirmat aceeași rețea de 226 de contacte la ambele lățimi. Toate piesele au o cale de contact până la traversă. Fiecare bloc LiMo atinge exact o șină, o sanie și patru șuruburi. Contactul nu dovedește rezistența îmbinărilor.
- **Curea:** atinge cele două roți și cele patru fălci. Pasul 5 și cele 20 de canale dau 100 pe tură de ieșire, deci 120° între formate. Cu 0,05 pe pas întreg se obțin 667 pași și o abatere de rotunjire de +0,0167 pe parte pe cursa completă. Nu este demonstrată angrenarea continuă sub sarcină.
- **Probă la vârf:** de la cititorul la t−110 până la t2086 sunt 2.196 mm. O eroare de orientare de 0,1 mrad adaugă aproximativ `2196 × 0,0001 = 0,220 mm`, aproape toată toleranța propusă de ±0,25 pe parte. Se măsoară ambele vârfuri în ambele sensuri, după reblocarea frânei. Forța de pornire, deformarea, planeitatea și paralelismul se verifică separat. Nici trecerea tijelor, nici citirea săniilor nu validează orientarea la capăt.

Motorul, frâna, reductorul, rulmenții, senzorii, cureaua și roțile rămân ipoteze sau geometrii simplificate conform [BOM](BOM.csv). [Studiul motorului](../Antrenare/README.md) și [varianta de palier](../Palier/README.md) nu sunt montate aici. `make(w, drive=…, idler=…, pulley=…)` acceptă funcții alternative în X/t/H, înainte de transformarea globală. Orice schimbare cere alt bilanț de piese și revalidare.

## Reproducere

Din rădăcina proiectului, păstrând I1 și baza C380-M. Python 3.13, build123d 0.13.0, trimesh 5.2.5, NumPy 2.5.5, fără `-O`. Pentru verificare fără scriere rulați numai `python -B "$p/verificare.py" --check` după definirea lui `p`.

```sh
p=proiect/LF-AIR20/I2/LFM
python -B "$p/nomenclator.py"
python -B "$p/model_i2.py"
python -B "$p/verificare.py"
python -B "$p/sectiuni.py"
python -B "$p/../Integrare/ansamblu.py"
```
