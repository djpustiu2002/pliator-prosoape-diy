# R37 A1 · ipoteze mecanice arhivate

**Versiune suspendată.** Datele rămân pentru comparație. Pentru schimbări ale geometriei LF trebuie refăcute forțele și interfețele. Nu comandați componente pe aceste valori.

## 34 direct

[Calcul](structura.py) · [reacțiuni](Reactiuni.csv) · [rigiditate](Structura.json) · [reglaj](Reglaj37/Montaj.md). În exemplul de 0,40% sunt 208 N inițial, 160 N relaxat pe fiecare din cele cinci piste. Rezultanta pe fiecare rolă pornește de la 5T × (t ieșire − t intrare), cu tangente unitare. Se adaugă greutatea estimată și se împarte simetric între lagăre. La 208 N, reacțiunile pe câte un lagăr pentru 1, 2, 3, 4, 6, 7 sunt aproximativ 1035, 767, 980, 847, 1036, 336 N. Pe un M12 la 980 N și 84,3 mm² rezultă 11,6 MPa axial. La 34 Nm și patru șuruburi în colțurile ±45 × ±33 mm, componenta tangențială individuală este 152 N. În calcul lipsesc excentricitățile reale, frecarea, șocul, sarcina lanțului și dezechilibrul.

Folosind 15 mm excentricitate, moment la capăt M = 15 543 Nmm. O fâșie în consolă lată de 90 și lungă de 90 mm, E = 210 GPa, I = bt³/12, se deformează cu ML²/(2EI). La 5 mm rezultă 0,32 mm și 41,45 MPa. La 3 mm rezultă 1,48 mm și 115,13 MPa. Cu lungimea liberă redusă la 45 mm, T3 ar da 0,37 mm. Se păstrează T5 doar ca referință. O traversă idealizată 52 × 40 × 3 pe 1 585 mm, simplu rezemată, încărcată central cu 1 kN, are săgeata PL³/(48EI) de aproximativ 3,12 mm. La jumătate din deschidere rezultă 0,39 mm. Necesită cântărire, controlul prinderilor și verificare a alinierii. [Formule de grindă](https://engineeringlibrary.org/reference/beam-forces-moments-air-force-stress-manual)

## Limite la transport

[Transmisii candidate](Actionari.md) · [benzi](../../docs/R37_Benzi.md). Bugetele de cuplu sunt estimări. Verificați suma dinților și numărul dinților în angrenare față de [ghidul Renold, p. 9](https://www.renold.com/upload/renoldswitzerland/roller_chain_designer_guide.pdf#page=9). Perechile 20/20, 20/19 și 26/23 au suma sub 50. Înainte de orice selecție, comparați 25/25, 40/38 și 52/46 la raport păstrat, cu verificarea gabaritului și apărătorilor.

Până la presorul 31, [traseul ideal](Traseu.csv) include o cădere liberă geometrică 115–119 mm și 237–251 mm parcurși pe 34 înaintea primului contact. La 500 rămân aproximativ 80 mm de control teoretic din amonte. La 900 frontul poate depăși ultima tangentă cu 56 mm înainte de eliberarea cozii. Protecția și sprijinul la ieșire sunt deschise. Traiectoria impusă nu demonstrează preluarea. Sarcina de apăsare disponibilă se măsoară ținând cont de tensiunea benzilor. [Arcurile istorice](../../docs/R37_Arcuri.csv) nu sunt selectate.
