# Presoare pasive, numărul de role și ghidajele benzilor

> **R35.** Acest document păstrează și soluții din etapele anterioare. Pentru piesele active, prinderi și dimensiuni au prioritate [starea actuală](../../STATUS.md), [registrul de atelier](../Atelier/BOM_R35.csv), [rampele](../modules/Longitudinal/README.md) și [pivotarea 31/32](R35_Pivoti_coaxiali.md).

Fotografiile și observația de pe utilaj arată cum se poate construi o casetă pivotantă cu doi tamburi terminali, un tambur întinzător și câte un arc de apăsare la fiecare capăt. Intrarea oblică permite pachetului să ridice caseta. Axa posterioară oferă un pivot comun. La rotația întregii casete, interaxele rămân constante, iar întinzătorul reglează banda la montaj. Dacă se ridică doar rola de apăsare într-o casetă fixă, lungimea traseului se schimbă și întinzătorul devine și compensator dinamic.

Pentru montajul cu ax comun, lagărele de pe cadru susțin axul; articulațiile prinse de casetă îi permit să pivoteze. Prevede opritoare elastice și acces la reglajul capetelor. Arcurile de apăsare lucrează simetric pe cele două laterale. Ancorele lor se prind de tabla structurală, iar pe elementul mobil se așază astfel încât linia arcului să păstreze un braț de pârghie care apasă în toată cursa. Reglează pretensionarea simetric și măsoară presiunea la ambele capete.

## Ce role se pot scoate

Brevetul descrie explicit câte doi tamburi terminali pentru presoarele 21 și 22. Dispozitivele 41 și 42 furnizează apăsare elastică. La nivelul de jos, 31 are apăsarea 43, iar o parte din 32 este solidară cu peretele B al F1. Figura 5 arată role de deviere pe traseele inferioare. [Brevet Jensen EP0612879B1, descriere și fig. 5](https://patents.google.com/patent/EP0612879B1/en#description)

| Presor | Rezultatul scoaterii rolelor la cotele actuale | Decizie de proiectare |
|---|---|---|
| 21, F1–A | Doi tamburi în CAD. | Întindere din fantele unei axe. Cursa elastică este funcție separată. |
| 22, F1–B | Cu numai rolele terminale, jocul minim urcă de la 6,82 la 11,15 mm. Pachetul modelat de 7,5 mm trece cu 3,65 mm până la presor, deci nu îl antrenează. | Doi tamburi sunt posibili după reconstrucția înălțimii și a intrării. Modelul montat păstrează rola intermediară. |
| 31, evacuare | Doi tamburi terminali lasă 76,49 mm și pierd contactul chiar la anvelopa de 72 mm. Cu trei role la pozițiile actuale, păstrând rola de apăsare, cursa schimbă lungimea benzii cu 31,25 mm. Varianta cu patru role și compensator păstrează secțiunea utilă, dar cere 44,79 mm de cursă de compensare, față de 22,07 mm în modelul actual. | Cinci role în modelul de referință. O casetă rigidă pivotantă de tipul fotografiat trebuie repoziționată ca ansamblu pentru a păstra apăsarea cu mai puține role. |
| 32, captare F2 | Cu doi tamburi terminali apare contact la repaus după intrarea pachetului. Ridicarea locală cere totuși compensarea a 36,45 mm de lungime. Încercarea directă cu trei role, inclusiv 32.3 în poziția existentă, nu a dat o buclă validă pe întreaga cursă. | Patru role în modelul de referință. Pentru trei role merită reconstruită caseta, cu axele solidare și gura de intrare verificată în 47 și 49. |

[Programul comparației la aceleași cote](../modules/Presoare/studiu_numar_role.py) · [Rezultatele secțiunilor Y/Z](../modules/Presoare/Audit_numar_role.json)

Tensionarea prin fante și două șuruburi este compatibilă cu mersul reversibil dacă geometria casetei rămâne constantă. Orice rolă de deviere rămasă trebuie să îndeplinească o funcție precisă, de exemplu ocolirea unei bucle adiacente sau compensarea cursei. O rolă înclinată pentru a corecta mersul lateral într-un sens poate împinge banda lateral în sensul opus după inversare. [Ghidul Habasit pentru benzi textile, pp. 15–16 și 25–27](https://www.habasit.com/-/media/Project/Habasit/NewWebsite/Downloads/Products/General-conveyor-belts/Fabric-Conveyor-Belts-Engineering-Guide.pdf)

## Apăsarea și forța necesară pentru antrenare

Pentru o casetă pivotantă, forța normală estimată este `N = (M_g + F_s1 × d_s1 + F_s2 × d_s2 − M_opus) / d_N`. Brațele sunt distanțele perpendiculare dintre pivot și liniile forțelor. `M_g` este momentul greutății, iar `M_opus` însumează momentele care ridică ansamblul. Verifică semnul și forța la repaus, la începutul ridicării și la grosimea maximă. La brațele locale ale modelului montat, pretensionarea benzilor poate ridica rola. Calculul cu o pretensionare **ipotetică** de 20 N pe bandă arată reacții către sus de **22,5–73,0 N la 31** și **77,1–87,3 N la 32**, înainte de greutate și arcuri. Aceste intervale se recalculează cu tensiunea benzii cumpărate. [Calculul reacțiilor](../modules/Presoare/Audit_forta_presoare_R31.json)

În mers stabil, rezistența echivalentă la suprafața benzii include `Σ(M_tambur/r)`, flexarea benzii și frecarea accidentală în ghidaje. La pornire și inversare se adaugă inerția tamburilor și a benzilor. La contact prin prosop, forța disponibilă este limitată de cea mai slabă dintre interfețele bandă inferioară–prosop și prosop–bandă superioară. Se folosește forța normală preluată de benzile care ating efectiv prosopul.

| Tamburi | Forța din pierderile în tamburi, exemplu cu 0,04 N·m per tambur și rază 29 mm |
|---:|---:|
| 3 | 4,14 N |
| 4 | 5,52 N |
| 5 | 6,90 N |

Valorile exemplifică efectul numărului de tamburi. Cuplul din tabel este o ipoteză. Pe banc se măsoară separat forța de pornire și forța în mers ale buclei presoare, la întinderea de lucru, în ambele sensuri. Un șnur înfășurat pe tambur și un dinamometru dau cuplul prin produsul dintre forța măsurată și raza de înfășurare. Apoi măsoară forța la care alunecă fiecare interfață, cu mostre din cele mai subțiri și cele mai groase prosoape și cu apăsarea de lucru. La inversare urmărește vitezele benzii superioare și inferioare până la stabilizare. Reglează arcurile astfel încât prinderea să fie repetabilă și tivul să nu se oprească în gura casetei.

## Ghidaje închise

Fiecare bandă trece pe ramura potrivită prin propria fereastră închisă pe contur. La stabilirea ferestrei se măsoară lățimea maximă a benzii, grosimea la îmbinare, deriva laterală și excursia pe toată cursa. Pieptenele poziționează lateral. În mers normal, banda trebuie să aibă joc pe toate laturile, iar muchiile trebuie să fie rotunjite. O fereastră separabilă cu traversă prinsă în șuruburi rămâne închisă în exploatare și permite extragerea unei benzi fără desfacerea ei.

Piesa LF de la racordul cu F1 sprijină trecerea textilei între mesele 29 și 19. Ghidajul închis care urmărește banda este o interfață diferită și se amplasează în afara traseului prosopului. La 21, 22, 31 și 32, așezarea pe retur trebuie verificată cu presorul la ambele capete de cursă, inclusiv cu îmbinarea între fălcile ferestrei. La 34 verificarea include pozițiile 47/49 și tranziția. Cotele finale ale tuturor ferestrelor depind de banda și îmbinarea alese.

## Traseul păstrat

F1 folosește lama 16. Benzile 19 și 20 duc prosopul spre +Y până la centrare. La pliere, 20 inversează și fețele active ale canalului duc materialul în jos. Presorul 22 trebuie să poată urmări inversarea prin contact, iar 21 urmărește 19. Pentru 50 × 90 cm, 34 în poziția 49 duce pachetul cu șase straturi direct sub 31, către 50. La variantele de 70 × 140, 90 × 180 și 100 × 200 cm, 34 primește spre −Y în 47, inversează spre +Y cu impulsul jetului 39 și capturează pachetul sub 32. După oprire se indexează 49, iar banda duce pachetul spre −Y și 50. Banda presorului rulează în același sens liniar cu banda de jos la fețele care ating prosopul. [Brevet Jensen, secvența din fig. 1 și 5](https://patents.google.com/patent/US5540647A/en#description) · [Secvența offline](../control/R31_secventa_F2.py)
