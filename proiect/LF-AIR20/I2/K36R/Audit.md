# ATF-01 · C380-I2 / K36R · audit funcțional P11

**Decizie: nu eliberați utilajul complet în fabricație.** Merită construite standurile de probă pentru tracțiune, priza F1 și intrarea sub presoarele F2. Prioritatea este B: modelul sever indică patinare chiar și la viteză constantă. În F1 sunt două riscuri diferite: tivul poate intra în fantă prea devreme, iar pliul poate ieși odată cu lama. Pentru W700 se adaugă centrarea și inversarea din F2. [Calcul de limite](Control/Limite.json) · [Grilă de grosimi](Control/Grosimi.csv) · [Centrare](Control/Centrare.csv)

Am pornit de la [cerințe](Cerinte.txt), am recitit geometria fiecărui format și am verificat separat dacă dimensiunile permit mișcarea, dacă timpii pot coexista și dacă au fost demonstrate forțele. Nu am creditat drept probe rapoartele statice P09 sau P10. Coordonate în mm, X700 axă de simetrie, +Y de la E spre F1, Z950 transportul superior, Z550 fața activă C. [Metoda STEP](ansamblu.py) · [Bilanț](bilant.py)

| Funcție | Verdict de proiect | Ce limitează încrederea |
|---|---|---|
| Susținere și pregătire pe E | Șanse bune cu acces lateral și masă aliniată | La W700 rămân 30 mm pe patul rigid la coadă. Spațiul pentru operator și colectarea sub masă trebuie încercate. [Cote E](E/README.md) |
| Retururi înalte, mișcare B și acces la ghidaje | Geometrie favorabilă în zonele controlate | Există sprijin prin alunecare pe praguri. Durata de viață, deriva și îmbinarea pe utilaj sunt deschise. [AB](AB/README.md) · [Service](Service.json) |
| Reglaj motorizat LF, treceri DUO | Cursa nominală este plauzibilă | Patinele se așază pe bandă sub greutate. Centrarea și jeturile reale nu sunt validate. [Control](Interfete.json) · [Flexie](Flexie_LF.csv) |
| Antrenare A/B și prindere după lamă | Blocaj critic | Tracțiune insuficientă în scenariul sever, apăsare nedovedită în canalul liber. [Efort](AB/efort.json) · [F1](F1_integrat.json) |
| Intrare în F2 și întoarcere W700 | Prefer casetele antrenate, condiționat de probă | Au avantaj la intrare față de rolele libere. Pot patina sau agăța tivul la inversare. [Priză](C/Priza.csv) · [Transfer](C/Transfer.csv) |
| Evacuare și articole succesive | Secvență nominală coerentă offline | Confirmările sunt sintetice. Ieșirea din zona senzorilor nu dovedește că prosopul a ajuns în recipient. [Loturi](Control/Loturi.csv) · [Blocaje](Control/Blocaje.csv) |

## 1. Tracțiunea limitează proiectul înaintea puterii motorului

Cele 13 benzi A și 9 benzi B au 51 × 1,5, cu T₀ presupus 30 N/bandă la 0,3%. Înfășurarea minimă din reglaj pe motoare este 139,25° și 135,62°. Formula de triere este `C = 2 n T₀ tanh(μtambur β/2)`, cu β în radiani. Cererea este `F = μpat[(mbenzi + 0,588) × 9,81 + Napăsare] + Faux + mechiv a`. Nu sunt coeficienți măsurați. [Intrări explicite](AB/efort.py) · [Rezultate](AB/efort.json)

| Caz | A: disponibil / cerut | B: disponibil / cerut |
|---|---:|---:|
| Mediu: μpat 0,28, μtambur 0,25, 40 N, 25 N, 1,5 m/s² | 229,9 / 81,1 N | 155,3 / 58,7 N |
| Sever: 0,50, 0,15, 80 N, 60 N, 2,5 m/s² | 140,6 / 177,3 N | 94,9 / 138,2 N |
| Sever, dar cu rampa simulată de 1,5 m/s² | deficit 20,4 N | deficit 32,3 N |

Exemplu B: `2 × 9 × 30 × tanh(0,15 × 2,3671 / 2) = 94,87 N`. Chiar cu `a = 0`, cererea rămâne `138,17 − 10,975 × 2,5 = 110,73 N`. Un motor mai mare nu repară lipsa de aderență. Nu aș mări direct tensiunea: la aceeași frecare ar trebui 43,69 N pe B doar pentru echilibru, cu efect asupra săgeții tamburilor și lagărelor. [Sensibilitate](Control/Limite.json)

**Criteriu propus pentru stand:** capacitate măsurată de cel puțin 1,25 ori cererea maximă adoptată, inclusiv la inversare. Pentru ipotezele severe, `μmin = 2 atanh(1,25 F / (2nT₀)) / β` dă 0,2405 pe A și 0,2801 pe B, rotunjit în sus. Dacă doar nouă piste A preiau sarcina integrală, estimarea urcă la 0,359. Măsurați perechea dos bandă / suprafață tambur pe uscat, cu umezeală și scame. Reevaluați acoperirea în Ø60 finit și unghiul de contact înainte de a adăuga o rolă. [Script](Control/limite.py)

## 2. F1: returul este rezolvat geometric, priza rămâne deschisă

După 183,5 mm de coborâre, fiecare bandă ocolește tamburul de jos, urcă spre T5 și revine sus. A are 5.769,881 mm pe fibra neutră, B are 1.936,618 mm. Retururile drepte ocupă Z793,5…795 și Z776,5…778. Coborârea până la Z703,5 apare local. T5 solicită fața opusă la Ø60, cu înfășurări de 33,83° și 76,52°. Tensionarea se face separat, fără mutarea nasului A spre E. Reglajul de lucru este ±3 mm; la service +38 A și +12 B, cu capacele deschise. Sunt necesare fișe de îndoire normală, inversă și joncțiune. [Profil](AB/miscare.json) · [Curse](AB/control.json) · [Secțiune](Vederi/01_F1_F2.svg)

**Înainte de pliere, tivul trebuie să treacă de la A la B.** Rostul minim este 34 mm, dar între tangențele orizontale ale tamburilor sunt 97 mm. În rețeta animată, de la tangenta A până la fața cea mai apropiată a lui B sunt `97 − 31,5 = 65,5 mm`. Un punct liber lansat orizontal la 600 mm/s ar coborî `9.810 × (65,5/600)² / 2 = 58,45 mm`, deci 26,95 mm sub axa lui B. Acesta este un test de sensibilitate la lipsa sprijinului, nu o predicție pentru țesătura legată de restul articolului. Animația impune trecerea. [Ipoteze și calcul](Control/tranzitii.py)

Prima alternativă de probat nu adaugă piese. Cu lama confirmată sus la Z1010, apropierea temporară a lui B cu 20 mm lasă 14 mm între benzi. Până la fața B rămân 45,5 mm; aceeași estimare dă 28,21 mm cădere, doar 3,29 mm deasupra axei. Manevra simulată adaugă 0,70 s la secvență și cere deschiderea completă înainte de inserție, cu rularea B compensată în timpul redeschiderii. Nu dovedește că tivul urcă pe B. Comparați ambele poziții pe stand cu confirmarea traversării și a centrării înainte de a permite lama. Nu includeți varianta îngustată în cadența nominală. [Comparație b0/b20](Control/TrecereAB.csv)

**După inserție.** Paturile orizontale rămân. Am eliminat contrapaturile verticale și nu am introdus role intermediare. O bandă fără deviere nu generează din tensiune o apăsare laterală garantată. Pentru pachet liber de 16 într-un rost de 10, abaterea ipotetică pe față este `(16 − 10)/2 = 3 mm`. La μtextil = 0,30, modelul de cordon estimează numai 3,57 N pe trei piste sau 5,95 N pe cinci. La egalitate grosime/rost contribuția calculată dispare. Rolele de capăt rămân rigide. Aș încerca un reazem elastic numai dacă se măsoară pierdere de priză în mijlocul canalului. [Model](AB/efort.py)

| Etapă | W500 | W700 |
|---|---:|---:|
| Grosime presupusă pe o ramură t₃ | 8 | 10 |
| Închidere b cu lama în canal, `15 − t₃` | 7 | 5 |
| Rost imediat după extragere, `34 − b` | 27 | 29 |
| Revenire liberă presupusă / excedent | 30 / 3 | 32 / 3 |
| b la prindere / rost final | 18 / 16 | 14 / 20 |
| Durata urmăririi B după retragere | 283 ms | 250 ms |

La preprindere numai B se apropie de lamă. Pe A rămân 7 sau 5 mm neocupați. O revenire cu 4 mm mai mică decât ipoteza lasă 1 mm liber după retragere. Comanda de coborâre trebuie condiționată de confirmarea prizei și de lama retrasă. În CAD, cu lama la Z870, distanța până la B ajunge la zero la b = 15; la b = 18 apare o intersecție de 4.607,85 mm³ pe banda centrală. Niciodată cursa completă cu lama jos. Valorile b sub textile sunt reacții modelate, nu comenzi de poziție rigidă. Dintre cele 30 de combinații de tiv și revenire, numai patru trec filtrul conservator de 1 mm la toate criteriile. Nu este o rată estimată de succes. La 2 mm de tiv suplimentar, sub patina LF rămân nominal 0,5 mm chiar înainte de a include încovoierea. [Grilă](Control/Grosimi.csv) [Limite](Control/Limite.json) · [Test negativ](F1_integrat.json)

## 3. Masa E și precizia la plierea longitudinală

Am prelungit E cu 740 mm față de P10. Pentru frontul la senzorul Y−105, coada W700 ajunge la `−105 − 1.400 = −1.505`. Față de T1 nominal Y−1585 are 80 mm **în interior**, minimum 70 mm la reglaj; față de începutul patului Y−1535 rămân doar 30 mm. La W500 rezerva minimă față de axă este 570 mm. Recomand pregătire laterală: de la capătul cadrului la front sunt 1.540 mm. Controlați accesul și traseul mâinilor înaintea oricărei porniri automate. [E](E/README.md) · [Geometrie](E/Verificari.json)

Puntea fixată doar pe E acoperă în proiecție cei 4 mm dintre învelișurile benzilor. Buza are 35 mm, două racordări și o scădere de 0,4 mm. Asta elimină fanta verticală deschisă, nu riscul de a prinde un fir sub buză. Jocul minim la inima punții este 1,25 mm. În ipoteza de încovoiere locală, `1,25 − 0,554 = 0,696 mm` rămân conservator pentru erori de montaj, deformări și bătăi. La probă măsurați după ancorarea separată, la cald și sub tensiune. Verificați și îmbinările celor 11 rigle, planeitatea patului și colectarea efectivă sub E. [Secțiune](Vederi/02_E_AB.svg) · [Model elastic și sarcini](E/README.md)

**A doua barieră trebuie folosită ca reper de poziție.** Prezență activă și gardă liberă permit teoretic aproape 67 mm variație a frontului. Porțiunea utilă LF este Y590…2020. La centru Y1305, W700 are `(2.020 − 590 − 1.400)/2 = 15 mm` pe fiecare capăt, echivalentul a 30 ms la 500 mm/s. Un avans de 40 mm trece testul binar, dar depășește zona cu 25 mm dacă se repetă cursa nominală. W500 are 265 mm rezervă. [Centrare fără corecție](Control/Centrare.csv)

Am calculat separat o corecție cu encoderul A. Dacă `on` și `off` sunt pozițiile la începutul și sfârșitul obturării gărzii Y−38, oprirea la centru devine `s = (on + off)/2 + 1.305 + 38`. La 40 mm avans W700: `(27 + 1.427)/2 + 1.343 = 2.070 mm`, în loc de 2.110. Coada ajunge la Y115 când `s = off + 153 = 1.580 mm`; abia atunci poate frâna E. Pentru dreptunghiul înclinat la 2°, proiecția `1.400 cos 2° + 700 sin 2°` lasă numai 3,21 mm pe capăt chiar după centrare. Cu buget provizoriu de 5 mm acest caz se respinge. La 3° lipsesc 2,36 mm. Verificați lungimea proiectată și oblicitatea separat: un singur fascicul nu distinge toate combinațiile de unghi și lungime. Acest calcul în 48 de cazuri presupune obturare completă și fără patinare; nu a fost implementat pe PLC și nu modifică automat animația nominală. [Calcul](Control/limite.py) · [Reper pe gardă](Control/Reper_garda.csv)

### Reglajul LF și jeturile DUO

- Reglajul rămâne motorizat, simetric, cu mașina golită. Lățimea exterioară trece de la 156,667 la 223,333 mm. Fiecare sanie parcurge 33,333 mm. Pe 74.703 perechi cu mișcare relativă, după filtrul de anvelope rămân 18 perechi rigide verificate în 21 de poziții și șase interacțiuni cu cureaua tratate separat. [Interfețe](Interfete.json)
- La ambele capete am măsurat zero volum comun pentru cele șase perechi. Fălcile dințate ating cureaua, iar șuruburile apropiate au circa 2,015 mm joc. Pe ramurile drepte am comparat faza teoretică a celor 13 locașuri pe falcă în 201 poziții. Abaterea maximă este 0,00034 mm sau mai mică, limitată de rotunjirea coordonatelor. Această verificare nu validează intrarea dinților pe roată, alungirea, pretensionarea ori profilul real. [Fazare](Formate.json) · [Model geometric](formate.py)
- Am verificat separat profilul idealizat 2D pe ambele tangențe și pe arcul de 180°, la pas de 0,01 mm. La fază nominală: minim 0,185 mm la roată și 0,126 mm pe flancul fălcii, fără suprapunere. La ±0,10 mm rămân numai 0,029 mm la falcă. La ±0,25 mm apare suprapunere și la roată, și la falcă. Cele 7 × 7.001 poziții evaluează sensibilitatea, nu dau toleranțe de comandă; profilul OEM, alungirea, excentricitatea și contactul sub cuplu rămân de verificat. [Scanare](Angrenare_LF.json) · [Metodă](angrenare_lf.py)
- În STEP, patina este la 5 mm de transportor. În modelul elastic unilateral cu E = 69 GPa, aluminiu de 2,5 mm și discretizare la 2 mm, chiar în gol o patină se sprijină cu aproximativ 2,85 N pe bandă, primul contact fiind la Y1214. La W700, strat 3 mm și tiv suplimentar 3 mm, sarcina calculată este 6,71 N, din care 5,21 N pe tiv. Proba de frecare la gol și de intrare a tivului este obligatorie. La reglaj comparați eforturile celor două sănii. [Model](flexie_lf.py) · [Rezultate](Flexie_LF.csv)
- Am verificat trecerea geometrică pentru cele două grupuri de câte 32 de duze și un martor Ø10 la trei șei pe fiecare parte. Axele DUO sunt la 48 mm de marginile W500 și la 148 mm de cele W700. O singură rețetă de suflare nu este demonstrată. Măsurați distribuția debitului și repetați cu țesătură uscată, umedă și tivuri. [DUO](interfete.py)

## 4. Ghidajele închise și mentenanța

Sunt șase piepteni: doi pe E, trei pe A și unul pe caseta B. În total `2 × 13 + 3 × 13 + 9 = 74` de ferestre. E are 52,4 × 5 mm, A/B 52,5 × 9,5 mm; joc lateral 0,70 și respectiv 0,75 mm pe fiecare cant. C–C din planșa 02 taie pieptenele E la Y−400. Al doilea, la Y−1050, are același profil, verificat prin translație și diferență de solide. [E](E/README.md) · [A/B](AB/README.md) · [Secțiuni](Vederi/02_E_AB.svg)

Am verificat spațiul de sub cele 16 capete M6 pe 70 mm și deschiderea nominală după îndepărtarea șuruburilor: talpa E în jos, capacele A/B în sus, la 1, 5, 9 și 12 mm. Nu am găsit volum comun în pozițiile verificate. Nu rezultă că încape o presă de îmbinare sau că o buclă închisă se poate scoate fără alte demontări. [Service](Service.json)

Cu `q = 0,0009006 N/mm`, `T = 30 N`, săgeata liberă `qL²/(8T)` este `0,0009006 × 1.613² / 240 = 9,76 mm` pe E și aproximativ 21,64 mm pe A. Ambele depășesc jocul inferior. Pragurile vor prelua sarcină. Urmăriți încălzirea, depunerea de scame, trecerea joncțiunii, frecarea și schimbarea de sens înainte de alegerea materialului final. [Efort A/B](AB/efort.json) · [Limite E](Control/Limite.json)

## 5. F2: aleg presoarele cu benzi scurte, cu două condiții

Prima condiție este să poată introduce un tiv real. A doua este să revină fără să sară de pe pachet sau să lovească transportorul. Am înlocuit rolele libere 31/32 cu două casete gravitaționale. Fiecare are biele paralele de 180 mm, o bandă de 440 × 0,8 mm și două rampe de 34,094°. Un singur motor auxiliar MP antrenează ambele linii și urmărește covorul C în ambele sensuri. Evit două acționări separate; păstrez însă MC pentru covor. [Construcție și transmisie](C/README.md) · [Secțiune](Vederi/01_F1_F2.svg)

| Treaptă rigidă | Rolă pasivă Ø62: efort orizontal | μ minim pe C singur, rolă liberă | μ comun estimat cu două fețe active |
|---|---:|---:|---:|
| 16 mm | 23,89 N | 1,51 | 0,307 |
| 20 mm | 30,78 N | 1,76 | 0,307 |
| 40 mm | 83,55 N | 14,48 | 0,307 |

Sunt două modele-limită, nu coeficienți măsurați și nici un raport de îmbunătățire. Primul creditează chiar toată greutatea articolului la 600 g/m²; al doilea presupune aderență egală pe cele două fețe, fără ajutor din F1 sau J40. La intrare `μ ≥ tan(34,094°/2) = 0,307`. Cu 21,58 N apăsare ideală rezultă `6,617 × 0,0214 = 0,142 N·m` pe presor. Cu două prize egale și randament ipotetic 85%, `2 × 0,14161 / 0,85 = 0,333 N·m` la MP, fără rezerva de accelerare, impact ori frecările suplimentare. Contactul pe plan rigid rămâne o linie, nu o zonă uniformă de presare. [Calcule](C/Priza.csv)

Puncte de oprire: numai 68,19° de înfășurare pe tamburul motric Ø42, îndoiri la Ø14 pe nasuri, trei curele sincrone fără întinzătoare proprii și netestate la interax fix. La 56 mm opritorul este atins, rămân doar 0,45 mm sub plafonul geometric Z675, iar μ ideal urcă la 0,528. Nu accept 56 mm ca grosime de producție. De verificat și îmbinarea, deriva foii late, flambajul tivului, deformarea rolelor și accesul lateral la MP. [Cursă](C/Cursa.csv) · [Verificări](C/Verificari.json)

### Ce se întâmplă la inversare

- **W500:** după atingerea lui C la 10,872 s, articolul pleacă direct spre −Y, numai sub 31. Nu există J40 sau inversare. Linia de apăsare se atinge la circa 11,298 s; rămân 137,60 mm până la eliberarea din F1. [Trasă W500](Control/Trasa500.csv)
- **W700:** contact la 11,304 s, transport +Y sub 32, indexare 350 mm de la contact. Frânare de la 12,331 s, zero între 12,571 și 12,631 s. La inversare, impuls J40 între 12,681 și 12,781 s. Pachetul dublat atinge linia 31 la 13,161 s, iar coada părăsește F1 la 13,281 s. Declanșarea depinde în realitate de contact și oprire confirmate, nu de cronometrul animației. [Trasă W700](Control/Trasa700.csv) · [Faze](Control/cicluri.json)
- La grosimile 20/40 mm, suprapunerea ideală a liniilor este `350 − 158,18 − 127,40 = 64,42 mm`. Rezerva până la pierderea prizei F1 este `700 − 350 − 185 − 127,40 = 37,60 mm`. După bugetul ilustrativ de alunecare, oblicitate și poziție rămân 53,89 și 27,06 mm. O buclă de material, un jet slab sau o întârziere pot consuma aceste rezerve. [Transfer](C/Transfer.csv)

### Corecție aplicată la evacuare

În prima rețetă, C accelera de la 300 spre 600 mm/s la deschiderea lui B, înainte de ieșirea cozii de sub 31. Am verificat dacă gravitația poate urmări muchia pe arcul central. Cu `z=h−28`, `f²=180²−z²`, masa translatată `m=1,9441 kg` și viteze în mm/s, forța generalizată descendentă necesară casetei este `F = −m (180/f)² [h″ + z(h′)²/f²] / 1.000`. La 31, W700, profilul inițial cerea aproximativ 46,12 N, peste cei 21,58 N disponibili din greutatea mecanismului. Am întârziat accelerarea până când coada calculată trece de Y2570, la 11,01 mm de nasul coborât. [Metodă](Control/revenire.py) · [Comparație](Control/Revenire31.csv)

| Linie | Necesar inițial pe arc | P11 la 300 mm/s | Rezervă ideală P11 |
|---|---:|---:|---:|
| 31, W500 | 30,25 N | 11,75 N | 9,83 N |
| 31, W700 | 46,12 N | 15,21 N | 6,37 N |
| 32, W700, revine mai devreme | 16,64 N | 16,64 N | 4,94 N |

Exemplu P11, 31 W700: `z=8,253 mm`, `h′=−209,58 mm/s`, `h″=−7.820,51 mm/s²` dau 15,21 N. Am evaluat 1.001 poziții pe arc și verificat accelerația prin diferențe finite în trei puncte. Modelul neglijează inerția bielelor, frecarea articulațiilor, efortul transmisiei și șocul la contact. Nu acoperă racordarea reală a tivului sau impactul final. Rezerva cea mai mică este la 32. Probați mai întâi gravitația, apoi amortizarea sau arcurile numai dacă măsurătorile le cer. [Profil 31](Control/Profil31.csv) · [Linia 32](Control/Revenire32.csv) · [Calcul independent](Control/tranzitii.py)

C rămâne la 300 mm/s încă 132,5 / 147,5 mm. Costul temporal este `Δs × (1/300 − 1/600)`, adică 0,221 / 0,246 s pe articol. La W700, ambele casete sunt ridicate în 54 de eșantioane între 12,951 și 13,481 s. Maximele estimate pe intervalele de eșantionare sunt 225,42 mm/s vertical și 33,02 mm/s în Y. La mișcare pe arc, `vlocal = vC − σ(h−28)h′/f`. Un singur MP nu poate compensa două ridicări diferite. Sunt obligatorii măsurări de viteză locală, alunecare, ridicare și impact; egalitatea comenzilor encoderelor nu le garantează. [Limite](Control/Limite.json)

## 6. Alimentare succesivă și blocaje

E are motor separat și două bariere de proces. În model, E pornește împreună cu A numai cu articol pregătit, gardă liberă, format stabil, LF și F1 libere, rezervare C și permisiuni active. Comenzile E și A coincid până când coada trece la Y115, la 36 mm după buză. E frânează separat. Pentru oprirea după ieșirea din gardă: `115 − (−38) = 153 mm`. La 500 mm/s, o întârziere ipotetică de 40 ms consumă `500 × 0,040 = 20 mm`; de aceea comanda de frânare se anticipează. Acesta este calcul de poziție, nu o confirmare de la senzori. [Reper](Control/Reper_garda.csv) · [Logica offline](Control/flux.py)

| Lot omogen, primul articol deja pregătit | W500, 500 × 900 | W700, 700 × 1.400 |
|---|---:|---:|
| E oprită, se poate pregăti articolul 2 | 2,740 s | 3,740 s |
| Articol 2 pregătit, ipoteză de lucru 3 s | 5,740 s | 6,740 s |
| Interval între lansări | 13,467 s | 14,493 s |
| Primul articol: coada trece de Y55 | 17,380 s | 18,906 s |
| Sfârșit ciclu individual, inclusiv oprire și golire | 17,920 s | 19,446 s |
| Suprapunere între noua lansare și încheierea ciclului precedent | 4,453 s | 4,953 s |
| Trei articole, de la prima lansare la ultima golire | **44,853 s** | **48,431 s** |

Intervalul este maximul dintre disponibilitatea E, eliberarea A/B + 0,10 s și `sfârșit C + 0,25 s − început TRANSFER`. De exemplu la W700: `19,4459 + 0,25 − 5,2033 = 14,4926 s`, iar lotul durează `2 × 14,4926 + 19,4459 = 48,4311 s`. Dacă pregătirea durează 15 s, a doua lansare se mută la 17,740 / 18,740 s. Nu există debit de producție garantat. [Loturi](Control/Loturi.csv) · [Raport complet](Control/Raport.json)

Am variat pregătirea de la 0 la 20 s în pași de o secundă. Fără confirmarea evacuării, în fiecare format 16 cazuri inhibă transferul al doilea din LF și 5 inhibă chiar lansarea următoare. Cele 19 injecții logice separate acoperă între altele lipsa articolului, abaterea vitezelor, priza, lama, intrarea în presor și lipsa energiei. Nu testează timpii de oprire, senzorii reali, erori multiple sau un PLC de siguranță. Oprirea articolului deja pe LF și recuperarea lui fără repornire automată trebuie încercate. [Blocaje](Control/Blocaje.csv)

Modelul presupune pachete rigide, grosimi date, transfer fără alunecare, indexare exactă și formarea reușită a pliului când este comandat jetul. Nu rezolvă buclarea, curgerea aerului, frecarea multistrat, lovirea tivului sau căderea liberă de la F1 la C. La ieșire, dispariția grafică a pachetului nu reprezintă o probă de colectare. Validați separat că articolul nu se înfășoară pe tambur și nu se acumulează sub E. [Trasă W500](Control/Trasa500.csv) · [Trasă W700](Control/Trasa700.csv)

## 7. Ce am verificat efectiv în CAD

În ambele formate sunt 1.065 de solide, șapte module, cu limite X143…1250, Y−1645…3670, Z0…1427,5 mm. Lungime 5.315 mm fără zone de service sau protecții suplimentare. Pe fiecare ansamblu, `1.065 × 1.064 / 2 = 566.580` perechi la repaus. Nu am găsit intersecții volumice, repere izolate sau erori de distanță. Cele 1.952 de contacte, dintre care 58 între module, formează două structuri separate: 946 de piese pe mașină și 119 pe E. Contactul CAD nu certifică o îmbinare. [Bilanț](Sinteza.json) · [Control W500](Static500.json) · [Control W700](Static700.json)

- **Jocuri:** 353 sub 1,1 mm în fiecare format. Șapte sunt de circa 0,05 mm: patru distanțiere ale pivoților 31/32, două ale rolelor de retur C și șaiba conică față de axul liber LF. Stabiliți ajustajul, toleranțele, bătaia și dilatarea înainte de comandă. [W500](Jocuri500.csv) · [W700](Jocuri700.csv)
- **Formate:** aceleași șase module în afara LF. Din cele 177 de corpuri LF, 79 au anvelope diferite: 37 deplasate de fiecare parte și alte cinci schimbări de anvelopă. Nu este o diferență de 79 de piese de cumpărat. [Comparație pe ID](Diferente.csv) · [Amprente](Formate.json)
- **Mișcare:** testul F1 față de AB acoperă 23.716 perechi și găsește 4,960 mm rezervă pe patul orizontal al rolelor superioare. Pentru B, anvelopa deplasată cu până la −24 mm are cel puțin 15 mm față de modulele externe, excluzând AB și F1 tratate separat. Casetele C au anvelope externe verificate și curse locale evaluate în poziții discrete. Nu există dovada absenței oricărui contact dinamic în combinații arbitrare de reglaje, uzură sau avarii. [F1 integrat](F1_integrat.json) · [Acces și anvelope](Service.json) · [Casete](C/Verificari.json)
- **Vizualizator:** am verificat local în Chromium 1.799 / 1.952 de eșantioane în cele două formate, schimbarea celor 177 de geometrii LF și afișarea celor trei articole. Abaterea maximă față de coordonatele verificate din CSV este circa 0,0003 mm, eroare numerică de redare, nu precizie fizică. Cele 38 de marcaje de sens sunt grafice. Secțiunile publicate sunt selective și nu includ cadrul, LF sau DUO. [Test HTML](TestHTML.json) · [Instrucțiuni de reproducere](README.md)

## 8. Complexitate și achiziții

P09 avea 791 de solide; P11 are 1.065. Diferența de 274 se explică integral prin `E +119, AB +42, C +113`. Am evitat contrapaturile verticale, rolele intermediare nejustificate și câte un motor pe presor. **Nu am redus numărul total de piese.** Beneficiul urmărit este pregătirea în paralel și intrarea activă la F2. Aș standardiza mai întâi piesele celor două casete, ghidajele și familia de benzi E/A/B. Aș păstra ambele casete până la proba de inversare. [P09](../K36/Sinteza.json) · [BOM grupat P11](BOM_grupat.csv)

Sunt 560 de poziții proprii, 347 standard și 158 comerciale. Dintre cele comerciale, 50 au statutul exact `REZERVARE`; celelalte includ și reconstrucții sau interfețe simplificate. Nu presupuneți că toate sunt modele de catalog. Totalul parțial de 5.183,61 EUR lasă 514 poziții fără preț separat, față de 174 la P09. Un câmp gol poate însemna și subcomponentă inclusă într-un ansamblu. Nu se poate susține o economie reală sau emite o comandă din această diferență. [BOM W700](BOM700.csv) · [Achiziții](Achizitii.csv) · [Piese proprii](Debitare.csv)

## 9. Ordinea probelor înaintea fabricației

Acestea sunt criterii propuse pentru dezvoltare. Nu au fost executate probe fizice. Înainte de orice mișcare pe stand trebuie definite și verificate protecțiile pentru acces și prindere, susținerea elementelor mobile, limitarea forței, oprirea, izolarea energiilor și prevenirea repornirii. Barierele textile de pe E nu protejează operatorul.

| Prioritate | Ce măsor | Când opresc dezvoltarea pe soluția respectivă |
|---|---|---|
| 1. Tambur B și apoi A | Cuplu, tensiune pe fiecare bandă, patinare, temperatură și urmărire la pornire, regim și inversare; uscat, umed și cu scame | Raport tracțiune disponibilă / cerere sub 1,25 în regimul acceptat sau încălcarea limitelor furnizorului. Revizuiesc acoperirea și înfășurarea. |
| 2. F1 complet | Trecerea tivului la b0 și b20 cu lama sus, apoi forță și poziție B, retragerea lamei și priza fără lamă. Filmare laterală și marcaje de deplasare pe textile | Orice pliu prematur, plecare odată cu lama, pierdere de contact sau imposibilitatea confirmării prizei. Nu compensez prin strângere rigidă. |
| 3. F1 → C → F2 | Distanța de la aterizare, grosimi 16/20/40 mm, ridicările ambelor casete, viteza fețelor, curentul MP, răspunsul J40, ieșirea reală | Tiv blocat, patinare, lovire la revenire, sensuri opuse, pierderea prizei înainte de preluare sau evacuare neconfirmată. |
| 4. E, punte, LF și DUO | Aliniere sub sarcină, acces lateral, tivuri în ambele orientări, offset 0/15/40 mm și oblicitate 0/1/2/3°. Repet cu șabloanele încărcate | Contact cu puntea, agățare, deriva benzilor sau intrarea în LF fără rezervă verificată. Respingeți automat articolele în afara ferestrei calificate. |
| 5. Lot integrat | Ambele formate în loturi separate, timpi de pregătire variabili, senzori lipsă, blocare evacuare și revenire după pierdere de energie | Orice relansare neautorizată, articol dublu, eroare de numărare sau depășire a toleranței de pliere agreate cu beneficiarul. |

Pentru preselecție propun cel puțin 30 de treceri pe combinație critică de format, grosime, tiv și umiditate, cu jurnal al tuturor ratărilor. Chiar fără nicio ratăre în 30 de probe independente, limita superioară unilaterală de 95% pentru probabilitatea de eșec este `1 − 0,05^(1/30) ≈ 9,5%`. Nu este o probă de fiabilitate industrială. Stabiliți separat ținta de disponibilitate, toleranța pliului și încercarea de anduranță.

**Înainte de debitare:** închideți lista OEM cu producător, cod de comandă, fișă, model verificat și interfețe reale; refaceți jocurile cu toleranțe de fabricație și montaj. Verificați rigiditatea și oboseala, sudurile și deformațiile, ancorarea și pardoseala, protecțiile, accesul la mentenanță, schema pneumatică, dimensionarea acționărilor și controlul de siguranță. Repetați verificările pe ansamblul rezultat. În starea actuală, aș finanța întâi standul B–F1, nu cadrul complet.
