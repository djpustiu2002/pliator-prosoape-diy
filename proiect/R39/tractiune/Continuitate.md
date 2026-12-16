# LF39-B · Continuitatea tracțiunii

Calcul de sensibilitate cu [modelul de frecare](transport.py), fără probă fizică. Coordonate Y în mm. P1 la −305 conform studiului istoric B2, P2 la +360. Am păstrat și comparația cu −330. P1 se rotește liber. P2 se ridică înainte de prima lamă și rămâne sus până la întoarcerea ambelor lame. Contactul geometric singur nu demonstrează antrenarea.

## Continuitate geometrică

Fiecare rolă Ø40 × 60 este centrată pe X700. Sub ea lucrează 24 + 24 mm de bandă, cu 12 mm fără bandă. Între șabloanele de 40 mm rămân cel puțin 72,67 mm. Axul de 67 mm are numai 2,83 mm pe parte, de verificat cu jocurile reale, paralelismul și cursa verticală. Deplasarea transversală a prosopului nu mută axul. Nici la ±20 mm și ±1° prosopul întins nu pierde acoperirea centrală. Plasarea pliurilor este o altă problemă.

La oprire centrul se află la Y770. Coloanele de mai jos dau deplasarea disponibilă în mm. Calculul minim rezervă 10 mm pe capăt pentru tiv, admite lungime cu 5 mm mai mică, eroare de oprire +20 mm și rotație ±1°. Pentru proiecția pe Y am scăzut conservator 50 tan(1°) pe capăt și am folosit lungimea proiectată. Zona de contact efectivă poate cere rezervă suplimentară.

| W × L | P1 și P2 nominal | Ambele minim | Ambele minim la −330 | P2 după pliu nominal | P2 după pliu minim | Rezervă X până la marginea rolei, desfăcut |
|---|---:|---:|---:|---:|---:|---:|
|500 × 900|235|208.1|183.1|40|6.6|192.1|
|700 × 1400|735|708.0|683.0|290|256.5|287.8|
|900 × 1800|1135|1108.0|1083.0|490|456.5|384.3|
|1000 × 2000|1335|1308.0|1283.0|590|556.5|432.5|

La 0,15 m/s, chiar formatul minim oferă peste 1,3 s pentru preluarea succesivă. P1 nu mai apasă la oprire. P2 poate recoborî pe pachet numai în staționare, după confirmarea retragerii lamelor, cu opritor și limitare a forței adaptate grosimii de până la 3h plus tiv. Sunt necesari nominal încă 2h, până la 16 mm peste poziția de alimentare. La 500 mm, rezerva minimă calculată este prea mică pentru a conta pe această reluare dacă tivurile nu coincid. P2 nu poate susține întreaga evacuare.

## Forțe înainte de pliere

Ipoteze de pornire din transport.py, μ bandă 0,40, μ tablă 0,20, accelerație 0,20 m/s², rezistență reziduală 0,30 N, coeficient de rezervă 1,30 și rezistență la rulare 0,03 P. Se verifică 500 și 600 g/m², h de 3, 5 și 8 mm. Am inclus urcarea buzei și corecția −2,75 mm. P este suma forțelor normale **efectiv transmise** la benzi. Fiecare presor trebuie să poată lucra singur.

| W | Lățime activă sub centru, mm | Marjă înainte de P1, N | P până la ±3 mm drept, N | P până la ±20 mm și ±1°, N | P în cazul dificil ±3 mm drept, N |
|---|---:|---:|---:|---:|---:|
|500|128.7–134.7|-0.06|2.52|5.01|6.43|
|700|195.3–201.3|0.71|3.56|7.89|9.16|
|900|250.0–256.0|1.66|4.86|10.71|12.66|
|1000|283.3–289.3|2.25|5.51|11.68|14.60|

P provine din bilanțul de efort longitudinal și moment de girație pentru articolul desprins de alimentare pe nasul de urcare. Cazul dificil presupune μ bandă și tablă 0,30 și rezistență suplimentară 0,60 N. Nu rezultă un reglaj universal. Verificați reacțiunea reală și tasarea înainte de alegerea arcurilor. Dacă ambele role sunt apăsate simultan, reacțiunile pe placă se cumulează.

Înainte de P1 am eșantionat frontul de la −571 până la −295 din mm în mm. Tracțiunea alimentării este idealizată pe toată lățimea până la −628, apoi se creditează doar benzile centrale după −545. Frecarea laterală este proporțională cu porțiunea intrată. Am păstrat întreaga penalizare de urcare, fără moment, fără înclinarea mesei amonte și fără rezistența de deschidere a rolei. Marja este capacitatea minus 1,30 ori cererea. Un rezultat pozitiv rămâne condiționat de alimentarea amonte.

**Intrarea sub rolă.** Dacă o treaptă rigidă de 8 mm trebuie să ridice o rolă R20 direct de pe bandă, raportul geometric între împingere și apăsare poate atinge √(2Rh−h²)/(R−h) = 1,33. Frotirul se deformează, dar o preîncărcare mare de la primul contact poate bloca tivul. Prevedeți o poziție de intrare cu sarcină redusă și aplicarea forței după trecerea tivului. P2 poate fi ridicat până la sosire. P1 rămâne de verificat, inclusiv forța sub propria greutate.

## Evacuare după pliere

Estimare la 500 g/m², μ 0,40. Ultimii 1 438 mm dintre eliberarea P2 și ieșirea cozii din șablon se parcurg fără presor local. În tabel se acordă tracțiune numai porțiunii de pachet de pe LF, cu distribuție uniformă între benzi și goluri. La ieșire rămân 662,64 mm disponibili până la tambur. Se ignoră ajutorul F1. Bugetul pentru rezistențe suplimentare este μmg₀ cosθ × f × a/g / 1,30 − m(g₀ sinθ + 0,20) − 0,30, unde f este fracția sprijinită, a lățimea activă, g distanța exterioară între șabloane și g₀ accelerația gravitațională. Prima coloană de forță presupune întreg pachetul susținut. A doua e limita la ieșirea cozii. Încărcarea în realitate se poate redistribui pe șabloane.

| W | Sprijin final LF | Buget la reluare, N | Buget final, N | Rezistență suplimentară tolerată la viteză constantă, final, N |
|---|---:|---:|---:|---:|
|500|73.6%|0.21|0.06|0.10|
|700|47.3%|0.88|0.19|0.28|
|900|36.8%|1.61|0.26|0.42|
|1000|33.1%|2.10|0.31|0.51|

Un buget sub zero exclude rezerva cerută în ipotezele respective. Un buget mic poate fi consumat de frecarea pe șabloane și tivuri. Verificați forța de extragere în funcție de deplasare și suprapunerea cu preluarea F1 înainte de a fixa configurația. Pentru o rezistență suplimentară de 1 N la ieșire, un deficit D ar necesita cel puțin 1,30 D / (0,40 − 1,30 × 0,03) N apăsare locală, fără efecte de girație. Un presor la Y360 nu furnizează această apăsare. Testați întâi preluarea sincronizată de către transportorul următor, cu senzori de confirmare și oprire la lipsa avansului. Nu este demonstrată tranzitarea reală.

Reproducere cu Python din directorul curent prin `python -B continuitate.py`. [Ipoteze și algoritm](transport.py) · [Calculul suportului](../Role.md) · [Șabloane](../../modules/LF39/LF_Sabloane.scad).
