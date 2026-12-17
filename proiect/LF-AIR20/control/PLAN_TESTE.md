# LF-AIR20 · Plan de verificare

**Executate doar probele software din primul tabel.** Celelalte etape sunt propuneri. Nu s-au efectuat încercări fizice, probe sub presiune sau validări de protecție.

## 1. Regresia offline

[Comenzi și ipoteze](SECVENTA.md) · [Codul testelor](test_secventa.py) · [Cronograma nominală](cronograma.csv)

| Verificare | Acoperire | Rezultat observat |
|---|---|---|
| Rețetă și pulsuri | W500/W700 × h3/h5/h8 | 6 secvențe corecte, fără jeturi simultane, ambele formate oprite la pliu |
| Succesiune și schimbare de format | 500, 500, 700, 500, 700, 700 pe același automat | 6 evacuări confirmate. SELECT în ciclu blocat separat |
| P2 și poziționare | 6 rețete × 7 abateri X cu aripile, pachetul, gabaritul și tranzitul declarate conforme | 42 defecte estetice consemnate și admise. Rata reală de pliere este necunoscută |
| Defecte generale | 2 formate × 9 stări × 9 defecte de permisiune, presiune, aval, blocaj, articol suplimentar, blocare și poziții S/D, jeturi multiple | 162 blocări cu comenzile retrase |
| Defecte specifice | 24 cazuri de intrări nevalide, oprire, poziție, jet, pliu, extragere, gabarit și evacuare. Alte 6 cazuri verifică un front prematur, o coadă falsă sau senzorul rămas ocupat | Blocare. Niciun articol suplimentar contorizat |
| Ieșire și presiune | 6 rețete × pierderea confirmării după S, după D sau la predarea activă | 18 opriri în model |
| Contact continuu | 100 eșantioane la accelerație, derivă acumulată, fereastră goală, lipsă antrenare | Eșantioanele individual acceptabile nu ascund deriva cumulată |
| Recuperare, timeout, parametri și predare | Revenirea energiei, RESET în sarcină, lipsă rețetă, lipsă articol, timpi incompatibili, predare pasivă sau viteze incompatibile | Refuz în condițiile simulate |

Au trecut **13 metode de test** cu Python 3.12. Aceste rezultate nu măsoară aderența, acuratețea senzorilor, consumul sau repetabilitatea textilelor.

## 2. Condiții înainte de energie

1. Se identifică revizia, gabaritul finit acceptat pentru fiecare articol și dimensiunile reale ale deschiderilor până la predare. Se fixează limitele aprobate pentru presiune, zgomot, consum, efort, viteză și uzură, cu incertitudini de măsură. Valorile lipsă se marchează N. Fără limită aprobată, rezultatul respectiv rămâne necalificat.
2. Se verifică fără energie prinderile, colierele, dopurile, capetele progresive, suprafețele, rosturile, returul benzilor și accesul la alimentările mediane. Se compară pe secțiune anvelopa tivului și a cusăturilor cu toate cele patru țevi, inclusiv perechea inactivă. Orice risc de contact periculos sau de agățare suspendă etapa.
3. Înaintea oricărei probe energizate se cer analiza riscurilor, calificarea de specialitate a ansamblului sub presiune, calculul de rezistență și oboseală, protecțiile și procedura de încercare aprobate. Se documentează separat validarea opririi, prevenirii repornirii, izolării și depresurizării. Simularea nu aprobă intervenții. [Ghidul HSE privind mentenanța](https://www.hse.gov.uk/work-equipment-machinery/maintenance.htm)

## 3. Ordinea probelor fizice propuse

| Etapă | Variabile și metoda de observare | Criteriu de trecere |
|---|---|---|
| Material | Ambele formate, frotir spălat de 500–600 g/m². Se identifică articolul, lotul, compoziția, umiditatea, masa, dimensiunile, grosimea liberă și sub sarcină definită, tivurile și colțurile | Anvelopă de material măsurată. h3/5/8 rămân puncte de studiu până la măsurare |
| Secțiune reprezentativă | Patru țevi rotunde fixe, șabloane, benzi și tiv real. Se compară Ø20/22/25 și poziții Z fixe, la nivelul șablonului și sub planul benzilor. Se observă intrarea, mijlocul și ieșirea | La W700 bara mică nu ridică centrul până la pierderea tracțiunii. La W500 bara mare nu agață aripa excentrică |
| Lungime completă | Se urmăresc repere pe textile și bandă, front, coadă, forța de tragere și rezistența la extragere. Se compară brațul activ cu perechea inactivă montată, jeturi oprite și active | Rezervă de tracțiune măsurată peste rezistența maximă cu marja aprobată. Fără derapaj care compromite ciclul sau agățare |
| Aer | Se măsoară sincron presiunea dinamică la intrare, centru și capete, debitul ori forța în aceleași puncte pe fiecare jumătate, cu și fără textile. Se urmăresc timpii reali de răspuns, etanșeitatea, zgomotul și consumul pe articol | Pentru aceeași configurație se raportează max `abs(qᵢ/medie−1)`. ±10% este reper preliminar din [auditul LF](../../R39/AUDIT_SURSE_INDUSTRIALE_2026-12-16.md), de corelat cu rezultatul pliului |
| Captură | Se variază separat în domeniul autorizat presiunea, unghiul, poziția X/Z, pasul și diametrul duzelor, ON, OFF, durata fiecărei serii, decalajul și așezarea. Se compară și jetul continuu la consum măsurat | Filmarea laterală și de sus confirmă prima aripă înainte de D, după D și la ieșire. Se verifică redeschiderea, tivul, suprapunerea, lățimea și înălțimea maximă |
| Repetabilitate | Pentru fiecare format se alternează 0, ±3, ±10, ±20 mm, cu rotații în ambele sensuri și tivul inversat. Se repetă pe articole independente și în loturi mixte cu schimb în gol | Se separă P0, P1 și P2. Se înregistrează toate articolele, inclusiv cele refuzate. Se repetă în condiții de uzură, scame și umiditate variabilă |
| Predare | Pe interfața viitoare se înregistrează rezervarea aval, frontul și coada la ieșire. Pentru F1→F2 se compară vitezele efective v1, v2 la contact și deplasarea relativă acumulată pe toată durata contactului | Predare activă, ambele transporturi antrenate, viteze sincronizate în toleranța calificată. Se exclude cedarea pasivă. Modulul F1/F2 rămâne nemodificat |

## 4. Verdictul pe articol și trasabilitatea

- **P0 funcțional** — agățare, blocaj, pierderea tracțiunii necesare, captură ratată, prima aripă desfăcută, articol suplimentar în câmp sau predare nereușită. Se suspendă încercarea și se documentează cauza înainte de reluare.
- **P1 gabarit** — pachet peste anvelopa aprobată de lățime, înălțime sau trecere. Se reține înainte de predare. O limită necunoscută nu permite declararea conformității.
- **P2 estetic** — cută interioară sau diferență vizuală fără efect asupra pliului funcțional, gabaritului ori tranzitului. Se consemnează și se permite trecerea. Excentricitatea singură nu stabilește verdictul.

Se păstrează pentru fiecare probă identificatorul, configurația, materialul, abaterile măsurate, semnalele și imaginile sincronizate, timpul, consumul și defectele. Se raportează articole acceptate / articole prezentate, separat pe format, configurație, lot și abatere. Se arată distinct ponderea P2 între cele acceptate și distribuția timpului de ciclu. Dimensiunea seriei de repetabilitate și durata anduranței se stabilesc înainte de calificare din rata maximă de defect convenită și nivelul de încredere cerut.
