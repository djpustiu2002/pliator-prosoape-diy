# P875 · palierul reglabil al roții libere LFM-C

[STEP W700](Palier_700.step) · [Secțiune de montaj](Sectiune.svg) · [Noduri și verificări W500/W700](Verificari.json) · [Piese](piese.csv)

**Studiu de montaj în reperul I1, nu desen de execuție.** 9 piese fizice: două unități NSK, o siguranță Rotor Clip, arbore, carcasă, două capace identice, distanțier și șaibă. Nu include roata și fixările existente, cureaua, traversa sau lagărele motorului. [Interfața I1](../../I1/LFM/lfm.py) păstrată: X875, t60, reazem la H80, butuc Ø12 la H118, plan la 5,5 de ax între H120–128, capăt H149. Faza planului față de W700 este −120° la W500. Cotele sunt în mm.

![Secțiune prin rulmenți și canal](Sectiune.svg)

## Componente și nivelul dovezilor

- **2 × [NSK 6001DDUCM](https://www.nsk.com/engineering/products/bearings/ball-bearings/deep-groove-ball-bearings/single-row-deep-groove-ball-bearings/6001dducm-apn.html)**, 12 × 28 × 8, r min. 0,30, două etanșări de contact, clasă Normal, colivie din tablă, 8 bile Ø4,762 conform tabelului „Drawing for Reference”. Umeri adoptați Ø15 și Ø25,7, racorduri R0,15, în limitele [NSK: da 14…15,5, Da ≤26, ra ≤0,3](https://www.nsk.com/engineering/6001dducm-apn.html). [2RS Bulgaria](https://www.2rs.bg/en-gb/6001dducm-nsk.html) afișa 3,58 € net/buc.; 7,16 € net perechea, fără transport sau confirmare de ofertă.
- **1 × [Rotor Clip CRS-12ST OIL](https://www.rotorclip.com/product/crs-12/)**, sârmă de oțel Ø1, diametru interior liber 10,40…10,80, fantă liberă 3, canal toroidal Ø11 ±0,05 cu R0,60. Centrul canalului este H82,40, raza cercului generatorului 6,10. Fanta montată **calculată**, nu garantată: 4,200 la Ø11 din conservarea lungimii fibrei medii, capete paralele, Ø10,60 liber. Nu substitui cu un inel pentru canal dreptunghiular.
- **Reconstrucții proprii, nu STEP de furnizor.** Nu s-a identificat un STEP cu drept explicit de redistribuire. Pentru NSK sunt de referință interfețele și datele de mai sus, nu forma internă: cercul bilelor Ø20, profilul căilor, secțiunea exactă a buzelor, colivia fără nituri și contactul fără joc desenat sunt convenții bazate pe [secțiunea DDU](https://www.nsk.com/engineering/media/catalog/product/d/g/dgbb_sr_dd_2.png). Cele 14 solide/rulment nu sunt piese comandate separat. Modelele nu servesc la calculul intern de contact.

## Fixare, joc și acces

1. **Inel exterior superior:** între umărul H104,5 și capac la H112,5; adu capacul la contact exclusiv pe inel, fără a preîncărca perechea. **Exterior inferior:** H84…92 între capac H83,6 și umăr H92,4; liber nominal 0,40 în fiecare sens. Două capace M30×0,75, porțiune filetată 2,6, cu degajare la fund și două crestături de 3 pentru cheie tubulară. Filetele M30 și M6 sunt cilindri nominali, nu elice. Verifică filetele utile, rezistența și blocarea contra desfacerii, inclusiv poziția capacului inferior, înaintea oricărei probe.
2. **Inele interioare:** umăr H112,5 → rulment 8 → distanțier Ø15/12,2 × 12,50 → rulment 8 → șaibă Ø15/12,1 cu con spre siguranță → CRS. Nu sprijini sârma direct pe racordul rulmentului. La H84 pe șaibă, conul este `H + 0,2r = 84,31` (r = raza locală); diferența axială până la sârmă este `84,31 − (82,4 + 0,2×6 + 0,5√1,04) = 0,2001`. Până la flanc, 0,2821 idealizat, fără deformare. **Nu cumula lățimi nominale:** măsoară B, cotele umerilor și sârma montată, selectează lungimea distanțierului și grosimea șaibei. Ținte de probă proprii: joc inițial la con 0,16…0,24, exterior inferior liber ≥0,35 pe sens, deplasare axială totală măsurată la roată ≤0,30 la rece și la cald. Verifică marja termică și centrarea curelei (0,75 nominal pe parte); respinge orice strângere accidentală.
3. **Ajustaje propuse:** fusuri Ø12 js5, carcasă sus Ø28 JS6, jos Ø28 H6 glisant. Jocul radial CM nemontat este 4…11 μm; vezi [NSK E1289c, p. 31, Ø10…18](https://www.nsk.com/content/dam/nsk/common/catalogs/ctrgPdf/bearings/e1289c.pdf). Potrivește selectiv fusurile cu ușoară strângere și locașul inferior cu alunecare efectivă; confirmă joc radial rezidual pozitiv la cald, fără rotirea inelelor pe scaune. CAD la cotele de bază, nu simulare de ajustaje.
4. **Pe banc:** montează rulmentul superior pe ax, apoi distanțierul; introdu de sus în carcasă. Așază rulmentul inferior de jos, reacționând numai prin inelul ajustat, nu prin bile. Reglează și asigură capacele, montează șaiba și inelul de jos cu con și împingător, verifică așezarea pe circumferință. Calibrul de sârmă deschisă la Ø12,2 interior lasă doar 0,079 la șaibă; nu dovedește elasticitatea sau trecerea sculei. Fixează butucul și montează bucla înaintea închiderii. Pentru acces la siguranță scoate palierul de pe traversă; sub ax sunt numai 0,80.
5. **Tensionare:** fantele de 24,6 × 6,6 și ambele blocări M6 se păstrează. La −8 scoate tirantul: rămâne numai 1 mm de angajare dacă nu îl scoți. Apropie corpul cu bucla liberă. La −2 / 0 / +2, tirantul M6×40 intră nominal 7 / 9 / 11; la +2 mai are 1,5 până la distanțier. Aceasta nu validează pretensionarea permisă. Blochează cu cele două șuruburi, nu doar cu tirantul. Sonda verticală Ø10 lasă 2 față de roată.

**Control geometric:** [rezultate](Verificari.json), 35 solide valide, 5.355 perechi/configurație cu filtrare prin gabarite și 165 candidate verificate B-Rep, 85 contacte interne și 7 cu I1; zero interferențe ≥0,0001 mm³ sau corpuri izolate. Sunt două poziții statice, nu o probă fizică. Pentru rezultanta radială F la H139,5, centrele H88 și H108,5 dau reacții de modul 1,512 F jos și 2,512 F sus, în sensuri opuse. Sarcina F, capacitatea axială a siguranței, rezistența canalului și capacelor, ieșirea din canal, etanșarea și durata în regim real rămân de verificat.

## Import reproductibil

Din `I2/Palier`, Python cu build123d 0.13.0 și dependențele I1: `python -B palier.py`, `python -B verifica_palier.py`, `python -B desen_palier.py`, `python -B repere_palier.py`. Fără `-O`. Testul reimportă STEP W700 și generează temporar W500. `palier.make(w)` întoarce numai cele 35 de tupluri `(nume, solid, hex)` locale X/t/H. Aplică `lfm.MUT` o singură dată pentru STEP în coordonatele înclinate I1, nu pentru un proiect cu altă origine. [Lista literală de înlocuire](Verificari.json): cheile `elimina_I1` și `introdu_I2`. Înainte de prefixare se elimină `Rulment_liber_0`, `Rulment_liber_1`, `Ax_liber`, `Inel_ax`, `Palier_tensionare`; arborele și carcasa noi refolosesc numele funcționale `Ax_liber` și `Palier_tensionare`.

```python
# Din I2/LFM, pe baza cu ghidaj LiMo și palier I1; fără a adăuga piesele de două ori.
import sys, model_i2, nomenclator
sys.path.insert(0, '../Palier')
import palier, repere_palier
piese = model_i2.make(700, idler=palier.idler)   # sau 500
bom = repere_palier.actualizeaza_bom(nomenclator.rows())
```
