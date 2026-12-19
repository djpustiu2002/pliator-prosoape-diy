# C380-I1 · Reglaj motorizat și controlul unui singur articol

[LFM-C: reglajul pe curea](Latime.md) · [Secvența de reglaj](Reglaj_LFM.csv) · [Contract JSON](interfata.json)

[Hartă I/O și verificări](Semnale.md) · [I/O CSV](I_O.csv) · [Automat](automat.py) · [Repere](repere.py) · [Banc sintetic](banc.py) · [Teste](test_control.py) · [Trasa W500](Trasa_W500.csv) · [Trasa W700](Trasa_W700.csv)

**Model logic offline, fără conexiuni la utilaj.** O singură rezervare acoperă traseul de la admisie până la confirmarea cozii în aval, oprire și verificarea zonei goale. Nu sunt permise două articole pe traseu. Când lipsește o confirmare, automatul așteaptă numai în fereastra prevăzută, apoi blochează ciclul. Nu numără o piesă pe baza timpului scurs.

**Lățimea se comandă numai prin LFM-C pe curea**, în gol. `RESET → SELECT → START` este respins chiar dacă pozițiile citite sunt perfecte. După `RESET` se cer `ZERO`, apoi `WIDTH` cu lățimea măsurată, ambele cu confirmări externe noi. Numai după acestea se pot cere `SELECT` pentru același format și `START`. [Supraveghetorul](latime.py) verifică ținerea poziției la fiecare scanare, inclusiv după admitere. W600 este numai probă de reglaj. Varianta manuală LF rămâne istorică, iar F12 nu are ieșire de comandă.

Modelul folosește [C380-M cu mese](../../mese/README.md), cele două tuburi fixe DUO la X498 și X902, A comun LF/19, B reversibil separat, lama transversală F1 și [evacuarea independentă E50](../E50/interfata.json). **Nu modifică și nu apelează [controlul LF separat](../../control/SECVENTA.md)** cu centrul Y770, patru ramuri de suflare și predare virtuală la Y2530. În I1 centrul LF este Y650, iar F1 preia articolul de pe aceleași benzi.

| Lot | Pregătire mecanică de referință | Traseu logic | Pachet ideal, fără tiv |
|---|---|---|---|
| W500, 500 × 900 | B −12; 35 blocat în 49 | LF → F1 → 34 direct −Y → 31A → 31B → E50. Interzise 32, cursa 35, sensul +Y al lui 34 și J40. | ≈167 × 450 mm |
| W700, 700 × 1400 | B 0; 35 blocat în 47 | LF → F1 → 34 +Y → 32 → oprire → indexare 35 → 49 blocat → inversare −Y și o singură comandă J40 → 31A → 31B → E50 | ≈233 × 350 mm |

W500 necesită totuși inversarea **lui B** pentru F1. Pozițiile respective sunt [ipoteze geometrice C380](../../aval/Traseu.csv), nu o selecție validată a rostului. Referința h5 și pachetele de calcul t6 = 15 / 20 mm nu se deduc din gramajul de 500 ori 600 g/m². **`lot_ok` este o condiție externă, injectată numai în simulare.** [Studiul de proces I1](../Proces/README.md) arată de ce această distincție contează: la W500 cu B −12 și trei straturi de 7,5 mm, marja brută spre banda 20 este −1,47 mm. Nici ipoteza rigidă la W700 nu dovedește prinderea după retragerea lamei. Un lot necalificat nu primește acord; varianta B −7 nu este o rețetă disponibilă. Alte lungimi, inclusiv 1800, nu au rețetă. Reglajul fizic al lui B și readucerea din 49 în 47 între articole mari sunt externe, numai în gol. Nu se simulează un stivuitor.

## Reproducere

Din rădăcina Git, Python 3.10+ cu biblioteca standard. Primele două comenzi nu rescriu datele; ultima regenerează cele trei trase, harta I/O și `interfata.json` în acest director. Sunt necesare fișierele sursă din proiect, inclusiv tabelele I1/Proces, interfața I1/E50 și [interfața mecanică](../LFM/interfata.json) cu [ansamblul W700](../LFM/overlay.glb). `--check` confruntă și 14 cote X ale anvelopelor GLB.

```sh
python -B proiect/LF-AIR20/I1/Control/test_control.py -v
python -B proiect/LF-AIR20/I1/Control/banc.py --check
python -B proiect/LF-AIR20/I1/Control/banc.py
```

Rezultatele de referință se citesc în timp **virtual** de la prima scanare, în ms. `RESET` este la 0, `ZERO` la 10, `WIDTH` la 5010, `SELECT` la 9510 și `START` la **9520 ms**. Ultima coloană scade acest reper. Cu pregătirea de la zero, primul articol ajunge în `GOL` la **49,36 s**, respectiv **53,02 s**. Un schimb direct W500 → W700 cu referința păstrată durează separat **7,82 s** în [testul în gol](Reglaj_LFM.csv). Coada este muchia de eliberare, nu ultimul eșantion acoperit.

| Trasă | Scanări / rânduri CSV | E50 Y1520 front / coadă | E50 Y1100 front / coadă | Aval Y950 front / coadă | START → GOL |
|---|---:|---:|---:|---:|---:|
| [W500](Trasa_W500.csv) | 4937 / 326 | 42540 / 45350 | 45160 / 47980 | 46100 / 48910 | 39,84 s |
| [W700](Trasa_W700.csv) | 5303 / 418 | 46820 / 49010 | 49440 / 51630 | 50380 / 52570 | 43,50 s |

Numai la W500, frontul trece de Y1100 **înainte** să se elibereze Y1520: distanța de 420 mm este mai mică decât pachetul de 450 mm, dar mai mare decât cel de 350 mm. Automatul tratează fiecare fascicul separat. Un nivel liber inițial nu poate ține locul trecerii cozii. Timpul este comparabil, nu identic cu [modelul analitic de ritm](../Proces/ritm.csv): aici se includ apropierea virtuală până la R17, eșantionarea pozițiilor, rampele și confirmările discrete. În durata START → GOL nu intră operatorul, revenirea 35, schimbul de lot sau incidentele. **Nu rezultă o cadență de producție sau atingerea țintei de 600–800 buc/h.**

CSV de proces: separator `;`, punct zecimal, UTF-8 cu BOM. Se păstrează schimbările stării, cererilor, poziției 35 și semnalelor enumerate, plus un reper la fiecare 200 ms; nu se comprimă calculul. La același timp se văd măsurătorile intervalului încheiat și cererea pentru intervalul următor. `W_HMI` este parametrul WIDTH sau SELECT, `W_tinta` indică destinația finală, iar `W_validat` desemnează numai lățimea confirmată de simulator, nu un lot calificat. `Xs_mm`, `Xd_mm` sunt centrele cărucioarelor. `R17_A_B_34_E50` dă sensurile în această ordine, iar `axe_oprite` și `axe_antrenate` sunt confirmări distincte. `memorie_S_D` folosește 0 = netrecut, 1 = ocupat, 2 = eliberat. `34_de_la_contact` este deplasarea semnată față de primul contact; `34_spre_iesire` crește în −Y din contact la W500 sau din inversare la W700. Câmpurile de drum sunt goale înaintea originii.

## Diagrama de stări

Înainte de selecție sunt obligatorii buclele de pregătire de mai jos, descrise [fază cu fază](Latime.md). `GOL` este o stare de repaus, nu o dovadă de referențiere sau de autorizare a lotului.

```text
BLOCAT → RESET → GOL fără referință
                  ↓ ZERO + confirmări S și D, frână, probe externe
                 GOL cu referință
                  ↓ WIDTH W + confirmări S și D, frână, probe externe
                 GOL cu W confirmat → SELECT W numai la 500 sau 700
```

După un articol, o lățime confirmată poate fi păstrată pentru următorul numai sub monitorizare continuă. STOP ori defect șterge și referința. Diagrama de proces indică stările de după pregătire:

```text
STOP/defect din orice stare ───────────────────────────► BLOCAT
                                                           │ RESET + ZERO + WIDTH
        ┌──────────────────────────────────────────────────┘
        ▼
       GOL ── SELECT ─► SELECTAT ── START ─► ADMISIE ── front R17 ─► LF_AVANS
        ▲                                                              │
        │                             coadă măsurată + prag de frânare │
        │                                                              ▼
        │           ASEZARE ◄── LF_D ◄── PAUZA ◄── LF_S ◄────────── LF_STOP
        │              │
        │              ▼
        │           F1_AVANS ─► F1_STOP ─► SENS ─► LAMA ─► RETRAGERE
        │                                                      │
        │                     contact confirmat pe 34          ▼
        │                 ┌──────────────────────────────── PREDARE
        │                 │                                    │
        │                 │ W500, 49, −Y                       │ W700, 47, +Y
        │                 │                                    ▼
        │                 │           INDEX ◄── FRANA_34 ◄── PLUS
        │                 │             │
        │                 │             ▼
        │                 │          REPER_49 ─► INVERS ─► J40 ─► CAPTURA2
        │                 ▼                                          │
        └── GOLIRE ◄── IESIRE ◄──────────────────────────────────────┘
```

Lipsa permisului, a aerului acceptat sau a rezervării, detectarea altui articol, depășirea unui termen, contradicțiile și acțiunile nepermise retrag **toate cererile logice** și șterg selecția. Prima cauză rămâne memorată. Resetarea cere un cadru valid: gol confirmat pe tot traseul, aval liber, transporturi oprite, lamă sus, 35 blocat, LFM oprit cu frâna confirmată și fără cuplu, fără jet ori confirmări de pliere rămase. Resetarea nu generează mișcare. `SELECT` și `START` sunt evenimente distincte. După o ieșire normală se revine în `GOL` fără pornire automată. Revenirea fizică a lui 35 nu este comandată de LFM. Dacă revenirea presupune ieșire din regimul monitorizat, se reia întreaga pregătire.

## Cum se iau deciziile

**1. Intrare și LF.** Distanța de oprire de proces este `d = v·τ + v²/(2a) = 160·0,040 + 160²/(2·800) = 22,4 mm`, cu v în mm/s, τ în s și a în mm/s². La frontul R17 Y−700 se memorează encoderul; după coadă se verifică lungimea. [Reglajele compacte](../../Reglaje_compact.csv), la v = 160, corecție și alunecare nule, dau pragurile R17 → LF **1778,105 / 2028,115 mm**. Oprirea se verifică la prag + d, cu filtrul numeric ±2 mm și cu poziția textilului confirmată separat. Un pas de 10 ms înseamnă până la 1,6 mm la viteza nominală. [Calculul traseului pe pantă](../../plc_compact.py).

**2. Suflarea.** Cu toate axele oprite: S 160 ms, pauză de cel puțin 150 ms, D 220 ms, așezare de cel puțin 80 ms. Suma minimă este 610 ms. Folosim duratele ferestrelor din [Timpi](../../control/secventa.py) și [calculul de ciclu](../../ciclu/ciclu.py), dar **o comandă continuă pe fiecare tub**, nu trenuri 40/20 ms. Sunt 380 ms comandate, nu 280 ms; nu se transferă consumul [studiului comparativ DUO cu trenuri](../Proces/Capacitate.md). Răspunsul de presiune, stingerea, primul pliu ținut inclusiv după D, pachetul și extragerea se verifică distinct. [Monitorizarea și limitele presiunii](Semnale.md).

**3. Relansare și F1.** A și B pornesc spre +Y. De la `b2` rămân `L_măsurată/2 − 175` mm până la mijloc; frânarea începe cu d înainte. Exemplu W700: 1400/2 − 175 − 22,4 = **502,6 mm** după `b2`. Se verifică separat oprirea la ținta locală ±2 și drumul A de la relansare ±5. Nominal, de la Y650 până la linia lamei sunt 1796,8 / 1802,8 mm; pragurile ideale 1774,4 / 1780,4 nu sunt o a doua comandă de frânare. În simulare, înregistrarea discretă a frontului și a cozii duce la opriri A la 1800,0 / 1804,8. Abaterile nu sunt o calibrare. [Principiul înregistrării B](../../../docs/F1_Secventa.md) și [pozițiile actuale](../../COMPACT.md).

Cu `centru1` nou la oprire, A intră în +Y, B în −Y și 34 pornește în sensul rețetei. Coborârea lamei cere sensurile măsurate, în limita de prepliere de 12 mm. Captura cere lamă jos plus un front nou la `canal`; revenirea sus este obligatorie înainte de predare. Avansul anterior capturii, efectul buclei și centrarea trebuie măsurate, nu se consideră compensate prin encoder. `f1_out` eliberat după L/2 de la frontul propriu cere oprirea A/B. 34 și E50 continuă independent.

**4. Martori de ghidaj.** De la relansare, `ms` și `md` memorează independent trecerea materialului la Y1713. Sunt admise ambele cozi eliberate înainte de captură sau una întârziată. La primul eșantion cu drum A ≥260 mm de la captură, ambele eliberări trebuie să fie deja memorate. Se respinge și o muchie apărută abia în acel eșantion. Marja geometrică teoretică este `309,51197 − 260 − 22,4 = 27,11197 mm`, ori **25,51 mm** scăzând încă un pas complet. [Tangenta 19.2–19.3](../../Bucla19.csv) nu este lungimea canalului [Z885 → Z570 de 316,397 mm](../Proces/indexare.csv). Referința la captură și latența efectivă trebuie demonstrate; marja nu este distanță de siguranță.

**5. 34 și 35.** Pentru pozițiile B și grosimile de referință, [secțiunile I1](../Proces/indexare.csv) dau după canal 118,884 mm până la primirea în 49 sau 58,764 mm până la primirea în 47. Distanțele verifică plauzibilitatea, nu înlocuiesc detecția. **Originea pe 34 este frontul de contact**, nu ieșirea F1, comanda motorului sau preluarea la 32. La W700, 32 preia nominal după 298,36 mm. Pragul de frânare al ansamblului A/B/34 este `1400/4 − 22,4 = 327,6 mm`. Este calculat de la contact, independent de 32. O lipsă a preluării la 32 blochează procesul; nu se așteaptă 32 pentru a iniția frânarea. Echivalarea poziției frontului cu un fascicul decalat fizic cu +20 mm ar necesita un prag local de 307,6 mm și recalibrarea originii, nu schimbarea țintei de 350.

Pe [trasa W700](Trasa_W700.csv), primul eșantion peste prag este la **328,0 mm**, iar oprirea la **350,4 mm**. Se verifică toleranța față de 350 mm o singură dată, fără o nouă scădere a anticipării. Viteza și latența sunt fixe în regresie. Pentru alte scenarii, vezi [sensibilitatea la frânare](../Proces/franare.csv); nu sunt rețete active.

Indexarea cere oprire confirmată, poziția 47 blocată inițial, 32 prezent, coada încă în F1, cursa 37 și frontul textil urmărit. La 34 oprit se verifică poziția A/−B în funcție de unghiul **măsurat** al lui 35, cu interpolare liniară între repere. Exemplu la 37°: 31,9153 mm suplimentari. Se folosesc [unghiurile 35](../../aval/Indexare.csv) și coloana `avans_arc_fix` din [măsurările geometrice I1](../Proces/indexare.csv).

| Poziție | 47 | 104 | 103 | 102 | 101 | 49 |
|---|---:|---:|---:|---:|---:|---:|
| Unghi 35, ° | 76,936 | 71 | 55 | 37 | 20 | 2,590 |
| A/−B de la oprire, mm | 0 | 3,4126 | 15,2485 | 31,9153 | 49,7201 | 57,9056 |

Aceasta este ipoteza de lungime constantă pe 34, **nu** aceea cu poziția Y a frontului fixă, care ar da 54,6887 mm. Modelul verifică o urmărire idealizată, nu proiectează servocontrolul. După deblocare și cursă se cer 49 zăvorât, oprire și confirmarea nouă `centru2`. Numai atunci este permisă inversarea; A/B continuă alimentarea activă, 34 și E50 se deplasează spre −Y. La viteze confirmate se emite o singură cerere J40 de 100 ms. Comanda și confirmarea capturii trebuie să încapă în primii 45 mm. În regresie: început la 4,0 mm, sfârșit la 16,0 mm și captură confirmată la 25,6 mm. Fără reîncercare la ratarea pliului.

**6. Evacuare.** Ambele rețete verifică succesiv 31A, 31B, E50 intrare, E50 ieșire, apoi reperul propus la receptor. Pentru un fascicul la Y, drumul de verificat este `drum_34 + 1672,08 − Y` față de aterizarea în 49 (W500) sau referința de inversare (W700); coada adaugă 450 respectiv 350 mm. Exemplu W700 la Y1520: `835,8266 + 152,08 = 987,9066 mm`. Este o proiecție pe Y după tangentă, fără o corecție măsurată a trecerii peste rost sau a transportului în aval. Se verifică separat drumurile encoderului E50. [Lanțul de contacte I1](../Proces/predare.csv) și [interfața E50](../E50/interfata.json).

Reperul la Y950 și preluarea activă dincolo de E50 sunt ipoteze de banc, nu piese livrate. După coada la Y950 se cere o **nouă** confirmare aval liber, toate reperele eliberate și staționare stabilă 200 ms. Lipsa răspunsului receptorului nu poate fi rezolvată prin prelungirea avansului în orb.

## Ipoteze numerice, termene și limite

- [Bancul](banc.py) furnizează citiri la 10 ms, cu integrarea vitezei medii pe pas, rampă ±800 mm/s² până la 160 mm/s, întârziere la frânare 40 ms. De exemplu, 40 ms înseamnă patru pași, iar rampa 160/800 = 0,20 s. Frontul R17 intră după 48 mm de apropiere virtuală. Se presupun tracțiune perfectă, muchii ideale, geometrie nominală și confirmări sintetice. Nu este o simulare dinamică a frotirului.
- În exemplu, lama ajunge jos după 100 ms, captura la 150 ms și revenirea cere încă 90 ms. Aceste ipoteze descompun aproximativ bugetul de 250 ms al [studiului de ciclu](../../ciclu/ciclu.py). Indexarea virtuală are 650 ms cu rampe de 200 ms și un pas de confirmare; `57,9056 / (0,65 − 0,20) ≈ 128,68 mm/s` este maximul sintetic de urmărire. Durata nu comandă compensarea. Întârzierile de 20 ms pentru observația jetului și 30–80 ms pentru confirmări optice sunt stimuli aleși pentru teste, nu specificații de componente.
- Verificarea în mișcare compară avansurile proiectate pe direcția comună între R17–A, A–B, A–34 și 34–E50. Se limitează `abs(Δs₁−Δs₂)/Δt` la 2 mm/s și `Σ abs(Δs₁−Δs₂)` la 1 mm pe pereche și articol, inclusiv la frânarea comună. Exemplu: 1,5 mm/s diferență trece testul instantaneu, dar după 67 pași produce 1,005 mm și blochează. [Toleranțe de regresie C380](../../plc_compact.py). Direcția și viteza trebuie confirmate înaintea lamei și a J40, prag virtual 70 mm/s. Pentru ultimul jet sunt reutilizate numai reperele sintetice 70 mm/s, 45 mm, 0,1 s și filtrul de muchie ±10 mm din [testul R36](../../../control/test_R36.py), nu schema de predare istorică.
- Termenele din [TERMEN](automat.py) sunt limite de detecție a blocării logicii, rotunjite peste parcursul de referință: ADMISIE 5 s, LF_AVANS 15 s, F1_AVANS 13 s, PREDARE 3,5 s, PLUS 2,7 s, IESIRE 14 s. De exemplu, pe W500 drumul rămas după primire până la ultima coadă este `1560,915 + 450 = 2010,915 mm`, adică aproximativ 12,57 s la 160 mm/s. Un termen de 14 s nu autorizează avansul după pierderea unui reper. Celelalte stări de transport și pliere au limite de cel mult 1 s, plus controalele de distanță, presiune și oprire. Nu există supraveghere a timpului real între apeluri; un cadru absent se reprezintă prin `None`, `valid=False` sau un salt al ceasului.

## Verificare executată

[Regresia](test_control.py) are **33 metode de test**: 18 adaptate și 15 noi. Redarea pe un al doilea automat include acum ZERO și WIDTH, fără cale separată de admitere. Exportul [I/O](I_O.csv) verifică 93 de nume de câmp, nu 93 de puncte de cablaj. Sunt 10 faze LFM-C și, distinct, **15 stări de proces la W500, 22 la W700**. Matricea comună acoperă `37 × 19 = 703` injectări de interdicții, comenzi ori STOP. În plus, `37 × 13 = 481` probe întrerup menținerea LFM-C, iar `10 × 19 = 190` atacă interblocările fazelor de reglaj. Pentru cele 13 + 14 linii optice active, `27 × 3 = 81` scenarii omit frontul, mențin ocuparea după coadă sau adaugă un front. Separat se verifică date vechi/contradictorii, depășiri de timp și de poziție, deriva, pierderea presiunii, indexarea defectuoasă, blocarea la lipsa confirmării aval și un STOP chiar în J40 urmat de golire, resetare și ciclu complet nou. Sunt verificări **software**, nu o rată de succes pe material.

Măsurare opțională cu `coverage.py 7.18.0`, Python 3.13.5, `python -B -m coverage run --branch proiect/LF-AIR20/I1/Control/test_control.py` urmat de `python -B -m coverage report -m --omit="*/test_control.py"` (fișierul de date poate fi mutat în afara copiilor de lucru prin variabila `COVERAGE_FILE`). În această rulare: `automat.py` 474/474 instrucțiuni și 236/236 ramuri; `latime.py` 97% combinat (cele cinci ramuri neexecutate sunt respingeri de fișiere CAD/date neconforme). Pentru cele cinci surse de implementare, 96% combinat față de 97% înaintea integrării, fără testele în numitor. Acoperirea ramurilor Python nu înseamnă epuizarea combinațiilor de intrări sau validare de siguranță.

**Siguranța rămâne separată.** Acest cod nu are PLC, conexiuni, comenzi de putere, limite de presiune, funcții de protecție sau autorizare de fabricație. Valori logice nule nu dovedesc oprirea, izolarea ori disiparea energiei. [Lista de măsurări și limitele de punere în funcțiune](Semnale.md) precizează ce trebuie calificat separat de specialiști.
