# AB · K36R — integrare mecanică, b = 0

**Înlocuiește integral AB din K36**, fără suprapunere. [STEP](AB.step.xz) și [BOM](AB.csv), mm în coordonate globale; [contract](../Interfete.md), [cerințe](../Cerinte.txt). Studiu CAD și calcule offline, nu documentație de lansare în fabricație. Reper, nu copie modificată pe disc: [AB P09](../../K36/AB.step.xz) și [lista](../../K36/AB.csv). Acest generator nu schimbă baza, DUO, LF, F1 sau C. În ansamblul P11, C se înlocuiește separat prin [modulul cu casete active](../C/README.md). Paturile orizontale, nervurile A, traversele, reazemele LF, casetele de la canal, ghidajele, lanțul de forță și picioarele sunt importate după nume. Obrazele refăcute nu mai au prelucrări pentru vechiul retur. Deschiderile de vizitare ocolesc noile palieruri și cele patru perechi de reazeme ale pieptenilor; la Y1305 rămâne fereastra DUO 1060…1340.

## Interfețe fixe și mobile

- Gabarit deschis X143…1139, Y45…3645, Z680…968,5. Doar motoarele exterioare depășesc Z950, la X≤255. A se sprijină pe cele 12 tălpi la Z680, G pe cele două baze; umerele LF la Z950. La E, tamburul A_T1 **nu se mută**. Tangenta benzii este la Y63,5, cota la Y79 este 945,634 aproximativ; puntea aparține E, nu se montează pe A.
- Benzi 51×1,5. A13 pe X350,404,458,538,592,646,700,754,808,862,942,996,1050; B9 pe X484…916 pas 54. La DUO rămân două rosturi de 29, altfel 3. De verificat comportarea tivurilor și articolelor înguste.
- [Mișcare](miscare.json): toate `B_`, inclusiv tija, au ΔY=−b pentru b=0…24; `A_` și `G_` nu translatează. Fanta verticală 34−b, axă Y2810−b/2. Cu lamă de 4 mm centrată la 2810, înainte de textile rămân 15 și 15−b: **b24 nu este o comandă cu lama jos**. Confirmarea prinderii și limitarea forței sunt obligatorii. Viteza de sus este raportată la modul; în reper global B se scade db/dt. Pentru coborâre A rulează spre +Y, B spre −Y. Toate rolele au ωX=−v/30,75, cu excepția T5, care are semnul opus. Nu se rotește motorul întreg. `alpha` și `delta` sunt unghiuri radiale în YZ de la +Y, în radiani; după fiecare arc urmează tangenta spre următorul, închidere circulară. Profilul JSON este parcurs de la motor spre canal (pe B invers față de transportul +Y).

## Traseu nominal

| Rol | A: T, Y / Z, înfășurare | B: T, Y / Z la b0, înfășurare |
|---|---|---|
| Motor sus | T1, 95 / 918,5 · 140,14° | T2, 3595 / 918,5 · 136,39° |
| Intrare canal | T2, 2761,5 / 918,5 · 90° | T1, 2858,5 / 918,5 · 90° |
| Ieșire canal | T3, 2761,5 / 735 · 123,83° | T4, 2858,5 / 735 · 166,52° |
| Contraflexie | T5, 2608,5 / 763,5 · 33,83° | T5, 2924,5 / 746,5 · 76,52° |
| Întinzător | T4, 207 / 825 · 39,86° | T3, 3479 / 808 · 43,61° |
| Lungime neutră montată | 5769,881 | 1936,618 |
| Z retur drept fără săgeată | 793,5…795 | 776,5…778 |

Ø60 finit pentru flexie normală **și inversă**; cereți furnizorului ambele minime ≤60 inclusiv îmbinarea și funcționarea reversibilă. [Calcul](traseu.py): tangente comune pe raze neutre semnate ±30,75; tronson drept √(d²−Δr²), arc 30,75·|Δα|. La contraflexie fața exterioară a benzii stă pe Ø60, nu dosul. Cel mai jos Z703,5 doar local la ieșirea canalului. Sub blocul DUO este disponibilă o rezervă verticală conservatoare de 35; sub traversa fixă a cilindrului și cea mobilă B, 11. Nu treceți conducte prin aceste gărzi.

## Montaj, ghidare și reglaj

În dispozitiv controlați paralelismul și montați rolele din interior înainte de închiderea perechii de obraze; la alezajele din câmp nu este prevăzută extragere laterală individuală a tamburilor asamblați. Verificați ordinea de montaj, deformarea după sudare, ajustajele, reținerea inelelor și adezivul la fusuri/paturi. Montați motorul în poziția întoarsă doar cu confirmarea orientării, ungerii, cablajului și prinderii anticuplu. Verificați în special M8 cu doar 7 mm priză în Al, consola și flexibilitatea tamburilor. Nu prescriem cupluri de strângere.

- Piepteni A la Y685,1370,2015; B la Y3035, **pe casetă**, nu pe cilindru. 52,5×9,5 per locaș, 0,75 lateral, 4 vertical pe față în CAD fără greutate; R0,6 pe intrări și R2,8 pe prag. Suprafață Al tratată antifricțiune, nu contact garantat fără uzură. Pragul inferior este sudat în plin, capacul cu dinți este prins de jos cu două M6×35, priză 13. Verificați poziția în ambele sensuri, temperatura și deriva. La A săgeata liberă estimată 21,64 mm implică sprijin efectiv pe praguri, nu mers fără frecare. Între praguri la pas maxim 685 se estimează încă 1,76 mm sub coardă (qℓ²/8T); B liber ≈1,15 mm.
- Numai la oprire izolată, pe banc: susțineți capacele și scoateți șuruburile dinspre inferior; ridicați capacele deasupra benzilor, înainte de detensionare. Slăbiți blocajele laterale și contrapiulițele, retrageți ambele M8×80, susțineți și ridicați palierul la ambele capete. Reglaj fin ±3 mm Z, service spre +Z până la +38 A și +12 B de la nominal. Reveniți simetric, verificați tensiunea pe fiecare bandă, blocați și remontați. Schimb prin capete deschise și îmbinare la fața locului, dacă admisă; nu este dovedit schimbul unei bucle prefabricate, accesul presei sau scoaterea integrală fără demontarea modulelor vecine.

## Triere mecanică — nu selecție de produs

[Scenarii calculate](efort.json) din [efort.py](efort.py), nu valori măsurate. Ipoteze per bandă: 30 N la 0,3%, k₁% ≈1,96 N/mm de lățime, 1,8 kg/m². Repaus teoretic 5752,62 / 1930,83 mm, nu cote de comandă. Reglaj −3…+3: A 33,38…26,69 N; B 40,83…19,40 N. La service ΔL=−20,60/−7,90 mm, excedent teoretic liber 3,34/2,11 mm. Nu ajunge pentru orice bandă; de exemplu pe A 0,5% ar cere 28,71 mm. Pentru această soluție trebuie benzi împerecheate, îmbinate pe mașină, cu rigiditate și relaxare confirmate.

La 0,60 m/s rezultă 186,33 rot/min pe tambur. S-a folosit R neutru 30,75, F=μpat·[(mbenzi+0,588)g+Napăsare]+Faux+mechiv·a, C=2nT₀·tanh(μtambur·β/2) cu β minim din reglaj, T₀ nominal 30 N. Mediu/sever: μpat 0,28/0,50, μtambur 0,25/0,15, apăsare suplimentară 40/80 N, auxiliare 25/60 N, a=1,5/2,5 m/s². Mediu A/B: 81,1/58,7 N, 2,49/1,80 N·m, marje 148,8/96,6 N. **Sever: deficit 36,7/43,3 N; ar patina**. Săgeată indicativă antrenor ca grindă tubulară simplu rezemată, sarcină concentrată: ≈0,66/0,46 mm. De calificat bătaia, deriva la inversare și distribuția sarcinii pe benzi, nu doar puterea.

**Adaptare F1:** fără table, traverse de contrapat sau role intermediare pe verticala de 183,5. Cordon deviat la mijloc, δ=max(0,(grosime−fantă)/2), lungime suplimentară √(183,5²+4δ²)−183,5. La fantă 10 și pachet 16, δ=3 pe parte; forță transversală estimată ~2 N/bandă; la μ textil 0,30 cele două fețe împreună ar transmite 3,57 N pe trei piste, 5,95 N pe cinci. La 8…10 mm nu apare strângere din acest model. Rolele de capăt nu se conformează: trebuie compresie locală ori redeschiderea B. Nu se garantează capturarea, în special pe articole subțiri; se probează cu măsurarea forței și alunecării înainte de a justifica un sprijin suplimentar. Model de sensibilitate, nu simulare de contact textil.

**Achiziții:** rezervări comerciale pentru benzi, cele două MR i8 alezaj Ø18, actuator și tijă TG38. Rulmenții 6004DDUCM păstrează doar interfața nominală K36, nu sunt CAD OEM. Verificați codul, geometria furnizorului, sarcinile, durata de viață și toate prinderile înainte de îngheț. Sumele preluate sunt parțiale, cost gol = nebugetat.

## Probe și reproducere

[Control local](control.json) pe STEP recitit: 308 solide colorate, etichete verificate cu lista (A 165, B 119, G 24). Corecții: capacele cu dinți se ridică pentru service; exportul separă definițiile pieselor identice, pentru a nu pierde identificatorii la reimport. Gardă față de calibrul buzei E 1,184; bandă–cot DUO 35,089; fereastră–cot 26,5; bandă–corp cilindru 20. Cursa nominală B: 22.491 perechi mobil/fix, 37 candidate după AABB, volum comun maxim nul pe anvelopele măturate conservatoare (cilindri coaxiali la ghidaje/tijă). Fanta verificată în 25 poziții. Reglaje: 201 teste OCC la extreme și service pentru rigidele mobile, banda centrală reconstruită și vecinii din modul; gărzi geometrice pe linia de retur la service ≥14,18 A și ≥3,61 B. Fără model de bandă slăbită, acces de sculă ori mișcare a textilelor. Auditul integral al utilajului aparține integrării.

Din acest director, Python cu build123d 0.13; nu folosiți `-O`. Păstrați `../../K36/AB.step`, `AB.csv` și `DUO.step` ca date de intrare. Rulați serial:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B model.py
sh static.sh  # necesită inspect; rescrie .control/facts.json și fit.json
python -B control.py
python -B efort.py
```

Am repetat inspecția statică **locală** pe STEP final din P11 (308 solide): 47.278 perechi, 708 contacte, zero volume de interferență și zero repere izolate. Pentru exportul final s-au confruntat volumele per etichetă (0,05 mm³), anvelopele (toleranță de comparație 2 mm între metodele de calcul, din cauza torurilor la rulmenți; nu toleranță de execuție) și s-au verificat geometria benzilor, cursele și prinderile. [Controlul local](control.json) a fost reprodus pe arhiva finală. Verificați și [trecerea peste canal înainte de pliere](../Control/TrecereAB.csv), separat de [prinderea cu lama retrasă](../Audit.md).
