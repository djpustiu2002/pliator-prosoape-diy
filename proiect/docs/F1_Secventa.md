> **Referință istorică.** Verifică [modificările R36](R36_Audit.md) înainte de utilizare. Pentru F2 contează [sensurile și J40](R36_Control.md).

# F1 · Transfer pe buze fixe și comandă

[Referința executabilă F1](../control/F1_secventa.py) rulează local cu `python proiect/control/F1_secventa.py`. Verifică logica de proces în scenarii sintetice. Reglajele și confirmările fizice rămân de validat pe banc.

## Secvența propusă

| Fază | Comenzi | Confirmare pentru trecerea la faza următoare |
|---|---|---|
| Pregătire | Ridică lama și așază B la poziția inițială a rețetei. | Automat din aval gata să primească, traseu liber, benzi oprite și poziția B confirmată prin encoder și opritor. |
| Transfer | Pornește A și B spre +Y. Cele două buze fixe scurtează înaintarea fără sprijin. | Prima fotocelulă de pe B confirmă marginea luată de banda B. O detecție sub rost înainte de comandarea plierii oprește ciclul. |
| Așezarea la jumătate | La a doua fotocelulă, memorează ambele encodere. Controlerul poziționează sincron ambele benzi și frânează la țintă. | Ambele benzi au parcurs distanța calculată și sunt oprite. B rămâne pe opritorul inițial. |
| Pliere | A trage spre +Y, B spre −Y. După confirmarea vitezelor și sensurilor, limba din inox coboară printre buze și împinge mijlocul prosopului în rost. | Cursa limbii și gura dintre buze sunt confirmate la poziția selectată. Limba a ajuns jos și detecția din canal confirmă capturarea pliului. |
| Ieșire | Ridică lama și continuă tragerea către 34. | Senzorul de ieșire a confirmat trecerea și s-a eliberat, fotocelula din canal e liberă și lama a revenit sus. |

Cele două transportoare merg în același sens la alimentare și în sensuri opuse la pliere. F1 folosește limba de inox pentru introducerea pliului. Electrovana F1 acționează cilindrul limbii. Jetul 39 este comandat de secvența F2. [Brevet Jensen, US5540647A, fig. 1–4](https://patents.google.com/patent/US5540647A/en#description) · [Controlul F2](../control/R31_secventa_F2.py)

## Poziția casetei B

Glisoarele păstrează cursa de cedare și pornesc de la opritorul inferior. Simularea la contact folosește poziții H21/H22 de −5/0 mm la 50 × 90 și 5/10 mm la 100 × 200, cu B la −12, respectiv +16 mm. Confirmă jocul și forța de apăsare cu un prosop pliat longitudinal din lot. [Auditul secțional](../modules/F1/Audit_ciclu_R29.json)

Poziția inițială se selectează înainte de transfer după grosimea măsurată a pachetului. Poziția −12 mm este capătul îngust al domeniului CAD −12…+16 mm și se folosește doar la o geometrie și o rețetă validate. Comanda către casetă se emite în pregătire, cu traseul liber, lama ridicată și benzile oprite.

Rezerva de deschidere pasivă este implicit **0 mm**. O rețetă cu rezervă pozitivă poate accepta deplasarea măsurată a B sub efortul textilului după începerea coborârii și în timpul evacuării. Verificarea cere o limită mecanică validată, presiunea de lucru verificată, confirmarea `relief_range_valid` și degajarea verificată pe tot domeniul rețetei. Înregistrarea mijlocului rămâne cea făcută cu B pe opritor, înainte de pliu. După deschidere, capturarea și ieșirea se confirmă prin senzori. Depășirea rezervei sau deplasarea înainte de pliere pune ciclul în defect.

## Repere de măsură și interfețe

- Fotocelula de preluare se montează după intrarea efectivă a materialului pe porțiunea antrenată a benzii B. Fotocelula de înregistrare se montează mai departe pe B, astfel încât cele două fronturi să apară separat la viteza nominală și să rămână cursă de frânare după al doilea front. Ambele trebuie să detecteze cel mai îngust pachet pliat longitudinal.
- Distanța de avans după a doua fotocelulă este `L/2 − d`, unde `L` este lungimea măsurată înainte de F1, iar `d` este distanța efectivă de transport de la linia de pliu la fotocelula de înregistrare, calibrată pentru poziția inițială B a rețetei.
- Comenzile `target_a_mm` și `target_b_mm` cer o mișcare de poziționare sincronă cu frânare. Doar reglajul de viteză se face la comenzile `velocity_*_mm_s` fără ținte. Traducerea la acționări și verificarea distanței de frânare rămân de făcut la integrare.
- Înainte să coboare lama, sensurile benzilor, diferența dintre vitezele lor și avansul de prepliere trebuie să intre în toleranțele validate. Fotocelula din canal trebuie poziționată astfel încât să confirme prinderea pliului între ramurile active. O margine lăsată în rost în timpul alimentării trebuie detectată ca abatere.
- La proba cu limba de inox, măsoară avansul fiecărei benzi de la confirmarea inversării până la contact și apoi până la confirmarea capturii. Limita offline de 12 mm se aplică până la comanda de coborâre. Limita generală de 12 s servește testării secvenței offline. Pentru integrare trebuie stabilite pe banc limitele de distanță și de timp de la comanda limbii până la captură. Măsoară-le cu marcaj la mijloc pe 50 × 90 cm și 100 × 200 cm. Dacă poziția de jos sau captura lipsește, referința rămâne în faza de inserție până la expirarea timpului de probă și înregistrează defectul.
- `admit_f1` rezervă primirea de către transportorul 34 la pornire. `receiver_ready` rămâne confirmarea disponibilității traseului. La rețetele cu F2, controlul sincronizează predarea, oprește benzile la reper și permite inversarea 34 numai după confirmarea că acționarea F1 poate ceda. Pentru punerea în funcțiune, confirmarea trebuie susținută de comportarea măsurată a acționării și de timpul real de oprire. [Programul etajului inferior](../control/R31_secventa_F2.py)
- La defect se oprește secvența și rămâne memorată cauza. Rearmarea cere traseu liber, benzi oprite, lamă ridicată și confirmări valide. Comanda de proces se testează separat de protecțiile și oprirea de siguranță ale utilajului.

În testarea sintetică, un reper ipotetic `d = 175 mm` produce avansuri de 275, 525, 725 și 825 mm pentru lungimile de 900, 1.400, 1.800 și 2.000 mm. Aceste valori demonstrează calculul, iar montarea se cotează după distanțele măsurate și frânarea disponibilă. Probele acoperă B fix, o rezervă pasivă simulată de 4 mm, deschiderea prematură și depășirea rezervei.
