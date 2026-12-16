# Cum apasă cele două șabloane

[Calculul cu contact unilateral](flexie.py) · [Rezultate](Flexie.csv) · [Bilanțul de tracțiune](Schiuri.md)

În R39-C capătul posterior e liber. Prosopul intră dedesubt, se întoarce peste suprafața de sus și iese longitudinal. Capătul liber trebuie să se poată ridica local. Forma CAD arată porțiunea activă încărcată uniform la înălțimea h, fără deformarea locală de la tiv.

Am testat o ipoteză mai strictă decât încărcarea uniformă. Două fâșii de oțel de 40 × 3,5 mm au împreună EI = 57,17 N·m² la E presupus 200 GPa. Stratul de alunecare de 0,5 mm este omis din rigiditate și din greutate. Fixarea este idealizată la Y−358. Forma liberă presupusă în absența greutății coboară 5 mm pe 258 mm, cu tangente orizontale. Restul are lungimea liberă până la Y1798. Sub sarcină, deplasarea nu poate depăși jocul până la suport sau la textilul rigid echivalent.

Pentru încărcarea proprie q de 21,56 N/m folosim soluția de consolă cu încărcare uniformă. Flexibilitatea în i pentru o forță în j este a²(3b−a)/(6EI), cu a și b distanțele mai mică și mai mare de la reazem. Rezolvăm pentru reacțiuni nenegative și joc nul la nodurile active. Am comparat pașii de 14 și 28 mm în 48 de poziții, pe trei grosimi și patru lungimi.

| Situație | Reacțiune verticală pe prosop, totalul perechii |
|---|---:|
| Fără produs | 0 N pe textil, 30,5–34,0 N direct pe bandă |
| Coada la Y−637 | 20,45–43,44 N |
| La pliere | 35,09–43,44 N |
| Capul la Y1912 | 28,57–43,28 N |

Diferența între discretizări pentru rezultanta pe textil rămâne sub 0,27 N. **La intrare se pot concentra circa 26,5 N într-un singur nod.** Aceasta nu este o presiune de contact. O muchie întărită poate opune rezistență chiar dacă suma forțelor pare favorabilă. În absența prosopului, cu μ patină–bandă ipotetic 0,20, frecarea suplimentară ajunge la 6,8 N sau aproximativ 0,21 N·m la rază de 30,4 mm. Nu este cuplul total al motorului. O bandă foarte aderentă poate uza rapid talpa dacă rulează în gol.

În timpul pliului, la μ transversal ipotetic 0,40, limita superioară de reținere calculată cu întreaga reacțiune ar fi 14,0–17,4 N pe pereche. Chiar aplicând η 0,75 și ρ minim 0,85, limita minimă globală este circa 8,95 N. Pentru h = 5, [estimarea reacției în secțiune](../cadere/Reactii.csv) ajunge la 2,59 N/m în medie pe intervalele de 50 ms, circa 5,2 N pe doi metri dacă secțiunile lucrează simultan. Forța distribuită neuniform, poziția tivului, aderența locală și încărcarea unei singure părți pot schimba acest bilanț. O sumă globală nu dovedește imobilitatea centrului.

**Limită.** Modelul elastic folosește un suport rigid fără compresibilitate și o treaptă de grosime la fiecare capăt. Calculul pe întregul traseu folosește separat ipoteza de presiune distribuită. Nu am convertit diferența dintre ele într-o rezervă suplimentară. Se măsoară forța de avans la ridicarea vârfului, la mers constant și la desprinderea de pe capătul liber. Dacă se concentrează sarcina la tiv, se schimbă rigiditatea sau profilul de intrare și se repetă analiza înainte de a crește forța.
