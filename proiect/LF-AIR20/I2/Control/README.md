# ATF-01 · C380-I2 / K36 — control și banc de încercare offline

**Concluzie:** ambele rețete se închid logic pe bancul ideal. Cu un singur articol pe traseu, modelul dă **17,299 s la W500** și **18,800 s la W700**, nu 600–800 buc/h. Confirmarea prizei pe material, ținerea pliului la retragerea lamei și formarea F2 rămân condiții de acceptare, nu rezultate ale simulatorului. [Timpi](Timpi.csv) · [Analiza mecanismelor, blocajelor și limitelor](Proces.md) · [Tema](../Cerinte.txt)

**Nu există I/O fizic, cod de producție sau funcții de siguranță validate.** Acesta este un model de referință executabil în Python. Senzorii și acordurile de calificare sunt sintetice. Nu se transferă reglajele pe o mașină și nu se pornesc mecanisme. `validare_fizica` rămâne `false` chiar la ieșire bună.

## Cum se reproduce

Din `proiect/LF-AIR20/I2/Control`, cu Python 3.10+ și numai biblioteca standard:

```sh
python -B test_control.py -v             # regresii logice și fizice reduse
python -B verifica.py --check           # recalcul, comparație octet cu octet, fără scriere
python -B verifica.py --run 500         # o piesă: LF + F1 + direct
python -B verifica.py --run 700         # o piesă: LF + F1 + F2
python -B verifica.py --run 700 --pod   # alternativă, traversare la b=20, apoi redeschidere
python -B verifica.py --run 700 --avarie 44  # fereastră J40 absentă
python -B hmi.py                        # consola interactivă
python -B verifica.py --regen           # opțional: rescrie 16 rezultate locale, nu harta I/O
```

`--check` compară și 22 de valori în interfețele [LFM](../LFM/interfata.json), [F1](../F1/interfata.json) și [F2](../F2/interfata.json), plus bugetul [I/O](io.csv); cere dosarele vecine. Verificarea nu importă STEP și nu caută interferențe. [Controlul A/B](../Transport/control.json) documentează separat cotele mecanice. `--run` și consola folosesc doar sursele locale. `--avarie N` numerotează de la 1 în sublista formatului ales din [Avarii.csv](Avarii.csv); un refuz așteptat înseamnă că testul a trecut, nu că piesa a fost bună.

### HMI textual

În [consolă](hmi.py), introduceți câte o comandă pe linie:

```text
RESET
ZERO
WIDTH 500
SELECT 500
START
PAS
FAZA
AUTO
WIDTH 700
SELECT 700
START
FAZA
LIPSA aer
STARE
GOL_SIM
RESET
ZERO
WIDTH 700
SELECT 700
START
AUTO
IESIRE
```

`PAS` avansează o scanare, `FAZA` până la faza următoare, `AUTO` până la primul defect sau la `GOL`. `AUTO` nu introduce un al doilea articol. `ZERO` și `WIDTH` execută imediat pe banc întreaga manevră confirmată. `STOP` retrage cererile logice, nu este oprire de urgență. `LIPSA` permite și `putere`, `siguranta`, `protectii`, `aval`. `GOL_SIM` furnizează *numai* cadrul sintetic de după o intervenție externă; nu șterge avaria și nu emite cereri. Răspunsul JSON arată starea, prima alarmă, timpul virtual al articolului, lățimea, rețeta, contorul, referința și cererea abstractă următoare. Reglajul X are cronometru separat.

## Arhitectură și interblocări

- [k36.py](k36.py) construiește profilul cinematic pe [coordonatele K36](../Contract.md). [automat.py](automat.py) validează evenimente HMI, ordine, limite, poziții, viteze, muchii și termene. [banc.py](banc.py) furnizează feedback-ul ideal și poate altera orice cadru. Niciun modul nu deschide porturi. Modelul este un **supervizor al unei traiectorii**: în absența unei confirmări până la termen blochează, nu recalculează din mers o nouă traiectorie.
- `BLOCAT → RESET → GOL → ZERO → WIDTH W → SELECT W → START`. Rețeta este aleasă explicit, nu dedusă dintr-un singur fascicul. Se verifică lungimea la Y160 și se cere separat conformitatea lățimii. Alte formate nu intră în ciclu. După succes se poate păstra lățimea sub supraveghere, dar este necesară o nouă pereche `SELECT` / `START`.
- `RESET` cere putere și permis de siguranță semnalate, acces autorizat, aer, ieșire rezervată, variatoare disponibile, date valide, gol confirmat, benzi oprite, lamă sus, B deschisă, jeturi stinse, frână X aplicată, cuplu X retras, poziții plauzibile și martorii de trecere inactivi. O comandă de reglaj în ciclu, o a doua piesă sau pierderea acordurilor blochează. Prima cauză rămâne memorată. Defectul anulează referința, lățimea și lotul; reapariția tensiunii sau aerului nu repornește nimic. Un model nou pornește întotdeauna blocat.
- `ZERO` verifică trecerea dinspre închis prin reperele ambelor cărucioare, cu retragere inițială până la `u=−1` mm dacă e necesar. `WIDTH` folosește `u=0,05·round((W−600)/(6·0,05))`; Xs=`625−u`, Xd=`775+u`. `g=190+2u` între muchiile exterioare: **156,70 / 223,30 mm** față de geometria ideală `W/3−10`. W600 este numai referință. Cuplul este cerut înaintea eliberării frânei; revenirea frânei precedă decuplarea. Testul cere repere noi, limite, concordanța motor–rigle, 200 ms de stabilitate, validarea externă a trecerii peste rosturi și a vârfurilor. [Poziții și timpi](Reglaj.csv) · [Interfața LFM necalificată](../LFM/interfata.json).
- La 5 mm/s pe parte, 50 mm/s², pași de 0,05 mm și răspunsuri auxiliare ipotetice, `ZERO` din W700 durează 4,99 s, `WIDTH` din zero 4,49 s, schimbarea directă între loturi 7,82 s, aceeași cerere repetată 0,86 s. Cele 9,48 s de pregătire inițială nu sunt incluse în timpul unei piese. [Reglaj.csv](Reglaj.csv) păstrează capetele de etapă și mostre intermediare. Acestea sunt ipoteze de banc preluate ca principiu din [I1/Control](../../I1/Control/Latime.md); nu folosim geometria de proces I1.

## Secvențele pe format

| Fază / durată, s | [500 × 900](Trasa_W500.csv) | [700 × 1400](Trasa_W700.csv) |
|---|---:|---:|
| Intrare progresivă pe A, inclusiv confirmare LF | 3,693 | 4,193 |
| LF pe loc, S → pauză → D → așezare | 0,610 | 0,610 |
| Transfer A+B la Y2810 și centrare | 2,968 | 2,968 |
| F1, de la apropiere la priza fără lamă | 2,033 | 1,966 |
| Coborâre până la contactul cu C | 1,167 | 1,167 |
| Depunere directă spre −Y, fără F2 | 1,500 | — |
| F2: index +Y, zero, inversare −Y, J40 și depunere | — | 2,593 |
| Evacuare, deschiderea B în paralel, oprire și gol | 5,328 | 5,303 |
| **START → GOL** | **17,299** | **18,800** |
| **Plafon aritmetic fără așteptare manuală, buc/h** | **208,1** | **191,5** |

Bilanțul [Timpi.csv](Timpi.csv) folosește valori nerotunjite. În convenția de aici F1 se încheie la confirmarea prizei după retragere, nu la ieșirea fizică a cozii din Z735. `predare`, `direct` și `F2` conțin în continuare alimentare din F1. W500 inversează B pentru F1, însă C nu merge niciodată în +Y; fără 32, index sau J40. W700 inversează C numai după 350 mm de la **contact**, confirmarea preluării la 32, marcajul de mijloc și confirmarea opririi. Nu există 35/37, R17 sau transfer E50. [Trasee și limite](Proces.md).

## I/O alocat, nu schemă electrică

[Harta semnalelor](io.csv) separă ipotezele de cablare de observabilele fără soluție fizică. Bugetul presupune **26 DI, 8 DO, 4 AI, 1 AO**, plus 3 canale de encoder bidirecțional și 6 dispozitive pe magistrală (două rigle, unitatea X și trei acționări). HSC nu înseamnă câte o intrare discretă simplă. Encoderul unui motor poate înlocui citirea separată de arbore doar după verificarea transmisiei; niciunul nu măsoară direct pânza.

- **8 poziții optice de proces**: intrare; două martore la ieșirile patinelor; traversare spre B; ieșire F1; aterizare; coadă Y145 și degajare Y55. Sunt funcții propuse, nu opt bariere validate sau instalate. Coada și degajarea sunt separate pentru că un singur fascicul nu confirmă preluarea externă. Omiterea uneia dintre cele două patine ar masca un tiv ținut doar pe o parte. Evitați umbrirea de către brațe și benzile continue. O barieră deasupra lui C nu echivalează automat cu măsurarea contactului.
- **Poziție și mișcare:** trei acționări independente pentru A/B/C (B și C reversibile în secvențe diferite), una pentru X. Trei encodere transport, plus encoderul motorului X și două cititoare directe; două confirmări rolă 31/32; două capete și poziția continuă a lamei; două citiri B pentru înclinare; efort distinct. Nu se adaugă actuatoare pe rolele pasive. C gestionează și evacuarea, fără al patrulea transport.
- **Pneumatică:** două ramuri LF DUO și una J40, trei distribuitoare de suflare; încă două distribuitoare pentru cei doi cilindri (lamă și B), în buget cu două comenzi fiecare; un regulator de efort separat pentru B. În total cinci funcții de distribuție, șapte semnale de electrovalve, o comandă de frână X și o referință analogică B. Comutația reală, controlul vitezei lamei și reținerea la pierderea aerului nu sunt rezolvate de numărul de bobine. O alegere cu patru linii LF independente ar adăuga două comenzi și două confirmări, neincluse aici.
- **Limita minimizării:** liniile `SIM` sunt ipoteze de banc, **nu** semnale disponibile gratuit. Măsurarea independentă a centrării, a ținerii pliului, a marcajului de mijloc și a traiectoriei aerului este încă necesară. `26/8` reprezintă bugetul propus pentru canalele enumerate, nu numărul suficient pentru validarea mașinii. Circuitul de siguranță separat, izolarea energiilor, monitorizarea căderii lamei și protecțiile nu sunt dimensionate. Nu există un minim de siguranță determinat în acest studiu.

## Dovezi și limitele testării

[21 de teste](test_control.py) acoperă inclusiv [89 de injecții nominalizate](Avarii.csv) — 41 la W500 și 48 la W700. Aceste cazuri trebuie să ajungă la `BLOCAT`, fără cereri și fără piesă contorizată. Alte teste întrerup fiecare dintre cele 24/29 de stări din variantele cu pod prin opt pierderi de permis și șase comenzi concurente, verifică timpul repetat, valori nefinite, bariere rămase ocupate, refuzul unei lățimi neeligibile, revenirea după defect și un al doilea ciclu. [Avarii](Avarii.csv) nu este o estimare a probabilităților. `0 cereri` nu garantează oprirea fizică sau lipsa energiei stocate.

[Muchii.csv](Muchii.csv) reține timpii de eșantionare, nu răspunsul unei fotocelule reale. `drum_local_mm` este A de la START pentru intrare/patine/punte, avans proiectat F1 pentru canal, `i+r` pentru contact și 32, `r` pentru 31 și ieșiri. [Trasa W500](Trasa_W500.csv) și [Trasa W700](Trasa_W700.csv) dau deplasările semnate **pe fază**, viteza de vârf semnată, pozițiile finale și comanda/confirmarea jetului. [cicluri.json](cicluri.json) conține coordonate **cumulate**, capete și tronsoane cu accelerație constantă; vezi [formatul exact pentru animație](FORMAT.md). CSV: UTF-8, separator `;`, punct zecimal, celulă goală dacă nu se aplică.

Se testează logica și consistența internă, nu probabilitatea plierii corecte. Bancul și automatul au un profil comun; stimuli ideali precum `priza`, `tractiune`, `mijloc`, `depus` sunt intenționat perturbabili. O eroare comună, o alunecare nedetectată sau un semnal fals dar plauzibil pot trece. La pierdere reală de alimentare nu se poate presupune că PLC va mai executa o scanare. Sunt necesare evaluare de risc, prevenirea accesului, opriri și probe de recuperare calificate independent. [Criterii de continuare](Proces.md).
