# C380 · de la captură la evacuarea 50

**Baza de comparație cu presoarele lungi.** Jocurile la 32 din punctul 4 și ridicările din tabel descriu varianta veche. Pentru [ansamblul actual](../ansamblu/README.md) folosește [cele trei module scurte](Simplificare.md) și [verificarea lagărelor](Lagare_mobile.csv). Alimentarea suplimentară la indexare rămâne de verificat. Limita la 56 rot/min privește vechiul reductor.

[Trasee](Traseu.csv) · [Indexarea 35](Indexare.csv) · [Rostul de ieșire](Iesire.csv) · [Scenarii](Scenarii.csv) · [Confirmări omise](Martori.csv) · [Calcul](traseu.py)

**Studiu de secțiune, mm.** Verifică traseul presupunând că pliul longitudinal s-a format și lama a capturat centrul. C380 translatează F1 și F2 cu −380 în Y. Am refolosit reglajele din [F1](../../modules/F1/Audit_ciclu_R29.json), secțiunile din [34](../../modules/Transport34/R31_Date_traseu34.scad), verificarea [31, 32 și J40](../../docs/R36_J40.json) și [șorțul 50](../../modules/Presoare/F2_Iesire.scad). Rezultatele se aplică pozițiilor indicate, inclusiv reglajului mecanic B. Un singur GLB static nu le reprezintă pe toate.

| Format cm | B, 21, 22 | Y pliu F1 | 34 la primire | Avans pe 34 înaintea inversării | Ridicare minimă 32 / 31 | Grosime finală presupusă | Lungime finală ideală |
|---|---|---:|---|---:|---|---:|---:|
| 50 × 90 | −12, −5, 0 | 2446,8 | 49 spre −Y | direct | — / 6 | 15 | 450 |
| 70 × 140 | 0, −3, 2 | 2452,8 | 47 spre +Y | 350 | 18 / 30 | 40 | 350 |
| 70 × 180* | 0, −3, 2 | 2452,8 | 47 spre +Y | 450 | 18* / 30 | 40* | 450 |
| 90 × 180* | 8, −1, 4 | 2456,8 | 47 spre +Y | 450 | 22 / 38 | 48 | 450 |

\* Extensii de calcul. La 70 × 180 am preluat grosimea și cursele din 70 × 140, fără confirmarea celor 100 mm suplimentari sub 32. Pentru 90 × 180 trebuie lărgit modulul LF. Cei 2446,8 mm sunt limita inferioară, cu 6 / 10 mm sub linia rețetelor W700 / W900. Verifică poziția reală B înainte de a calcula avansul. Cursa geometrică pozitivă nu garantează presarea.

## Unde poate aluneca prosopul

1. A și B avansează împreună. La F1 se inversează B, A continuă și lama intră după poziționare. Confirmă capturarea, retragerea lamei, coada liberă de pe șabloane și sincronizarea cu 34. Secțiunea canalului de la Z885 la Z570 are 316,39 mm. [Studiul LF](../COMPACT.md) folosește o tangentă mai scurtă pentru oprire.
2. La 50 × 90, 34 preia direct spre 31 și 50, fără inversare și fără J40. Între Z570 și fibra de pe 34 sunt 118,94 mm. Confirmă direcția frontului la aterizare. La duble, avansul L/4 se referă la **materialul deja ajuns pe 34**. Un encoder pornit la ieșirea F1 trebuie corectat pentru predare, frânare și alunecare.
3. Am deplasat conturul 34 cu jumătate din grosimea pachetului, am eșantionat fibra la cel mult 0,5 mm în Y și am adunat segmentul vertical de alimentare și drumul de pe 34 în șase poziții. La 70 × 140, cu Y al frontului fix, coborârea 47 → 49 cere încă **54,69 mm** de material. La 90 × 180 cere **54,55 mm**. Dacă pe 34 se păstrează exact L/4, cererea crește la **57,91 / 58,70 mm**, iar frontul trebuie să se deplaseze. Sunt două ipoteze cinematice. Îndoirea, slăbirea și deplasarea benzii la indexare schimbă rezultatul.
4. **Risc de pierdere a controlului la inversare.** În poziția intermediară 102, la 37°, 32 are la repaus deja 5,74 / 2,56 mm liber față de pachet. În 49 are 35,57 / 31,95 mm. Măsoară poziția 35 și deplasarea efectivă a materialului. F1 trebuie să poată furniza diferența coordonat. Verifică poziția 49 blocată, cursa 37, mijlocul real și aderența. Fără aceste confirmări blochează inversarea. Nu programa compensarea ca avans fix pe timp. Pentru referință, [37](../../modules/Transport34/Audit_reglaj37.json) are 46 mm mecanic și aproximativ 5,34 mm variație geometrică a centrului. Nu este rezerva de lungime a prosopului.
5. După indexare, 34 inversează spre −Y. F1 livrează activ în jos. Mai sunt teoretic 233,33 / 335,14 mm înaintea ieșirii F1, după scăderea porțiunii verticale. Impulsul J40 se condiționează de mișcarea corectă și fereastra calibrată. La 49 direcțiile spre mediană sunt 45,76° / 43,97° față de orizontală. La 43° raza intră în grosimea ideală. Nu rezultă debitul sau forța. Confirmă capturarea și trecerea pe sub 31.

## Ieșirea

Pentru revizia cu Ø63 și tălpi prelungite se aplică [șorțul 50 corectat](Iesire_50.md). Valorile de mai jos păstrează baza istorică.

La 50, buza superioară a tablei de 2 mm este cu 3,27 mm peste punctul de plecare al benzii, la 26,61 mm în față. Marginea ideală urmează tangenta cu doar **4,10 mm rezervă verticală**. Un tiv curbat poate agăța. Verifică pe piesa reală raza, bavura și reglajul șorțului și măsoară săgeata tivului la traversare. Cel mai scurt pachet mai are aproximativ 126 mm pe 34 când frontul atinge capătul tablei, în ipoteza rostului parcurs drept. Alunecarea pe pantă doar prin gravitație pentru un corp rigid liber cere μ static sub 52/190 ≈ 0,274. Testează și prosop umed. Detectează frontul și coada la 31 și dincolo de capătul 50, apoi cere traseu liber înainte de reset.

## Reproducere

Din rădăcină rulează `python -B proiect/LF-AIR20/aval/traseu.py --check`. Fără opțiune se regenerează CSV. Cele 108 combinații verifică pozițiile proiectate la ±20 mm și centru, alunecare LF 0 / 10 / 40% și viteze 120 / 160 / 200 mm/s. 200 depășește [reperul de catalog M34](../../modules/Transport34/M34_Montaj.md) de circa 174 mm/s. Abaterea X este doar o translație a pachetului ideal pe șorț. Nu modelează cute. Cele 132 de omisiuni sunt un test de completitudine a unei secvențe sintetice. Se resping și rețeta greșită și un impuls tardiv. Ordinea exactă a fronturilor depinde de senzori și de format. Fără funcții de siguranță, validare fizică sau autorizare de fabricație.
