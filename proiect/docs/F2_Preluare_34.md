# F2 · Prinderile presoarelor și preluarea cu aerul oprit

Aceasta este analiza R29 cu tuburile în pozițiile inițiale. Studiul R30 verifică inversarea cu tuburile scoase și noua poziție a jetului 39. [F2 R30](F2_Pliu_R30.md)

## De ce presorul 32 este prins de F1

În brevet, peretele mobil 8 deplasează transportorul din aval al F1 și o parte a transportorului superior 32. Mișcarea păstrează racordul în dreptul laturii mobile a rostului. Presorul 31 formează culoarul spre evacuare cu banda 34 și are apăsare elastică documentată prin reperul 43. [Brevet Jensen US5540647A, fig. 1 și 5](https://patents.google.com/patent/US5540647A/en#description)

| Interfață R29 | Ce se deplasează | Montajul verificat |
|---|---|---|
| Șinele HGR20R ale F1 | Caseta B și consolele 32-G se mută împreună pe Y, de la −12 la +16 mm. | Două șine de 840 mm și patru patine HGW20CC. Pe fiecare obraz B, cele două console 32-G prind în patru găuri Ø9 pentru M8, la Y3070 și Y3280 cu Z720/Z744. |
| Ghidajele MGN15R ale presoarelor | Presorul 32 se poate depărta suplimentar cu +40 mm pe Y și +40 mm pe Z. Presorul 31 poate urca cu 40 mm și se retrage în sensul −Y. Rolele, benzile și motorul fiecărui presor se mișcă împreună. | Patru șine MGN15R L150 și patru patine MGN15H pe fiecare presor. Cursa oblică este 56,57 mm. La deschiderea maximă rămân 15,03 mm între extremitatea patinei și capătul șinei. |
| Suportul fix al presorului 31 | Presorul 31 își face cursa față de cadru și de obrazul fix F1-A. | Primul suport este pe montantul de la Y2340. Al doilea prinde la Y2655, Z680/Z715. |

Fețele de reazem au contact în CAD la trei combinații de deschidere. Ghidajele oblice ale întregii casete sunt soluția proiectului pentru reglarea culoarului. Rămân de proiectat prinderea completă, opritoarele și mecanismul de preîncărcare. Masa estimată numai pentru metal este de 23 kg la 31 și 19 kg la 32. Pentru 31, ridicarea pe șina înclinată la 45° cere deja aproximativ 160 N înainte de motor și frecare. Două pistoane Ø20 la 2,5 bar dau aproximativ 157 N teoretic. Selecția existentă de probă trebuie recalculată după cântărire și măsurarea forței. [Modelul presoarelor](../modules/Presoare/Presoare.scad) · [Cotele de montaj](../modules/Presoare/README.md)

## Simulare în ambele sensuri

Banda 34 se rotește deja la 180 mm/s în sensul de preluare. Jeturile 39 și 40 sunt oprite, iar tuburile Ø18 rămân în pozițiile din CAD. Am folosit ieșirea F1 R29 la Z570 și grosimi ilustrative ale pachetului în șase straturi de **15 mm** la 50 × 90 cm și **36 mm** la 100 × 200 cm. Secțiunea frontală a pachetului este un contur circular de acel diametru. Modelul verifică o coborâre verticală și apoi **300 mm** pe suprafața activă, cu un eșantion la 1 mm. Pozițiile 47/48 folosesc retrageri geometrice 31/32 de 25/24 mm, iar 49 folosește 20/20 mm. Simularea presupune că frecarea pune pachetul în mișcare după contact. Valoarea frecării, alunecarea dintre straturi și compresia reală se măsoară cu frotir.

| Poziția rolei 35 și sensul benzii 34 | 50 × 90 cm, pachet 15 mm | 100 × 200 cm, pachet 36 mm |
|---|---|---|
| 47, −Y către 31 | Cade pe 34 și are culoar liber în zona urmărită. | Cade pe 34. Conturul atinge tubul 39 după circa 13 mm. Pragul geometric este 30,07 mm. |
| 47, +Y către 32 | Cade pe 34 și are culoar liber în zona urmărită. | Cade pe 34. Conturul atinge tubul 40 după circa 19 mm. Pragul geometric este 22,07 mm. |
| 48, +Y către 32 | Cade pe 34 și are culoar liber în zona urmărită. | Contact la tubul 40. Pragul geometric este 35,55 mm. Poziția 48 vine din configurația de referință cu trei poziții. |
| 49, −Y către 31 | Culoar liber în zona urmărită. | Culoar liber în zona urmărită. Pragul este 40,38 mm, limitat de presorul 31 la reglajul analizat. |
| 49, +Y către 32 | Culoar liber în zona urmărită. | Culoar liber în zona urmărită. Pragul este 47,57 mm. Sensul +Y este o probă de preluare, iar evacuarea 50 este spre −Y. |

În 47, un calcul cu tuburile scoase din geometrie dă praguri de **38,01 mm spre 31** și **40,27 mm spre 32**, la aceleași poziții ale presoarelor. Acest calcul identifică tuburile montate ca obstacol pentru pachetul de 36 mm din scenariu. La pornirea oblică sau la un tiv decalat cu 8 mm spre −Y, ambele pachete din simulare pot lovi tubul 39 chiar în cădere, inclusiv în 49. Căderea centrată are circa 3,53 mm rezervă la tubul proximal pentru 50 × 90 și 5,79 mm pentru piscină.

La 47, panta de la aterizare favorizează −Y. În sensul opus, 34 începe pe o urcare de circa 8,3°. Pentru un corp liber pe această pantă, frecarea statică trebuie să depășească aproximativ 0,15, înainte de efectele frecării interne a pachetului și ale alimentării din F1. La 49 spre −Y, urcarea inițială este de circa 2,75°. Proba de 300 mm se termină înainte de întreruperea de circa 6,3 mm în proiecția suprafeței active, la Y2531–2537. Trecerea peste această întrerupere și până la evacuarea 50 cere verificare cu tivul. [Datele simulării](../modules/Presoare/Audit_preluare_34.json) · [Scriptul reproductibil](../modules/Presoare/simuleaza_preluare_34.py)

## Formarea celui de-al doilea pliu

Banda 34 poate prelua și orienta capătul care coboară. Pentru plierea a doua, trebuie capturat **mijlocul** pachetului între banda 34 și presor, în timp ce banda inversează. Brevetul folosește jetul 39 sau 40 la această inversare. Referința PLC curentă primește în −Y, apoi la prosopul de piscină de 2.000 mm inversează după o deplasare nominală de 500 mm de la reperul calibrat. În acel moment restul pachetului poate fi încă alimentat de F1. Confirmarea preluării și măsurarea pliului urmăresc atât encoderul de pe 34, cât și viteza suprafețelor 31/32. [Brevetul, secvența pliurilor](https://patents.google.com/patent/US5540647A/en#description) · [Referința PLC](../control/R25_secventa_transversala.py)

Pentru confirmarea fără aer la banc, se marchează capătul și mijlocul, se menține 34 în sensul ales înainte de predarea F1 și se urmăresc intrarea în culoar și ieșirea completă. Se începe în 49 spre 31, apoi se repetă în 47 spre ambele părți cu grosimea măsurată. Proba formării F2 cere o inversare la mijloc, observarea celor două brațe și măsurarea pachetului în 12 straturi. La 100 × 200 cm, un pachet ipotetic de 72 mm în 12 straturi depășește chiar și jocurile maxime din culoarele 47/+Y și 49/−Y, de circa 60 și 58 mm. Se măsoară grosimea sub presiunea de lucru înainte de a decide despre jeturi sau degajare suplimentară.
