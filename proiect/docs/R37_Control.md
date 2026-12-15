# R37 · Control offline și lot mixt

**Studiu de logică. Fabricația și probele motorizate rămân blocate.** Modelul nu are ieșiri hardware și nu îndeplinește funcții de siguranță. Valorile de test sunt sintetice. Un defect rămâne memorat, fără reîncercarea jetului sau repornire. O instanță reprezintă o singură piesă.

## Pliere longitudinală activă pe rampe fixe H45

Toate formatele folosesc două lame. MechanicalLF citește [secțiunile R37](R37_Margini.json), verifică diferența de nivel de 45 mm și benzile de 25 mm. Înainte de captură, modelul cere lățime, lungime, abatere laterală, rotație și grosime de tiv. Lipsa unei măsurători, o valoare nefinită sau un tiv în afara intervalului (0, 8] mm blochează piesa. Studiul folosește lungimile nominale până la stabilirea unei toleranțe pe banc.

Pentru **W500**, intervalul de studiu este 495–505 mm, cu abatere maximă ±5 mm și rotație maximă ±0,25°, inclusiv incertitudinile. Calculăm separat rezerva fiecărei margini la intrare și în pregătire, cu lățimea măsurată. Minimul trebuie să acopere integral cei 25 mm. La 495 × 900, ±5 mm și ±0,25° rezultă 27,75 mm minim. La 500 × 900, ±20 mm și ±1° rămân 9,32 mm în cazul nefavorabil. Acesta este un caz comparativ respins. Pentru celelalte formate testăm ±5 mm la lățime, ±20 mm la centrare și ±1° cu același control de acoperire. Controlul geometric nu confirmă tracțiunea. Achiziția tuturor măsurătorilor înainte de captură necesită o zonă de observare adecvată în amonte.

Cu banda oprită, șablon blocat, poziție confirmată și jet LF inhibat, ambele lame trec din PARK în READY la fiecare piesă. La W500 vârfurile merg din X520 / 880 în X584,67 / 815,33. Stânga pliază până la X779,33 și revine. După reconfirmarea ambelor poziții READY, dreapta pliază până la X620,67 și revine. Ambele se retrag în PARK. Modelul verifică pozițiile de fiecare dată cu toleranța sintetică ±0,5 mm și termenul de 2 s pe etapă. Admiterea în ciclul 34 cere confirmarea finalizării mecanice. Alternativa pneumatică AirLF rămâne independentă.

## Transport și oprire

[Secvența R37](../control/R37_secventa.py) supraveghează [traseul R36](R36_Control.md). W500 trece prin F1, 34 spre −Y, 31 și 50 fără J40. W700, W900 și W1000 primesc spre +Y, inversează o dată spre −Y cu J40 și ies prin 31 și 50. Indexarea 47 → 49 este ipoteza de referință. O confirmare independentă a menținerii pachetului este obligatorie la cedare și în timpul indexării. Nu s-a demonstrat existența contactului fizic.

Separat, parametrul de simulare `fixed49=True` studiază [caseta 32 coborâtă cu 46 mm](R37_F2.md). Pe toate formatele cere confirmarea configurației, 35 în 49 și blocarea permanentă. La dublu se trece de la cedarea confirmată la inversare fără cerere de indexare. Configurațiile sunt reciproc excluse. Pe varianta de bază nu se acceptă caseta coborâtă. Cotele și timpii senzorilor sunt sintetici în ambele variante.

La evacuare, reperul cozii F1 trebuie să se elibereze după o deplasare egală cu lungimea pachetului final în scenariul ideal. Pentru dublu, eliberarea lui 32 se verifică la cursa de poziționare minus distanța senzorului față de origine. Toleranța sintetică este ±10 mm. Aceste relații trebuie recalibrate cu textile reale, ținând seama de cădere și alunecare.

| Stare publică | Condiție și ieșire |
|---|---|
| EVACUATED | După eliberarea cozii la 50 se solicită viteza zero. Rezervarea rămâne ocupată. |
| STOPPED | Viteză indicată zero și variație de encoder ≤0,25 mm timp de cel puțin 120 ms. |
| COMPLETE | O citire suplimentară confirmă oprirea și traseul liber. Abia acum apare done. |

Modelul verifică distanța după eliberare față de v²/(2a) + vτ + toleranță, cu termen de oprire de 1 s. Verifică fiecare deplasare față de (v₀ + v₁)Δt/2 și acumulează deriva peste incertitudinea de 3 mm/s. Eșantioanele la peste 25 ms, salturile de viteză, semnalele invalide și pierderea permisiunilor produc defect. Se urmăresc poziția normalizată a lui 35, trecerea intermediară, eroarea declarată pentru 37, lama F1 retrasă și forțele reziduale A/B la cedare. Pragurile de 1 mm pentru 37 și 2 N pe ramură sunt exclusiv injecții de test. Curba reală 37, forțele, vitezele de contact, detectarea mijlocului nemarcat și alunecarea trebuie măsurate. Defectele comune ale senzorilor pot rămâne nedetectate.

AirLF este un experiment separat pentru W500. Cere bandă oprită, lame parcate, ghidaj și bypass blocate, centru reținut și presiune confirmată. Impulsul stâng trebuie urmat de confirmarea primei clape înaintea impulsului drept. Pierderea primei clape, inversarea ordinii și expirarea așteptării blochează secvența. Semnalele sunt ipotetice. Rămân de probat trecerea fizică, stabilitatea textilelor și debitul.

## Lot mixt

[Cronograma](../control/R37_cronograma.py) preia timpii R36. Primul prosop este pregătit. La schimbare se așteaptă eliberarea completă, apoi se adaugă 15 s ipotetice de reglaj, încărcarea până la Y770 și plierea LF. Cele patru curse LF de 0,60 s sunt completate cu deplasarea simultană PARK → READY și retur, calculată la viteza medie a cursei de pliere. Acest supliment este de 0,399 s pentru W500 și 0,144 s pentru W700. La W900 și W1000 pozițiile coincid. Se rezervă 0,16 s pentru confirmarea opririi. Revenirea 49 → 47 se suprapune cu pregătirea când urmează un format mare. Pentru W500, 1000, 700, 700, 900, 500, durata de la prima plecare LF la ultima eliberare 34 este 270,33 / 219,96 / 199,03 s la 180 / 250 / 300 mm/s. Timpii operatorului și ai actuatoarelor rămân de măsurat. O rezervare refuzată încheie lista plecărilor.

În comparația cu 49 fix, aceeași succesiune durează 268,08 / 217,71 / 196,78 s. Diferența de 2,25 s reprezintă patru indexări sub material și o revenire care nu se suprapune cu pregătirea. Estimarea izolează timpul de indexare și păstrează celelalte ipoteze identice. Căderea F1 și viteza admisibilă pot schimba rezultatul.

## Reproducere în Python 3.10+

~~~powershell
python -B proiect/control/test_R36.py -v
python -B proiect/control/test_R37.py -v
python -B proiect/control/R37_cronograma.py
~~~

[Testele R37](../control/test_R37.py) integrează mișcarea lui 34 la cel mult 20 ms pentru 12 combinații de format și viteză pe fiecare variantă. Verifică defecte de semnal și oprire, interblocări LF și loturile mixte. Mișcările LF sunt testate prin poziții discrete. Nu se simulează dinamica textilelor sau funcționarea unei instalații pneumatice.
