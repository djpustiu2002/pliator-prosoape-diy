# F1 R29 · Montaj și verificarea ciclului

Transportorul B folosește aceeași buclă reversibilă 20, cu 170 mm în plus pe ramura de sus. Buzele A și B au nasuri coborâte și teșite pe dedesubt. Presoarele 21 și 22 se reglează vertical înaintea lotului. Limba de inox introduce pliul între ramurile descendente.

## Transportorul B

1. Așază perechea de șine HGR20R de 840 mm între Y3010 și Y3850, pe tălpile de oțel 66 × 860 × 22 mm. Centrele celor două patine de pe fiecare parte sunt Y3110 și Y3690 la B=0. Prinde fiecare talpă în cele trei perechi de găuri Ø9 din dreptul reazemelor Y3030, Y3435 și Y3840. Reazemul de la Y3435 se sprijină pe lonjeron.
2. Montează obrajii B pe patine. La spate, rigidizează-i cu traversa RHS 30 × 30 × 3, lungime 514 mm, cu centrul la Y3780/Z875. Sudează la capete flanșele 68 × 46 × 8 mm. Prinde fiecare capăt cu patru M8 la 46 × 22 mm. Verifică montarea traversei înainte de strângerea grupului portlagărelor.
3. La B=0, axa tamburului conducător este Y3873,524/Z934,186 mm. Față de R28, axa avansează cu 169,800 mm și urcă 8,238 mm pe aceeași tangentă. Centrează arborele și motorul în găurile noilor obraji.
4. Montează cele cinci benzi de 80 mm. Lungimea geometrică pe fibra neutră este 2.977,56 mm la nominal și 2.966,79–2.988,71 mm între extremele CAD ale întinzătorului. Confirmă pretensionarea și lungimea de comandă cu modelul ales de furnizor. Verifică returul pe cursa de întindere și cablul motorului la B=−12…+16. Motorul ajunge la Y4057,52 mm în aval la deschiderea maximă.

## Presoarele 21 și 22

Fiecare presor are câte un glisor T8 pe fiecare obraz, cu rolele și motorul montate pe glisor. Întinderea benzii se reglează separat la rola cu fante orizontale. Consolele fixe preiau șuruburile de ridicare. Cele două urechi ale fiecărui glisor se sprijină pe șuruburi, iar șuruburile de blocare strâng glisorul pe fața obrazului.

1. Montează consolele fixe T10/T6 și glisoarele stânga/dreapta în oglindă. Prezintă urechile T8 în ferestre la ambele capete ale cursei înainte de fixarea prin sudură. Păstrează suprafețele de sprijin coplanare.
2. Cu utilajul oprit, slăbește blocajele M8, reglează perechile de șuruburi M8×70 și măsoară jocul sub presor la ambele margini și la mijloc. Ridică uniform stânga și dreapta. Strânge contrapiulițele și blocajele. Există patru blocaje pe fiecare obraz A și cinci pe fiecare obraz B.
3. Verifică manual rotirea și trecerea unui etalon pe toată lățimea utilă. Reglează după grosimea măsurată a celor trei straturi și repetă pentru schimbarea lotului. Cursa 21 este 0–10 mm. Cursa 22 este 0–16 mm.

Adaptoarele reductoarelor superioare se rotesc cu 90° în plan și folosesc câte două distanțiere Ø15/8,5 × 40 mm. Motoarele inferioare folosesc distanțiere de 32 mm. [Registrul reperelor de atelier](../Atelier/Control_1la1.json)

## Buzele A și B

Ambele piese sunt din inox 304, lățime 458 mm, T2, R interior 3 mm și K nominal 0,42. Nasul se finisează după îndoire, cu teșire pe dedesubt de 2,5 × 1,4 mm. La cant rămâne 0,6 mm. Se lustruiesc muchiile nasului și ale suporturilor unde poate atinge frotirul.

| Piesă | Desfășurată | Îndoire | Axa de îndoire |
|---|---:|---:|---|
| Buza A | 458 × 20,19 mm | 85,82° | 11,26 mm de la cantul de intrare |
| Buza B | 458 × 18,92 mm | 94,76° | 9,14 mm de la cantul inferior al nervurii |

Controlează profilul cu un cupon din același lot de tablă. În Y/Z nominal, A începe la 2807/927,30 mm, iar nasul B spre banda 20 este la 2868/913,40 mm înainte de decalajul casetei. Măsoară poziția nasului după montaj la mijloc și la capete. Ținta de poziționare verificată în secțiune este ±0,15 mm pe Y și Z. Jocul rigid minim față de benzi în model este 1,23 mm. În combinațiile cu deplasarea geometrică de ±0,15 mm, jocul de la A la banda sa poate scădea la aproximativ 1,02 mm.

## Ciclul simulat

Alimentarea trece pe A și B în același sens. După centrarea cu encoderul, B inversează și limba de inox coboară. La captură, limba se retrage. Urmează revenirea tivului și predarea la 34. Simularea începe cu prosopul pliat longitudinal în trei. Pachetul rezultat măsoară aproximativ 167 mm lățime la 50 × 90 cm și 333 mm la 100 × 200 cm. Banda 34 pleacă spre −Y în ambele rețete. Animația F1 include primii 10 mm după contactul cu 34. Studiul F2 măsoară culoarele de preluare pe următorii 300 mm. [Preluarea pe banda 34](F2_Preluare_34.md)

| Măsură | 50 × 90 cm | 100 × 200 cm |
|---|---:|---:|
| Grosime ipotetică a celor trei straturi | 7,5 mm | 18 mm |
| Opritor inițial B | −12 mm | +16 mm |
| Ridicare presor 21 / 22 | 0 / 2 mm | 9 / 14 mm |
| Joc sub presor 21 / 22 | 11,80 / 8,82 mm | 20,80 / 20,82 mm |
| Rost între buze la alimentare | 24 mm | 52 mm |
| Cedare B în model | 2,48 mm | 0 mm la opritor |
| Joc între limbă și banda B la coborârea completă | 7,28 mm | 20,02 mm |
| Rezervă până la tangenta tamburului din spate la centrare | 586,25 mm | 49,53 mm |
| Revenirea tivului la B la 180 mm/s | 2,33 s | 5,31 s |

În simulare, la ambele formate, tivul coborât cu 1 mm față de tangentă păstrează minimum 0,54 mm deasupra profilului A la intrare și 0,55 mm deasupra profilului B la inversare. La nasul buzei B, drumul tangent are 2,47 mm marjă înainte de coborârea tivului. Dacă tivul urmărește curbura tamburului până la muchie, rămâne o ridicare de 2,63 mm. Verificarea pe frotir trebuie să acopere această traiectorie și colțurile cu tiv desfăcut. [Rezultate pe secțiuni](../modules/F1/Audit_ciclu_R29.json) · [Auditul transferului](../modules/F1/Audit_Transfer.json)

Poziția +16 mm folosește opritorul deschis existent și asigură joc pentru scenariul de 18 mm. Cursa pasivă folosită la prosopul de mâini este o ipoteză offline de 4 mm disponibilă, cu cedare rezultată de 2,48 mm. Referința PLC pornește cu rezerva dezactivată până la măsurarea forței și a cursei utile. [Secvența F1](F1_Secventa.md)

Verificarea digitală folosește contururi CAD, cinematica și o aproximație de compresie. Proba fizică urmărește grosimea la tiv și sub presor, încovoierea în dreptul buzelor, așezarea celor două capete la inversare și confirmarea capturii înainte să se ridice limba. F1 predă când 34 este gata. Testarea ghidajelor F2 și a preluării de către 34 în ambele sensuri cu aerul de pliere oprit se face după validarea F1.
