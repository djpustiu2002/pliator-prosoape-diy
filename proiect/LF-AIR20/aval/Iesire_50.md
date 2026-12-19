# Șorțul 50 · modificare în C380

[Comparație la cele nouă poziții ale lui 34](Iesire_50.csv) · [Calcul](iesire_50.py) · [Poziție inițială](Iesire.csv)

**Propunere în mm, reper C380.** Retrage șorțul cu 6 în sensul evacuării (−Y) și coboară-l cu 4 în Z. Păstrează panta de 52/190, grosimea de 2 și lungimea de 196,99. Punctele feței inferioare devin (1640, 588) spre tambur și (1450, 536) la evacuare. Muchia de primire de pe fața superioară ajunge la (1639,47, 589,93). Verificarea se referă la muchie dreaptă, înainte de rotunjire și debavurare.

| Poziția șorțului | Salt orizontal | Muchie peste punctul de plecare | Rezervă verticală sub tangentă | Joc la tambur | Joc la bandă |
|---|---:|---:|---:|---:|---:|
| Inițială | 26,61 | +3,27 | 4,10 | 6,54 | 5,12 |
| Numai coborâre cu 4 | 26,61 | −0,73 | 8,10 | 3,16 | 1,74 |
| Retragere 6 și coborâre 4 | 32,61 | −0,73 | 9,76 | 6,86 | 5,44 |

Am prelungit tangenta superioară de la Y1672,08 și am calculat distanța minimă dintre secțiunea completă a tablei și [conturul 34](../../modules/Transport34/R31_Date_traseu34.scad), inclusiv zona înfășurată pe tamburul 34.1. Cele nouă poziții discrete ale mecanismului au același rezultat la evacuare. Poziția 48 servește doar comparației. Criteriul de proiectare a fost menținerea jocului inițial față de banda nominală. O abatere cumulată ipotetică de 2 mm spre bandă ar lăsa 3,44 mm în soluția propusă. Abaterea reală se măsoară cu îmbinarea benzii și bătaia tamburului.

**Compromis.** Crește lungimea fără sprijin. Pentru o săgeată presupusă proporțională cu pătratul saltului, rezerva verticală împărțită la saltul pătrat crește matematic de la 5,79 la 9,18 m⁻¹. Această comparație nu modelează tivul. Verifică prin filmare săgeata și curbarea marginii la fiecare viteză și grosime. Verifică separat dacă produsul părăsește complet șorțul. Cota de control a evacuării trebuie deplasată cu −6 în Y dacă este legată de capătul tablei. În [calculul inițial](Traseu.csv) distanțele de după tangenta 34.1 și poziția capătului 50 corespund vechii muchii. Distanța dreaptă prin gol crește de la 26,81 la 32,62, reducând cu 5,81 rezerva la trecerea frontului peste capătul tablei.

## Montaj

- Scurtează cei doi montanți de la 397 la 394,642 nominal. Reducerea este 4 − 6 × 52/190 = 2,358, păstrând plăcile de capăt și capetele filetate la același Y. Cota se reglează din poziția reală a buzei. Zecimalele indică rezultatul geometric și nu prescriu precizie de debitare.
- La cele patru găuri de trecere Ø6,6 păstrează X484 și X916. Pe desfășurata tablei, măsurat pe pantă de la muchia de ieșire, axele trec de la 108 și 123 la **114,221 și 129,221**. Axa fiecărui șurub rămâne normală la suprafață. Verifică angajarea în [capetele de sub tablă](../../modules/Presoare/Presoare.scad), suprafața liberă pentru tiv și lipsa capetelor proeminente. Găurile existente Ø5 au rol de pilot, fără confirmarea filetului util.
- Tălpile de 43 × 120 au Y1508…1628. Inițial numai 31 mm călcau pe lonjeroane și axul montanților Y1565 era în consolă. Extinderea lonjeroanelor cu 100 până la Y1497 asigură reazemul pe întreaga lungime de 120 mm. Prindere cu șuruburi. Verifică local pereții profilului la strângere, accesul și rigiditatea îmbinării.
- Secțiunea nu verifică toate capetele de șurub, mișcarea textilelor sau rezistența la efort. Nu elibera piesele după vechile cote din [referința istorică](../../modules/Presoare/F2_Iesire.scad).

Reproducere cu Python și Shapely prin `python -B proiect/LF-AIR20/aval/iesire_50.py --check`. Fără argument se regenerează CSV.
