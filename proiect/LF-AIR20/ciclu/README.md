# C380 · evacuare directă și ocuparea benzilor

Studiu în mm, s și mm/s pentru [cerințele din 18 decembrie](../../../AUDIT_C380_OEM_TRANSMISII_MESE_BOM_2026-12-18.md). Am folosit [presoarele scurte](../aval/Brate.csv) cu tamburi Ø63, [șorțul 50 retras și coborât](../aval/Iesire_50.md) și [reglajele compacte](../Reglaje_compact.csv). Calculele presupun un articol deja pliat longitudinal, capturare la F1, viteze sincronizate la contact și urmărirea traiectoriei impuse. Nu sunt probe cu material, program de automatizare sau permisiune de pornire.

## Decizii de traseu

| Prosop | Ghidaje la h5 | Pachet ideal în treimi egale | Secvență de studiu |
|---|---:|---:|---|
| 500 × 900 | 156,67 | 166,67 × 450 | F1 o dată. 34 blocat geometric în 49, sens −Y către 31A, 31B, 50. |
| 700 × 1400 | 223,33 | 233,33 × 350 | F1, 34 în 47 spre +Y, 350 mm pe 34, apoi indexare, inversare −Y cu J40, 31A, 31B și 50. |

Dimensiunile ideale nu includ tivul, grosimea la întoarcere sau abaterea de centrare. [Șabloanele](../SABLOANE_REGLAJ.md) au o corecție de 10 mm la h5. Măsoară lățimea rezultată înainte de a fixa rețeta.

**500 × 900.** Din canalul F1 la Y2479,03 Z570, pliul cade pe ramura 34 care se mișcă deja către ieșire. Se folosește fizic porțiunea de evacuare a lui 34. Nu există deviere spre 32, cursă 47 → 49, inversare, a doua pliere sau impuls J40. Comanda lor se inhibă pentru tot ciclul. Nu am introdus o trecere pasivă prin F2 sau o masă intermediară. Un stivuitor separat nu este modelat.

- La grosimea de 15 mm, distanța verticală la fibra mediană de pe 34 este 118,94 mm. Canalul de la Z885 măsoară 316,39 mm. Când frontul ajunge pe 34, rămân 450 − 316,39 − 118,94 = **14,67 mm** deasupra intrării în canal. Aceasta este rezerva teoretică înainte ca întreaga piesă să fi intrat în canal. Pliul trebuie să se îndrepte spre −Y, fără a se răsuci spre 32.
- La 198,43 mm de la aterizare, 31A trebuie să fi preluat materialul. Mai rămân circa **132,63 mm** înaintea ieșirii inferioare F1. La grosime ipotetică de 24 mm rămân 132,03 mm. Acoperirea permite predarea activă. Nu demonstrează aderența și nici ridicarea rolei de la tiv.
- La ieșire, după trecerea frontului peste capătul 50, teoretic rămân 220,40 mm pe 34. După desprinderea cozii de 34, viteza pe tablă devine necunoscută. Panta 52/190 cere μ static sub aproximativ 0,274 pentru pornire gravitațională a unui corp rigid aflat în repaus. Verifică separat tivul și scamele.

**700 × 1400.** În 47, la grosimea de 20 mm, căderea este 58,76 mm. Linia presată de 32 apare la 298,36 mm după contactul cu 34. Frontul depășește această linie cu 51,64 mm la atingerea pragului de 350. La 24 mm depășirea este 51,01 mm. Indexarea trece prin 104, 103, 102, 101 și 49. La lungime constantă pe 34, distanța de alimentat suplimentar din F1 este de 57,91 mm. La front staționar în Y rezultă 54,69 mm din [calculul geometric](../aval/Indexare.csv). Compensarea trebuie corelată cu poziția reală 35, lungimea de material și cursa 37. **Nu introduce o corecție fixă din timp.** La dublare, rezerva minimă a lungimii între contactele succesive este 18,49 mm la 40 mm și 18,26 mm la 48 mm. Pachetul trebuie să treacă prin ambele module 31. Rezerva la frontul ieșit de pe 50 este 120,40 mm. Testul cu pachet majorat nu dovedește trecerea prin lama sau buzele F1.

[36 secțiuni pe 34](Pozitii34.csv) acoperă nouă poziții discrete pentru fiecare format și două grosimi. Pozițiile etichetate „interzis” sunt numai comparații. [82 de poziții pe X](Amprente.csv) acoperă −20…+20 în pași de 1. La formatul mic, W500, lățimile minime comune la 19–21, 19–20 și 34–31 sunt 82,67 / 117,33 / 108,67. O cută fără pierdere de transport se consemnează separat de lipsa capturii, blocaj sau pliu lipsă.

## Frânare, senzori și ocupare

Pentru proces, am folosit d = v × latență + v² / (2a), a = 800 mm/s². [Tabelul complet](Ocupare.csv) are 48 de combinații la 20, 40 și 80 ms. În tabelul de mai jos latența este 40 ms. Pragurile 34 se măsoară de la contactul pe 34 în 47. Marja este 309,512 − distanța martorului − d. Valori negative înseamnă că oprirea ar depăși tangenta folosită de [calculul PLC](../plc_compact.py).

| Viteză m/min | Oprire | Marjă la 260 | Marjă la 80 | Prag de frânare 34 | Durată mic / mare, s | Ritm mic / mare, buc/h |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 24,03 | 25,48 | 205,48 | 325,97 | 35,00 / 38,51 | 103 / 93 |
| 20 | 82,78 | −33,27 | 146,73 | 267,22 | 18,97 / 21,36 | 190 / 169 |
| 30 | 176,25 | −126,74 | 53,26 | 173,75 | 14,04 / 16,20 | 256 / 222 |
| 40 | 304,44 | −254,93 | −74,93 | 45,56 | 11,89 / 14,03 | 303 / 257 |

Acestea sunt scenarii chiar și unde marja este negativă. Calculul la 80 mm este o propunere pentru studiu până la 30 m/min. Nu am modificat pragul activ de 260 mm. Pentru cele două formate, în grila anterioară de corecții și alunecare, martorul Y1713 ar trece pe liber în maximum 0 / 14,68 mm de avans după captură. Dacă trece înainte de captură trebuie memorată tranziția ocupat → liber. Fără confirmare validă, blochează avansul și evaluează separat oprirea de siguranță.

- Rezervă traseul la frontul Y−700. Urmărește transferul 28–A cu encoder pe fiecare grup și confirmă coada. Pornește A și B împreună spre spate. La poziționare, B inversează către fantă, A continuă predarea, lama intră și revine. Supraveghează diferența de avans integrată pe A/B/34 la transfer. Nu elibera altă piesă în timpul inversării.
- Pentru 34 cere confirmarea poziției blocate și a sensului înaintea predării. În 47, la 20–40 m/min, pragul de frânare este **înainte de 32**. Măsurarea trebuie începută la predare, cu senzor pe front și encoder pe 34. Confirmă că 32 preia în timpul decelerării. Urmărește deplasarea transversală a frontului și presiunea, apoi impune indexare terminată, repliere cu J40 permisă o singură dată și confirmarea noii direcții.
- Amplasamente de studiu pentru ochii de detecție, fără prelucrarea actuală a tablei. 34 are un gol de 14 mm centrat la X747, iar la 31/32 golul vecin este X730…750. O rază verticală la X745 are numai 5 mm până la o margine nominală. Verifică deriva, golul din pat și vizibilitatea inclusiv cu brațele ridicate. Pentru o pereche plasată cu 20 mm mai departe pe ramura +Y, scade acei 20 mm din pragul tabelat. La ieșire, confirmă frontul și coada cu fasciculul sub capătul Y1449,47 al șorțului și verifică stivuitorul liber. Dacă lipsește o tranziție sau apar două fronturi, blochează alimentarea. Senzorii sunt cerințe de integrare, fără model comercial aprobat.
- [59 de încercări de defect](Evenimente.csv) acoperă evenimente absente, dublate, interzise și confirmarea tardivă 49. Sunt verificări de completitudine și de precedență parțială fără I/O, timeout real sau comandă de securitate.

**Timpul teoretic** folosește deplasări pornire–oprire pentru distanța R17–LF, relansarea LF–F1 și traseul de ieșire. Pentru produsul mare se mai adaugă cursa prin F1 până la 350 mm de avans pe 34. Pentru distanța D, T = D/v + v/a dacă D ≥ v²/a, altfel 2√(D/a). Ferestrele LF însumează 0,61 s din [Timpi](../control/secventa.py). Ipotezele sunt 0,25 s pentru captură, 0,65 s suplimentare la indexare și 0,20 s pentru confirmarea finală. Corecția de lungime la indexare încape cinematic în 0,65 s la accelerația presupusă. Modelul atribuie convențional viteza transportorului inclusiv cozii pe șorț. Nu include încărcarea operatorului, timpii reali de revenire sau reinițializarea 35 între produse mari. Staționările reale se măsoară.

**Ținta de 600–800 buc/h rămâne incompatibilă cu secvența analizată.** La 40 m/min, doar avansul din Y−700 până la LF, apoi la F1 și transportul unei jumătăți de lungime la pliere, la viteză constantă, solicită 6,07 / 6,83 s pe piesă. Chiar fără timpi auxiliari și fără evacuare, plafonul pentru această rezervare exclusivă este 593 / 527 buc/h. Creșterea capacității ar necesita altă gestiune a ocupării sau altă arhitectură și reverificarea distanțelor de oprire. Nu autoriza suprapunerea articolelor pe A după acest calcul.

**Lungime.** [Comparația](Lungime.csv) folosește gabaritul din [model](../ansamblu/C380_700.json). În geometria actuală, proiecția de la marginea mesei Y−1050 la frontul W700 centrat pe F1 ajunge singură la 4202,8 mm, fără capăt de bandă, motor și rezervă. Reorientarea motorului din spate singură nu asigură 4 m. Pentru 3,5–3,7 m analiza trebuie să includă poziția mesei, a șabloanelor și fantei, eliberarea cozii și o geometrie nouă pentru B.

## Verificări la primul exemplar

După închiderea riscurilor, protecțiilor, interblocărilor și verificarea opririi și izolării energiilor conform [planului de probe](../control/PLAN_TESTE.md), califică separat LF, F1, 34 în 49 și F2 în 47 → 49. Măsoară vitezele și distanțele reale de oprire, filmând marcajele mediane și tivurile. La W500 urmărește căderea, prima prindere, lipsa comenzii J40 și orientarea pliului spre ieșire. La W700 urmărește preluarea la 32, poziția mediană în timpul indexării și rostul de trecere cu 12 straturi. Măsoară forța de tragere și temperatura cu paturile instalate. Un blocaj, o protecție nefuncțională, o comandă neprevăzută ori un pliu lipsă impun oprirea încercării și remediere.

Pentru integrare, după măsurarea întârzierilor și alegerea unei viteze admisibile, propun 100 de cicluri pe format, câte 50 la 500 și 600 g/m². În fiecare lot de 50, folosește 20 centrate și câte 15 la fiecare abatere ±20 mm. Înregistrează numărul de pliuri, sensurile, distanța între capete, durata între fronturi succesive, blocajele, cutele și intervențiile. Toleranța estetică se stabilește separat. Anduranța vine după calificarea acestor serii și a ciclului termic, cu limitele componentelor alese. Nicio probă fizică nu a fost efectuată.

Reproducere din rădăcina Git cu Python, Shapely 2 și sursele de geometrie aval. Rulează `python -B proiect/LF-AIR20/ciclu/ciclu.py --check` pentru comparația CSV. Omiterea opțiunii regenerează tabelele.
