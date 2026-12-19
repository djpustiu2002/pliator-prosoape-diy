# K36 · bilanț de proces și riscuri textile

[Control, HMI și reproducere](README.md) · [Cote contractuale](../Contract.md) · [Profilul cinematic](k36.py) · [Calculele de sensibilitate](analize.py)

**Întrebarea decisivă este dacă același material rămâne controlat în timpul schimbării prizei.** La W700 există nominal 67,58 mm de rezervă între preluarea de către 31 și pierderea ultimei tracțiuni în F1. O deviere care consumă încă 80 mm o transformă într-un gol de 12,42 mm. Nici timpul, nici două encodere care indică aceeași viteză nu demonstrează controlul pânzei. [Preluare.csv](Preluare.csv)

Toate lungimile sunt în mm, axele conform contractului. Cotele mecanice se citesc în [A/B](../Transport/control.json), [F1](../F1/interfata.json), [F2](../F2/interfata.json). Calculele de mai jos folosesc o linie ideală, fără întindere, cu martori externi simulați. Nu sunt analize dinamice de țesătură, încercări de proces, măsurători de frecare sau validări de siguranță.

## 1. Alimentare, lungime și LF

La START frontul este deja prezentat la Y95, coada se introduce progresiv. Pozițiile pe A până la pliere sunt `front = 95 + A`, `coadă = front − L`. Selecția manuală a lotului se confruntă cu distanța măsurată între muchiile la Y160. Omiterea frontului, lungimea greșită sau un nou front după coadă declanșează defect. Nu se presupune că lungimea identifică lățimea.

| Reper | W500 | W700 |
|---|---:|---:|
| Drum nominal de la START până la LF | 1.660 | 1.910 |
| Drumul de la front Y160 până la LF | 1.595 | 1.845 |
| Articol oprit, față de contactul Y590…2020 | 855…1755 | 605…2005 |
| Marjă longitudinală LF pe fiecare parte | 265 | **15** |
| Articol longitudinal pliat, la F1 | 2360…3260 | 2110…3510 |
| Rezervă după ieșirea cozii din patine până la F1 | 340 | **90** |
| Rezervă până la axa tamburului de capăt B deschis | 335 | **85** |

În calcule: `LF=1305`, `F1=2810`, transferul între centre este **1.505 mm**. [W500](Trasa_W500.csv) · [W700](Trasa_W700.csv). La W700, 1% eroare de transport pe cei 1.845 mm înseamnă 18,45 mm, mai mult decât cei 15 de la capătul patinei. De aceea confirmarea poziției textile la LF rămâne un martor distinct. La Y2020 ambele părți trebuie să se elibereze înainte de inserție. Condiția de defect după depășirea ferestrei detectează agățarea, dar nu garantează că o poate evita: la 600 mm/s, oprirea de proces de 144 mm nu încape în ultimii 90 mm.

Alimentarea de referință este 500 mm/s, transferul A+B 600, accelerația 1.500 mm/s². Profilul trapezoidal repaus–repaus are timpul `d/v + v/a` dacă `d ≥ v²/a`, altfel `2√(d/a)`. Pentru latență virtuală `τ=0,040 s`, rezerva de frânare este `vτ + v²/(2a)`, fără a dubla întârzierea deja anticipată în profil. La intrare rezultă 103,33 mm; după coada la Y160 mai rămân 695/445 mm până la țintă. De la frontul la Y2900 până la centrarea F1 rămân 360/610 mm, față de 144 mm necesari. Eșantionarea mai poate adăuga 5/6 mm. La 1.200 mm/s și 800 mm/s² ar trebui 948 mm: rețeta rapidă nu încape. [Franare.csv](Franare.csv)

Pe loc se comandă S 160 ms, pauză 150 ms, D 220 ms și așezare 80 ms. Total **610 ms**; două comenzi continue, nu trenuri de impulsuri. Este un precedent de [logică I1](../../I1/Control/README.md), nu o probă pe [DUO K36](../K36/DUO.csv). În banc, răspunsul/reziduul ramurii durează 20 ms, iar la 30 ms se cere concordanța. Se verifică separat primul pliu și păstrarea lui după al doilea. Pachetul de ordinul `W/3` este doar o aproximare: `g=W/3−10` caracterizează șabloanele, nu lățimea garantată la ieșire.

## 2. Traversarea spre B și prinderea asimetrică

**Rostul de 34 nu este deschiderea dintre tangentele superioare.** Centrele Y2761,5 și 2858,5 sunt la 97 mm; cele două raze de 31,5 reduc la 34 distanța dintre fețele verticale. La 600 mm/s un vârf perfect flexibil lansat orizontal în vid ar coborî `9.810·(34/600)²/2 ≈ 15,75 mm` numai pe cei 34 mm. Pe 97 mm ar coborî 128,20 mm, ceea ce indică întâlnirea cu contururile reale, nu o săgeată calculată a prosopului. Riscul este ca tivul să fie tras în jos în loc să urce pe B. [Punte.csv](Punte.csv)

Alternativa `--pod` închide B cu 20 mm înaintea traversării (rost 14, proiecție la Z950 de 77 mm), apoi o redeschide în repausul lui A, compensând cu **−20 mm de rulare B** pentru a anula avansul superior produs de caseta care revine spre +Y. Cele două manevre la 80 mm/s și 800 mm/s² costă 0,70 s. Căderea liberă pe 14 mm s-ar reduce la 2,67 mm; forfecarea, agățarea, înclinarea și alunecarea rămân de măsurat. `b=20` ar fi incompatibil cu lama: peretele B la Y2807 intră 5 mm în anvelopa până la Y2812. **Niciodată nu se inserează în această postură.** Se cere B din nou deschisă și centrul confirmat la Y2810. [Timpi.csv](Timpi.csv) · [Teste](test_control.py).

### Presoare, limbă, B și continuitatea prizei

1. A și B se opresc după transfer. Lama verticală de 4 mm la Y2808…2812 coboară mai întâi 60 mm până la Z950, apoi 80 mm până la Z870. Bugetul este 0,350 s pentru apropiere (300 mm/s, 2.000 mm/s²), 0,533 s pentru inserție (240, 1.200), 0,510 s pentru revenirea de 140 mm (400, 2.500). Împărțirea în două curse cu viteză nulă la limita dintre ele este o aproximație conservatoare; profilul nu rezultă automat dintr-un distribuitor pneumatic simplu. [F1](../F1/interfata.json) · [Trase](cicluri.json).
2. La inserție numai, A rulează +Y, B −Y. Pe fețele verticale ambele împing spre −Z. Se aproximează aportul pe fiecare parte prin `d = π(31,5+t3/2)/2 + (918,5−870) − (2810−2761,5)`. Ultimul termen scade lungimea orizontală deja existentă. Rezultă 55,76 / 57,33 mm, nu 80 mm. Un avans de 80 ar putea aduce 24,24 / 22,67 mm suplimentari pe fiecare parte în această ipoteză. Nu se rezolvă contactul cu raza lamei, curba reală pe tambur sau alunecarea. [Asimetrie.csv](Asimetrie.csv).
3. Cu lama jos, jocul A este 15, cel pe B este `15−b`. La creșterea forței, preprinderea **pe B contra limbii** are drept poziție estimată `b_pre = 15−t3B`. Pentru `t3=8/10` înseamnă `b=7/5`, respectiv rost `27/29`. Pe A rămân 7/5 mm peste stratul comprimat: **nu există strângere simetrică demonstrată**. `b=30−2t3` ar presupune pe nedrept centrarea automată a lamei. Se cer bucla, rolele, efortul și priza confirmate 80 ms înainte de retragere. Pragurile de bază concordă cu [ferestrele F1](../F1/ferestre.csv). [Trasa W500](Trasa_W500.csv) · [Trasa W700](Trasa_W700.csv).
4. Cu B limitată în forță, monitorizarea prizei continuă în timpul retragerii. Abia după lamă sus se bugetează apropierea suplimentară de 11/9 mm către `b≈34−t6`, la 60 mm/s și 600 mm/s². Rostul de lucru rezultat este `16/20`, adică `b=18/14`, urmat de confirmare 60 ms. Aceste poziții sunt **răspunsuri sintetice la compresie**, nu comenzi rigide. Valoarea virtuală `F/Fmax=0,65`, acceptată de la 0,40 până la 1, nu prescrie N sau bar. Menținerea forței și compensarea pierderii celor 4 mm ai lamei sunt ipoteze. Dacă revenirea materialului nu umple rostul intermediar, pachetul poate fi extras odată cu lama. [Avarii de priză](Avarii.csv).
5. Reperul nu rămâne la 2810. Mediana `2810−b/2` ajunge la **2801 / 2803**; abateri de +1 / +3 mm față de Y2800. Deplasarea totală a casetei poate trage suplimentar ramura aval: `B−b` este mișcarea feței superioare în reper fix. Nu se corectează automat cu un adaos pe B: o asemenea rotire ar modifica și mersul vertical din canal. [54 de cazuri](Asimetrie.csv) separă tivuri A/B, variația arcului și deriva ±2% (±9 / ±14 mm pe jumătate). Ultima coloană este scenariul-limită de antrenare integrală, nu o eroare măsurată.

Rolele 21/22 nu pot fi singurul mijloc de retenție. Din geometria [brațelor F1](../F1/interfata.json), `Y21 = 2590 + √(140²+30²−(t3−30)²)`. În modelul fără alunecare coada părăsește 21 la `p ≈ L/2−(2810−Y21)+80−d` = 395,71 / 644,44 mm: chiar înainte de aterizare la W500 și la `i≈244,44` la W700, deci înaintea inversării. Zona verticală trebuie să prindă efectiv, pe ambele margini. Monitorizarea efortului pe casetă nu măsoară automat tracțiunea în țesătură: de exemplu, [estimarea Transport](../Transport/efort.json) separă inerția B de frecarea ghidajelor și include scenarii de rezervă negativă la pornire. O comandă de presiune nu dovedește că aceste rezistențe sunt depășite uniform.

## 3. Aterizare, F2 și ieșire

La apropierea de C, ambele benzi superioare duc spre −Z, C merge deja în sensul rețetei. După inserție se parcurg în convenția verticală încă `870−550=320` mm, dintre care `735−550=185` fără ghidare prin canalul drept. La 300 mm/s, cei 185 mm durează 0,617 s dacă materialul este dozat de sus. Un punct liber cu viteză inițială descendentă 300 mm/s ar ajunge în circa 0,166 s, din `185=300t+4905t²`. Nu este același fenomen. Sunt posibile oblicitate, colaps lateral, destindere, agățarea tivului și o buclă. Nu se înlocuiește semnalul de aterizare cu timpul de cădere. [Muchii măsurate virtual](Muchii.csv)

### W500 — fără F2

C merge exclusiv spre −Y. [Contactul](Trasa_W500.csv) la 10,472 s definește `r=0` deși C a rulat deja −320. La `t6=16`, poziția rolei încărcate este Y2713,47, deci preluarea apare la `r≈86,53`. Coada iese din prinderea de sus la `r≈450−185=265`. Rămân **178,47 mm** de acoperire ideală după preluare. După eliberare, A/B frânează în gol pe 30 mm și C continuă depunerea până la `r=450`. Nu se cere apăsarea 32, inversare C sau J40. [Preluare.csv](Preluare.csv)

### W700 — măsurarea indexului, coada și jetul

- [Contact](Trasa_W700.csv) la 10,904 s: encoder C = +320. Se memorează `C0` numai la frontul de contact. `i=C−C0`. În scenariul nominal rola 32 ridicată cu 20 mm are Y2925,99; `i≈125,99` este preluarea, **nu** originea indexului. La `i=308` se cere frânare sincronă A/B/C: întârziere 12 mm, frânare propriu-zisă 30 mm, stop la `i=350`, C absolut +670, front Y3150, 250 mm până la axa Y3400. Oprirea de 60 ms cere și confirmarea marcajului median, canalului și rolei 32.
- **La ultimii 50 mm (i=300…350) coada este tratată ca prinsă în canalul descendent, Y≈2800, Z735…918,5, nu ca material nou care intră pe sus.** Martorul superior Y2900 s-a eliberat deja, cel la Z735 este încă ocupat. La stop mai sunt `700−350=350` mm până la coadă; proiecția dreaptă dă Z900. La `i=300`, proiecția strict dreaptă de 400 mm ar da Z950, cu 31,5 mm peste capătul drept al nipului. [Coada_W700.csv](Coada_W700.csv) arată separat calculul drept, anvelopa limitată la 918,5 și o cale cu rezervă suplimentară constantă 31,5 mm (Z918,5 → 868,5). Surplusul trebuie regăsit pe racord, în compresie sau pe o cale deviată. Anvelopa pentru animație nu este o dovadă de conservare a lungimii; dacă această rezervă nu există, ipoteza cozii în nip pe toată fereastra nu este confirmată.
- La 12,231 s, C reîncepe în −Y, A/B reîncep în jos. `r = C_stop−C`. J40 este solicitat **o singură dată** de la 50 la 150 ms după inversare, după confirmarea sensurilor și în fereastra admisă de martorul extern. În rampa de 1.500 mm/s² aceasta înseamnă `r=1,875…16,875`. Cu decalaj de 20 ms, fereastra fizică ipotetică devine 3,675…21,675; la 50 ms ajunge la 30 mm, peste pragul experimental de 25. Lipsa ferestrei blochează; nu se repetă impulsul. [Jet.csv](Jet.csv) · [Defecte](Avarii.csv).
- La `t12=40`, `Y31≈2702,58`, deci `r31≈97,42`. Eliberarea F1 în ipoteza dreaptă este la `r=350−185=165`; pierderea rolei 32 la `r≈350−125,99=224,01`. Suprapunerea nominală 32/31 este **126,59 mm**. Rezerva F1/31 scade de la 67,58 la **36,08 mm** dacă se consumă 31,5 mm în plus. La `r=350` se termină depunerea; ambele jumătăți ar trebui să coincidă pe C. [Preluare.csv](Preluare.csv) folosește pozițiile sub sarcină, cu `Y31=2578+√(140²+31²−(31+h31)²)` și `Y32=3060−√(140²+31²−(31+h32)²)`.

**Unde lovește, de fapt, J40?** Axa din [interfața F2](../F2/interfata.json) pornește la (Y2851, Z658) și țintește (Y2745, Z555). La Y2800 intersectează verticala în **Z608,44**, adică 58,44 mm deasupra lui C. Dacă perdeaua suspendată rămâne verticală, ea poate intercepta jetul înaintea cutei. În aproximația de fir drept și întârziere 20 ms, punctul intersectat este la circa **62…80 mm de marcajul de mijloc**, nu chiar în el. [Jet.csv](Jet.csv) nu modelează conul, volumul ocupat de tiv, debitul sau impulsul aerului. Distanța minimă de 6,48 mm a axei finite la mantaua 31 în poziția de jos nu confirmă capturarea materialului. Un front turtit de 40 mm depășește raza rolei de 31: o treaptă rigidă are risc de împingere frontală în loc de ridicare. [Calculul mecanic F2](../F2/Transfer.csv) dă pentru W700 20/40 mm un coeficient de frecare minim de 14,482 în cazul-limită de treaptă rigidă, față de 0,371 dacă materialul formează o rampă de 80 mm. Această diferență impune verificarea formei reale a frontului și a ridicării sub ambele capete ale rolei.

**Sensibilitate.** [Index.csv](Index.csv) compară 108 combinații. Pentru întârzieri suplimentare de contact și de frânare în ms, modelul de perturbare este `(350+300·(Δt_contact+Δt_frână)/1000)·(1+ε)`. Un decalaj de 10 ms înseamnă 3 mm, ±3% alunecare înseamnă ±10,5 mm la indexul nominal. Diferența lungimilor celor două jumătăți este dublul erorii de centrare. Cazul cu +30 ms, +40 ms, +3% și încă 70 mm de cale are **−34,55 mm** rezervă F1/31. Acestea sunt contrafactuale, nu rețete autorizate de automat.

### Evacuare comună

Frontul spre ieșire este `Y=2800−r`. Pentru ambele lungimi finale, 450 și 350, ordinea este front 145 → front 55 → coadă 145 → coadă 55. Drumul până la ultima muchie este 3.195 / 3.095 mm, incluzând depunerea, **nu** de adăugat încă o dată. Peste ultima muchie se mai bugetează 144 mm de bandă liberă și 100 ms de confirmare gol. [Muchii.csv](Muchii.csv). Y55 este în afara tangentei Y95: mișcarea deasupra receptorului extern la Z557 este o ipoteză. O cădere prematură poate elibera optic fără să predea pachetul; e necesar martorul aval și test real. Lipsa perechii front/coadă ori gol neconfirmat nu incrementează contorul.

## 4. Grosime, tiv, alunecare și supraveghere

[Grosimi.csv](Grosimi.csv) încrucișează 2 formate × 2 gramaje × 4 valori H1 × 8 seturi de măsuri `(t3, t6, free6, t12)` × 4 adaosuri de tiv = **512** cazuri. `h1` este grosimea comprimată sub patină; `t3` pe ramură; `t6` în prindere; `free6` după destindere; `t12` sub 31 la W700. Gramajul modifică numai masa `GSM·W·L/10⁶` în grame, nu grosimea. Se obțin 225…270 g, respectiv 490…588 g pentru 500…600 g/m². Cele două exemple de banc folosesc `h1=2,5`, `t3/t6/free6=8/16/30` și `10/20/32`, `t12=40` la W700. Nicio valoare de compresie nu este măsurată.

La tiv local `e` se verifică scenariul suprapunerii `t3+e`, `t6+2e`, `t12+4e`. Marja de preselecție este ipotetic 1 mm la patină H5, la lamă și rolele superioare (15), la ambele limite de rost (10…34), la apropierea B rămasă, la umplerea rostului de preprindere după revenire și la capetele de cursă 31/32 (56). Un tiv local nu este creditat drept revenire pe întreaga lățime. **64/256 cazuri W500 și 62/256 W700** rămân candidate, nu aprobate. Cazurile nu sunt eșantioane probabilistice. Validarea necesită profilul real al tivului și curbele grosime–efort, inclusiv după relaxare și la trecere oblică. [Cod](k36.py)

În [automat](automat.py), un pas în ciclu este ≤10 ms și se include fiecare capăt de rampă. Sunt praguri de regresie, nu toleranțe prescrise utilajului: erori encoder sub 2 mm și viteză sub 5 mm/s, dezacord B stânga–dreapta ≤0,45 mm, abaterea B față de răspunsul de lot ≤1,5 mm, lamă sub 1 mm, ferestre de muchie 7 mm (8 la 31 și ieșiri), contact și index ±2 mm. Momentul de contact și opririle nominale sunt eșantionate exact la frontiere; o scanare nesincronizată la 300 mm/s poate acoperi 3 mm. Captura rapidă și calibrarea latenței trebuie demonstrate. Un termen încălcat blochează cererile, dar aceste ferestre **nu** sunt distanțe de oprire. Oprirea reală cu material rămas în mecanism și evacuarea după incident nu sunt simulate.

## 5. Cadență și limita suprapunerii

Se rezervă exclusiv mașina până la gol. Intervale minime în această politică: **17,299 / 18,800 s**, presupunând următorul front pregătit instantaneu. Adăugarea a 1,5 s de muncă neacoperită ar reduce plafoanele la 191,5 / 177,3 buc/h. [Timpi.csv](Timpi.csv)

Pentru a testa o alternativă de flux, [Suprapunere.csv](Suprapunere.csv) intersectează rezervările a două piese identice decalate cu pasul `P`. A este rezervată de la START până la frânarea sa completă după coada Z735, inclusiv opririle LF/F1; B de la transfer până la redeschidere; C de la coborâre până la gol. Suprapunerea fiecărei resurse este `max(0,T_resursă−P)`. Este o relaxare analitică a regulii unui singur articol, **nu un mod HMI**.

| Rezervare sau pas, s | W500 | W700 |
|---|---:|---:|
| A comună alimentare–LF–F1 | 11,555 | 13,081 |
| B | 7,993 | 8,969 |
| C | 7,994 | 9,063 |
| Conflict pe A la 600 buc/h (6 s) | 5,555 | 7,081 |
| Conflict pe A la 800 buc/h (4,5 s) | 7,055 | 8,581 |
| Pas ipotetic până la B redeschisă | 12,297 | 13,773 |

Chiar fără rezervarea integrală, `max(T_A,T_B,T_C)` plafonează această strategie la **311,6 / 275,2 buc/h**. Așteptând și redeschiderea B înaintea admisiei: 292,8 / 261,4. Aceste limite nu exclud alte arhitecturi, dar suprapunerea doar cu evacuarea nu atinge obiectivul. Creșterea analitică la 750/900/400/900 mm/s (intrare/transfer/nip/ieșire) și 2.500 mm/s² lasă A ocupată 8,99 / 10,10 s. Nu s-au validat la aceste viteze senzorii, acționările, manevra operatorului sau plierea. Nu activați alimentarea simultană: o nouă piesă s-ar supune acelorași opriri și relansări ale lui A. [Timpi și limite](Timpi.csv).

## 6. Probe necesare înainte de orice calificare

1. Măsurați h1, ramurile, pachetul complet, revenirea în timp și tivurile în mai multe puncte, pe ambele fețe. Comparați cu ferestrele de prestudiu, fără a converti GSM în mm.
2. Documentați cu marcaje și imagini sincronizate întinderea la alimentare, LF la ambele capete, intrarea peste deschidere, efectul redeschiderii B și pierderea eventuală a centrului. Verificați și eliberarea unilaterală întârziată a vârfurilor.
3. Corelați efortul B, diferența pe cele două ghidaje, poziția lamei, rotația rolelor și deplasarea marcajelor din ambele ramuri la retragere. O pierdere de tracțiune sau un tiv ridicat de lamă invalidează conceptul de prindere pentru lotul încercat.
4. Urmăriți căderea efectivă, coada în ultimii 50 mm, punctul primului contact, marcajul la i=350, zona lovită de jet și preluarea sub 31 înainte să dispară ultima tracțiune. Comparați și cazurile negative, nu doar centrările reușite. Confirmați predarea la receptorul real.
5. Separați testele virtuale [de avarie](Avarii.csv) de evaluarea calificată a accesului, inerției, energiei pneumatice reziduale, menținerii sarcinilor și repornirii. Nu se declară un nivel de siguranță, o cadență demonstrată sau acceptarea pentru fabricație.
