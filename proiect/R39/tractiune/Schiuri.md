# LF39-C · Tracțiunea sub șabloane

**Rezultat de calcul.** Șabloanele pot prelua tracțiunea centrală dacă alunecă ușor pe frotir și transmit suficientă apăsare benzilor. La intrare există o porțiune fără contact cu șabloanele. P0 și P4 sunt exclusiv comparații de calcul, absente din CAD C. Scenariul cu pornire lentă fără role este analizat separat mai jos. Varianta [B2](Preluare.md) cu P1, P2 și P3 este retrasă din arhitectura C.

## Ipoteze și calcul

Distanța exterioară între șabloanele centrate pe X700 este g = W/3 − c. Pentru grosimi h de 3, 5 și 8 mm, c este 8, 10 și respectiv 14 mm. Fiecare șablon de 40 × 4 mm are ipotetic 3,5 mm oțel și 0,5 mm strat de alunecare dedesubt. La 7 850 kg/m³ greutatea oțelului este 21,56 N/m pe pereche. Se neglijează masa stratului. Aplicarea distribuită q între Y−100 și Y1798 este o ipoteză, fără determinare prin elasticitatea șablonului. Greutatea suspendată de reazem, curbura și efectul tivului pot schimba mult distribuția.

[Calcul reproductibil](schiuri.py) cu NumPy, [geometrie de contact](transport.py), [alimentarea R17](../../modules/Alimentare/R17_Alimentare.scad) și [șabloane](../../modules/LF39/LF_Sabloane.scad). La fiecare mm, pentru lungimea de suprapunere ℓ în metri, Q = 21,56 ℓ. La Q maxim de 40,92 N nu se presupune contact pe întreaga lungime a fiecărui prosop. ρ este fracția de lățime a celor două șabloane deasupra benzilor centrale, calculată prin intersecția geometrică la fiecare format. η este fracția care produce apăsare utilă în acea zonă. Taxăm frecarea pe întreaga suprafață încărcată, inclusiv deasupra golurilor.

**Marja în N** se calculează M = μb (N₀ + ηρQ + P) − 1,30 (D₀ + μp Q + 0,03 P). N₀ este reacțiunea utilă a benzilor prin greutatea articolului. În această primă serie D₀ include gravitația pe pantă, accelerația 0,20 m/s², 0,30 N rezidual, urcarea pe buze și frecarea laterală 0,20. P are 6 N numai dacă rola respectivă este activă și acoperită la minimum 12 mm de ambele tivuri. Marja pozitivă permite încă M/1,30 N rezistență fizică. Dacă η reprezintă exclusiv reducerea presiunii de contact în ambele sensuri, rezultatul alternativ reduce și frecarea μp Q cu η. Modelul principal penalizează mai sever pierderile de transmitere.

Sunt incluse 500 și 600 g/m², h de 3, 5 și 8 mm, lungimi nominale și ±5 mm, oprirea la Y770 ±10 mm și coada amonte susținută ideal. În prima serie se pornește cu frontul la Y−613, deja trecut cu 12 mm de P0. La intrare P0 se află la −625. P4 este la 1900 pe pachetul de 3h. După pliere, pe porțiunea de pe șabloane se atribuie greutatea marginilor suportului de sus cu frecare laterală, fără credit de tracțiune pentru acea greutate. Se oprește calculul când coada ajunge la Y1798. Nu se creditează tracțiunea F1.

## Unde rămâne un deficit

Pentru μb = 0,40, μp = 0,10 și η = 75% se arată minimele pe fiecare fază fără apăsare exterioară. Coloana P0 adaugă doar rola de intrare și coloana ambele include P4. Ferestrele P0 și P4 sunt chiar intervalele în care rolele ar putea ajuta.

| W | ρ minim | Fereastră P0 | Apoi până la pliu | Reluare până la P4 | Fereastră P4 | Doar P0 | Ambele |
|---|---:|---:|---:|---:|---:|---:|---:|
|500|85.00%|-0.537|+0.141|+1.554|+0.076|+0.076|+0.141|
|700|100.00%|-0.629|+1.970|+3.909|+0.242|+0.242|+1.537|
|900|85.00%|-0.748|+1.776|+3.364|+0.339|+0.339|+1.418|
|1000|99.17%|-0.802|+3.425|+5.135|+0.400|+0.400|+1.364|

La W500, L895 și h8, imediat după pierderea P0 coada ajunge la Y−636, frontul la +259. Contactul util estimat are lungimea de 359 mm și Q de 7,74 N. Rezerva de +0,141 N se consumă cu numai 0,108 N de rezistență suplimentară. La ieșirea fără P4 rămân doar +0,076 N în cazul cel mai slab. Aderența fără role este insuficientă la preluare. Când frontul ajunge abia la Y−100, ℓ = 0 și mărirea presiunii pe șabloane nu ajută.

## Sensibilitate și praguri

Minimele globale acoperă toate formatele, intrarea și evacuarea. Coloanele pe format includ ambele role. μb cerut este maximul raportului 1,30 × rezistență / reacțiune utilă pe traseu în ipotezele rândului. Ultimele două rânduri schimbă și frecarea laterală la 0,30 și rezistența reziduală la 0,60 N.

| μb | μp | η | Fără role | Doar P0 | Ambele | W500 | W700 | W900 | W1000 | Ambele dacă și frecarea scade cu η | μb cerut cu ambele | μb cerut fără role |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|0.40|0.10|50%|-0.802|-0.537|-0.537|-0.517|+0.118|-0.537|+0.304|-0.014|0.532|0.926|
|0.40|0.10|75%|-0.802|+0.076|+0.141|+0.141|+1.537|+1.418|+1.364|+0.392|0.375|0.926|
|0.40|0.10|100%|-0.802|+0.076|+0.799|+0.799|+1.537|+1.418|+1.364|+0.799|0.289|0.926|
|0.40|0.20|50%|-4.879|-4.879|-4.879|-2.451|-2.809|-4.879|-4.100|-0.537|0.788|0.926|
|0.40|0.20|75%|-1.776|-1.776|-1.776|-0.880|-0.440|-1.776|-0.674|-0.362|0.555|0.926|
|0.40|0.20|100%|-0.802|-0.208|-0.208|-0.208|+1.414|+0.555|+1.364|-0.208|0.429|0.926|
|0.55|0.10|50%|-0.422|+0.072|+0.072|+0.072|+1.738|+1.583|+2.644|+0.575|0.532|0.926|
|0.55|0.10|75%|-0.422|+0.281|+0.976|+0.976|+2.694|+2.654|+2.644|+1.228|0.375|0.926|
|0.55|0.10|100%|-0.422|+0.281|+1.881|+1.881|+2.694|+2.654|+2.644|+1.881|0.289|0.926|
|0.55|0.20|50%|-2.000|-2.000|-2.000|-1.105|-0.683|-2.000|-0.981|+0.072|0.788|0.926|
|0.55|0.20|75%|-0.422|-0.030|-0.030|-0.030|+1.876|+1.227|+2.644|+0.473|0.555|0.926|
|0.55|0.20|100%|-0.422|+0.281|+0.875|+0.875|+2.694|+2.654|+2.644|+0.875|0.429|0.926|
|0.30|0.20|75%|-5.556|-5.556|-5.556|-2.736|-3.120|-5.556|-4.854|-3.251|0.669|1.456|
|0.30|0.20|100%|-3.285|-3.285|-3.285|-1.583|-1.509|-3.285|-2.446|-3.285|0.517|1.456|

**Prag de funcționare.** Local, un metru suplimentar ajută numai când μb ηρ > 1,30 μp. Cu μb = 0,40, μp = 0,10 și ρ = 85%, condiția locală este η > 38,24%. Pentru acoperirea tuturor rezistențelor la toate formatele cu P0 și P4, fracția minimă calculată devine 69.66%. Cu η = 75% pragul pentru μb este aproximativ 0,375. Coeficienții nu sunt date de furnizor. Fără apăsare la intrare coeficientul cerut ajunge mult mai mare, independent de optimizarea patinei în zona încă neatinsă.

**Alegere de studiu.** Măsurați pe frotir, inclusiv cu tiv, dacă perechea μb ≥ 0,55 și μp ≤ 0,10 poate fi obținută cu η ≥ 75%. P0 este o opțiune pentru o revizie ulterioară dacă nu se poate controla încărcarea inițială. Construiți suportul amonte astfel încât coada să nu atârne. P4 ar putea furniza o rezervă de tracțiune dacă transportorul următor nu preia suficient de devreme. Pentru o pierdere moderată după P0 încercați extinderea în amonte a zonei active prin preformare. La ρ = 85%, μb = 0,40, μp = 0,10 și η = 75%, fiecare 100 mm suplimentari de contact înaintea poziției critice adaugă 0,27 N marjă dacă intrarea rămâne liberă. Când coeficientul local este negativ, creșterea apăsării agravează blocarea.

Bilanțul este scalar, fără predicția girației, deformării sau trecerii tivului. Sunt necesare distribuția reală de reacțiuni pe ambele șabloane, forța de extragere, rezistența reală a cozii și vitezele relative între alimentare, LF și F1. Frecarea pe benzile neacoperite de prosop poate mări cuplul motor și uzura fără a trage prosopul. Nu sunt demonstrate inițierea de pe masă, ridicarea rolelor, eliberarea F1 sau plierea reală. [Analiza anterioară a cozii](Preluare.md) rămâne relevantă numai la intrare.

Rulare în directorul curent prin `python -B schiuri.py`.


## Alimentarea fără role, pornire lină

Ipoteze modificate pentru întreg traseul, a = 0,08 m/s², rezistență reziduală 0,10 N, μp = 0,10 și η = 75%. Nicio apăsare exterioară. Masa și panta rămân aceleași. Înainte de axa Y−625 a tamburului de ieșire al R17, dacă s mm sunt așezați pe porțiunea dreaptă, marja în N este

M = (μb f cos α − 1,30 sin α) mg₀ s / L − 1,30 (ma + Drez).

f este acoperirea minimă a pistelor de alimentare la ±20 mm, α = 6,19°. Numai greutatea porțiunii s apasă pe bandă, dar accelerăm tot articolul și taxăm integral rezistența reziduală. Tocmai de aceea modelul prezice deficit la s mic. Acesta nu descrie o măsurătoare și nu dovedește că prosopul real se oprește. Suportul pentru restul lungimii este ideal, fără masă proprie sau frecare adăugată. Se cere alimentare fără coadă suspendată.

| W | μb | Așezare minimă teoretică veche / lină, mm | Marjă la 100 mm | La 250 mm | La 350 mm | Până la Y−100 după tambur | Între Y−625 și oprire | Extragere | Y front la minimul de intrare după tambur |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
|500|0.40|943.9 / 322.9|-0.106|-0.035|+0.013|-0.235|-0.235|+0.371|-100|
|500|0.55|573.4 / 196.2|-0.075|+0.042|+0.120|-0.065|-0.065|+0.577|-100|
|500|0.70|411.8 / 140.9|-0.045|+0.119|+0.228|+0.086|+0.086|+0.782|-100|
|500|0.90|299.3 / 102.4|-0.004|+0.221|+0.371|+0.272|+0.272|+1.056|-280|
|700|0.40|777.9 / 272.1|-0.115|-0.015|+0.052|-0.277|-0.277|+0.579|-100|
|700|0.55|472.6 / 165.3|-0.072|+0.093|+0.202|-0.035|-0.035|+0.883|-100|
|700|0.70|339.4 / 118.7|-0.029|+0.200|+0.353|+0.179|+0.179|+1.187|-269|
|700|0.90|246.7 / 86.3|+0.029|+0.344|+0.554|+0.434|+0.434|+1.592|-288|
|900|0.40|696.1 / 248.3|-0.128|+0.001|+0.088|-0.336|-0.336|+0.725|-100|
|900|0.55|423.5 / 151.1|-0.073|+0.140|+0.282|-0.021|-0.021|+1.109|-100|
|900|0.70|304.3 / 108.6|-0.017|+0.279|+0.477|+0.254|+0.254|+1.492|-269|
|900|0.90|221.3 / 78.9|+0.057|+0.465|+0.736|+0.584|+0.584|+2.004|-289|
|1000|0.40|662.5 / 238.5|-0.137|+0.011|+0.110|-0.354|-0.354|+0.817|-100|
|1000|0.55|404.6 / 145.7|-0.073|+0.168|+0.329|-0.001|-0.001|+1.249|-100|
|1000|0.70|291.2 / 104.8|-0.011|+0.324|+0.548|+0.307|+0.307|+1.682|-271|
|1000|0.90|212.0 / 76.3|+0.073|+0.533|+0.840|+0.678|+0.678|+2.259|-291|

La masa existentă se pot așeza până la 357,08 mm în poziția nominală. O lungime inițială mai mare crește marja la plecare, dar nu modifică minimul ulterior când prosopul părăsește treptat masa. La 500 mm și μb = 0,70 minimul de după tambur este la Y−100. Șabloanele încă nu apasă, benzile LF poartă numai zona centrală, iar marginile urcă pe lame. Poziția de încărcare propusă este minimum 250 mm pe R17, cu un reper de poziție și restul articolului susținut. Minimul teoretic la μb = 0,70 este 140,9 mm pentru cel mai mic format. Cu 250 mm și μb = 0,70 marja minimă pe traseu este +0,086 N. Doar 0,066 N frecare suplimentară pot epuiza această rezervă. O coadă de frotir de 500 mm lățime, 500 g/m² și 30 mm suspendați ar cântări deja 0,074 N.

| W | μb minim comun la 250 mm | Marjă minimă dacă R17 rămâne la 0,40 și LF ajunge la 0,70, N | Marjă minimă la 0,70 comun cu η = 50% și μp = 0,20, N |
|---|---:|---:|---:|
|500|0.6147|-0.134|-0.050|
|700|0.5743|-0.129|+0.179|
|900|0.5614|-0.145|+0.254|
|1000|0.5503|-0.143|+0.307|

**Condiție de păstrare a configurației fără role.** Măsurați separat frecarea pe benzile R17 și pe LF, inclusiv la pornire. Aderența ridicată pe o singură masă nu se extinde automat la cealaltă. Verificați bugetul total de rezistențe, mai ales sprijinirea cozii. Dacă lipsește aderența înaintea șabloanelor, încercați un suport amonte antrenat sincron sau reveniți la apăsare locală pe R17. Valoarea 0,70 este o ipoteză de studiu, fără calificare pe material. Nu se eliberează configurația pentru producție pe baza acestor calcule.
