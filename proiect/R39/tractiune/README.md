> Studiu comparativ R39-B anterior. Pentru desenul C fără role consultați [calculul actual](Schiuri.md) și [încovoierea șabloanelor](Flexie.md).

# LF39-B · Pot benzile centrale să tragă prosopul pe lame?

**Cu frecările din [auditul R38](../../../AUDIT_R38_PENTRU_R39_2026-12-15.md), tracțiunea din greutatea proprie este insuficientă la toate cele patru formate.** Suportul pe lame rămâne o variantă de studiu. La 50 × 90 cm trebuie asigurată și prima parte a transferului, până când materialul ajunge la presorul central propus. Rezultatele reprezintă un bilanț de forțe și momente, fără validare pe material. Nu sunt reglaje de producție.

## Șase benzi de 51 mm

Pozițiile X inițiale sunt 529, 586, 643, 706, 763 și 820 mm. Fanta mediană are 12 mm. Celelalte patru fante au câte 6 mm. Am calculat suprapunerea benzilor cu zona plană dintre șabloane, fără a credita automat porțiunea de bandă de sub textilele care urcă pe lame. Încărcarea golurilor se poate redistribui efectiv pe benzile vecine. Ipoteza este conservatoare în această privință.

Date pentru h de 5 mm, 600 g/m², produs centrat și drept, cu coada la începutul nasului. Coeficienții ipotetici de frecare sunt 0,40 pe bandă și 0,20 pe lamă, cu viteză constantă, fără rezistențe suplimentare. Pragul de studiu pentru rezervă este 30% peste forța cerută.

| Format cm | Lățime plană susținută mm | Lipsă de tracțiune N, fără rezervă | μ minim al benzii la 30% | Apăsare suplimentară la 30% N |
|---|---:|---:|---:|---:|
| 50 × 90 | 132,67 | 0,163 | 0,822 | 0,82 |
| 70 × 140 | 199,33 | 0,257 | 0,724 | 1,47 |
| 90 × 180 | 254,00 | 0,398 | 0,712 | 2,33 |
| 100 × 200 | 287,33 | 0,452 | 0,694 | 2,75 |

O bandă mai aderentă ajută. În acest model, coeficientul minim pentru o rezervă longitudinală de 30% ajunge la **0,889** pe toate formatele la h de 3, 5 și 8 mm. Valoarea omite efectul de rotire. Numărul și lățimea benzilor nu stabilesc coeficientul utilizabil. [Studiul privind contactul bumbac–metal](https://www.sciencedirect.com/science/article/pii/S0301679X24008090) privește țesături simple, iar pentru frotirul și finisajele noastre este necesară măsurarea.

### Presor liber de 60 mm pe centru

Presorul între X670 și 730 acoperă câte 24 mm de bandă pe fiecare parte a fantei. Rezultantele ideale sunt la ±18 mm față de centru. Un dezechilibru între aripi poate roti prosopul, chiar dacă suma forțelor de tragere ajunge. Brațul scurt al presorului explică diferențele de mai jos. Valorile sunt **forțe totale în N**, maxime pe formatele și grosimile de studiu. Ultimele două coloane includ echilibrarea momentului de rotire.

| μ pe bandă | Doar avans, centrat | Decalaj până la 3 mm, drept | Decalaj până la 20 mm și rotire până la 1° |
|---|---:|---:|---:|
| 0,40 | 2,95 | 3,53 | 8,75 |
| 0,60 | 0,71 | 1,08 | 6,32 |
| 0,80 | 0,08 | 0,22 | 4,24 |
| 1,00 | 0 | 0,03 | 2,16 |

[Tabel pe format și grosime](Sase_benzi.csv) · [Sensibilitate la pornire și frecare](Sase_sensibilitate.csv). Cu μ de 0,40/0,20, accelerație 0,20 m/s² și rezistențe suplimentare de 0,30 N, rezultă până la 5,51 N pentru ±3 mm drept și 11,65 N pentru ±20 mm cu rotire. La 0,30/0,30 și 0,60 N suplimentar, ultimul prag ajunge la 31,67 N. Coeficienții și forțele parazite sunt ipoteze independente. Sarcina pe unitate de lățime este P/48 N/mm în modelul ideal. Presiunea de contact în Pa cere și lungimea amprentei reale în sensul transportului. O presiune ridicată poate deforma frotirul, iar o rolă pasivă nu poate fi considerată un dispozitiv automat de centrare.

### Comparație istorică cu un singur presor

În desenul B2 se folosesc mai multe puncte de preluare. Vezi [analiza actualizată](Preluare.md).

1. **Înainte de preluare.** Cu capul la Y360, s-au parcurs 867 mm de la începutul nasului Y−507. La 50 × 90 rămân doar 33 mm în amonte de nas. Chiar dacă presupunem alimentare ideală pe întreaga lățime până la Y−507 și aceeași frecare cu banda, la h de 5 și μ de 0,40 lipsesc 0,251 N pentru rezerva țintă. La μ de 0,60 lipsesc 0,096 N. La μ de 0,80 rămân doar 0,059 N. Traseul real de la ultimul contact al alimentatorului poate fi mai nefavorabil. O a doua apăsare amonte, cu preluare suprapusă în timp, merită analizată dacă tracțiunea măsurată nu ajunge.
2. **Pe nas.** Când coada ajunge la Y−507, capul prosopului mic este la Y393. O rolă la Y360 are 33 mm de material dincolo de axă. Bilanțul de mai sus presupune contact deplin în acel moment.
3. **La oprire.** Cu mijlocul la Y770, coada se află la Y320, 70, −130 sau −230 mm. La Y360 rămân minimum 40 mm de contact în sens longitudinal până la coadă, înainte de abateri. Presorul trebuie retras și poziția liberă confirmată înainte ca lamele să îi traverseze volumul. După ridicarea lui trebuie reverificată separat menținerea centrului în timpul pliului. Modelul de tracțiune la transport nu o asigură.

### Verificare față de racordul desenat

[Transfer.scad](../../modules/LF39/Transfer.scad) · [Calcul separat](Racord.csv). Grila principală tratează toată ridicarea ca pe un singur racord echivalent. În desenul analizat, nasul cubic începe la Z33,4 și se termină cu 0,25 mm peste lamă. Ridicarea sa locală este cu 2,75 mm mai mică decât în grilă, iar panta maximă în dreapta la h de 8 mm ajunge la 13,90° față de orizontală. Buza anterioară alungită începe la Y−571 și ajunge la Y−545, cu 7,77° global. Am adunat urcările pozitive, ignorând recuperarea la treptele descendente, pentru o comparație energetică pe produs drept. La 50 × 90 și h de 8, μ minim al benzii la 30% devine 0,889. Bilanțul nu prezice agățarea tivului sau comprimarea la treaptă.

La 50 × 90, când capul ajunge la Y360, coada este la Y−540. Ea a depășit deja cu 31 mm începutul buzei desenate la Y−571. Dacă tracțiunea amonte se încheie acolo, **lipsește suprapunerea** cu presorul de la Y360. Verificarea cu alimentare ideală până la Y−507 este, așadar, optimistă. Pozițiile buzei și presorului se referă la configurația din acest calcul.

## Comparația cu pistele din R38

[Rezumat 2 × 152 mm](Rezumat.csv) · [8.064 scenarii](Tractiune.csv) · [Pierdere de contact la o rolă plasată doar în amonte](Inertie.csv).

Pe pistele originale X542…694 și X706…858, cu **lamele portante R39-C**, la h de 5 mm lipsesc 0,138 / 0,218 / 0,297 / 0,373 N pentru simplul avans. Dacă lățim benzile de la 152 la 160 mm păstrând fanta mediană, câștigul maxim pe grila de grosimi este 0,044 N la formatul mare. Șase benzi de 51 mm acoperă 306 mm în total, față de 304 mm inițial, însă pierd contact util pe centru din cauza fantelor. Comparația izolează efectul lățimii și al poziției benzilor. R38 avea suplimentar antrenare pe rampe.

La 0,15 m/s, o singură rolă în amonte la Y−400 lasă de parcurs 170…720 mm după pierderea contactului. O integrare a energiei cinetice la μ de 0,40/0,20, fără rezistențele șablonului, dă numai 23…51 mm până la oprirea materialului. Modelul presupune frecare cinetică egală cu cea statică și limitează viteza la cea a benzii. Pasul de 1 mm a fost comparat cu 0,25 mm. Diferența la oprire este sub 0,01 mm numeric.

## Metodă și limite

Regenerare din rădăcina depozitului prin `python -B proiect/R39/tractiune/transport.py` cu Python 3.10+ fără dependențe. Lungimi în mm, masă în kg și forțe în N. Date de bază în [R38](../../R38/README.md).

- Unghiul mesei θ rezultă din axele tamburilor, aproximativ 0,459°. Deschiderea g = W/3 − c folosește provizoriu c = 8, 10, 14 mm pentru h = 3, 5, 8 mm. În seria cu două benzi se verifică și c = 0. Masa este W × L × gramaj × 10⁻⁹. Nu se presupune o corelație măsurată între grosime și gramaj.
- Pentru proiecția utilă a benzilor B, aderența creditată este C = μ_b mg₀ cosθ B/W, cu g₀ = 9,81 m/s². Cazul limită cu întreaga greutate din deschiderea centrală repartizată pe benzi se obține înlocuind B cu g. Aportul necunoscut din apăsarea șabloanelor se omite. Greutatea redistribuită pe textilele suspendate, deformarea suportului și frecarea tivului cu ghidajele cer măsurători.
- Nasul de 240 mm este modelat printr-o ridicare cubică H(3s² − 2s³) cu s de la 0 la 1, H = 17 + 2h în stânga și 17 + 3h în dreapta. La h de 8 mm panta maximă în dreapta, cu înclinarea mesei, ajunge la 14,83°. Pentru avans la viteză constantă se adună rezistența pe aripi, urcarea pe nas și înclinarea întregii mese. Pentru produs drept și centrat, R = mg₀ sinθ + ma + F₀ + mg₀(1 − g/W)[μ_l cosθ + (H_S + H_D)(cosθ − μ_l sinθ)/(2L)]. Pe partea plană dispare termenul cu H. În cazurile cu oblicitate se integrează lățimile și momentele la fiecare secțiune, cu abatere locală d + (u − L/2)tanα, u măsurat de la coadă. Centrul de masă este decalat cu d. Modelul nu urmărește deformarea țesăturii în timp.
- În ipoteza de rezistență la rulare 0,03 P, condiția pe avans este C + μ_b P ≥ 1,30(R + 0,03 P). Pentru momentul de rotire se distribuie forța între cele două jumătăți de contact și cele două zone presate, fără tracțiune negativă. Calculul caută prin bisecție cel mai mic P compatibil cu forța și momentul, în ipoteza optimistă că forțele locale se pot repartiza liber. Pe frotir flexibil se pot forma cute sau întârzieri locale, chiar când acest bilanț admite o soluție.
- Scenariile cu două benzi combină patru formate, trei grosimi, două corecții pe grosime, două gramaje (500/600), șapte decalaje (0, ±3, ±10, ±20), trei rotații (0, ±1°), două poziții și patru seturi de frecare și rezistență explicite în script. Pe șase benzi, grila de bază folosește 600 g/m² și corecțiile provizorii, iar scenariile de sensibilitate includ și 500 g/m². Rezultatele nu reprezintă probabilități de succes.

Pe primul exemplar protejat se măsoară separat tragerea disponibilă, rezistența pe ambele lame și nasuri, forța suplimentară la șabloane, amprenta rolei, alunecarea pe fiecare pistă, întârzierea unui tiv față de celălalt și poziția finală după eliberare. Repetarea pe ambele fețe ale produsului, la umidități diferite și cu scame, trebuie să preceadă alegerea apăsării și a vitezei.
