# R37 · Arhitectura minimă de banc pentru plierea prosoapelor

**Propunere de studiu pentru o singură piesă pe ciclu. Fabricația și probele motorizate rămân blocate.** Documentul descrie semnale, stări și criterii de probă. Nu conține o schemă de cablare, un program de utilaj sau o evaluare de conformitate.

## 1. Ce se poate verifica separat

| Etapă | Configurație minimă propusă | Ce trebuie demonstrat înainte de integrare |
|---|---|---|
| LF 28/29 | Intrare măsurată, rampe fixe H45, două lame și șabloane blocate pe format | Poziția fiecărui tiv, acoperirea laterală, cele două pliuri, retragerea ambelor lame |
| F1 și transport 34 | Pachet pregătit separat, A/B independente, lamă 16, 31/32, 35/37, J40 și evacuare 50 | Predare, poziție mediană, cedare, captură și oprire după evacuare |
| Integrare | Aceleași măsurători, rezervare comună a traseului și accept aval | Loturi mixte, refuz alimentare, schimbare format și recuperare după defect |

Pentru fiecare etapă propunem un automat programabil de proces (PLC) cu intrări pentru encodere și captură de fronturi, o interfață locală de operator (HMI), un jurnal cu ceas monoton și o funcție de protecție independentă de secvențiere. Un calculator poate analiza jurnalul offline. [Modelul Python](../control/R37_secventa.py) primește valori sintetice. PLC-ul, interfața, achiziția și protecțiile rămân de proiectat.

La **W500**, după F1, 34 merge direct spre −Y prin 31 și 50, fără J40. Pentru **W700, W900 și W1000** urmează avans +Y și o singură inversare spre −Y cu J40. Pe banc se studiază o singură configurație mecanică la un moment dat. Referința 47 → 49 cere menținerea pachetului. [Alternativa cu 49 fix](R37_F2.md) cere 32 coborât cu 46 mm și blocarea permanentă în 49. Comutarea software între ele nu poate substitui verificarea montajului. Plierea longitudinală pneumatică `AirLF` rămâne un experiment separat.

## 2. Intrări și ieșiri de studiu

Fiecare rând grupează semnale funcționale. Nu reprezintă un număr de borne. Intrările de poziție, forță și presiune au nevoie de valoare, unitate, timp și stare de validitate. La o măsurare lipsă se blochează tranziția. Pentru semnalele memorate se propune controlul vechimii și al succesiunii, inclusiv după întreruperea comunicației.

| Grup | Intrări propuse și punct de observare | Rezultat logic urmărit | Legătură cu modelul |
|---|---|---|---|
| P0 · permisii | Pornire distinctă, oprire normală, permisie externă, stare senzori, presiune dinamică și accept aval | Refuzul piesei sau memorarea defectului în ciclu | `Inputs.start`, `permission`, `sensors_ok`, `pressure_ok`, `free50`. Stopul operatorului rămâne de integrat |
| P1 · intrare | Două profiluri transversale în poziții cunoscute, prezență front/coadă, encoder de măsură și grosime tiv | Lățime, lungime, centrare, rotație și decizie de admitere | `Textile.admitted` și `reserve` primesc rezultate calculate în amonte |
| P2 · LF | Pozițiile X stânga/dreapta, bandă oprită, șabloane blocate, piesă poziționată, jet LF inhibat | Ținte PARK → READY → pliu stâng → READY → pliu drept → READY → PARK | `MechanicalLF.tick`, apoi `mechanical_lf_done` |
| P3 · F1 | Preluare, reper, rost, ieșire, encodere și viteze A/B, poziție și blocare B, lamă sus/jos | Ținte A/B, faza lamei, urmărire 34, cerere de cedare | [CycleF1](../control/F1_secventa.py), [HandoffF1](../control/R36_secventa.py). Cuplarea la banc rămâne de făcut |
| P4 · predare | Ieșire F1, coadă liberă, lamă retrasă, forțe reziduale A/B, urmărire și cedare confirmate | Menținerea rezervării, permisiunea de inversare | `f1_exit`, `tail_clear`, `blade_up`, `residual_a_n`, `residual_b_n`, `tracking_ready`, `release_ready` |
| P5 · traseu | Capete 47/49, blocare și progres 35, poziție 37 față de curba de compensare, configurație 32, cursă presoare și contact textil | Cerere 49 numai pe traseul indexat. Blocare la configurații incompatibile | `Cycle34.tick`, `fraction35`, `error37_mm`, `lowered32`, `press_travel_ok`, `hold_ok` |
| P6 · F2 | Encoder semnat 34, viteză măsurată separat, prezență 32, reper median independent, intrare 31 și presiune la colector | Țintă de poziție, reper de frânare, sens și impuls J40 unic | `Cycle34`, `_Fixed49`, `Commands.target`, `brake_at`, `speed`, `jet40` |
| P7 · evacuare | Fronturi la 31 și 50, coadă F1, accept aval distinct de prezența la 50, viteză și encoder la oprire | Piesă evacuată, oprire confirmată, apoi eliberarea rezervării | `mouth31`, `output50`, `free50`, `Cycle34._stop`, `done` |

La intrare, lungimea de observare trebuie să permită măsurarea cozii înaintea angajării pe rampe. Interaxul de circa 355 mm al lui 28 nu asigură singur măsurarea unui prosop de 900 mm. Pe primul banc se poate măsura piesa întinsă separat, apoi se reconfirmă poziția la intrare. Pentru W500, filtrul provizoriu cere 495–505 mm, maximum ±5 mm și ±0,25°, tiv peste zero și de cel mult 8 mm, cu acoperire integrală a celor 25 mm pe ambele benzi. [Pragurile R37](R37_Control.md) includ ipoteza lungimii nominale.

**Două verificări încă lipsesc.** Poziția finală a unei lame confirmă deplasarea mecanică. Așezarea fiecărei clape trebuie urmărită separat, inițial prin marcaje și înregistrare optică. La F1, secvența existentă modelează deja tragerea în rost la inserție. Condiția `blade_up` din R37 verifică predarea către 34. Rămâne de verificat separat dacă materialul este tras cât timp lama se retrage și cum se limitează această mișcare fără pierderea capturii.

## 3. Poziționare și temporizare

1. **Calibrarea poziției.** Pentru fiecare encoder se măsoară factorul k în mm pe impuls și semnul. Se înregistrează contorul N la fiecare front. Deplasarea este k × (N₂ − N₁). La aceeași fotocelulă, diferența dintre coadă și front estimează lungimea în mișcare monotonă. Se compară cu lungimea măsurată independent înainte de LF și după F1. Patinarea sau schimbarea sensului invalidează o estimare simplă.
2. **Controlul mișcării.** Se compară deplasarea cu (v₁ + v₂) × Δt / 2. Viteza dedusă din aceleași impulsuri nu oferă verificare independentă. La 300 mm/s, 20 ms înseamnă 6 mm. Pentru un reper de ±2 mm trebuie studiată memorarea poziției chiar la front, cu măsurarea latenței totale. Limita software de 25 ms nu garantează precizia de poziționare.
3. **Poziționarea F2.** E₀ este poziția encoderului 34 la frontul de ieșire F1. Ținta de studiu este E₀ + L/4 + corecția căderii + corecția alunecării. Frânarea se anticipează cu v²/(2a) + vτ. La 180 mm/s, 700 mm/s² și 40 ms rezultă 30,34 mm. Poziția finală se confirmă prin oprire și reper median marcat. O celulă acoperită permanent indică prezența, fără a identifica mijlocul. Procedeul pentru material nemarcat rămâne deschis.
4. **Inversare și J40.** Se cer menținerea materialului, cedarea F1, traseul blocat în 49, 31 disponibil, deplasare și viteză efective spre −Y. Exemplul din [testele R37](../control/test_R37.py) folosește pragul de 40 mm/s, fereastra de 45 mm și durata de 100 ms. Sunt date sintetice. Se vor măsura întârzierea valvei, presiunea, debitul și deplasarea pliului. La ratarea capturii, jetul nu se repetă automat.
5. **Evacuare.** Fronturile de la 31 și 50 trebuie să corespundă pozițiilor și lungimii finale. `EVACUATED` păstrează rezervarea. `STOPPED` cere viteză indicată zero și variație de encoder de cel mult 0,25 mm timp de 120 ms. O citire suplimentară confirmă traseul liber pentru `COMPLETE`. Limita de 1 s pentru oprirea de proces este un prag de simulare.

## 4. Protecții, defect și resetare

**Oprirea de urgență (E-stop)** trebuie să fie accesibilă în fiecare mod. Acționarea ei trebuie să oprească și modulele asociate care ar continua să creeze pericol. Cererea rămâne memorată până la deblocare intenționată. Deblocarea permite pregătirea unei porniri ulterioare. Apărătorile și interblocările rămân necesare la lame, role, transmisii și alimentare. Vezi [Directiva 2006/42/CE, anexa I, §1.2.3–1.2.4.4](https://eur-lex.europa.eu/legal-content/RO/ALL/?uri=celex%3A32006L0042), [ISO 13850](https://www.iso.org/standard/59970.html) și [ghidul HSE privind protecțiile](https://www.hse.gov.uk/work-equipment-machinery/introduction.htm).

Pentru banc se propune ca dispozitivele de urgență, interblocările și confirmările elementelor finale să fie tratate printr-o funcție de siguranță independentă. PLC-ul de proces primește doar starea permisiei și diagnosticul. Alegerea între releu și automat de siguranță, nivelul de performanță necesar, reacția fiecărei axe și a pneumaticii, timpul maxim și distanțele de protecție depind de evaluarea riscurilor. Se ia în calcul inclusiv căderea lamei la pierderea presiunii. Referințele de proiectare sunt [ISO 12100](https://www.iso.org/standard/12100?browse=tc) și [IEC 60204-1, ediția 6.1](https://webstore.iec.ch/en/publication/71256). Fișele publice indică domeniul standardelor. Proiectul de siguranță și validarea acestuia aparțin specialiștilor competenți.

**La deblocare sau mentenanță**, oprirea de urgență nu asigură izolarea energiilor. Procedura trebuie să prevadă separarea și blocarea surselor electrice și pneumatice, verificarea izolării, controlul aerului rezidual și al energiei din arcuri și susținerea pieselor care pot cădea. Vezi [HSE, întreținerea echipamentelor](https://www.hse.gov.uk/work-equipment-machinery/maintenance.htm) și [ISO 14118](https://www.iso.org/standard/66460.html).

| Eveniment | Reacție de proces propusă | Condiție pentru următorul ciclu |
|---|---|---|
| Stop normal | Prioritate față de Start, inhibare alimentare, oprire coordonată și păstrarea stării piesei | Traseu verificat, piesă rezolvată și o nouă comandă Start |
| Defect de senzor, blocaj sau pierdere permisie | Memorarea primei cauze, refuzul noilor cereri de mișcare sau jet. `FAULT` rămâne memorat în model | Cauză eliminată, verificarea pozițiilor și resetare deliberată |
| E-stop sau deschiderea unei protecții | Reacție prin funcția de siguranță, independentă de HMI. Marcare ciclu întrerupt | Verificare zonă, restabilirea protecțiilor, rearmare separată și resetarea procesului |
| Revenirea tensiunii, aerului sau comunicației | Stare blocată, abandonarea comenzilor vechi, poziții necunoscute până la reconfirmare | Start eliberat, confirmări noi și o nouă acționare voluntară |

**Resetarea propusă** cere poziții cunoscute, lipsa mișcării, traseu verificat și cauza eliminată. Ea nu inițiază mișcare, revenire automată la origine sau impuls de aer. Dacă lipsesc referințe, recuperarea rămâne blocată până la definirea unei proceduri specifice. În Python, fiecare instanță `Cycle34` deservește o singură piesă. Rezultatul gol `Commands()` exprimă absența unei cereri software. Reacția fizică a instalației nu este simulată.

## 5. Interfața locală și probele de defect

Ecranul principal propus arată formatul, configurația 35/32, etapa curentă și prima condiție care împiedică avansul. Pagina de diagnostic afișează starea și vechimea fiecărei măsurători, poziția țintă și reală, vitezele, presiunea și forțele A/B. Schimbarea rețetei cere linie liberă și oprită. Confirmarea mesajului, resetarea procesului și pornirea sunt acțiuni distincte. Jurnalul păstrează rețeta, piesa, timpul monoton, fronturile, contoarele, prima cauză, starea dinaintea defectului și rezultatul inspecției pliului. Piesele evacuate și cele acceptate se numără separat.

| Probă | Rezultat așteptat | Acoperire |
|---|---|---|
| P1–P2 · măsurare lipsă, tiv peste limită, poziție imposibilă, jet LF neinhibat | Refuz sau defect fără pliu următor | `test_h45_limits`, `test_h45_sequence` |
| P3–P4 · lamă neretrasă la predare, forță lipsă sau excesivă | Blocarea predării ori a inversării | `test_failures`. Mișcarea efectivă în rost necesită probă separată |
| P5–P6 · 32 incompatibil cu 35, salt de poziție, eroare 37, encoder divergent, reper median pierdut | Defect memorat, fără continuarea ciclului | `test_failures`, `test_false_complete` |
| P7 · coadă ori 32 eliberate prematur, aval ocupat, viteză reziduală, termen depășit | Nicio confirmare de ciclu complet | `test_false_complete`, `test_timeout`, `test_failures` |
| P0 · Start menținut, pierdere HMI, revenire energie, resetare repetată | Nicio reluare sau comandă memorată executată automat | Probă de integrare propusă, absentă din model |
| Protecții · oprire de urgență, acces, pierdere de energie și defect al elementului final | Stare sigură definită pe fiecare pericol, reacție măsurată, fără repornire | Plan de validare separat, de aprobat înainte de probele motorizate |

Regresiile logice se reproduc din rădăcina proiectului cu `python -B proiect/control/test_R37.py -v`. [Cronograma de lot](../control/R37_cronograma.py) compară timpi ipotetici de rezervare. Niciun rezultat software nu certifică oprirea fizică, calitatea pliului sau siguranța operatorului.
