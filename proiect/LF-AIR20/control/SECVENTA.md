# LF-AIR20 · Secvența de proces

**Studiu offline, fără ieșiri electrice sau pneumatice.** [Modelul](secventa.py) simulează un apel ciclic al controlerului. [Scenariile](test_secventa.py) furnizează măsurări sintetice. Un rezultat pozitiv verifică ordinea comenzilor în aceste condiții. Formarea pliului și protecția persoanelor rămân de demonstrat separat.

Din rădăcina depozitului, cu Python 3.10+ fără pachete externe, se pot rula regresia și regenerarea [cronogramei](cronograma.csv).

```powershell
python -B proiect/LF-AIR20/control/test_secventa.py -v
python -B proiect/LF-AIR20/control/test_secventa.py --csv
```

În CSV apare câte un rând la schimbarea comenzii. Coloana `oprita` reprezintă măsurarea dinaintea comenzii `banda`. Encoderul în mm este cumulativ pe cele șase articole. Primul front devine reperul fiecărui articol.

## Contractul pentru o singură piesă în LF

Pentru început se lucrează pe loturi. Lotul mixt din simulare presupune schimbarea fizică a reglajului și reconfirmarea lui în gol. Nu există comandă de mișcare a țevilor, de repoziționare a benzilor sau de lamă LF.

| Faza | Intrări și decizie | Comandă |
|---|---|---|
| BLOCAT | La inițializare și după defect. RESET separat cere permis extern, aer stabil, zonă goală, oprire confirmată și lipsa jeturilor | Totul inactiv, inclusiv după RESET |
| GOL | SELECT în gol și cu banda oprită. START ulterior cere rețeta, clasa de grosime, ambele poziții X confirmate, șabloanele blocate și rezervarea aval | Permite admisia unui singur articol |
| ADMISIE, AVANS | La frontul de intrare Y=0 se memorează encoderul. La coadă se calculează lungimea. O a doua intrare blochează ciclul | Cere avans până la pragul de frânare |
| FRANARE | Se verifică oprirea și encoderul staționar, frontul și coada măsurate independent, formatul, acoperirea aripilor, poziția și rotația | Retrage cererea de mișcare pentru ambele formate |
| S, PAUZA | Pe tot intervalul se verifică poziția și oprirea. În pauză se solicită confirmarea primului pliu | Numai S500 sau S700, apoi toate închise |
| D, VERIFICARE | Primul pliu trebuie să rămână format inclusiv după al doilea jet. Se cer confirmări noi pentru pachet, gabarit și extragere liberă | Numai D500 sau D700, apoi toate închise |
| EVACUARE | Niciun jet măsurat. Rezervarea aval pentru piesa curentă se menține. Senzorul de ieșire trebuie să treacă liber → ocupat → liber, cu drum compatibil la ambele muchii | Cerere de relansare. Rampa de viteză rămâne de calificat |
| ELIBERARE | LF gol, intrare și ieșire libere, confirmări de pliu șterse, bandă oprită | Se contorizează articolul și se revine în GOL. Următorul START este separat |

Un instantaneu `Citire` grupează semnalele. `aval_liber` înseamnă disponibil și rezervat pentru acest articol, inclusiv la predare. O celulă ocupată chiar de articolul predat nu poate furniza singură această informație. `al_doilea` este detecția independentă a următorului articol în zona interzisă. Dacă două textile se suprapun fără a produce front distinct, este necesară validarea reală a detecției lor. La lipsa rezervării, pierdere de energie semnalată, blocaj, măsurări incompatibile sau timp depășit, comenzile se anulează în model, iar rețeta se șterge. Revenirea semnalului nu reia ciclul.

## Parametri de regresie

Din [R39](../../R39/Retete.csv) se citesc W, L, h, g și se verifică Y. Pentru h=3/5/8 mm se calculează X stânga/dreapta = 700 ∓ g/2 mm. Deschiderea g se poate schimba printr-o rețetă nouă după probe. Dimensiunea finită și toleranța gabaritului cer acceptare separată.

| W × L în mm | g în mm, în ordinea h | Coada și frontul Y | Câmp ipotetic Y | Valve |
|---|---|---|---|---|
| 500 × 900 | 158,667 / 156,667 / 152,667 | 320 și 1220 | 280…1260 | S500, D500 |
| 700 × 1400 | 225,333 / 223,333 / 219,333 | 70 și 1470 | 30…1510 | S700, D700 |

Toate valorile următoare sunt ipoteze **E**, exclusiv pentru verificări numerice.

- Un pas are 10 ms. Timpul maxim pe stare activă este 5 s, redus la 0,5 s la frânare și eliberare. Pasul encoderului este de cel mult 20 mm. Pragul de frânare precede frontul țintă cu 20 mm. Senzorul de ieșire fictiv este la Y=2530 mm cu fereastră ±20 mm, după șablonul care se termină la 1798 și după tangenta extremă a benzii la 2491,04 mm. Este un reper virtual pe receptor. Se cere confirmare independentă a preluării active de la Y=2440,64 până la ieșirea cozii. Integrarea senzorului cu F1 rămâne deschisă.
- Se testează toleranțe de ±0,25 mm la fiecare șablon, ±5 mm la dimensiunile textile, ±10 mm la centrul Y=770 și ±2 mm între encoder și fiecare muchie observată. În X, ambele linii de pliu trebuie să rămână sub articol, iar aripile să fie în câmp. Abaterea ±20 mm singură nu respinge articolul. Verificarea geometrică dreptunghiulară nu poate confirma capturarea.
- Un tren are durata `N × ON + (N−1) × OFF`. În exemplu ON=40 ms și OFF=20 ms. Stânga are trei impulsuri în 160 ms, pauza între aripi este 150 ms (scenariu inspirat de Foltex AT230, [registru](../REGISTRU_SURSE.md)), dreapta are patru impulsuri în 220 ms, urmate de 80 ms de așezare. Timpul cumulat cu comandă deschisă este de 280 ms. Aceste valori nu constituie reglaje OEM sau o predicție de consum.
- Se cere și confirmarea independentă `presiune_rest_ok` înainte de trecerea la aripa opusă și înainte de avans. Pragul și latența se stabilesc experimental. Se compară jeturile măsurate cu comanda precedentă la fiecare pas. Întârzierea exactă de un pas este o simplificare. De măsurat deschiderea, închiderea, presiunea reziduală și separarea reală a jeturilor. Un semnal de comandă nu demonstrează plierea. Confirmările de poziție și calitate rămân intrări sintetice până la calificarea metodei de măsură.

## Separarea funcțiilor

**Procesul** solicită avansul și una dintre cele patru valve. Poate semnala un defect. Nu comandă funcțiile de protecție. **Protecția externă** furnizează numai `permis_extern` către model. Proiectarea, analiza de risc și validarea opririi de urgență, interblocării apărătorilor, prevenirii repornirii și controlului energiilor sunt independente. Ieșirile software nule nu demonstrează oprirea, izolarea sau lipsa aerului captiv. Deblocarea fizică cere o procedură validată de izolare, prevenire a reconectării și disipare verificată a energiei. [HSE, „Maintenance of work equipment”, secțiunea „Isolate plant and machinery”](https://www.hse.gov.uk/work-equipment-machinery/maintenance.htm)

**Interfața aval** rămâne separată. Pentru F1→F2, funcția `predare_activa` verifică la fiecare eșantion de contact că ambele transporturi sunt antrenate și că vitezele liniare efective, proiectate în sensul transferului, sunt pozitive și coincid în toleranța declarată. O rolă antrenată pasiv de articol nu satisface contractul. Verificarea reală trebuie să acopere întreg contactul, inclusiv accelerația, și să măsoare alunecarea. O turație de motor identică nu certifică viteza periferică. `contact_sincron` integrează și suma |v₁−v₂| Δt în mm la pas uniform. Respinge secvența goală, abaterile instantanee și deriva cumulată peste limitele furnizate. Nicio comandă către F1/F2. Transportul comun LF–F1 rămâne condiționat de verificarea opririlor și a rezervării aval.
