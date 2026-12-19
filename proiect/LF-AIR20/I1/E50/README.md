# E50 · casetă activă pentru evacuare

**C380-I1 · studiu de integrare, nu documentație de execuție.** E50 înlocuiește șorțul 50 și suporții săi cu o bandă orizontală acționată independent, în sensul **−Y**. Cele două formate folosesc aceeași casetă. Nu se schimbă 34, 31A, 31B și nici cadrul principal. Scopul este predarea controlată, cu confirmarea cozii. Panta [șorțului anterior](../../aval/Iesire_50.md), 52/190, nu dovedea că un prosop se va opri: frecarea, umiditatea, viteza și contactul cu 34 nu au fost măsurate.

[STEP în mm](E50.step) · [GLB de inserat](overlay.glb) · [Manifest](overlay.json) · [Plan cotat](Plan.svg) · [Secțiune de transfer](Transfer.svg) · [BOM](BOM.csv) · [Inventar pe solide](Piese.csv) · [Rezultate](Verificari.json) · [Interfața pentru control](interfata.json)

![Secțiune centrală, cu rosturile dintre cele două benzi și punte](Transfer.svg)

## 1. Ce se montează și ce se păstrează

Reperul este [Mese_C380.glb](../../mese/Mese_C380.glb), W700 de referință. X este transversal, Y crește în sensul alimentării inițiale, Z în sus. STEP folosește milimetri în acest reper. Pentru ambele GLB, după transformarea nodului în coordonate globale, `(x,y,z) = (X,Z,−Y)/1000` în metri. E50 se adaugă **fără o nouă rotație sau translație**. Din 1.165 de noduri se elimină exact `Presoare · 50 01` și `Presoare · 50 02`. Cele 86 de noduri noi au prefixul `E50_I1_`. Rezultă 1.249 de noduri pentru **bază + E50**, înainte de celelalte modificări I1. Cele patru seturi `Evac_*` există deja în bază și nu se dublează în STEP.

![Casetă E50 în plan și detaliul tălpii amonte](Plan.svg)

| Reper din [lista de materiale](BOM.csv) | Execuția reprezentată, mm | Ce trebuie închis |
|---|---|---|
| 01–06 · covor, role, arbori | Bandă 370 × 1,2, X515…885. Două mantale Ø40/35, lungime 390, cu câte doi butuci. Arbori Ø18, fusuri Ø12, două reazeme 12 × 28 × 8 pe arbore și inele exterioare. Axe la Z568,8. | Compatibilitate diametru minim de înfășurare, îmbinare, aderență, centrare, ajustaje, legătură de cuplu butuc–arbore–manta, reazem de localizare și reazem cu libertate axială. Nu s-au ales coduri de catalog. |
| 07–13 · obraji, sănii, acționare | Nas fix la Y1609. Motor pe dreapta (+X), ax la Y1049 nominal. Arborele ajunge la X990. Anvelopă cilindrică Ø84, X956…1121, cu alezaj Ø12, angajare 34, talon pentru reacție 2 × M6 și rezervă până la Z650 pentru conector. | Grup cu reductor și codor de ales. Prinderea pe arbore tubular, izolarea sarcinii radiale, compensarea nealinierii, cablul și raza sa de curbură sunt deschise. Dacă grupul real nu încape, se reface integrarea; nu se micșorează fictiv reperul cumpărat. |
| 14–18 · punte și pat | Punte demontabilă din inox, lățime 462. Profil util Y1624…1644, Z582,5…590,5, muchii R0,6, două capete lărgite și șuruburi M4 îngropate la X481/919, Y1626. Pat 408 × 491 × 4, Y1087…1578, Z superior 588,8, trei nervuri prinse lateral la Y1110/1325/1550. | Finisajul punții și patului, rigiditatea, fixarea pe dos a nervurilor, scamele și frecarea dosului benzii; fără capete de șurub în calea produsului. |
| 19–20 · bariere optice | Două perechi opuse, la Y1520 și Y1100, Z596. Urechi și piulițe separate. | Distanța de lucru, fasciculul, reglajul în Z, reflexiile, neuniformitatea produsului și imunitatea la scame. Senzori de **proces**, nu de protecție. |
| 21–29 · susținere | Două tălpi noi de 43 × 120 × 8 pe Z105. Centrele celor patru găuri Ø9 sunt la X395/1005 și Y1524/1595. Se păstrează M8 × 60, tuburile anti-strivire, șaibele și piulițele [din C380-M](../../ansamblu.py). Montanți amonte 30 × 40 × 3 la Y1560. Aval: doi montanți 40 × 40 × 3 la Y1160, traversă și reazeme M16 pe Z0. | Rezistența lonjeroanelor, sudurile, oboseala, șuruburile, stabilitatea, calarea și ancorarea în pardoseală. Reazemele noi preiau consola, nu se adaugă găuri în cadrul principal. |

Gabaritul nominal al modelului este X359…1121, Y1000…1644, Z0…650, respectiv **762 × 644 × 650 mm**. E50 singur nu prelungește amprenta longitudinală C380-M. Nu rezultă de aici că utilajul întreg, receptorul, apărătorile și accesul se încadrează în ținta de lungime. Detaliul tălpii păstrează axele găurilor, nu conturul lateral vechi: s-a lăsat 1 mm spre suportul limitrof. Filetele sunt convenții cilindrice, unele organe sunt anvelope; volumele nu reprezintă mase de achiziție.

## 2. Transferul pe care trebuie să-l demonstreze bancul

În secțiunea X700 a [bazei](../../mese/Mese_C380.glb), muchia exterioară a benzii 34 la Y1672,08 are Z590,664. La Y1722,08 are Z576,824. Panta măsurată este `(576,824−590,664)/50 ≈ −0,2768`. La Y1644 prelungirea tangentei ajunge la Z598,44, cu **7,94 mm** peste punte. Creștetul real al conturului este Z591,763. Puntea este la Z590,5, iar covorul E50 la Z590. Aceste cote nu simulează curbarea marginii textile.

- **Proiecții în Y:** 28,08 până la prima muchie a punții, 20 pe punte și 15 până la tangenta E50. Total 63,08. Nu confundați cu rosturile radiale și nici cu distanța parcursă efectiv de un tiv. Numai puntea scurtă este pasivă.
- **Jocuri minime măsurate:** 3,648 între 34 și punte, 3,936 între punte și E50 pe STEP (3,937 pe GLB), 3,874 între cele două benzi. Cel mai apropiat element lateral de 34 este obrazul la **3,570**. Dacă închiderea cumulată ipotetică ar fi 2 mm, ar mai rămâne 1,570 mm lateral și 1,648 mm la punte. Acesta nu este un buget de toleranțe aprobat. Măsurați bătăile, îmbinările, săgețile, fuga laterală, regimul termic și poziția după remontare. Un rost mic nu este o distanță de protecție.
- [Cele nouă profile 34](Pozitii34.csv) din [sursa traseului](../../../modules/Transport34/R31_Date_traseu34.scad), translate cu −380 în Y, dau 3,645 mm la punte și 3,871 mm între benzi. Diferența față de GLB este sub 0,01 mm. Comparația locală include și poziții istorice, fără a le comanda în I1. Nu este o verificare continuă a mecanismului 35.

**Rezerva față de 31B.** Folosim distanța până la tangenta 34 din [Acoperire.csv](../../aval/Acoperire.csv). În aproximația cu proiecții drepte, `rezervă = L_pliat − d(31B, tangentă) − ΔY`. Un rezultat negativ înseamnă că ieșirea cozii de sub 31B poate preceda preluarea pe porțiunea plană E50. Nu înseamnă pierderea automată a tracțiunii inferioare pe 34.

| Parcurs | L pliat | d pe 34 | La punte, ΔY 28,08 | La E50, ΔY 63,08 | Suprapunere ideală pe cele două benzi |
|---|---:|---:|---:|---:|---:|
| W500 · LF + F1, 49 direct spre −Y, fără 40 sau indexare | 450 | 308,045 | +113,875 | +78,875 | 386,92 |
| W700 · LF + F1 + F2, 47 apoi 49 și o singură asistare J40 | 350 | 302,904 | +19,016 | **−15,984** | 286,92 |

La W700, circa **0,10 s** la 160 mm/s pot rămâne fără apăsare de sus înaintea tangentei E50. Prioritatea este filmarea transferului peste punte și măsurarea forței rezistente și a deplasării efective. O îmbunătățire a rostului nu validează singură acest interval. Dacă transferul nu se repetă fără desfacere, nu se califică formatul; se revede ghidarea, fără a crește arbitrar forța presorului.

**Rigiditate orientativă.** Din conturul real al punții rezultă `A=107,82 mm²` și `I=470,91 mm⁴` față de orizontala prin centroid. Ipoteză simplu rezemată pe L=438 mm, inox cu E=190.000 N/mm² și ρ=7.900 kg/m³. Cu `q=A ρ 10⁻⁹ g=0,00836 N/mm` și g=9,81 m/s², `5qL⁴/(384EI)=0,045 mm`. O perturbație centrală ipotetică de 10 N adaugă `FL³/(48EI)=0,196 mm`. Nu este o sarcină de proiectare. Calculul nu acoperă răsucirea, lovirea, jocul șuruburilor sau bavurile.

## 3. Acționare independentă, tensionare și urmărire

E50 urmărește **viteza liniară măsurată** a lui 34 în faza de evacuare, nu turația motorului 34. E50 nu copiază avansul +Y al W700, indexarea sau inversarea. La W500 poziția 49 rămâne blocată, fără J40. În ambele cazuri, la predare trebuie să existe confirmarea sensului −Y, a disponibilității receptorului și a sincronizării înaintea frontului. După trecerea cozii, continuarea evacuării se judecă după confirmările fizice, nu după un temporizator. Vezi [logica offline](../Control/README.md) și [semnalele](../Control/Semnale.md).

- Pentru diametre egale, `L_neutră = 2 C + π (D+t)` presupune fibra neutră la jumătatea grosimii. Cu C=560, D=40, t=1,2 rezultă **1.249,43 mm** montați. Cursa simultană ±6 în Y a celor două sănii dă C=554…566 și 1.237,43…1.261,43 mm. Acestea nu sunt lungimi de comandă; `L_liberă = L_montată/(1+ε)` cere alungirea de instalare aprobată de furnizor. Cele două împingătoare M8, contrapiulițele și patru fante 20,6 × 6,6 pe fiecare sanie permit reglajul. Verificați paralelismul independent stânga–dreapta; nu s-a validat o cursă oblică. O abatere suficientă poate consuma cei 10 mm de rezervă pe fiecare capăt al rolei.
- Cu același diametru de pas ipotetic, `n = 60 v / [π (D+t)] = 74,17 rot/min` la 160 mm/s. Codorul este o cerință pentru grupul rezervat, nu o măsurare existentă. Se etalonează mm/impuls direct pe covor și pe 34 sub sarcină și se controlează alunecarea separat. Pentru o eroare relativă constantă de 1%, `Δs ≈ 0,01 (L_pliat−63,08)` dă **3,87 / 2,87 mm** la W500 / W700. Nu este o toleranță admisă.
- Pentru W700 la 600 g/m², `m = 0,7 × 1,4 × 0,6 = 0,588 kg`, iar `m a = 0,470 N` la 0,8 m/s². Aceasta este numai inerția prosopului. Pentru selecție se măsoară rezistența totală la pornire și în regim `F`, fără dublarea termenilor de inerție. La un **exemplu ipotetic** de 25 N la covor, cu raza de pas 0,0206 m și fără pierderi, `M = F r = 0,515 N·m`, `P = F v = 4 W` la 0,16 m/s. Se adaugă inerția rotativă `J α`, pierderi, serviciu termic, accelerații, reacții în lagăre și rezerva aprobată înainte de alegerea motorului. Verificați relația `T₁−T₂=F`, limita de aderență `T₁/T₂ ≤ exp(μ θ)` cu unghi θ≈π și μ **măsurat** pe perechea reală. Nu sunt stabilite pretensionarea și cuplul.

## 4. Senzori și limita responsabilității E50

[Interfața](interfata.json) este comună cu studiile de proces și control. Se urmăresc frontul și coada la **fiecare** dintre `e_in` (Y1520), `e_out` (Y1100) și `aval` (Y950 propus pe receptor). La 160 mm/s, între fronturile de pe E50 se estimează `420/160 = 2,625 s`. Ocuparea ideală a unei bariere este 450/160 = 2,813 s pentru W500 și 350/160 = 2,188 s pentru W700. La W500 cele două bariere pot fi acoperite simultan pe 30 mm; la W700 poate exista un interval cu **ambele libere** pe 70 mm în timp ce produsul se află pe bandă. Niciuna dintre stări nu dovedește eliberarea. Fasciculul la 6 mm peste covor poate rata o margine joasă; validați optic sau reproiectați detecția.

Când coada părăsește `e_out`, mai sunt **45…57 mm** până la axa motorului, în funcție de reglaj. `accept_aval` trebuie menținut pe toată predarea; după front și coadă la receptor se cere revenirea independentă `liber_aval`, plus oprirea confirmată și traseu liber înaintea unui alt articol. Un singur prosop, fără stivuire. În lipsa receptorului și a confirmărilor nu se poate declara evacuarea completă. Timpii din [Scenarii.csv](Scenarii.csv) se bazează pe proiecții Y și viteză constantă. De la tangenta 34 până la coada la Y950, `(1672,08−950+L_pliat)/160` înseamnă circa 7,33 s sau 6,70 s **numai pentru acest segment**. Nu este o demonstrație de 600–800 buc/h. La v=160, latență τ=0,040 s și a=800 mm/s², `vτ+v²/(2a)=22,4 mm`; la 500 rezultă 176,25 mm. Sunt exemple cinematice, nu distanțe de siguranță.

**Interfață de propus receptorului, nu transportor livrat.** Rezervăm pentru verificare un nas de rază exterioară 12,2, nivel superior Z589, X495…905, centru Z576,8, `Y_receptor = Y_motor − 37`, cu o cutie până la Y900, Z520…589. Jocul față de E50 în cele trei reglaje este `√(37²+8²)−21,2−12,2 = 4,455 mm` dacă receptorul este repoziționat mecanic după tensionare. **Nu blocați receptorul la Y1012 independent de reglaj:** la Y_motor=1043, `√(31²+8²)−33,4 = −1,384 mm`, adică interferență. Aceasta este o configurație respinsă, nu un contact în ansamblul livrat. Se cere un reper comun reglabil, blocare și reverificare după intervenții. Volumul ipotetic a fost controlat doar față de E50, nu certifică un transportor terț, rostul de transfer al tivului, susținerea, viteza receptorului sau accesul.

## 5. Montaj, extragere și limitele verificării

[Verificari.json](Verificari.json) conține perechile critice și metoda este în [verifica.py](verifica.py). Controlul rulează pe fișierele recitite, nu pe imagine.

- Fiecare dintre cele 86 de solide STEP are volum pozitiv și o singură componentă. Pentru fiecare dintre trei reglaje în Y (0, −6, +6), se filtrează 3.655 perechi prin cutii aliniate la axe, apoi se măsoară distanța și se intersectează solidele cu extindere comună. Rezultat: **142 contacte, 0 intersecții volumice peste 0,001 mm³, 0 piese fără legătură** per postură. La capete se translatează grupul și se reface bucla, nu se simulează elasticitatea. Arbore–obraz minim 2 mm; pat–senzor 1,2 mm, motor–senzor minim 1,58 mm la +6. Traseu optic ideal Ø2 liber între capete. Contactul pat–dosul benzii este intenționat.
- Overlay: 86 corpuri închise, abatere maximă a limitelor cutiilor față de STEP de 0,007 mm. Din **100.018** perechi noi–vechi, 194 ajung la intersecție volumică pe triangulații, fără suprapuneri peste 0,001 mm³; șase contacte intenționate, două tălpi pe lonjeroane și patru capete M8 pe tălpi. Găurile noi Ø9 lasă nominal 0,5 radial la Ø8. Cele mai mici distanțe față de pereții 34 și acționarea 34 sunt 6 și 10 mm. Față de caseta superioară: 31B la 296,95 mm, 31A la 594,73 mm, 19 la 276,95 mm, structura LF la 179,32 mm. În prima iterație s-au găsit interferențe cu pereții 34 și piulițele senzorilor. Șeile amonte au fost retrase cu 26 în Y și patul îngustat la 408. Profilul săniilor și prinderile punții au fost degajate. Nu s-a frezat nicio piesă existentă.
- **Service proiectat:** în condiții de izolare verificate de personal competent, cu receptorul scos din culoar, cablurile decuplate și dispozitiv de susținere dimensionat separat. Cele opt M8 ale casetei sunt accesibile de jos conform unui cilindru de sculă Ø18 × 160 (minimum 2,80 mm), nu s-au simulat mâna și cheia reală. După extragerea șuruburilor, cele 57 de corpuri ale casetei au un traseu geometric de **+12 Z, −250 Y, +1200 X**, succesiv, la tensiunea nominală. Verificarea folosește înfășurătoarea convexă a fiecărui corp între capetele fiecărei translații; față de baza reținută și reazeme rezultă minimum 3,57 / 3,57 / cel puțin 12 mm, excluzând decolarea de pe reazemul la Z504. Este necesar spațiu extern până la X2321, plus dispozitivul de ridicare. Nu s-au inclus sculele de ridicare, cablurile, viitoarele apărători sau receptorul.
- Pe banc, susțineți grupul înaintea separării de fus; scoaterea motorului permite accesul axial la șuruburile saniei. Destinderea controlată, demontarea punții, a senzorilor, inelelor și a unui obraz cu prinderile nervurilor eliberează accesul lateral la buclă. La remontare se verifică paralelismul, rotația, centrarea, întinderea, poziția receptorului și fiecare rost. Ordinea de detaliu și extragerea individuală a inelelor, lagărelor și benzii necesită probă de montaj după selecția reperelor.

Verificarea nu validează conflicte deja prezente între componentele vechi, cursa continuă a întregii mașini, modurile de defect, rezistența sau textilele. Cotele pe mesh sunt aproximări; zecimalele sunt utile pentru regresie, nu toleranțe de fabricație.

## 6. Înaintea oricărei calificări

**Nu există apărători E50 în acest model.** Se cer o evaluare de risc și un proiect de protecție aprobate de specialiști: acoperirea returului și a capetelor de arbori, izolarea zonelor de prindere 34–punte–E50 și E50–receptor, protecție la punctele de strivire ale săniilor și la grupul motor, acces de curățare și măsuri contra repornirii. Protecțiile fixe ori interblocate, distanțele de acces, oprirea și blocarea energiilor electrice, pneumatice și mecanice stocate se definesc și se validează înainte de probe. Nu se permite degajarea manuală cu benzi în mișcare. Semnalele de proces nu înlocuiesc funcțiile de securitate.

| Etapa propusă | Variabile și măsurări | Condiție de avans |
|---|---|---|
| Fără energie | Controlul pe mașină al cotelor, tijelor, înălțimii la Z590, îmbinărilor, rosturilor, receptorului, accesului, fixării și rotației libere în dispozitiv | Buget de toleranțe cu rezervă demonstrată inclusiv sub sarcină, fără contact parazit; documentație de siguranță și limite de încercare aprobate. |
| Banc protejat, fără produs | Bătaie, fugă laterală, efort de pornire și mers, temperaturi, curent, codor față de suprafață, oprire, detectarea unei rupturi de sincronism și a pierderii disponibilității aval | Nicio atingere; limitele de efort, temperatură, poziție și oprire validate independent. Nicio reluare automată. |
| Textile, W500 apoi W700 | 500 × 900 și 700 × 1.400, 500/600 g/m², uscat/spălat și umiditate măsurată, tiv simplu/dublu, loturi diferite. Pachete ideale de 6/12 straturi. Măsurați înălțimea liberă și comprimată. Centru, decalaj ±20, oblicitate ±1° ca puncte de studiu, nu limite aprobate. | Filmare sincronizată a tivului, frontului și cozii, verificarea intervalului fără 31B, a alunecării, păstrării pliului, capturii aval și absenței alarmelor false. Raportați încercări, reușite, defecte și intervenții pe fiecare combinație; nu extrapolați la 1.800 mm. |
| Defecte simulate, apoi validate în condiții autorizate | Lipsă front/coadă, fascicul murdar sau permanent ocupat, derapaj, pierdere aval, receptor deplasat, articol suplimentar | Nicio numărare sau readmisie falsă. Oprire conform funcțiilor validate și revenire doar după confirmarea golirii, verificări și rearmare distinctă. |

Acestea sunt **probe de propus**, nu rezultate fizice. Scenariile de 200 și 500 mm/s sunt exclusiv sensibilități numerice. Nu există un prag de frecare, o grosime calificată ori o cadență garantată.

## 7. Reproducere din rădăcina depozitului

Folosiți un mediu virtual separat: versiunile OCP și trimesh folosite aici diferă de mediul istoric. Referință testată: CPython 3.13.5 pe Linux, [dependențe](requirements-e50.txt). `python-fcl` este necesar pentru distanțele pe triangulații. Nu folosiți `-O` la verificări.

```sh
python -m pip install -r proiect/LF-AIR20/I1/E50/requirements-e50.txt
# Regenerare exclusiv în E50:
python -B proiect/LF-AIR20/I1/E50/e50.py
python -B proiect/LF-AIR20/I1/E50/verifica.py
python -B proiect/LF-AIR20/I1/E50/desene.py
# Regresie fără rescriere pe exporturile livrate:
python -B proiect/LF-AIR20/I1/E50/verifica.py --check
python -B proiect/LF-AIR20/I1/E50/desene.py --check
```

[Generatorul](e50.py) scrie modelul, manifestul și listele. [Regresia](verifica.py) recitește STEP, GLB și sursele C380, compară nomenclatorul și limitele fiecărei piese, apoi verifică montajul și produce tabelele. [Desenele](desene.py) folosesc contururile GLB; planul este simplificat, secțiunea este tăiată efectiv la X700. La modificarea interfeței se revizuiesc și cotele textuale, ipotezele și regresiile celorlalte module. Nu se compară octeții STEP, deoarece metadatele de export se pot schimba.
