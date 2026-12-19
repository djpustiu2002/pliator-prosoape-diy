# ATF-01 · C380-I1 — reglaj motorizat și evacuare activă

**Studiu din 19.12.2026, nu documentație de fabricație.** Configurația de referință are două șabloane longitudinale pe o singură curea dințată, cu mișcări opuse, și o casetă de evacuare acționată independent. [Ansamblul W700](Integrare/README.md) păstrează baza C380-M. Nu include puntea manuală sau prototipul F12-P1. Achiziția, execuția și pornirea utilajului rămân blocate.

[Planșă de ansamblu](Integrare/Ansamblu.png) · [Modele de descărcat](Modele/) · [Registru de achiziții](Comerciale/Achizitii.csv) · [Teste de control](Control/test_control.py) · [Audit istoric](Audit_functional_independent_C380.md)

## Cum deschideți modelele

Patru fișiere au depășit limita de transfer și sunt păstrate fără pierderi în [Modele](Modele/). Din rădăcina unei copii a ramurii `studiu/c380-i1` rulați o singură dată, cu Python 3 și biblioteca standard:

```sh
python -B proiect/LF-AIR20/I1/despacheteaza.py
```

[Scriptul](despacheteaza.py) verifică fiecare parte și fiecare rezultat cu [sumele SHA-256](Modele/manifest.json). Nu descarcă nimic și nu înlocuiește un fișier diferit. Trimiterile din fișele modulelor la cele patru nume de mai jos sunt **căi locale după extragere**. Pentru descărcare din GitHub folosiți coloana din dreapta.

| Fișier local în I1 | Ce conține | Arhivă |
|---|---|---|
| `Integrare/C380-I1.glb` | Mașina completă pentru vizualizare, W700, poziția 47, B0. [1.377 de noduri](Integrare/Verificari.json), inclusiv geometria istorică. | [Partea 1](Modele/C380-I1.glb.xz.001) și [partea 2](Modele/C380-I1.glb.xz.002) |
| `Integrare/C380-I1_PARTIAL_LFM700_E50.step` | **STEP parțial** în mm: 141 de solide LFM și 86 E50. Cele 227 de solide nu reprezintă întreaga mașină. | [STEP comprimat](Modele/C380-I1_PARTIAL_LFM700_E50.step.xz) |
| `LFM/LFM_500.step` și `LFM/LFM_700.step` | Două poziții alternative ale aceluiași mecanism, câte 141 de solide. | [W500](Modele/LFM_500.step.xz) · [W700](Modele/LFM_700.step.xz) |

[Verificările de integrare](Integrare/Verificari.json) nu indică interferențe între LFM și E50 în cele două poziții analizate. Nu certifică mișcarea continuă, comportarea textilului sau toate perechile din baza veche. [STEP E50](E50/E50.step) și [STEP F12 separat](F12/F12.step) se descarcă direct.

## Ce se folosește și ce rămâne experimental

| Modul | Decizie și limită |
|---|---|
| [LFM-C · reglaj pe curea](LFM/README.md) · [plan](LFM/Plan.svg) | Câte o sanie pe fiecare ramură, cu două citiri directe. Se reglează numai în gol și cu transportul oprit. Nu există ridicător; reglajul fizic rămâne inhibat până la proba trecerii patinelor peste rosturi. |
| [LF · contactul patinelor](LF/README.md) | Calculul de contact se păstrează. Puntea cu indexare manuală este istorică, nu alternativa de lucru. |
| [E50 · evacuare](E50/README.md) · [secțiune](E50/Transfer.svg) | Banda activă înlocuiește șorțul pasiv. Predarea de la 34 și trecerea cozii trebuie confirmate pe material. |
| [Proces · F1/F2](Proces/README.md) · [capacitate](Proces/Capacitate.md) | La W500, B−12 lasă 6,03 mm pe partea benzii 20. Pentru 7,50 mm ipotetici lipsesc 1,47 mm. Trebuie măsurate inserția și prinderea după retragerea lamei, pe același lot. |
| [F12-P1 · prototip de banc](F12/README.md) | Propunere separată pentru prinderea și preluarea pliului. Nu se montează în modelul I1 și nu are o rețetă de comandă. |
| [Control · simulare offline](Control/README.md) · [reglaj](Control/Latime.md) | Un singur articol. W500 (500 × 900 mm): F1 și evacuare, fără F2. W700 (700 × 1.400 mm): F1 și F2, apoi evacuare. W600 este numai o probă de poziționare. Nicio ieșire fizică nu este activată. |
| [Comerciale · repere și surse](Comerciale/README.md) · [matrice](Comerciale/Matrice.csv) | Comparațiile cu mașinile comerciale nu țin loc de selecție a pieselor pentru ATF-01. Registrul acoperă familii, nu toate pozițiile utilajului. |

## Ce blochează fabricația

- **Piese comerciale.** [Gates 800-5M-15](https://www.gates.com/content/dam/documents-library/catalogs/light-power-and-precision-manual.pdf#page=42) și [P20-5M-15 tip 6F](https://www.gates.com/content/dam/documents-library/catalogs/light-power-and-precision-manual.pdf#page=51) sunt repere de catalog. Alezajul livrat Ø6,35 necesită realezare pentru Ø12. În [ambele STEP LFM](LFM/Verificari.json) s-au măsurat **16,50 mm între flanșe**, adică 0,75 mm nominal pe fiecare parte a curelei centrate, conform [recomandării din tabelul 23](https://www.gates.com/content/dam/documents-library/catalogs/light-power-and-precision-manual.pdf#page=80). Dinții, diametrul și grosimea flanșelor, butucii, fixările M4 în loc de 8-32 și motoreductorul rămân reprezentări simplificate, nu modele de producător. [BOM LFM](LFM/BOM.csv) · [BOM E50](E50/BOM.csv)
- **Interfețe.** La reductorul LFM, corpul de 48 mm plus pilotul de 3 mm explică gabaritul axial de 51 mm; pilotul Ø38 și cele 4 găuri M5 pe pătrat de 47 mm sunt propuneri din [model](LFM/lfm.py). La [E50](E50/README.md), cele patru găuri Ø9 sunt la X395/1005 și Y1524/1595. Pe [reazemele A/B](Comerciale/Acces.csv), trecerea sondei Ø8 prin găurile Ø9 nu garantează accesul sculei. Controlați și spațiul de montare, strângere și demontare.
- **Înainte de comandă**, completați [registrul](Comerciale/Achizitii.csv) pentru fiecare piesă cumpărată: producător, cod integral și variantă, desen cotat cu revizie, toleranțe și **model CAD original al producătorului**. Înlocuiți volumele aproximative, confruntați cotele de control, arborii, alezajele, flanșele, pasul și adâncimea găurilor. Reluați verificările de montaj, cursă, acces și sarcină. `N` înseamnă neconfirmat, nu zero.
- **Proces și gabarit.** [Lungimea nominală de 4.801,524 mm](Integrare/Verificari.json) depășește limita de 4.000 mm. [Cadența de 600–800 buc./h](Proces/Capacitate.md) nu este atinsă în ipotezele de studiu. Sunt necesare probe pe textile reale, confirmarea schemei electrice și pneumatice și evaluarea de siguranță înainte de punerea în funcțiune.

## Audit și verificări repetabile

[Auditul independent original](Audit_functional_independent_C380.md), datat 19.12.2026, privește [revizia 9d49c76](https://github.com/djpustiu2002/pliator-prosoape-diy/commit/9d49c760ee17c6bd800538b0d1dde5fd98a3aca6) și scena anterioară de 830 de corpuri. A fost păstrat integral. În I1, referința este [Mese_C380.glb](../mese/Mese_C380.glb); patinele lucrează prin contact, reglajul este motorizat, iar ieșirea este activă. Aceste schimbări de proiect nu înlocuiesc proba fizică. Ipotezele auditului despre frecare, aer, blocare sau cadență nu sunt reglaje aprobate.

Din rădăcina depozitului, după extragere și instalarea dependențelor indicate în fișele modulelor:

```sh
p=proiect/LF-AIR20/I1
python -B "$p/Integrare/integrare.py" --check
python -B "$p/Integrare/test_integrare.py" --step --check
python -B "$p/Comerciale/verificare.py"
python -B "$p/Control/test_control.py"
python -B "$p/Control/banc.py" --check
python -B "$p/Proces/test_proces.py"
```

Au trecut [33 de teste de control](Control/test_control.py) și [11 teste de proces](Proces/test_proces.py). Rezultatele sunt verificări software, nu rate de succes la pliere.
