# R36 · Predarea F1, inversarea 34 și ritmul de alimentare

**Studiu offline. Utilaj blocat.** [Secvența R36](../control/R36_secventa.py) returnează defect fără date sintetice explicite. Nu are ieșiri hardware. [F1](../control/F1_secventa.py) și [F2 R31](../control/R31_secventa_F2.py) rămân referințele R35, cu alt sens de primire. Nu se combină F2 vechi și F1 adaptat. Programul R36 nu îndeplinește funcții de siguranță.

## Rețetele și confirmările

| Format cm | 34 la predare | Avans nominal +Y | După oprire | Pachet ideal pe Y |
|---|---|---:|---|---:|
| 50 × 90 | −Y | — | Fără inversare ori jet, direct 31 → 50 | 450 mm |
| 70 × 140 | +Y | 350 mm | O inversare −Y, J40 → 31 → 50 | 350 mm |
| 90 × 180 | +Y | 450 mm | O inversare −Y, J40 → 31 → 50 | 450 mm |
| 100 × 200 | +Y | 500 mm | O inversare −Y, J40 → 31 → 50 | 500 mm |

1. Se cere traseu liber și oprit, permisiune, presiune, accept aval separat de celula 50, blocarea configurației 35, compensare 37 și cursă disponibilă 31/32. Contactul de poziție trebuie să confirme 49 la simplu, 47 la intrarea în dublu. La oprirea la mijloc, după cedarea F1, modelul solicită deplasarea 47 → 49. Comanda de inversare așteaptă 49 confirmată și blocată. Indexarea sub material rămâne ipoteza critică de probat. Resetul 49 → 47 se face numai după evacuare, în afara ciclului simulat.
2. 34 pornește în sensul rețetei. Admiterea în F1 cere sens și viteză măsurate, plus urmărire armată pentru F2. Adaptorul HandoffF1 păstrează [secvența de pliere F1](F1_Secventa.md) până la predare. În rost, A trage în +Y, B în −Y, ambele după modulul vitezei măsurate pe 34, plafonat la viteza rețetei.
3. Frontul ieșirii F1 memorează encoderul E₀. Pentru F2, ținta este E₀ + L/4 + corecția căderii + corecția alunecării. Se confirmă separat sosirea la 32, prezența cozii în F1 și oprirea la reper. Un senzor independent trebuie să confirme mijlocul real, de exemplu un marcaj urmărit optic în probe. O fotocelulă permanent acoperită nu localizează mijlocul. Procedeul pentru textile nemarcate rămâne deschis.
4. Cu 34 oprită la țintă, F1 cere cedarea după ridicarea lamei și oprirea ambelor benzi. Confirmarea trebuie să urmeze cererii și să persiste până la eliberarea cozii. Verificarea fizică va măsura forța reziduală în ambele ramuri și viteza sub tracțiune. Referința de turație zero sau simpla dezactivare a unui reductor melcat nu certifică cedarea. Dacă se opune, trebuie studiată predarea activă sincronizată ori decuplarea înainte de aprobare.
5. J40 cere deplasare și viteză măsurate în −Y în fereastra calibrată. Impulsul este unic. Pentru ambele trasee, intrarea și ieșirea din 31 și 50 se compară cu lungimea finală și encoderul. Finalizarea cere coada liberă și toate reperele eliberate. Un ciclu nou cere o instanță nouă și confirmarea opririi. Defectul rămâne memorat. Lipsa comenzilor la defect nu oferă oprire sigură.

## Frânare

La decelerație constantă ipotetică a = 700 mm/s², t = v/a și d = v²/(2a). Cu întârzierea τ, comanda se anticipează la țintă − d − vτ. Adaptorul de poziție ar trebui să execute profilul. Distanța de frânare nu se scade a doua oară din ținta de oprire.

| v mm/s | Oprire ideală s | d mm | +v la −v ideal s | Rezervă cu τ = 40 ms, mm |
|---:|---:|---:|---:|---:|
| 180 | 0,257 | 23,14 | 0,514 | 30,34 |
| 250 | 0,357 | 44,64 | 0,714 | 54,64 |
| 300 | 0,429 | 64,29 | 0,857 | 76,29 |

Nu sunt măsurate latența, inerțiile reflectate, încălzirea, șocul, aderența, energia recuperată și timpii de răspuns servo/pneumatic. La [M34 candidat](../modules/Transport34/M34_Montaj.md) viteza neutră de catalog calculată în proiect este circa 174 mm/s. 250 și 300 mm/s necesită verificarea transmisiei, VFD, frânei și cuplului disponibil. Nici 180 mm/s nu are accept fizic.

## Cronogramă de lot

[Calculul](../control/R36_cronograma.py) programează șase prosoape identice, cu alimentare 28 și LF 29 solidare. Reperul fiecărui ciclu este plecarea din parcarea LF, după retragerea ambelor lame. Alimentarea următoare cere zona de intrare liberă, poziții confirmate, rezervare F1 și 34 și accept 50. Următorul prosop poate avansa pe LF în timpul prelucrării precedentului. Va aștepta în parcarea LF până când întregul traseu F1+34 devine liber. Un blocaj cunoscut înaintea plecării amână rezervarea. O pierdere a acceptului în ciclu provoacă defect în modelul de secvență.

Ipotezele se modifică în Scenario. Centrul [parcării LF](../modules/Longitudinal/LF_Interfete_si_retete.json) este Y770, ieșirea LF la Y2460,64, linia de pliu aproximată la Y2838 și intrarea de calcul la Y−980. Primul avans comun este 2.068 mm până la centrarea F1. Pasul între centre permite introducerea următorului prosop din amonte și ieșirea cozii precedentului la minimum 100 mm dincolo de LF înainte de parcarea următoare. Profilul LF oprește la centrarea F1, apoi reia restul avansului după coborârea lamei. Se presupune sincronizarea LF–F1 pe durata contactului, fără alunecare. Se vor măsura efectiv coada, abaterea pe pantă și racordul înaintea adoptării.

Fiecare cursă LF durează ipotetic 0,60 s, patru curse succesive. Lama F1 are 0,32 s pe sens. Retragerea se suprapune cu cei 400 mm ipotetici până la reperul F1. Cedarea la inversare durează 0,20 s. Se rezervă câte 0,45 s pentru fiecare schimbare de poziție a lui 35, inclusiv revenirea între două articole mari. Distanța până la 50 este 800 mm de la reperul fazei de evacuare, apoi se adaugă lungimea pachetului și se rezervă oprirea lui 34. Accelerația este simetrică, fără limită de variație a accelerației. Calculul este separat de testele discrete ale senzorilor. Pierderile de timp cu schimbarea formatului, operatorul și recuperarea din defect rămân în afara estimării.

| Format cm | 180 mm/s | 250 mm/s | 300 mm/s |
|---|---:|---:|---:|
| 50 × 90 | 21,66 s | 16,12 s | 13,82 s |
| 70 × 140 | 24,40 s | 18,58 s | 16,19 s |
| 90 × 180 | 25,52 s | 19,38 s | 16,85 s |
| 100 × 200 | 26,07 s | 19,78 s | 17,19 s |

În toate cele 12 scenarii pasul este limitat de rezervarea F1+34. Pentru 100 × 200 la 180 mm/s, LF este gata după 18,74 s, iar 34 se eliberează la 26,07 s. Dacă rezervarea piesei 3 este întârziată cu 5 s, cele șase plecări sunt la 0,00 / 26,07 / 57,14 / 83,21 / 109,28 / 135,36 s. Media celor cinci intervale crește cu 1 s. Rezultatele depind de ipotezele de rezervare și de timpii cilindrilor. Se înlocuiesc cu măsurători la sarcină înaintea oricărei estimări de producție.

## Reproducere

Din rădăcina proiectului, cu Python 3.10 sau mai nou, fără dependențe externe.

~~~powershell
python -B proiect/control/test_R36.py -v
python -B proiect/control/R36_cronograma.py
python -B proiect/control/F1_secventa.py
python -B proiect/control/R31_secventa_F2.py
~~~

[Testele](../control/test_R36.py) acoperă 12 trasee, 33 de scenarii de defect, cuplarea cu F1 pentru patru formate, blocarea configurațiilor invalide, permisiunile de alimentare și cronograma. Fronturile sunt evenimente sintetice, fără integrarea mișcării sau a textilelor. Distanțele optice, corecțiile, pragurile și impulsul din FIXTURE servesc doar testelor. Rămân de stabilit pozițiile senzorilor și ale 35, cursa 37, geometria și debitul J40, reglajul elastic al presoarelor și capacitatea de cedare. Sunt necesare evaluarea de risc, protecțiile și validarea separată a siguranței înaintea probelor motorizate.
