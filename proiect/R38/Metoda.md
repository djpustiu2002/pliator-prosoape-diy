# R38 · Domeniul și limitele calculelor

[Rezultat](README.md) · [Surse tehnice](Surse_LF.md) · [Indicatori](Indicatori.json) · [Cazuri textile](Simulari.csv)

## Geometrie, mm

[geometrie.py](geometrie.py) generează [referința](Rezumat.csv) cu g = W/3, inclusiv comparația R37, înainte de introducerea ghidajului. [Curse](Curse.csv) este o verificare de secțiune la 101 poziții pe sens, inclusiv h = 10 ca suprasarcină de studiu. **Pentru proiectul curent folosiți [Retete.csv](Retete.csv) și [Tolerante_complete.csv](Tolerante_complete.csv)**, care includ nasul de intrare și corecțiile de grosime.

Cu axa X700 și originea locală în linia de pliu, materialul disponibil pe partea scurtă este Wreal cos α / 2 − Lreal |sin α| / 2 − |dx| − g/2. [rezultate.py](rezultate.py) construiește conturul convex de sus peste suporturile din secțiune. Folosește lungimea până la marginea interioară a benzii laterale, separat la ghidaj și la lamă. Rezerva finală scade suplimentar 25 mm de bandă. Se consideră o deplasare de 3 mm spre exterior a muchiei benzii, pentru montaj și urmărire, plus 3 mm de drum pentru tiv. Sunt ipoteze de sensibilitate. Nu există un model de tragere inclus în acest calcul.

Pe format, 3 lățimi × 3 lungimi (nominal și ±5 mm) × 21 decalaje la pas de 2 mm × 5 unghiuri la pas de 0,5° = 945. Patru formate înseamnă 3 780 combinații. Patru setări inclusiv referința dau 15 120 evaluări. Unghiurile din [Contact.csv](Contact.csv) sunt pentru o coardă întinsă pornită din planul central. Pentru textile groase, șablon ridicat, curbură sau tensiune redusă, unghiul local efectiv se poate schimba. Garda la intrare compară colțul de atac al ghidajului cu dreapta ideală între centru și urcarea aripii la Y−378. Șablonul se modelează după [ipoteza de încovoiere R37](../docs/R37_Sablon.md), cu o limită plană la grosimea stratului. Poziția finală corectată nu a fost verificată prin măsurarea unei piese reale.

[Reperare.csv](Reperare.csv) evaluează un criteriu separat pentru două muchii drepte. Fiecare citire se compară cu ±W/2 față de centru. La eroarea absolută maximă se adaugă 0,5 mm incertitudine presupusă. Limita totală de 3 mm respinge 1 240 din cele 1 260 poziții sintetice intenționat severe. Acesta este un filtru de intrare foarte restrictiv. Nu estimați randamentul unei spălătorii din această grilă. Câmpurile de corecție indică deplasarea teoretică a celor două capete la îndreptare. Marginile ondulate impun mai multe citiri. Fără supraveghere în lungime, simpla confirmare la intrare nu asigură păstrarea centrării.

## Material flexibil în secțiune

[textil.js](textil.js) discretizează fiecare aripă ca lanț 2D cu noduri la maximum min(3,9 mm, 0,9h). Integrarea Verlet folosește gravitația 9 810 mm/s², amortizare exp(−9Δt), proiecții succesive ale distanțelor și o regularizare de curbură. Contactul cu obstacolele dreptunghiulare se calculează la raza h/2. Corecția tangențială este limitată la μ ori corecția normală, o aproximație de frecare. Coeficienții sunt ipoteze, inclusiv 0,20 pentru lamă, 0,18 la șablon, 0,40 la bandă și 0,35 între straturi. Viteza de 170 mm/s este a lamei în calcul. Nu se transferă ca parametru de automatizare.

În origine se impune fixarea liniei de pliu. Se simulează așezarea, avansul, staționarea, revenirea și relaxarea. La dreapta se presupune un prim strat depus, plan și imobil. La stânga stratul revine între șabloane peste centrul impus. Cele două calcule sunt separate. Nu sunt modelate autocoliziunea completă, cusăturile individuale, rigiditatea măsurată, aerul, alunecarea centrului, mișcarea pe Y sau ieșirea de pe șablon. La extrema unui tiv scurt se simulează variația lungimii libere pe o singură aripă. Nu este o simulare tridimensională a întregului prosop. Cazurile cu întoarceri ale firului sunt semnale de risc.

Pentru calibrare, g = W/3 − c și lungimea aripii = W/3 + c/2 + δ. Se variază c în funcție de h. Pe prosoapele centrate de 5 mm fără corecție diferența până la linia opusă este de ordinul 13–16,5 mm. Cu c = 10, erorile de ambele semne se reduc în secțiunile studiate. Deficitul este g minus poziția capătului după relaxare. Măsurarea la eliberare poate da alt rezultat. Calibrarea și evaluarea folosesc același model, fără date de test independente. Coloana initial este proiecția capătului dincolo de începutul benzii după repaus. O proiecție pozitivă nu înseamnă presiune de contact.

[serii.js](serii.js) și [sensibilitate.js](sensibilitate.js) produc 200 de calcule, incluzând variații ale frecării și cazuri cu lama retrasă. Pentru abatere maximă de lungime peste 5%, abatere locală a unui segment peste 20% sau pătrundere raportată în lamă peste 0,5 mm, rezultatul inițial este marcat instabil. Aceste limite filtrează probleme numerice severe. Sunt prea largi pentru certificarea unei cote. Din 15 cazuri refăcute la 1 ms și 48 iterații, toate trec filtrul. În [Simulari.csv](Simulari.csv) sunt păstrate și rândurile inițiale. Se aleg rezultatele evaluabile. Cele două cazuri de 1000 mm la μ = 0,45 cu deformări numerice foarte mari nu permit o concluzie de blocaj fizic. [Convergența](Convergenta.csv) compară doar h = 5, μ = 0,20, c = 10, centru, 2 ms și 24 iterații față de 1 ms și 32 iterații. Diferența maximă de 0,35 mm nu limitează eroarea fizică.

## CAD

[56 de poziții](../modules/LF38/LF_Audit_geometric.json) la corecție 10, 50 perechi de grupuri pe poziție, inclusiv patru poziții retrase de comparație. [Alte 24](../modules/LF38/Extreme_LF38.json) la corecții 8 și 14, cu ambele capete ale curselor. [24 verificări locale](../modules/LF38/Ghidaj_LF38.json) pentru cala 1,5 la pregătire și capătul din dreapta. Două poziții de întindere −6/+1 sunt verificate la W1000. Praguri din [cod](../tools/r14_coliziuni.py) de 0,01 mm la suprapunerea cutiilor pe fiecare axă și volum de peste 0,5 mm³. Nu apar interferențe peste aceste limite în perechile selectate. Nu este o baleiere continuă sau o verificare a fiecărei perechi de piese din același grup. Fixările de catalog și sudurile nu sunt modelate integral. În [Control_STEP.json](Control_STEP.json) recitirea fațetată verifică topologia discretă și volumele. Nu certifică suprafețe de prelucrare.

## Regenerare din rădăcina Git în PowerShell

Python cu numpy, trimesh și manifold3d, Node 20 și OpenSCAD. Pentru exportul STEP este necesar OCP. Pentru lagăre pregătiți fișierele conform [catalogului](../modules/Catalog/README.md).

```powershell
python -B -X utf8 proiect/R38/geometrie.py
python -B -X utf8 proiect/R38/reperare.py
node proiect/R38/textil.js
foreach ($w in 500,700,900,1000) {
  node proiect/R38/serii.js $w
  node proiect/R38/sensibilitate.js $w
  node proiect/R38/rafinare.js $w
}
python -B -X utf8 proiect/R38/rezultate.py
node proiect/R38/test_player.js
python -B -X utf8 proiect/modules/LF38/verifica_montaj_lf.py
python -B -X utf8 proiect/modules/LF38/extreme.py
python -B -X utf8 proiect/modules/LF38/ghidaj.py
python -B -X utf8 proiect/R38/export_lf.py
```
