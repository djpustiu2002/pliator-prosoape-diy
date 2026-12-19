# K36 · F1 — prima pliere transversală

**Geometria rigidă a trecut verificarea locală. Tracțiunea continuă nu este demonstrată.** Ramura B se prinde întâi pe limbă; ramura A nu are aceeași strângere. Materialul poate urca odată cu lama sau se poate opri la un tiv. Nu se aprobă fabricația sau punerea în funcțiune.

[STEP comprimat](F1.step.xz) · [Generator](model.py) · [Inventar](piese.csv) · [Interfață](interfata.json) · [Montaj, verificări și limite](Montaj.md) · [Contract](../Contract.md)

![F1: rolele 21 și 22, inserția între A și B și ferestrele nominale](F1.svg)

## Ce se montează

Două role libere Ø62 × 350, una pe fiecare linie, cu brațe identice din tablă de 6 și sarcină gravitațională. Portalul rămâne fix, inclusiv axele de oscilație ale liniei 22. Numai lama are actuator în F1. Benzile, paturile și translația casetei B sunt **repere externe**, nu se dublează în [model](model.py).

[Inventarul](piese.csv) cuprinde 77 de solide (48 proprii, 20 standard, 9 comerciale, dintre care cinci reprezintă un singur cilindru). Buget însumat 538,30 EUR, nu ofertă; fără manoperă de ansamblu, automatizare sau protecții. Față de [89 de solide în I1](../AuditBaza/Module.csv), comparația este doar de inventar, nu de funcții sau cost.

## Secvență și condiții de refuz

1. **Transfer.** A și B rulează spre +Y. Cu B deschisă sunt 97 mm între tangentele superioare, dar numai 34 între fețele verticale. Verificați că tivul a traversat și ambele linii apasă înainte de oprirea la Y2810. Un tiv căzut între tamburi nu este recuperat de 22. [Variante de traversare](../Control/Punte.csv)
2. **Inserție.** B la `b=0`, lama fixă pe Y2808…2812; coborâre 60 mm până la Z950, apoi 80 până la Z870. A avansează, B inversează; ambele fețe verticale trag spre −Z. Aport ideal pe ramură 55,76 / 57,33 mm pentru W500 / W700, nu 80. Rezervă longitudinală peste cele două linii la sfârșitul inserției, calculată la distanța de 80 mm: 314 / 563 mm. [Calcul](ferestre.csv)
3. **Preprindere limitată în forță.** `b` pozitiv deplasează B spre −Y. La stânga în desen rămân 15 mm; la dreapta `15−b`. Pentru grosimea comprimată `T3` pe B se așteaptă `b≈15−T3`, **nu** `30−2T3`. Se cer buclă prezentă, ambele linii încărcate, apropiere bilaterală concordantă, efort și priză stabile (80 ms în simulare). Un temporizator sau presiunea singură nu confirmă prinderea. [Control](../Control/Proces.md)
4. **Retragere.** Se menține limitarea efortului și se urmărește priza pe toată ridicarea. Numai după confirmarea Z1010 se permite apropierea suplimentară către `b≈34−T6`. Confirmare simulată 60 ms, apoi transport în jos. Pozițiile din [mișcare](miscare.json) sunt răspunsuri ipotetice, nu comenzi de strivire. Fără dovadă de prindere ori la pierderea ei se blochează secvența; nu se repetă automat inserția.

| Ipoteză în mm, fără tiv | W500 × 900 | W700 × 1400 |
|---|---:|---:|
| T3 / T6 comprimat / T6 revenit | 8 / 16 / 30 | 10 / 20 / 32 |
| b cu limba jos → cu limba sus | 7 → 18 | 5 → 14 |
| Rost intermediar → de lucru | 27 → 16 | 29 → 20 |
| Mediană finală `2810−b/2` | 2801 | 2803 |
| Lățime pe benzi la `g=W/3−10` | 150,67 din 156,67 | 211,33 din 223,33 |

[Tivuri](ferestre.csv): pentru adaos local `e`, se testează `T3+e`, `T6+2e`, fără spor de revenire pe întreaga lățime. Marjă de preselecție 1 mm: F1 singur admite teoretic `e≤2` în ambele scenarii; de la 2,5 nu mai ajunge revenirea. Patina H5 cu H1=2,5 reduce deja la `e≤1,5`. Tivurile asimetrice, grosimea și relaxarea se măsoară pe lot, nu se deduc din gramaj. [Asimetrii](../Control/Asimetrie.csv)

## Unde se pierde controlul

La viteza ideală fără alunecare, cu `p=0` la Z950 și contact pe C la `p=400`, [linia 21 pierde coada](miscare.json) la `p≈395,71 / 644,44`. Pentru 22, dacă B antrenează complet ramura în timpul închiderii, pierderea poate avansa la `377,71 / 630,44`. Așadar, la W500 ambele role pot elibera înaintea aterizării; la W700 înaintea inversării C (`p=750`). **Prinderea în canal până la Z735 este indispensabilă.** Cei 185 mm până la C nu sunt ghidați. Rezerva ideală după preluarea de către 31 este [178,47 / 67,58 mm](../Control/Preluare.csv); un drum suplimentar de 80 mm produce un gol de 12,42 mm la W700. Verificare prin marcaje pe ambele ramuri, măsurarea efortului, a alunecării, a revenirii și a trecerii tivului oblic, de la traversare la preluarea de jos.
