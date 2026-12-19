# F2 · trei module scurte cu axe paralele

[Poziții, mm](Brate.csv) · [Gabarit](Gabarit.csv) · [Acoperire](Acoperire.csv) · [Calcul](simplificare.py) · [Trasee](README.md)

**Propunere de studiu.** Înlocuiește casetele lungi [31/32](../../modules/Presoare/README.md) cu trei module de câte doi tamburi. 31A preia pliul, 31B îl însoțește pe urcarea spre 50, 32 susține inversarea. Sunt șase tamburi în loc de nouă. Cresc numărul de articulații și numărul de bucle de bandă de la 10 la 15. Cu cinci benzi pe modul, lungimea neutră însumată scade aproximativ de la 14,44 la 6,87 m. Economiile de greutate și rezistență la pornire trebuie recalculate cu accesoriile.

| Modul | Axă fixă Y / Z în C380 | Interax | Direcția brațului | Z mobil min…max | Lungime neutră bandă |
|---|---|---:|---|---|---:|
| 31A | 2379,268 / 557,792 | 112 | −Y | 485,40…534,61 | 426,32 |
| 31B | 2090 / 575 | 112 | −Y | 538,45…589,68 | 426,32 |
| 32 | 2630+B / 560 | 160 | +Y | 462,78…524,23 | 522,32 |

Păstrează axa 31.4 și refă obrajii. La 32 pivotul este mutat spre intrare, pe partea B. Propunerea preia tubul L386, fusurile Ø20 și cinci benzi de 60 pe pas 80. Ambii tamburi Ø63 pe modul. La pivot folosește doi rulmenți cu flanșă KFL004 pe obrajii ficși și doi pe interior pentru brațe coaxiale, la rola liberă încă doi pe brațe. Rezultă 18 unități. Centrele găurilor de prindere la ±35,5 față de ax, cu orientare după degajarea reală. Verifică prin modelul de furnizor stiva axială, accesul la șuruburi și jocul de minimum 10 mm până la tambur. Păstrează ghidarea închisă pe retur, solidară cu brațele, cu reglaj simetric al interaxului blocat după tensionare. Pentru benzi de 1,4, lungimea neutră este 2C + π × 64,4. Rotația brațelor nu modifică interaxul, deci în model nu trebuie compensator pe presor. Compensatorul 37 rămâne pe 34. Lungimile libere de comandă depind de pretensionarea producătorului.

## Controale și riscuri

- Secțiunea presorului este segmentul dintre axe dilatat cu R32,92, incluzând 0,02 mm convenție CAD. Calculul rezolvă prin bisecție distanța la [conturul 34](../../modules/Transport34/R31_Date_traseu34.scad) egală cu grosimea presupusă. Verifică 57 combinații discrete, inclusiv 47, 104, 103, 102, 101 și 49. În secțiunile testate cel mai mic joc al buclelor față de F1 este 5,37 mm la 31A, iar față de corpul J40 este 17,59 mm la 32. Nu sunt incluse plăci, arcuri, coturi de furtun, prinderi sau curse intermediare continue.
- La 70 × 140 cu pachet de 20 mm, 32 trebuie să coboare de la Z521,45 la 482,56 în timpul indexării. Frontul depășește linia presată cu cel puțin 51,64 mm dacă se păstrează lungimea de 350 mm pe 34. Astfel geometria permite contact și în 49. Verifică răspunsul arcului și alunecarea reală la inversare. Nu presupune că 32 ține pachetul după ce marginea trece de el.
- La același format, 31A singur lasă până la tangenta ieșirii 270,99 mm de avans fără apăsare superioară după trecerea cozii. Cu 31B rezervele geometrice succesive sunt 18,49 / 31,91 / 47,10 mm. Prima include segmentul vertical, ultima se oprește la tangentă. Nu includ arc real de pliere, tivuri sau toleranțe. Păstrează 31B în studiul de bază.
- **Risc de atac abrupt la 31A** în 49. La gol, brațul face 40,27° cu orizontala. Rola mobilă trebuie să urce fără împingerea tivului înapoi. O probă de tragere și măsurarea forței de intrare sunt esențiale înainte de înghețarea acestui pivot. Compară cu o variantă de pivot coborât dacă produsul se adună. Nu compensa un blocaj crescând forța arcului.
- Un cuplu net de închidere de 1 Nm pe modul produce static 9,23…12,21 N la 31A, 9,02…10,84 N la 31B și 6,27…7,60 N la 32. Calculul împarte cuplul la brațul normalei de contact. Aceste valori sunt sensibilități, fără frecare sau inerție. Pentru arcuri simetrice reglabile însumează greutatea și ambele contribuții de cuplu. Măsoară cuplul de pornire și verifică aderența inclusiv la inversare înaintea alegerii arcurilor și opritoarelor.

Recalcul din rădăcină cu Python și Shapely 2 prin `python -B proiect/LF-AIR20/aval/simplificare.py --check`. Fără opțiune se regenerează tabelele.
