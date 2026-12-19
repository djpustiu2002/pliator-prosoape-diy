# K36 · Transportul superior A/B

**Prototip de integrare, nu pentru fabricație.** [AB.step](AB.step) este în poziția deschisă, fără textile. [Lista de piese](piese.csv) are un rând pe solid; bugetul este estimativ, fără oferte. [Contract](../Contract.md) · [Generator](ab.py) · [Control pe STEP](control.json) · [Calcul mecanic](efort.json).

**Nu suprapuneți acest STEP peste DUO îngropat.** Aici se verifică varianta cerută cu 15 + 9 benzi, pat plin. [Varianta de integrare DUO](../K36/baza.py) derivă separat din acest generator: schimbă distribuția benzilor, profilul patului, nervurile, pieptenele și trecerile prin obraze. Controalele și bugetul de aici nu i se transferă automat.

## Montaj în utilaj

A unește alimentarea cu LF până la F1. B are o singură translație. În coordonatele utilajului, **toate cele 101 repere `B_`**, inclusiv motorul și tija, primesc ΔY = −b; cele 136 `A_` și 24 `G_` rămân pe loc. Rularea pe tamburi se suprapune acestei transformări. Presoarele și lama aparțin [F1](../F1/), nu se dublează aici.

| Interfață în mm | A | B, b=0 |
|---|---:|---:|
| Centre Y, la Z918,5 și Z735 | 95 / 2761,5 | 2858,5 / 3595 |
| Antrenor la Z735 | T4, Y95 | T3, Y3595 |
| Benzi continue de 51 × 1,5; pas 54 | 15; X296,5…1103,5 | 9; X458,5…941,5 |
| Lungime neutră montată, nu de debitare | 5893,208 | 2033,208 |
| Gardă nominală motor față de Y0 / Y3695 | 45 | 50 |
| Gardă la lonjeron, sub grupul motor | 5 | 5 |

**Reazeme LFM confirmate:** cele două suprafețe plane la **Z950** acoperă integral X265…285 și X1115…1135, Y330…370, câte **800 mm²**, verificate prin intersecție cu două calibre de 1 mm. Finisați împreună după sudarea umerilor; rămâne de detaliat legătura cu picioarele LFM. Tălpile A și soclurile G se sudează pe benzile portante la Z680, X261…289 și X1111…1139. Nu se găuresc implicit lonjeroanele. Gabarit nominal al modulului X143…1139, Y45…3645, Z680…950. Sunt libere culoarele laterale exterioare ale portalului F1.

### Asamblare și intervenții

1. **În dispozitiv:** sudați separat subcadrele de aluminiu, traversele dintre obraze și nervurile contrapatului vertical. Verificați diagonalele, cota traverselor Z946 și planeitatea după răcire. Finisați canturile patului de 2,5 la R1,15; contrapatul are R1,95. Fixarea de dedesubt evită capetele expuse. Stratul adeziv nu e modelat; compensați-l prin prelucrare, nu ridicați suprafața peste Z948,5. Calificați adezivul și compatibilitatea chimică a patinelor POM.
2. **Tamburi:** montați fusurile C45 în mantaua Al Ø60×3, contact Ø54×23 la fiecare capăt. Calificați solidarizarea cilindrică, izolarea galvanică, bătaia și echilibrarea **înainte** de benzi. Locașurile deschise spre capete permit introducerea pe Y a perechilor de tamburi și portlagărelor, înainte de cuplarea modulelor. Patru șuruburi M8×16 pe pereche blochează poziția. Angajarea de 7 mm în aluminiu trebuie verificată la smulgere; nu prescriem cuplul de strângere.
3. **Lagăre:** cele 16 interfețe nominale 20×42×12, racord minim 0,6 și umeri Ø25/Ø37 respectă limitele [NSK 6004DDUCM](https://www.nsk.com/engineering/6004dducm-apn.html); corpul unic cu degajări nu reproduce bilele, jocul intern sau etanșările reale. D localizează axial între portlagăr și obraz. La S, locașul mai adânc lasă 1 mm spre exterior, nu ±1 mm. Controlați dilatarea diferențială, reținerea inelelor, ajustajele și capătul motor: acolo opritorul reține grupul, nu strânge inelul interior. Cota de catalog nu validează durata de viață sau regimul termic.
4. **Caseta:** montați bucșele în patine, introduceți barele prin reazemele și patinele aliniate, fixați barele după reglaj. Stânga conduce, dreapta permite ±0,25 transversal. Jocurile de fabricație la Ø16 nu sunt reprezentate. Instalați actuatorul central pe traversa fixă, cu tija retrasă. Cu benzile încă deschise, coborâți rama B pe patinele avansate la b24, apoi aliniați și apropiați manual traversa mobilă de tijă. Prindeți M10 prin accesul Ø28. Cursa este limitată de patru perechi de opritoare, nu de fundul cilindrului. Controlați simultaneitatea, paralelismul și libertatea tijei; evitați sarcina laterală pe garnituri.
5. **Benzi:** treceți capetele deschise peste pat, în jurul celor patru tamburi și prin pieptenele de retur. Pentru schimb individual, folosiți banda uzată ca pilot, scoateți-o și închideți noua bandă la fața locului pe un suport de îmbinare, fără a lipi pe pat. Detensionarea afectează toate benzile din modul. Condiție: furnizorul permite îmbinarea în mașină și accesul presei după eliberarea elementelor de deasupra. Cu bucle închise din fabrică, schimbul individual fără demontare **nu este demonstrat**. Nu există reglaj de tensiune separat pe fiecare bandă; controlați lungimile împerecheate, deviația și uzura la dinții pieptenelui (0,75 mm lateral nominal).
6. **Reglaj și motor:** în stare izolată, cu energiile evacuate, susțineți grupul și desfaceți opritorul axial. Rezervați cel puțin 120 mm pentru extragerea spre −X, suplimentar sculei și mâinii. Demontați grupul pentru acces la șuruburile din spate. Slăbiți blocajele și contrapiulițele, împingeți alternativ cu cele două M8×70, urmăriți paralelismul și blocați. Cele două role exterioare se mută împreună ±10; variația perimetrului este ±20, fără schimbarea fantei. Reveniți cu pana, urechea pe bolț și reținerea axială. Verificați cursa cablului B și reacția pe bolțul Ø12 la braț de 89. Ferestrele laterale permit aspirarea scamelor **numai la oprire izolată**; protecțiile, accesul real al sculelor și secvența completă de demontare necesită control separat.

**Ordine impusă la service:** [verificarea prin volume măturate](control.json) confirmă extragerea motorului cu 120 mm spre −X, după scoaterea șurubului și a opritorului (rămân 12 mm până la fus). Pentru tamburi, separați A de B pe banc, scoateți benzile, motorul, bolțul și blocajele perechii. La capătul dinspre F1 **scoateți și contrapatul vertical**: păstrat pe loc, acesta ar intersecta tamburul de sus cu 9.825 mm³ la 30 mm de extragere. Montați-l ultimul, cu o legătură demontabilă de calificat. Fără piesele enumerate, cele patru pachete au culoar verificat de 100 mm spre capătul propriu. Proba nu acoperă sculele, masele suspendate sau alte module.

## Mișcare și verificări

Rotație în jurul X: la alimentare viteza pe fața de sus este +Y, deci ω negativ pe A și B. La inserție A continuă și B inversează prin zero, ambele fețe interioare coboară. La deplasare viteza globală a feței superioare B este `vB − db/dt`. Fanta verticală are `g = 34 − b`, axa `Y = 2810 − b/2`. Cu lama de 4 la Y2810, jocurile laterale înainte de textile sunt 15 și 15−b: **nu închideți la 24 cu lama jos**. Prinderea se limitează în efort și se confirmă înainte de retragere. Cursa extremă e o verificare de gabarit, nu o comandă de strivire.

- [Control geometric](verifica.py): 261 solide valide și etichete identice cu lista, 33.930 perechi, 611 contacte, zero interferențe, zero izolate la 0,001 mm și zero erori de distanță. Am decalat trei perechi de tălpi, degajat suporturile returului B, restabilit contactul traversei de efort cu obrazele și așezat cele 16 capete înecate în scaune.
- Profile analitice: câte 4 sferturi de cerc interioare R30 și 4 exterioare R31,5 pe buclă, 96 contacte cu tamburii, suprafața la Z950, rosturi de 3. Gardă pat–manta 6,321 nominal, minimum 5,064 la probele întinzătorului; contrapat–manta 4,858. Cele două extreme ale fiecărui reglaj au fost verificate pe rigide, fără benzi elastice; nu este o verificare continuă a detensionării.
- **Translație continuă 0…24:** 16.160 perechi mobil–fix, 39 candidați. În reperul B, fiecare fix este majorat prin prisma sa măturată pe +Y; barele și tija sunt tratate prin cilindri coaxiali. Volum comun maxim nul la pragul de `10⁻⁵ mm³`, cu atingerile intenționate. Fanta măsurată separat la 25 poziții scade de la 34 la 10; opritoare la ambele capete. Între suportul returului și baza fixă rămân 3 mm. Metoda acoperă translația nominală **în AB**, nu deformarea, frecarea, toleranțele, furtunurile sau mișcarea celorlalte module.

## Tracțiune și limite

[Calculul local](efort.py) este un **test de sensibilitate la tensiune joasă**, nu selecția de sistem. Ipoteze: 20 N/bandă, 1,8 kg/m², W700 la 600 g/m², accelerație 1,5 m/s², i8, η0,80. La 0,60 m/s rezultă 186,33 rot/min la tambur și 1490,62 la motor. `Fcap = 2nT₀ tanh(μ·π/4)` la înfășurare 90°; `M = F·0,03075`. Caz mediu/sever: μ pat pornire 0,28/0,50, mers 0,20/0,35, μ tambur 0,25/0,15, apăsări suplimentare 40/80 N, alte rezistențe 25/60 N. Nu adunați cazurile.

| Caz | Cuplu cerut tambur A / B | Rezervă de aderență A / B | Putere mecanică de vârf motor A / B |
|---|---:|---:|---:|
| Mediu | 2,69 / 1,85 N·m | +28,84 / +9,64 N | 71,7 / 51,2 W |
| Sever | 5,23 / 3,96 N·m | **−99,70 / −86,63 N** | 133,6 / 102,7 W |

În sever **ar patina**; în mediu, dacă doar 9 benzi A preiau tot efortul, lipsesc 17,69 N. Nu rezolvați doar prin creșterea puterii. Verificați μ, pretensionarea relaxată, acoperirea la Ø60 finit, contactul central și deformarea. La ipoteza locală: reacții medii estimate pe lagărele de lângă motor 317/221 N; săgeată retur 3,14/1,47 mm, pat 0,030/0,012 și traversă 0,109/0,091 mm pentru greutate și încă 50 Pa uniform pe pat. Modele simplu rezemate, nu probe de planeitate sau oboseală. B mobilă ~38,2 kg cu motor ipotetic de 5,5 kg: ~30,5 N inerție la 0,8 m/s², încă 30…75 N de frecare presupusă, înainte de strângere.

**Înainte de selectare:** [studiul de sistem](../Selectie/) testează alte ipoteze. La 0,3% pretensionare sunt necesari 8,81 mm de reglaj pe A; la 0,5%, **14,66 mm depășesc retragerea disponibilă de 10** pornind din nominal. Nu refolosiți săgeata locală de la 20 N pentru o bandă mult mai rigidă. Corpul motorului este o rezervare cu alezaj Ø18, pană 6×6 și ureche proprie, nu un produs verificat. Actuatorul rezervat are Ø40, tijă Ø12, cursă internă 32 și utilă 24; referința de calcul cu tijă Ø16 nu este interschimbabilă fără refacerea interfețelor. Păstrați blocată fabricarea până la alegerea componentelor, probele pe textile și evaluarea de siguranță.

Reproducere din acest director, Python cu build123d 0.13, fără `-O`: `export OPENBLAS_NUM_THREADS=1`; apoi `python -B ab.py`, `python -B verifica.py --inspect` (necesită CLI `inspect`), `python -B efort.py`. SHA-256 al STEP se regăsește în ambele rezultate JSON. Fără `--inspect` se refolosesc datele inspecției anterioare pentru același STEP.
