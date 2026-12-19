# C380-I1 · ansamblu de referință W700

**[Deschideți modelul complet GLB](C380-I1.glb)** pentru a vedea pe aceeași mașină reglajul motorizat [LFM-C](../LFM/README.md) și evacuarea activă [E50](../E50/README.md). Poziția este W700, 47, B0. Puntea cu reglaj manual și experimentul F12 nu sunt montate. Nu sunt comenzi pentru o mașină reală.

[Planșă cotată](Ansamblu.png) · [STEP parțial, LFM700 + E50](C380-I1_PARTIAL_LFM700_E50.step) · [Rezultate](Verificari.json) · [Plan LFM](../LFM/Plan.svg) · [Transfer 34–E50](../E50/Transfer.svg) · [LFM la W500](../LFM/LFM_500.step)

![Vedere de ansamblu, proiecție laterală și gabarit](Ansamblu.png)

## Ce se verifică

- Din [C380-M](../../mese/Mese_C380.glb) se păstrează 1.150 din 1.165 noduri: se înlocuiesc 13 pentru LFM și 2 pentru E50. Se adaugă 141 noduri LFM și 86 E50. Total **1.377**, fiecare cu nume unic și poziții distincte. Se păstrează transformările și geometria bazei, inclusiv tuburile DUO și traseul 34. Coordonatele glTF în metri sunt `(X,Z,−Y)/1000`; baza este identificată prin SHA-256 în [generator](integrare.py).
- Extremele nominale în mm sunt X −125…1.525, Y −1.050…3.751,524 și Z 0…1.268. **Lungimea de 4.801,524 mm depășește limita de 4.000 cu 801,524 mm**, fără apărători, receptor sau acces. Modulele nu măresc gabaritul de referință. Nu rezultă că amprenta cerută este rezolvată.
- STEP conține numai cele **227 de solide** native noi, în două grupuri. Nu este conversia triunghiurilor istorice în solide. Reimportul verifică numele, validitatea, volumele și separarea modulelor. La cele 12.126 de perechi LFM–E50 pentru fiecare format nu există suprapuneri: distanța minimă STEP este **355,020 mm la W700**, respectiv **358,344 mm la W500**. W500 înlocuiește numai modulul LFM în această verificare, nu repoziționează mecanismele aval ale GLB. Pentru contacte cu baza, vedeți [testul LFM](../LFM/Verificari.json) și [testul E50](../E50/Verificari.json).
- În cele 227 de geometrii adăugate nu s-au găsit triunghiuri degenerate sau plase fără volum orientat. În baza păstrată rămân 768 de triunghiuri degenerate și 462 de plase care nu trec testul de volum brut. **Nu s-a validat la coliziuni fiecare pereche istorică**, nici ciclul continuu în sarcină. GLB este pentru integrare vizuală, nu fabricație.

## Limite comerciale și de proces

**Nu toate componentele comerciale au model real.** Curea și roți: [Gates PowerGrip HTD 800-5M-15](https://www.gates.com/content/dam/documents-library/catalogs/light-power-and-precision-manual.pdf#page=42) și [Gates P20-5M-15 tip 6F](https://www.gates.com/content/dam/documents-library/catalogs/light-power-and-precision-manual.pdf#page=51) sunt referințe de catalog, nu STEP de furnizor. Fața utilă de 16,50 mm este corectată conform [Gates, tabelul 23](https://www.gates.com/content/dam/documents-library/catalogs/light-power-and-precision-manual.pdf#page=80). Alezajul Ø12 necesită realezare de la Ø6,35 livrat. Dinții, flanșele și butucii rămân simplificări proprii, de verificat înaintea achiziției. Motoreductoarele LFM și E50 sunt anvelope neconfirmate. Statutul fiecărui reper este în [BOM LFM](../LFM/BOM.csv) și [BOM E50](../E50/BOM.csv). Refaceți integrarea după alegerea componentelor și verificarea accesului, rigidității, cablajelor și protecțiilor.

[Secvența offline](../Control/README.md) distinge W700 cu F2 și predare spre −Y de W500 fără F2. W600 servește numai la controlul poziției. Nu există ridicător LFM; trecerea peste rosturi cere probă în gol. [Verificarea procesului](../Proces/README.md) tratează separat grosimea, prinderea și predarea textilelor. Nu sunt atestate debitul, siguranța sau funcționarea fizică.

## Reproducere din rădăcina proiectului

Python 3.13, build123d 0.13.0, trimesh 5.2.5, NumPy 2.5.5. Primele două comenzi Python verifică fișierele existente fără a le rescrie. Următoarele două regenerează din modulele salvate, nu refac baza istorică.

```sh
p=proiect/LF-AIR20/I1/Integrare
python -B "$p/integrare.py" --check
python -B "$p/test_integrare.py" --step --check
python -B "$p/integrare.py" --step
python -B "$p/test_integrare.py" --step --write
```

Planșa se poate reface separat cu `python -B "$p/desen.py"` în mediul cu comanda CAD `render`, Pillow și fonturile DejaVu Sans. Pentru randări pregătite anterior, transmiteți ca argument directorul cu `Iso.png` și `Side.png` generate în axele XYZ ale utilajului. Fișierele de inspecție intermediare nu sunt necesare verificărilor CAD.
