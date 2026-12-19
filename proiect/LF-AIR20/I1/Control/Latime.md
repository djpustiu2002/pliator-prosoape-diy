# LFM-C · Poziționarea motorizată a șabloanelor

[Automatul complet](README.md) · [I/O](Semnale.md) · [Modelul de control](latime.py) · [Bancul X](banc_latime.py) · [Trasa la 10 ms](Reglaj_LFM.csv) · [Contractul pentru integrare](interfata.json)

**Se deplasează șabloanele numai pentru reglaj, în gol.** Cureaua nu pliază prosopul. În timpul plierii, LFM-C rămâne cu frâna pusă, motorul fără cerere de cuplu și ambele poziții supravegheate. Reglajul este o condiție obligatorie în același [automat](automat.py) care admite materialul, nu o animație separată. Nici `ZERO`, nici `WIDTH` nu pornesc transportul. Nu există o cale de indexare manuală, o comandă de șurub, o comandă de ridicare sau o interfață F12.

**Stare: exclusiv regresie offline.** [Mecanica](../LFM/interfata.json) declară `calificat: false`. Pozițiile, probele și confirmările sunt stimuli sintetici de test. Niciun semnal de la banc nu poate acorda o calificare reală a lotului, a traversării sau a menținerii poziției.

## Geometrie și transmisie

Operatorul introduce prin `WIDTH` lățimea transversală W în mm, nu lungimea detectată de R17. Se acceptă o valoare numerică finită între 500 și 700 inclusiv, fără a o plafona. La [corecția h5](../../Sabloane_pozitii.csv), `g = W/3 − 10` este distanța dintre **muchiile exterioare**. Fiecare patină are lățimea de 40 mm. Rezultă `Xs = 700 − (g/2 − 20)` și `Xd = 700 + (g/2 − 20)` pentru **centrele cărucioarelor**. Simbolurile `x_s`, `x_d` din grupul LFM sunt aceste centre; `xs`, `xd` din cadrul procesului rămân muchiile de pliere.

| W | Xs / Xd nominale, mm | Muchii exterioare, mm | g, mm | Pași absoluți față de zero | Utilizare în model |
|---:|---:|---:|---:|---:|---|
| 500 | 641,667 / 758,333 | 621,667 / 778,333 | 156,667 | −333 | Numai lotul 500 × 900, fără F2 |
| 600 | 625,000 / 775,000 | 605,000 / 795,000 | 190,000 | 0 | Referință și probă în gol, niciun articol |
| 700 | 608,333 / 791,667 | 588,333 / 811,667 | 223,333 | +333 | Numai lotul 700 × 1400, cu F2 |

Conform [interfeței LFM-C](../LFM/interfata.json), cele două prinderi sunt pe ramuri opuse ale unei curele HTD 800-5M-15. La deschidere S scade în X și D crește. O rotație la ieșire înseamnă `20 × 5 = 100 mm` pe fiecare parte. Raportul nominal 10:1 dă 10 mm/rotație motor, 0,05 mm/cărucior la 200 pași întregi pe rotație și 0,10 mm de variație a lui g pe pas. La 5 mm/s pe fiecare cărucior rezultă `60 × 5/10 = 30 rot/min` la motor. Nu se presupune precizia micropășirii. Nici prețul, nici durata simulată nu stabilesc cuplul sau puterea necesare.

**De ce apar 666 și 667 pași.** [Calculul mecanic](../LFM/Verificari.json) rotunjește cursa geometrică între capete: `33,333… / 0,05 ≈ 667`. Aici zero este central; cele două destinații absolute sunt `round(±16,666… / 0,05) = ±333`. Diferența lor este **666 pași**, adică 33,30 mm și 3,33 rotații de motor pe [banc](Reglaj_LFM.csv). La W500 se obțin 641,65 / 758,35, g = 156,70; la W700 se obțin 608,35 / 791,65, g = 223,30. Abaterile de rotunjire sunt de 0,0167 mm pe parte și 0,0333 mm pe g. Nu se adună 667 la un capăt deja rotunjit. Eroarea maximă ideală de cuantizare de 0,025 mm pe parte nu include jocul, elasticitatea, pasul real sau deriva.

[Comparația automată](latime.py) confruntă [contractul mecanic](../LFM/interfata.json) cu cerințele locale înainte de rulare. `banc.py --check` verifică și prezența curelei, reductorului, motorului, frânei, encoderului și fălcilor din [GLB W700](../LFM/overlay.glb). Compară **14 cote X**: două roți la 525/875, două repere, patru limite și cele două seturi patină/sanie/cititor, plus lățimile patinelor. Se folosesc anvelopele declarate ale pozițiilor glTF, fără transformări suplimentare, conversie m → mm și filtru de 0,02 mm pentru discretizare. Acesta nu este control de toleranță de atelier, nici probă a funcției sau verificare a coliziunilor.

## Secvență în același automat

```text
BLOCAT ── RESET valid ──► GOL fără zero
GOL ── ZERO sau WIDTH ──► L_REVOCA ─► L_CUPLU ─► L_LIBERA

ZERO:    L_LIBERA ─► [L_RETRAG] ─► L_ZERO ──┐
WIDTH:   L_LIBERA ───────────────► L_TINTA ─┴► L_BLOCHEAZA

L_BLOCHEAZA ─► L_DECUPLEAZA ─► L_STABIL ─► L_PROBE ─► GOL
```

În traseul comun, după `L_ZERO` sau `L_TINTA` urmează `L_BLOCHEAZA`. Dacă `WIDTH` nu cere niciun pas, se trece direct de la `L_REVOCA` la `L_STABIL`, fără eliberarea frânei. Pentru toate fazele de reglaj sunt necesare permisul de proces, rezervarea aval, golirea și oprirea confirmate, nicio tracțiune pe cele cinci transporturi, lama sus, presiunea reziduală de proces acceptată, fixările și pozițiile B/35 păstrate, `traversare_ok` și `cale_libera`. Orice acțiune concurentă blochează secvența. Tabelul separă termenele de defect de confirmările care provoacă tranziția.

| Fază | Condiție de ieșire | Termen virtual maxim |
|---|---|---:|
| `L_REVOCA` | Referința este obligatorie pentru WIDTH. Se anulează lățimea precedentă și se cer toate cele trei probe vechi la zero. | 1 s |
| `L_CUPLU` | Cuplu confirmat cu frâna încă pusă. | 0,5 s |
| `L_LIBERA` | Confirmare distinctă de eliberare, cuplu menținut, nicio deplasare prematură. | 0,5 s |
| `L_RETRAG` | Doar la ZERO, dacă pornirea este aproape de zero sau dinspre deschis. Repaus confirmat pe partea închisă. | 5 s |
| `L_ZERO` | Apropiere în deschidere, două repere noi, poziții absolute S/D și encoder concordante, oprire confirmată. | 5 s |
| `L_TINTA` | Ținta de lățime cuantizată, deplasare dovedită separat pe cele trei canale, poziții conforme, oprire confirmată. | 8 s |
| `L_BLOCHEAZA` | Frâna cu arc din nou confirmată, motorul menține cuplul până atunci. | 0,5 s |
| `L_DECUPLEAZA` | Cuplu retras și confirmat absent, frâna rămâne aplicată. | 0,5 s |
| `L_STABIL` | Minimum 200 ms continuu fără mișcare, conformitate S/D și a motorului, frână confirmată. | 0,5 s |
| `L_PROBE` | Trei confirmări noi: așezarea la rosturi și ambele vârfuri, plus coordonatele muchiilor. Pierderea unei confirmări primite blochează. | 30 s |

**Referențiere.** Sunt necesari cititori absoluți deja calibrați. Se compară drumurile `uS = 625 − Xs` și `uD = Xd − 775` cu `uM = 10 × rot_motor − offset`. La prima căutare, offsetul provizoriu este `10 × rot_motor − (uS + uD)/2`. Dacă media inițială depășește −0,5 mm se face o apropiere pregătitoare la −1 mm. Altfel se merge direct spre zero. Ambele repere trebuie să fie inactive la începutul apropierii pozitive și fiecare să apară în timpul ei. Cele două semnale rămân active la oprire și stabilizare, iar pozițiile se verifică din nou. Abia atunci referința poate fi utilizată la WIDTH. Un nivel activ la pornire sau la retragere nu ține loc de trecere nouă. Niciun opritor nu servește drept origine.

**Supraveghere.** La zero și la destinație se verifică simultan erorile fiecărei părți ≤0,25 mm, ale distanței g ≤0,50 mm și ale centrului ≤0,25 mm față de X700. La fiecare citire se cer date S, D și motor de aceeași vârstă cu cadrul și diagnostic valid. Limitele electrice S 606,8…643,2 și D 756,8…793,2 sunt exclusive, verificate atât numeric, cât și prin patru semnale. Opritoarele S 605/645, D 755/795 sunt separate de acestea cu 1,8 mm. Nu se deduce că rezerva este suficientă la defect.

Filtre suplimentare **doar pentru regresie**: diferență de cel mult 0,15 mm între fiecare cititor și deplasarea echivalentă a motorului, avans fără inversare de maximum 0,075 mm/scanare de 10 ms, lipsa progresului permisă cel mult 150 ms pe fiecare canal, diferență finală față de ținta motorului ≤0,01 mm echivalent. La menținere se verifică deriva față de poziția memorată la oprire, nu numai față de cadrul precedent: maximum 0,01 mm pe canal. Reperele simulate au ferestre diferite S/D (aproximativ ±0,10/0,05 mm); o prezență la peste 0,25 mm sau o absență în ±0,025 mm este contradictorie. Aceste filtre necesită verificări de rezoluție, zgomot, sincronizare, histerezis și frânare reală. La staționare, date înghețate dar retimbrate corect nu sunt detectabile numai din valoare.

**Traversarea rosturilor.** Mecanica nu are ridicare. Înainte de orice deplasare se cer calificarea externă a traversării și confirmarea căii libere. [Sprijinul calculat](../LFM/Verificari.json) nu exclude înclinarea, agățarea sau deformarea patinelor. După orice ZERO sau WIDTH, inclusiv o cerere repetată, sunt obligatorii trei confirmări noi, independente de rigle și de encoder. Se verifică și muchiile la capătul liber față de țintele nominale și față de cărucioare. Pe banc, aceste trei semnale sunt stimuli cronometrați, iar muchiile sunt ideale. Într-o calificare fizică se măsoară ambele vârfuri și conturul pe lungime sub sarcină, trecerea în ambele sensuri, jocul la inversare, alunecarea în cleme, tensiunea curelei și menținerea inclusiv la pierderea energiei. În lipsa probelor se păstrează interdicția; nu se substituie cu un timp de așteptare.

**Admitere și recuperare.** ZERO validează referința, nu un format de lucru. WIDTH validează poziția pentru W, nu materialul. Numai `SELECT` pentru aceeași W întreagă, cu lot calificat separat și F1/35 corect pregătite, poate fi urmat de `START`. Măsurarea lățimii în LF este încă o verificare, nu o comandă de repoziționare. În ciclu, pierderea menținerii, a probelor, a poziției sau o nouă comandă retrage cererile. STOP și orice defect păstrează prima cauză, anulează selecția, lățimea și referința. Revenirea nu repară singură defectul: se cere gol confirmat, apoi un nou RESET, ZERO, WIDTH, SELECT și START. Ieșirile nule nu constituie oprire de siguranță sau izolare de energie.

## Buget virtual de timp

Pe [bancul X](banc_latime.py), accelerația ipotetică este 50 mm/s²; viteza de 5 mm/s este atinsă după 0,10 s. Pentru curse de cel puțin 0,50 mm, `T = d/5 + 0,10 s`; pentru curse mai scurte, `T = 2√(d/50)`. Timpul se rotunjește în sus la 10 ms. Se simulează 10 ms pentru anularea probelor, 40 ms la fiecare schimbare de cuplu, 60 ms la fiecare schimbare de frână, 200 ms de menținere și răspunsuri externe la 450, 550 și 650 ms după intrarea în verificare. Ultimele trei se suprapun. Astfel, în exemplul cu mișcare, totalul auxiliar este **1,06 s**. Sunt ipoteze de test, nu timpi de catalog sau de intervenție umană.

| Eveniment în [trasa de reglaj](Reglaj_LFM.csv) | Mișcare | Durată până la GOL |
|---|---:|---:|
| ZERO de la postura W700 | 17,65 mm închidere + 1 mm deschidere | 3,63 + 0,30 + 1,06 = **4,99 s** |
| WIDTH 500 sau 700 pornind de la zero | 16,65 mm | 3,43 + 1,06 = **4,49 s** |
| WIDTH 500 → 700 cu referința păstrată | 33,30 mm | 6,76 + 1,06 = **7,82 s** |
| WIDTH 700 → 600 ori 600 → 500 | 16,65 mm | **4,49 s** fiecare |
| WIDTH 500 repetat explicit | 0 mm, fără eliberarea frânei | 0,01 + 0,20 + 0,65 = **0,86 s** |
| Următorul articol identic, fără nou WIDTH | 0 mm, condiții monitorizate continuu | **0 s suplimentare pentru LFM-C** |

În [W500](Trasa_W500.csv) și [W700](Trasa_W700.csv), `RESET` reprezintă un singur eveniment la t = 0. Cu referința refăcută, `START` apare după `4,99 + 4,49 + 4 × 0,01 = 9,52 s`, incluzând separarea comenzilor. La repetare cu confirmările păstrate, rămân două scanări între `GOL` și `START` pentru `SELECT` și `START`. La W700 se presupune readucerea externă a lui 35 la 47 între articole; durata și secvența acesteia nu sunt simulate. Nici timpii de pregătire ai operatorului, schimbarea lui B, curățarea, diagnosticul sau realimentarea nu intră în buget. Dacă se pierde monitorizarea, nu se folosește cazul de repetare. Aceste durate nu sunt o cadență de producție.
