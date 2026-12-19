# ATF-01 · C380-I2 / K36R · P11

**Studiu mecanic și cinematic. Fabricația utilajului complet rămâne blocată.** Începeți cu [auditul funcțional](Audit.md). Primul stand propus este B–F1: măsurați aderența tamburului, traversarea fantei și reținerea pliului după extragerea lamei. Niciun script nu comandă utilajul.

[Secțiune F1 și F2](Vederi/01_F1_F2.svg) · [Transfer E–A și piepteni](Vederi/02_E_AB.svg) · [BOM grupat](BOM_grupat.csv) · [Cerințe primite](Cerinte.txt) · [Interfețe](Interfete.md)

## Ce este montat

P11 păstrează K36/P09 ca referință și înlocuiește modulele AB și C în ansamblul de studiu. Masa E are motor separat și este mai lungă cu 740 mm față de P10. La pregătirea W700, coada se află cu 30 mm în interiorul patului rigid. Alimentarea este prevăzută din lateral. Gabaritul neprotejat este 5.315 lungime × 1.107 lățime × 1.427,5 înălțime, în mm. Nu include spațiul operatorului, colectorul sau zona de intervenție. [E](E/README.md) · [Bilanț CAD](Sinteza.json)

- [A și B](AB/README.md): coborâre F1 de 183,5 mm, întoarcere locală și urcare spre T5, fără table în spatele benzilor verticale. Paturile orizontale rămân. Două ghidaje E, trei A și unul B închid individual 74 de locașuri pe retururi.
- [LF și DUO](Interfete.json): reglajul distanței dintre șabloane rămâne motorizat. Schimbarea de format se face cu toată mașina golită, inclusiv E. [Diferențe geometrice](Diferente.csv) · [Verificare de fază](Angrenare_LF.json)
- [F1](F1_integrat.json) și [C/F2](C/README.md): W500 trece direct sub 31; W700 trece pe la 32, oprește, inversează cu J40 și intră sub 31. Două casete pe brațe, o acționare auxiliară comună. C accelerează la evacuare numai după degajarea calculată a lui 31. [Revenire](Control/Revenire31.csv)

| Format | STEP, mm | GLB, metri, arhivă în două părți | Nomenclator | Trasă |
|---|---|---|---|---|
| W500 · 500 × 900 | [Ansamblu](ATF-01_C380-I2R_W500.step.xz) | [001](C380-I2R_W500.glb.xz.001) · [002](C380-I2R_W500.glb.xz.002) | [BOM500](BOM500.csv) | [1.799 mostre](Control/Trasa500.csv) |
| W700 · 700 × 1.400 | [Ansamblu](ATF-01_C380-I2R_W700.step.xz) | [001](C380-I2R.glb.xz.001) · [002](C380-I2R.glb.xz.002) | [BOM700](BOM700.csv) | [1.952 mostre](Control/Trasa700.csv) |

Fiecare STEP este complet: 1.065 de solide în șapte module. Nu adăugați din nou modulele peste el. Pentru un singur model, decomprimați fișierul `.step.xz` cu 7-Zip sau `xz -dk`. GLB este pentru inspecție vizuală, nu pentru cote. [Identificatori W500](Export500.json) · [Identificatori W700](Export700.json) · [Achiziții](Achizitii.csv) · [Debitare](Debitare.csv). Ultimele două liste provin din W700 și nu autorizează comenzi.

## Vizualizator autonom, fără server

**Cu proiectul complet**, păstrați structura de directoare a ramurii `studiu/c380-i2`. Din `proiect/LF-AIR20/I2/K36R`, cu Python 3.10+ și biblioteca standard:

```sh
python -B despacheteaza.py --doar-viewer
```

Deschideți `ATF-01-K36R.html` local într-un browser desktop cu WebGL. Selectați formatul și apăsați **Redare**. La W700 urmăriți „F1 / F2” la 12,6–13,5 s și „Lateral” la 15,2 s pentru suprapunerea cu articolul următor. Folosiți secțiunea la X700 pentru a vedea canalul. Marcajele de sens și textilele sunt grafice. Nu deschideți direct șablonul `Viewer/index.html`. [Test de redare](TestHTML.json)

**Doar pentru HTML, fără proiect sau Python:** descărcați în același director toate cele trei părți, [001](ATF-01-K36R.html.xz.001), [002](ATF-01-K36R.html.xz.002) și [003](ATF-01-K36R.html.xz.003). Concatenați în ordine binară, apoi decomprimați o singură dată:

```sh
cat ATF-01-K36R.html.xz.00{1,2,3} | xz -dc > ATF-01-K36R.html  # Bash
sha256sum ATF-01-K36R.html
```

În Windows, din `cmd.exe`, apoi extrageți `.xz` cu 7-Zip:

```bat
copy /b ATF-01-K36R.html.xz.001+ATF-01-K36R.html.xz.002+ATF-01-K36R.html.xz.003 ATF-01-K36R.html.xz
```

Verificați amprenta `html_sha256` din [TestHTML.json](TestHTML.json). Pentru GLB, principiul este identic, folosind numai cele două părți ale aceluiași format. Amprente: [GLB W500](GLB_W500.json) și [GLB W700](GLB.json).

## Reproducerea verificărilor

Lucrați într-o copie a ramurii complete, fără `-O`. Comanda fără opțiuni extrage ambele STEP, modulele necesare, ambele GLB și produce HTML. `--doar-viewer` extrage ambele GLB și reconstruiește HTML, fără STEP. Nu citește părțile `html.xz`, care sunt o cale de livrare independentă. Nu suprascrieți modificări locale: `--actualizeaza` permite înlocuirea exporturilor STEP/GLB din K36R cu versiunile arhivate. Rapoartele și HTML se rescriu la rulare. [Script](despacheteaza.py)

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B despacheteaza.py
python -B Control/flux.py
python -B Control/limite.py
python -B Control/revenire.py
python -B Control/tranzitii.py
python -B despacheteaza.py --doar-viewer
```

În [loturi](Control/Loturi.csv), timpul de la prima lansare la golirea celui de-al treilea articol este 44,853 / 48,431 s. Sunt loturi omogene, cu pregătire presupusă de 3 s după oprirea lui E. Semnalele sunt sintetice. Corecția pe două fronturi optice și apropierea temporară B sunt studii de sensibilitate separate, nu funcții PLC sau mișcări în rețeta animată. Lățimea nominală geometrică LF este 156,667 / 223,333 mm; rețeta virtuală cuantifică fiecare sanie la 0,05 mm și raportează 156,70 / 223,30 mm. [Limite](Control/Limite.json) · [Calculul rețetei](../Control/k36.py)

### Verificare avansată pe STEP restaurat

Mediul folosit: Python 3.13.5, build123d 0.13.0, NumPy 2.5.5, SciPy 1.18.1, Shapely 2.2.0, matplotlib 3.11.2, trimesh 5.2.5. `inspect` este utilitarul CAD extern cu subcomenzile `refs` și `interference`, nu modulul Python omonim. Fără acesta păstrați rezultatele statice publicate și săriți peste cele două comenzi `sh`. Pentru testul browserului sunt necesare Playwright 1.66.0 și Chromium. Sursele comune sunt în I2 și I1, inclusiv `I1/LF` și `I1/LFM`. [Controale de bază](control_static.sh)

```sh
sh control_static.sh 500 700
python -B bilant.py
python -B interfete.py
python -B formate.py
python -B angrenare_lf.py
python -B flexie_lf.py
python -B service.py
python -B f1_integrat.py
python -B C/verifica.py
python -B E/verifica.py
sh AB/static.sh && python -B AB/control.py
python -B AB/efort.py
python -B sectiuni.py
python -B test_viewer.py
```

În copii curate am reprodus controlul static pe ambele formate, interfețele, accesul, verificările locale, diferențele de format, calculele de proces, BOM și HTML. Rapoartele CAD corespund fișierelor arhivate, nu unei exportări ulterioare cu metadate diferite. [Sinteză](Sinteza.json) · [Rezultate de proces](Control/Raport.json)

### Regenerare geometrică separată

După restaurare, `python -B ansamblu.py 500 700` reasamblează ambele modele din module și rescrie STEP, BOM și amprentele de export. Pentru refacerea **modulelor** din repere, înaintea reasamblării extrageți suplimentar `../K36/AB.step.xz` și `../F2/C.step.xz` în directoarele lor, apoi folosiți instrucțiunile [AB](AB/README.md), [E](E/README.md) și [C](C/README.md). Nu modificați etaloanele.

Într-o copie nouă, după reexport, refaceți controalele statice și rapoartele derivate, apoi `python -B scene.py 500` și `python -B scene.py 700` pentru GLB. Recomprimați fiecare STEP și ambele GLB înainte de a rula din nou `despacheteaza.py`: GLB se împarte în două părți, prima de 2.200.000 octeți. Refaceți testul HTML, apoi comprimați HTML în XZ și împărțiți-l în trei fișiere cu același pas. Verificați amprentele și numărul de părți. Nu combinați arhive din revizii diferite. [Generator STEP](ansamblu.py) · [Generator GLB](scene.py)
