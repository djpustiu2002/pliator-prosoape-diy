# R37 · lanțuri exterioare pentru presoare

**Un motor pe grupa 19+21, unul pe 20+22 și M34 comun pentru 34+31+32.** Studiu geometric cu 35 în 49 și caseta 32 coborâtă cu 46 mm conform [studiului F2](R37_F2.md). Indexarea tamburilor începe la 1. Se păstrează independența A/B și ridicarea pasivă.

Fiecare buclă are pinion conducător de 20 de dinți, ghidaj de 16, pinionul presorului pe exteriorul buclei și al doilea ghidaj de 16 pe culisă. Lanț simplu cu role, pas ipotetic 9,525 mm. Atacul exterior inversează rotația. Cele două suprafețe care ating prosopul merg astfel în același sens. Două pinioane cu lanț deschis simplu ar antrena suprafețele în sensuri opuse.

## Calcul nominal

| Axe | Ø neutre mm | Dinți motor/presor | Eroare v | rpm la 180 mm/s | Zale | Interax mm | Δ drum mm | Cursă ghidaj mm | Dinți min. presor |
|---|---|---|---|---|---|---|---|---|---|
| 19.1 → 21.2 | 59.400/59.400 | 20/20 | +0.000% | 57.87/-57.87 | 112 | 201.3…205.8 | 7.54 | 4.07 | 7.73 |
| 20.2 → 22.2 | 59.400/56.400 | 20/19 | -0.053% | 57.87/-60.92 | 136 | 324.1…327.3 | 2.85 | 1.45 | 7.23 |
| 34.1 → 31.1 | 59.369/59.400 | 20/20 | +0.052% | 57.90/-57.90 | 116 | 224.2…224.2 | 0.00 | 0.00 | 7.71 |
| 34.6 → 32.4 | 59.369/59.400 | 20/20 | +0.052% | 57.90/-57.90 | 92 | 99.2…109.8 | 21.69 | 11.65 | 7.68 |

[Rezultatele](R37_Transmisii.json) includ coordonate Y/Z pentru toate cele patru axe, diametre primitive, viteze la 180/250/300 și unghiuri. Rulare cu Shapely 2 și `python -B proiect/tools/transmisii_r37.py`. Surse CAD în modules, F1/trasee.scad, F1_Presoare.scad, R31_Date_traseu34.scad și R35_Traseu.scad. Ø neutru = Ø tambur + 1,4. Raport de viteze liniare = 20/Z × Ø presor / Ø conducător. Verifică diametrul de rulare sub sarcină.

Pe axa unitară u de la conducător la presor în poziția zero, ghidajele sunt la +70 mm de presor și ±85 perpendicular. Al doilea se deplasează pe u. Calcul pe cercuri primitive, cu arcele convertite în pași, lungime pară aproximată, rezolvare prin bisecție și test de contur simplu. Se verifică ulterior închiderea discretă, pulsația reală, faza, jocurile dintre ramuri și toate obstacolele în 3D.

* 21 și 22 folosesc al doilea ax pentru a evita reglajul de ±12 al primului. Pas vertical de calcul 1 mm între −6…10 și 0…16. La 22 întreaga transmisie urmează B. Culisă cu compensare elastică amortizată, verificată în ambele sensuri. Măsoară reacția verticală și variația vitezei la ridicare. Lanțul poate modifica apăsarea sau înclina caseta.
* 31 și 32 folosesc axe care rămân fixe în casetă la ridicarea de 66/70. La 32, B −12…16 impune compensare. Blocarea ghidajului este posibilă doar dacă B rămâne fix. Dacă B se mișcă în ciclu, ghidajul trebuie să urmărească B inclusiv la 34 oprit, cu verificarea rotirii induse a lui 32. 34.6 preia cuplu prin banda 34. Verifică aderența în ambele sensuri. Dacă patinează, studiază arbore intermediar cu transmisie pozitivă separată de la 34.1, tot cu M34.
* La +Y, 32 primește. La oprire toate se opresc împreună. La −Y, 32 returnează activ ramura către pliu, iar 31 preia pachetul. Cedarea este prin ieșirea cozii și ridicare pasivă. O roată liberă unidirecțională ar pierde antrenarea într-un sens. Confirmă că ramurile nu se tensionează, măsoară jocul la inversare și decalajul sub sarcină. Dacă 32 trebuie oprit separat, intercalează ambreiaj comandat și verifică rularea liberă. Jet numai după sens confirmat. W500 trece direct fără jet.

## Eforturi și montaj

La 1 Nm pe pinionul conducător de Ø60,89, diferența de tensiuni este circa 32,85 N. În ipoteza simplificată a redistribuirii egale, 20 N inițial ar da 36,4/3,6 N. Acesta este un exemplu, fără prescripție de pretensionare. Dimensionează din cuplul maxim măsurat inclusiv pornirea și inversarea, săgeată, uzură, sarcina radială și limitele producătorului. Adaugă rezervă de montaj și uzură peste cursele calculate.

Studiază exteriorul opus motoarelor, cu prelungirea fusurilor Ø20 F1, Ø25 la 34 și Ø20 la presoarele F2. Confirmă transmiterea cuplului prin capace și fusuri, butuci, pene, încovoierea în consolă, lagărele, accesul, carcasa și separarea lubrifiantului de textile. Dacă spațiul nu permite atac pe exterior, compară o pereche de roți dințate egale pe axe fixe pentru inversare, urmată de lanț deschis. CAD, puterea și protecțiile rămân de validat. Fabricația și probele motorizate rămân blocate.

## Antrenare comună sau rulare pasivă

[Schema cinematică și punctele de control](R37_Transmisii.svg) arată **propunerea** la B=0 și H=0. Ridicarea rămâne pasivă în ambele variante. La rulare liberă, prosopul pornește și inversează întreaga casetă prin frecare. Cu lanț, motorul preia acest efort chiar înainte de captură. Presiunea necesară pentru tractarea textilei și pentru trecerea tivului rămâne de măsurat. În lipsa contactului, nici motorul comun nu poate trage prosopul.

| Presor | Masă echiv. kg | Rezistență N | Normală pasivă N | Cuplu adăugat Nm | ΔT lanț N | T minimă pe banda slabă N | Viteză instantanee față de jos |
|---|---|---|---|---|---|---|---|
| 21.2 | 3.76 | 8.3 | 41.6 | 0.275 | 9.0 | 1.9 | -1.23…+1.25% |
| 22.2 | 5.66 | 11.2 | 56.1 | 0.370 | 12.2 | 2.6 | -1.33…+1.28% |
| 31.1 | 5.87 | 14.1 | 70.7 | 0.466 | 15.3 | 3.2 | -1.18…+1.30% |
| 32.4 | 5.17 | 12.0 | 60.0 | 0.396 | 13.0 | 2.8 | -1.18…+1.30% |

**Ipoteze de comparație.** Metoda din [verifica_tractiune.py](../modules/Presoare/verifica_tractiune.py), cu pereți F1 de 3 mm și F2 de 2 mm. Masa echivalentă la suprafață este suma I/r² a tamburilor plus cinci benzi de 60 mm la 1,8 kg/m². Rezistența este masa echivalentă × 0,7 m/s² + Σ(0,04 Nm / rază neutră) + 3 N pentru flexare. Pasiv, N ≥ 1,5 × rezistență / 0,30 pentru cea mai slabă interfață, înainte de sarcina textilă. Lanțul are randament ipotetic 90%. JSON include scenarii redus și ridicat. Nu sunt incluse masele transmisiei, tensiunile de șoc sau pierderile lui 34.

La M34 cele două bucle cer în plus circa 0.86 Nm în scenariul mediu și 1.45 Nm în cel ridicat. Verifică separat regimul de inversări. Pentru banda superioară tabelul folosește tensiunea minimă pe ramura slabă F/[5 × (exp(μβ) − 1)], β în radiani, μ=0,20 și sarcină distribuită egal. Pe 34.6, β=169.49°, diferența totală de tensiuni pentru 32 este 13.35 N. Rezultă 7.75 / 3.31 / 1.87 N minim pe banda slabă la μ=0,10 / 0,20 / 0,30. Măsoară tensiunea pe fiecare ramură după inversare. Dacă 34.6 alunecă, se pierde sincronizarea chiar dacă lanțul rămâne în priză.

**Reacția lanțului pe glisiere.** La tensiune medie ipotetică 20 N și sarcina intermediară, proiecția pe Z a celor două forțe tangente pe axul superior este +4.2…+14.8 N la 21 și -3.4…+10.3 N la 22, peste toate pozițiile eșantionate și ambele sensuri. Semnul pozitiv descarcă apăsarea. Acesta este un efect unilateral la capătul axului, înainte de frecarea glisierelor, presupunând că ghidajele lanțului se sprijină pe peretele inferior. Verifică forțele pe ambele margini și la tiv unilateral.

**Efect poligonal.** Viteza pe un tronson drept este ωR cos φ, |φ| ≤ π/Z. Pe un pinion de 20, 19 și 16 dinți scăderea față de maxim este 1,23 / 1,36 / 1,92%. Ultima coloană combină extremele la conducător și presor, cu ramură ideală și ghidaje fără pulsație suplimentară. Nu este o limită garantată a buclei reale. Frecvența de angrenare este circa 19,3…32,2 Hz pentru 180…300 mm/s. Măsoară simultan suprafețele, nu doar turațiile medii. Verifică jocul la inversare, fazele, efectul deplasării ghidajului și patinarea sub tiv. Dacă lanțul perturbă apăsarea sau introduce decalaje inacceptabile, compară o curea sincronă cu dinți pe ambele fețe, tot de la motorul comun.

**Restricție nouă la 21.** La H21=0, B=−12 și lamă −8,1°, bolțul Ø12 din F1.scad trece la 1.68 mm în proiecție de axa ghidajului Ø48.82 primitiv. Bolțul oglindit ocupă X1007…1031. Trebuie separat axial întregul ghidaj cu lanț, suport și apărătoare, inclusiv de levier și portlamă. Dacă mutarea spre exterior suprasolicită fusurile, schimbă traseul. Proiecția arată risc de interferență, fără verificare volumică. Soluția cu role pasive elimină aceste piese și lubrifierea suplimentară, dar cere proba forței din tabel. Prioritatea rămâne antrenarea comună.
