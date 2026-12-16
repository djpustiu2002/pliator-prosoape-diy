# ATF-01 / R39-C — Audit consolidat de documentație industrială, brevete, CAD și transfer tehnologic

**Data:** 16.12.2026 · **Destinatar:** Codex / ingineria Rotex Clean  
**Statut:** decizie de arhitectură LF-AIR20 și audit de soluții; **NU este o eliberare pentru fabricație**.  
**Bază internă:** [README R39-C](README.md), [README proiect](../../README.md), [comparație](Comparatie.md), [Jensen](Jensen.md), [service Girbau](Service_Girbau.md), [service online](Service_online.md), [tracțiune](tractiune/Schiuri.md), [flexie](tractiune/Flexie.md), [acționare](Actionare.md), [role](Role.md), [riscuri atelier](atelier/Control.csv).

> **Supliment prioritar de documentație (16.12.2026):** [repere dimensionale și desene industriale LF-AIR20](REPERE_LF_AIR20_INDUSTRIALE_2026-12-16.md) și [registru de cote CSV](REPERE_LF_AIR20_COTE.csv). Chicago Air Chicago Express (4 bare OEM, manual aliniere), Foltex AT230 (cote șabloane, aer pulsat), Electrolux SN14945 și brevete US/CN. Separă cotele verificate de parametrii proiectului; nu prelua automat dimensiuni/înălțimi ale altor utilaje.

## DECIZIE ACTIVĂ — 16.12.2026: LF pneumatic cu patru profile fixe 20×20 mm (LF-AIR20)

**Decizie explicită a utilizatorului, ulterioară R39-C:** reproiectează longitudinalul pentru ambele formate prioritare (500×900 și 700×1400 mm, frotir 500–600 g/m²) prin jeturi de aer, nu cu lame. R39-C, Jensen cu lame și celelalte arhitecturi rămân documentație de comparație, nu sarcini de reconstruit înainte de această variantă. F1/F2 rămân în backlog pentru integrare după calificarea LF; păstrează deciziile tehnice despre ele din auditul funcțional. Nu se autorizează fabricația sau achiziția pe baza acestui studiu.

### A. Arhitectura decisă
- Masă plană cu benzi longitudinale fixe pe lățimea utilă, inclusiv sub șabloane și sub aripi; fără benzi care se deplasează lateral, fără rampe laterale portante mari, fără lame longitudinale / patine / actuatoare / mecanisme de revenire. Păstrează pe cât posibil un singur motor pentru alimentare și LF, cu traseu continuu și viteze periferice corelate. Oprire controlată la pliu inițial; optimizarea plierii din mers numai după probe.
- Patru distribuitoare longitudinale FIXE, profile pătrate 20×20 mm exterior (preferință constructivă inox neted, material, grosime și calificare ca element pneumatic de stabilit), două pe fiecare latură, la pozițiile pentru format mic și mare. Doar perechea corespunzătoare rețetei este alimentată; două impulsuri separate stânga/dreapta, nicidecum simultane. Nicio ridicare activă a profilelor. Alimentare unică la mijlocul lungimii fiecărui profil, de jos sau din lateral într-o zonă liberă, debit împărțit spre cele două capete etanșe. Prinderi demontabile fără piese proeminente în calea textilului. Patru supape independente; eventual zonare pneumatică numai dacă măsurarea o cere.
- Fața superioară a fiecărui profil aproximativ la nivelul feței superioare a șablonului relevant, NU la +50 mm arbitrar; înălțimea rezultă din geometria șablonului și a tivului. Orificii pe zona superioară/interioară care chiar injectează aer sub aripa textilă, orientate spre centru și ușor în sus; 15–25° este interval de încercare, nu cotă de găurire. Capetele de intrare și ieșire netezite/racordate progresiv cu piese fără muchii/praguri. Nu închide zona duzelor sub o rampă. Evită agățarea frotirului în bavuri, cordoane, capete, racord și găuri. Verifică dacă direcția jetului rămâne corectă când materialul se sprijină pe profil.
- Două șabloane superioare subțiri, libere în aval, cu poziții confirmate pentru cele două formate; reglaj simetric existent adaptat numai dacă e necesar. Pe durata plierii sunt fixe. Nu se schimbă poziția fără zonă liberă. Un grilaj superior permeabil la aer sau dispozitiv de retenție a primei aripi se introduce numai dacă testul arată ridicare/desfacere, fără blocarea extragerii. Nu adăuga prese sau alte actuatoare preventiv.

### B. Audit geometric P0 — conflict între cele patru profile și benzile fixe
- Pentru pliu ideal în trei părți egale, la W500 axele pliurilor ar fi X=±83,33 mm față de centrul longitudinal, iar la W700 X=±116,67 mm; diferența de 33,33 mm pe fiecare latură. Acestea sunt axe teoretice de pliere, NU axe ale țevilor. Pozițiile reale ale duzelor vor avea offset exterior către aripă optimizat din secțiuni și probe. Folosește rețetele și dimensiunea finală cerută (nu presupune W/3 dacă se dorește altă suprapunere).
- Dacă offsetul este identic pentru cele două formate, profilele de 20 mm lasă doar ~13,33 mm între ele. O bandă existentă de 51 mm nu încape în acel rost; nici o bandă nominală de 13 mm nu are automat joc suficient la urmărire. Reproiectează distribuția benzilor fixe pe lățime, inclusiv rolele, distanțierele, ghidajele și întinzătoarele; nu obliga montarea unei benzi între cele două profile dacă susținerea poate fi validată altfel. Nu conserva mecanic cele șase benzi vechi doar pentru că existau. Optimizează pozițiile și lățimile pe ambele formate și verifică deplasarea axială la tensionare.
- La W700 profilele W500 nealimentate pot fi sub zona centrală, sub șablon sau pe linia pliului: riscul principal este să ridice prosopul din contactul cu benzile centrale, să împiedice trecerea pe sub șablon ori să formeze o cută nedorită. La W500 verifică intrarea excentrică și eventualul contact cu profilele exterioare W700 nealimentate. Modelează secțiuni pentru fiecare profil activ/inactiv, + toleranțe și tiv măsurat. În caz de imposibilitate, testează offset diferențiat, distribuție alternată a benzilor, înălțimi fixe adaptate și/sau două zone longitudinale succesive; acestea sunt alternative documentate doar după ce configurația de bază a fost testată, nu revenire automată la profile mobile/lame. Nu masca o incompatibilitate cu o simulare textilă rigidă.
- Verifică gabaritul de montaj al racordului median sub masă, între retururile benzilor, traverse, tamburi și cadrul existent; verifică schimbarea de bandă, curățarea scamelor, demontarea profilelor, accesul la fitting și capete. Profilul pătrat are avantajul prinderii simple și al orientării fixe a duzelor, dar muchiile trebuie să fie rotunjite/netezite.

### C. Alimentare centrală și distribuție aer — calcul preliminar, nu dimensionare finală
Alimentarea mediană este o alegere bună: două ramuri cu lungime aproximativ L/2 și debit aproximativ Q/2, cu pierderi mai mici și simetrie potențială față de alimentarea dintr-un capăt. **Nu garantează uniformitatea**: racordul, jetul la intrare, scurgerea axială variabilă, presiunea tranzitorie, perforațiile acoperite de material și scamele pot modifica debitul. Modelul trebuie să compare alimentarea centrală și unilaterală folosind aceleași valori; validează presiunea/debitul la mijloc și spre ambele capete în timpul impulsului, nu doar static.
- Exemplu de geometrie: 20×20 exterior cu perete ipotetic 1,5 mm -> interior 17×17, A≈289 mm² (neglijând razele colțurilor). Pentru L=1.400 mm, volum aproximativ 0,405 L; lungimea activă trebuie dedusă din lungimea reală, toleranțe, oprire, tiv și racorduri, nu înghețată la exact 900/1.400 mm. Profilele pentru formatul mic pot fi mai scurte. Testează lungimi active adecvate și eventual zonarea numai dacă e justificată.
- Exemplu de sensibilitate **fără prescripție de găurire**: 36 orificii egale Ø1,0 / Ø1,5 / Ø2,0 mm ar însuma ~28,3 / 63,6 / 113,1 mm², adică ~14,1 / 31,8 / 56,5 mm² pe ramură. Compară cu aria de curgere reală a racordului, supapei și furtunului. Un port/filet nominal sau diametru exterior de furtun nu indică aria efectivă. Debitul variază cu pătratul diametrului: mărirea de la 1 la 2 mm înseamnă de patru ori aria și, la aceeași presiune locală și regim, aproximativ de patru ori debitul.
- Model de ordin de mărime: aer ideal la 20°C, presiune locală ipotetică 4 bar absolut, descărcare la atmosferă, Cd ipotetic 0,7; în regim strangulat, ~33 L/min aer liber la 20°C și 1 atm pe mm² de orificiu. Cele trei arii de mai sus ar cere circa 0,93 / 2,10 / 3,73 m³/min pe O SINGURĂ bară dacă presiunea se menține. Un impuls ipotetic de 0,3 s ar consuma ~4,7 / 10,5 / 18,7 L aer liber, plus umplerea distribuitorului dacă este depresurizat. Acestea sunt exemple ideale de sensibilitate, nu setări, debit real, presiune recomandată sau consum măsurat. Folosește presiune absolută în model; distinge debitul instantaneu de media pe ciclu, condițiile de referință Nl/min și FAD-ul compresorului. Referință ecuație curgere compresibilă: https://www.nasa.gov/aeronautics/aeronautics-stem/bga/mass-flow-choking/ .
- Dimensionează din măsurătoare și calcul: număr/pas/diametru/poziție duze, pierderea de presiune pe fiecare ramură, secțiunea racordului central, debit nominal/comportament supapă (date ISO 6358 sau curbe furnizor), furtunuri, regulator, filtru, eventual rezervor tampon certificat, capacitate și ciclu de lucru compresor. Nu presupune că 20 mm exterior asigură singur debitul și nu încerca să compensezi lipsa debitului prin creșterea necontrolată a presiunii. Un rezervor improvizat din profil nu este acceptat. Verifică rezistența la presiune a fețelor plane, colțurilor, orificiilor, sudurilor și capacelor, oboseală la impulsuri și etanșeitatea, conform evaluării de risc și cerințelor aplicabile; folosește componente certificate acolo unde este necesar. Dacă profil comercial necalificat nu poate fi justificat, păstrează forma/montajul de 20×20 ca țintă și propune un distribuitor calificat sau presiune de lucru validată. Nicio probă sub presiune fără procedură sigură, protecție, limitare de presiune, izolare/depresurizare și verificare de specialist.
- Propune măsurarea uniformității jeturilor (presiune dinamică și debit/forță pe puncte repetabile) la capete și mijloc, cu și fără textile. Prag inițial de studiu: variație a debitului/forței între poziții ≤±10% față de media la aceeași rețetă, de confirmat după corelarea cu pliu. Dacă distribuția nu e bună, optimizează restricțiile/duzele și pierderile înainte de a mări presiunea sau a multiplica racordurile. Monitorizează zgomot, condens, scame, uzură și consum de aer.

### D. Secvență și validare
1. Selectare rețetă W500/W700 (lungime, lățime, toleranță de centrare). Confirmare poziție șabloane, disponibilitate F1, presiune stabilă și stare sigură. Dacă se amestecă formatele, schimbă șabloanele numai când zona este liberă; cele patru profile și benzile NU se mișcă. Inițial, operare pe loturi este acceptabilă dacă schimbarea automată e încă nevalidată.
2. Alimentare și poziționare cu encoder + senzori; verifică front/coadă în câmpul de pliere și oprirea benzilor, fără pierderea aderenței. Activează doar bara stângă selectată; pulsează și lasă materialul să se așeze, apoi bara dreaptă selectată. Timpul impulsului/pauzei se califică experimental. Nu deduce captura din simpla deschidere a electrovalvei; confirmă rezultatul la prototip prin cameră/senzor adecvat și criteriu măsurabil. Nu activa bara nepotrivită; nici două bare simultan în versiunea inițială.
3. Ambele supape închise; confirmă pachetul liber, repornire lină și ieșire din capetele libere ale șabloanelor; transfer F1 după calificare. Interblocare în caz de format incert, presiune insuficientă, blocaj, lipsă confirmare sau pierdere energie; prevenire repornire neintenționată. Evită suflarea celui de-al doilea prosop care se află încă în câmpul precedent. Optimizarea din mers/opririlor următoare e ulterioară.
4. Probe întâi pe o secțiune reprezentativă cu toate cele patru profile, banda reală, ghidaj, tiv, apoi pe lungimea utilă integrală și ambele formate; verifică inclusiv al doilea jet care poate desfăcea primul pliu. Măsoară centrare (0, ±3, ±10, ±20 mm și rotire), forțe de tragere, presiune/debit în impuls, video stânga/dreapta, poziții margini, suprapunere, dimensiune pliată, timp ciclu și consum aer. Mase nominale (fără variația umezelii/tivului): 0,225–0,270 kg și 0,490–0,588 kg; folosește eșantioane reale spălate. Testează frecarea și tracțiunea cu toate profilele montate și jet oprit/pornit. R39-C vechi nu are rezultate transferabile automat.
5. Criterii preliminare: fără agățare, pierdere tracțiune, ridicare a centrului, pliu nedorit, desfacere primă aripă sau blocare la extragere; limitele de calitate ale pachetului stabilite din rețetele aprobate. Înregistrează rata de reușită și defectele, nu declara industrial validat înainte de testele de repetabilitate și anduranță. Formatele 900×1800 și 1000×2000 rămân analiză viitoare, nu promite compatibilitate cu numai patru bare dimensionate pentru primele două.
6. Livrează revizie CAD nouă parametrizată, păstrează R39-C intact; secțiuni frontale și longitudinale cu fiecare format, toate profilele active/inactive, benzi, șabloane, racorduri și anvelopă textil. Verifică geometria reală și componente comerciale 1:1, BOM diferențial (eliminate lame, cilindri LF, patine, suporturi speciale; adăugate bare fixe, valve, racorduri și ghidaje conforme), schema pneumatică, model de debit și secvența PLC, plan probe, registru de riscuri și cost comparativ. Arată ce e dovedit și ce e NEVALIDAT. Nu genera desene de debitare aprobate până la calificarea critică LF.

### E. Documentarea industrială de referință pentru noua variantă
- [US5556360A – High production folder construction](https://patents.google.com/patent/US5556360A/en): bare de aer opuse, situate sub aripi; suflare secvențială peste ghidaje, reglajul distanței barelor și șabloanelor, control din senzori, oprire minimă. Fig. 5–6 pentru secțiune și relația bară/ghidaj. Nu demonstrează profilul pătrat fix cu două poziții sau alimentarea centrală propusă.
- [US5300007A – Folder construction](https://patents.google.com/patent/US5300007A/en): grilaj superior permeabil pentru limitarea ridicării și ghidarea aripii; verifică fig. 11–14 și efectul asupra pachetului.
- [Texfinity t.Towel, broșură p.3](https://www.texfinity.com/media/dragdrop/2015_04_23/t.Towel%20folder%20English.pdf#page=3): pliu primar cu aer pulsatoriu peste șabloane, două pliuri transversale cu inversarea benzilor și jet; confirmă principiul industrial, nu cote ale ATF.
- [Electrolux 1.3 SN14945](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN14945_GBFR.pdf): verifică mecanismul de suflare, reglaje și secvențe. [B&C PF manual](https://bandctech.com/Manuals/PF-Commercial-Small-Piece-Folder-Manual.pdf) pentru rețete, role, F1/F2; [Yamamoto FT12B manual](https://www.onomichi-yamamoto.co.jp/file/manual_dl?file=FT12B_J_Installation_Operation+and+Maintenance+Instructions_1.0.7.pdf&pk=532), [portal CAD](https://www.onomichi-yamamoto.co.jp/download/manual/), [DXF FT12B](https://www.onomichi-yamamoto.co.jp/file/manual_dl?file=FT12B.dxf&pk=217) (DXF neinspectat, nu proiect de execuție confirmat).
- [HJ Weir piese/service](https://www.weirlaundry.co.uk/spares-and-servicing/), [Automa 1982 US4573959A](https://patents.google.com/patent/US4573959A/en) pentru cercetare istorică și comparație. Dosarul de surse anterior, inclusiv Jensen, Electrolux/VEGA, Girbau, CLM, Baiqiang/Sea Lion, OLMA, B&C, Yamamoto, CAD China, imagini, coduri și piste de transfer, rămâne integral. Reconstrucția Jensen din cataloage este cercetare comparativă, nu condiție de blocare a implementării LF-AIR20. Respectă licențele și nu substitui cote estimate celor confirmate.

**Limite:** aceasta este o decizie de arhitectură și un audit de fezabilitate preliminar; nici simularea CAD nouă, nici dimensionarea finală pneumatică, nici probele fizice nu au fost efectuate.

---

> **Arhivă tehnică păstrată:** secțiunile 0–8 de mai jos păstrează cercetarea externă și măsurătorile R39-C de dinaintea deciziei. Instrucțiunile vechi despre preferința lamelor, cursa, sprijinul lateral antrenat sau cumpărarea unui model nu prevalează asupra deciziei LF-AIR20. Nu pierde referințele originale.

## 0. Cum se utilizează dosarul

Acest audit consolidează cercetarea externă din conversațiile din 16 decembrie 2026 și o corelează cu README-ul R39-C citit din GitHub la momentul publicării. Nu reprezintă un audit geometric nou al tuturor fișierelor CAD. Paginile și valorile extrase în conversațiile anterioare sunt indicii de lucru, nu valori reverificate independent, una câte una, la această publicare. Pentru fiecare valoare folosită în proiect, Codex trebuie să consulte desenul original, legenda, ediția, numărul de serie și unitățile, să citeze pagina și să consemneze dacă a verificat-o vizual.

**Clasificare:**
- **M** = manual de service / catalog piese / desen de montaj (preferat pentru dimensiuni și componente).
- **P** = brevet public, bun pentru cinematică și principiu, nu automat desen la scară.
- **C** = model CAD listat; geometria, conținutul arhivei, licența și posibilitatea descărcării trebuie verificate.
- **B** = broșură, fotografii, video ori ofertă comercială, utile pentru configurație, nu pentru cote de fabricație.
- **T** = pistă de transfer/licențiere/comercializare, nu dovadă că există proiectul de execuție la vânzare.
- **H** = ipoteză inginerească pentru ATF-01; necesită validare.

Linkurile externe sunt centralizate din cercetarea anterioară; unele necesită cont, abonament ori acces regional. Nu s-au achiziționat arhive, nu s-a obținut proiectul industrial complet și nu s-au descărcat toate fișierele CAD. Imaginile de mai jos sunt linkuri către planșe publice originale (pot să nu se încarce inline); nu sunt capturi reconstituite. Nu redistribuim arhive sau manuale comerciale cu drepturi neclarificate. Pentru utilizarea comercială, verificare licență și libertate de operare, inclusiv brevete active în jurisdicțiile relevante.

## 1. Rezumat executiv istoric — anterior deciziei LF-AIR20

Cea mai mare valoare practică nu este încă un brevet generic, ci convergența între:
1. **Jensen Butterfly / Tematic / ALPHA T5:** lame longitudinale culisante, șabloane reglabile, sprijin lateral antrenat; cataloage de piese cu cilindri, axe, curele și repere.
2. **Electrolux / VEGA Multifold:** manuale cu cote de montaj, fotografii reale, piese, trasee de transport și reglajul șabloanelor.
3. **Girbau FT-MAXI / FTQ:** desene explodate și fotografii ale lamelor/rolelor, relevant pentru service și toleranțe.
4. **CLM Chuandao / Texfinity:** brevet CN216445675U, lame independente pe ghidaje, acționări sub masă; documentație foarte bună pentru alternativa electrică.
5. **Baiqiang MJ18A/MJ18D, Sea Lion:** mecanisme de reglare simetrică prin biele sau curele; brevete care descriu modulele separat.
6. **B&C PF-1/PF-3:** trasee de benzi, fotografii transmisii și lista dimensională; sursă pentru eventualul F1/F2.
7. **Yamamoto FT10BT/FT12B:** acționări electrice ale lamelor, scheme de control și detalii de montaj; DXF de instalare/ansamblu, de verificat.
8. **OLMA:** reglarea șabloanelor, ghidarea și tensionarea benzilor, desene de layout.
9. **CAD public pentru ultima stație a unui pliator de cearșafuri:** de inspectat ca referință F2, nu ca mașină completă.

**Decizie istorică (depășită pentru LF):** această comparație surse rămâne utilă; arhitectura activă de studiu este LF-AIR20 din secțiunea de mai sus. Nu se autorizează fabricația.

## 2. Starea CAD de bază în repository (R39-C, istoric pentru noul LF)

Conform [README R39-C](README.md), nu mai există role presoare longitudinale, benzi laterale repoziționate sau rampe lungi în soluția activă. Alimentatorul R17 are benzi proprii; LF are șase benzi de 51 mm pe tamburi comuni, racorduri scurte de 240 mm, două lame portante și șabloane libere la ieșire. La schimbarea formatului, racordurile sunt deplasate în gol; în timpul pliului rămân fixe. Benzile se opresc la pliere; prima lamă trebuie să elibereze tivul și să revină integral înaintea celei de-a doua. Nu porni evacuarea înainte de eliberarea ambelor lame.

| Format (cm) | Deschidere la h=5 mm | Cursa unei lame | μ minim comun de studiu |
|---|---:|---:|---:|
| 50×90 | 156,67 mm | 188,67 mm | 0,615 |
| 70×140 | 223,33 mm | 255,33 mm | 0,574 |
| 90×180 | 290,00 mm | 322,00 mm | 0,561 |
| 100×200 | 323,33 mm | 355,33 mm | 0,550 |

Cotele sunt interne R39-C, nu cote Jensen. La h=5 mm, fețele lamelor sunt +27/+32 mm față de benzi. Modelul de tracțiune presupune 250 mm așezați inițial, coada susținută ideal, accelerație 0,08 m/s², rezistență reziduală 0,10 N, μ pe lame 0,20 și sub șablon 0,10, transfer util 75%, rezervă 1,30. La μ=0,70 rezerva minimă W500 este +0,086 N; la 0,55 este −0,065 N. La μ alimentare 0,40 și μ LF 0,70 toate formatele pierd rezerva. Nu interpreta aceste cifre drept măsurători.

Simularea transversală internă: 72/72 aripi la centru sau ±3 mm au îndeplinit criteriile de studiu; 0/48 la ±20 mm. Ipotezele de centru fix și prima aripă imobilă după depunere trebuie încercate fizic. Auditul CAD la poziții discrete nu demonstrează lipsa coliziunilor pe întreaga traiectorie. Ajustajele, cablajul și protecțiile rămân deschise.

**Interpretare:** tracțiunea, depunerea tivului și centrarea sunt blocajele reale, nu simpla alegere a cilindrului. În proiectul comercial de referință, transportul lateral activ poate rezolva o problemă pe care lama portantă pasivă R39-C o lasă deschisă.

## 3. Documente de referință industrială — catalog păstrat; prioritizare conform LF-AIR20

### 3.1 Jensen: familia Butterfly / Tematic / ALPHA

| Document / acces | Ce trebuie extras |
|---|---|
| [P – EP0505318B1](https://patents.google.com/patent/EP0505318B1/en) | Transportor central și două transportoare laterale supraînălțate, șabloane, lame culisante, reglajul poziției inițiale; avertisment despre deplasarea transversală repetată a benzilor. |
| [P – EP1295982A1](https://patents.google.com/patent/EP1295982A1/en) | Familia TEMATIC Plus, mecanism și referințe către brevete conexe. |
| [M – ALPHA T5, 6F0373, 373 pagini](https://pt.scribd.com/document/1102321362/T5-MANUAL-6F0373-PT-pdf) | Capitol VIII, 4–6 (LF), 21–22 (transmisii); catalog piese Tematic Pro, scheme pneumatice/electrice. Verifică numerele de pagini imprimate vs vizualizator. |
| [M – Butterfly Fox M6D0459, 433 pagini](https://www.scribd.com/document/680000315/6D0459-FOX-MANUAL) | 254–257 principiu; 344–383 service/configurare; 415 role; 418–421 LF, capete șabloane și sincronizare; 428–433 stivuire/benzi/piese. |
| [B/M – Tematic Plus, generația 2002](https://manualzz.com/doc/25467930/jensen-tematic-plus--tematic-uniform-plus-maquinaria-de-l...) | Lame cu translație orizontală, întinderea prosoapelor uzate; transfer reversibil. URL din cercetare, poate necesita căutarea titlului dacă e trunchiat. |
| [B – Concorde TF, PDF](https://www.jensen-group.com/fileadmin/user_upload/Images_from_Figma/Products/Hospitality/Concorde_TF/Jenfold_Concorde_TF_EN.pdf) | Alternativă: clapete pivotante și aspirație, pliere din mers. |
| [P – EP0612879A1](https://patents.google.com/patent/EP0612879A1/en) | Reglarea canalelor și transportoare. |
| [P – US6915929B2](https://patents.google.com/patent/US6915929B2/en) | Canal reglabil, acces pentru deblocare; intervalul 15–50 mm raportat anterior trebuie verificat. |
| [B – ALPHA by JENSEN](https://www.alpha-by-jensen.com/) | Familia economică și distribuitori. |
| [B – Jensen despre producția din Xuzhou](https://www.jensen-group.com/nl/news/news-detail/engineered-in-europe-perfected-in-china-and-admired-at-texcare-asia) | Legătura oficială dintre ALPHA și Jensen; nu presupune identitate CAD între modele. |
| [B – Butterfly Classic / portal](https://www.jensen-group.com/de/north-america/butterfly-classic) | Configurații și acces documentație producător. |
| [M/T – catalog distribuitor Laundryplace](https://www.laundryplace.online/en/Spareparts/Machines/Ironer/Folding-machines/) | Piese Butterfly/Tematic/Fox, Image MTF etc. |

**Imagini originale din EP0505318B1 (linkuri directe):**

[Fig. 1 – ansamblu](https://patentimages.storage.googleapis.com/eb/3b/47/3e2c12246daa94/imgf0001.png) · [Fig. 2](https://patentimages.storage.googleapis.com/46/55/df/259fd692dab374/imgf0002.png) · [Fig. 3](https://patentimages.storage.googleapis.com/c7/9f/b3/98f6577ed2e1e9/imgf0003.png) · [Fig. 4](https://patentimages.storage.googleapis.com/fc/f3/ea/bbf7dac10ea561/imgf0004.png)

![Jensen EP0505318B1 figura 1, desen original](https://patentimages.storage.googleapis.com/eb/3b/47/3e2c12246daa94/imgf0001.png)

![Jensen EP0505318B1 figura 2, desen original](https://patentimages.storage.googleapis.com/46/55/df/259fd692dab374/imgf0002.png)

![Jensen EP0505318B1 figura 3, desen original](https://patentimages.storage.googleapis.com/c7/9f/b3/98f6577ed2e1e9/imgf0003.png)

![Jensen EP0505318B1 figura 4, desen original](https://patentimages.storage.googleapis.com/fc/f3/ea/bbf7dac10ea561/imgf0004.png)

Repere de verificat în brevet: 6 transport central, 7/8 lateral, 9/10 șabloane, 11/12 lame, 20 motor, 21 șurub, 22a/b filete opuse. Extrage poziția transversală a transportului lateral, fața lamei și ordinea transferului; verifică dacă transportoarele laterale se repoziționează rar și reglajul lamelor este independent.

**Piese de verificat în manualul ALPHA T5 / Tematic Pro, nu BOM ATF-01:**

| Reper | Specificație raportată | Cod |
|---|---|---|
| Cilindru principal | Ø32 × 360 mm | 5030658 |
| Cilindri reglaj | Ø25 × 5 / 10 / 20 / 40 / 80 mm | 5030664 / 5030665 / 5030666 / 5030667 / 5030671 |
| Curea dințată | HTD 5M L2395 | 71210850 |
| Curea șabloane | HTD 5M L1181 | 5100054 |
| Ax călit | Ø30 × 1205 mm | 426C2630 |
| Rolă | Ø51 × 2 × 1200 mm | CN5080039 |
| Șablon | 60 × 2175 mm | 426C2570 |
| Bucșă liniară | Ø20 mm | 5010096 |
| Ghidaj special / placă plastic M5 | — | 406C0420 / 406C0460 |

[Reper comercial cilindru 32×360](https://tingue.com/products/air-cylinder-32-360-rndc).

Alte valori raportate în capitolul VIII 21–22: benzi 48×4490, 150×6070, 150×4780, 48×2375 mm; fulii Ø19/52,5, Ø19/51,5, Ø24/50,2×45. Identifică exact modulul și sensul cotelor.

**Butterfly Fox, cap. 13.2.5:**

| Cod | Reper |
|---|---|
| 426D3930 / 426D0960 | Lamă dreapta / stânga |
| 406D7810 / 406D7800 | Șablon intrare / ieșire |
| 406D1650 | Patină POM |
| 5100152 | Curea dințată |
| 409B0020 | Fulie de tensionare |
| 5098637 / 5098638 | Carcase lagăr |

Reglajul separat al intrării și ieșirii prin cilindri scurți de curse diferite este o pistă pentru compensarea geometriei, nu o cerință de copiat. Verifică dacă sunt montaje în serie/opus sau mecanisme distincte. Nu însuma cursele până nu este confirmată schema pneumatică.

### 3.2 Electrolux / VEGA Multifold — cote de montaj, imagini și catalog

| Document | Pagini / utilitate |
|---|---|
| [M – Towel Folder 1.3, SN14945](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN14945_GBFR.pdf) | [34 LF](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN14945_GBFR.pdf#page=34), [35 reglaj](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN14945_GBFR.pdf#page=35), [122 cartuș VEGA](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN14945_GBFR.pdf#page=122). |
| [M – 1.3 SUPER SN13587](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN13587_GBFR.pdf) | [38 desen 23002051_1](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN13587_GBFR.pdf#page=38), [102 LF](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN13587_GBFR.pdf#page=102), [103 transmisie](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN13587_GBFR.pdf#page=103), [104 fotografie și piese](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN13587_GBFR.pdf#page=104), [107 transversal](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN13587_GBFR.pdf#page=107). |
| [M – 1.1 SN11855](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.1_SN11855_GBNL.pdf#page=126) | Generație veche, desen ansamblu. |
| [C – TowelFolder1_1.dwg](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/CAD/TowelFolder1_1.dwg?version=1788425479) | DWG original listat; conținut neinspectat, probabil layout. |
| [C – CAD/BIM 1.1](https://www.electroluxprofessional.com/la/pd/l%C3%ADnea-de-planchado/plegado-de-toallas/Towel-folder-1.1/) / [CAD/BIM 1.3](https://www.electroluxprofessional.com/la/pd/l%C3%ADnea-de-planchado/plegado-de-toallas/Towel-folder-1.3/) | Patru fișiere CAD/BIM la 1.3; inspectează geometria interioară, nu confunda BIM cu producție. |
| [B – VEGA Multifold S](https://www.vegasystems-group.com/product/vega-multifold-s/) | Producător și configurație. |
| [M – VEGA MTF-4S-NL-C8-V0100](https://www.scribd.com/document/667294016/Vega-MTF-4S-NL-C8-V0100) | Catalog de piese suplimentar, acces neconfirmat. |

Date preliminare de transcris din planșele originale:
- Desen 23002051_1, p.38: 175±1 mm distanță minimă șabloane, cote de montaj 588±2 și 125±2 mm, joc inițial aprox. 2 mm. Nu aplica în LF39C fără identificarea reperelor.
- p.104: 2× cilindru special Ø40×400; câte 1× Ø40×50, Ø40×25, Ø40×100; 6× axe Ø25×1231; 25× lagăre KGHK-25; 11× role Ø51, IL 898 mm; flanșă cilindri opuși și bloc special. Verifică varianta mașinii, IL și codurile exacte.
- p.107: motor 0,25 kW/680 rpm; role Ø51×963 cu fulie; fulii Ø60; cilindru Ø25×50; lagăr GIKR10-PW; curea 40×1900.
- SN14945 p.34–35: reglaj simetric, arbore de sincronizare, repoziționare benzi și duze la schimbarea programului; jeturi pulsatorii. Numărul de trepte raportat anterior: 40; verifică.

Cartușul VEGA MULTIFOLD / Electrolux SN14945 (p.122) este o dovadă a relației OEM pentru documentul respectiv, nu dovadă că toate generațiile sunt identice.

### 3.3 Girbau FT-MAXI / FTQ

[M – FT-M1211A, 96 pagini](https://www.manualslib.com/manual/1026436/Giabau-Ft-Maxi.html)

| Pagina în vizualizator | Ansamblu |
|---:|---|
| [43](https://www.manualslib.com/manual/1026436/Giabau-Ft-Maxi.html?page=43) | Benzi alimentare |
| [49](https://www.manualslib.com/manual/1026436/Giabau-Ft-Maxi.html?page=49) | Cadru |
| [51](https://www.manualslib.com/manual/1026436/Giabau-Ft-Maxi.html?page=51) | Masă de pliere |
| [53](https://www.manualslib.com/manual/1026436/Giabau-Ft-Maxi.html?page=53) | Masă centrală |
| [55](https://www.manualslib.com/manual/1026436/Giabau-Ft-Maxi.html?page=55) | Șabloane 4M05975 |
| [59](https://www.manualslib.com/manual/1026436/Giabau-Ft-Maxi.html?page=59) | Ghidaje benzi 4M05954 |
| [61](https://www.manualslib.com/manual/1026436/Giabau-Ft-Maxi.html?page=61) | Modul transversal |
| [65](https://www.manualslib.com/manual/1026436/Giabau-Ft-Maxi.html?page=65) | Benzi transversale |
| [67](https://www.manualslib.com/manual/1026436/Giabau-Ft-Maxi.html?page=67) | Conducte aer |
| [69](https://www.manualslib.com/manual/1026436/Giabau-Ft-Maxi.html?page=69) | Transmisie/motor |
| [71](https://www.manualslib.com/manual/1026436/Giabau-Ft-Maxi.html?page=71) | Transmisie intermodule |

Ax de ghidare raportat Ø25×1394, bucșe Ø25/35×40, masă 4M05616. Verifică legenda înainte de BOM. [B – FT series, fotografii mecanisme p.5](https://www.girbau.com/wp-content/uploads/2025/12/FT-series_Brochure_EN.pdf#page=5): lame electrice, masă perforată, role/arcuri în zona presării, mecanism transversal. Varianta FTQ nu trebuie confundată cu FT-MAXI.

### 3.4 CLM Chuandao / Texfinity — alternativă longitudinală electrică

**[P – CN216445675U](https://patents.google.com/patent/CN216445675U/zh)** · [PDF integral](https://patentimages.storage.googleapis.com/83/aa/0b/1aca5a8dc17236/CN216445675U.pdf)

| Planșă | Link la imaginea originală în PDF |
|---|---|
| 1 – mecanism LF, ghidaje și transmisii | [p.9](https://patentimages.storage.googleapis.com/83/aa/0b/1aca5a8dc17236/CN216445675U.pdf#page=9) |
| 2 – mașină completă | [p.10](https://patentimages.storage.googleapis.com/83/aa/0b/1aca5a8dc17236/CN216445675U.pdf#page=10) |
| 3 – secțiune alimentare | [p.11](https://patentimages.storage.googleapis.com/83/aa/0b/1aca5a8dc17236/CN216445675U.pdf#page=11) |
| 4 – inițial | [p.12](https://patentimages.storage.googleapis.com/83/aa/0b/1aca5a8dc17236/CN216445675U.pdf#page=12) |
| 5 – primul pliu | [p.13](https://patentimages.storage.googleapis.com/83/aa/0b/1aca5a8dc17236/CN216445675U.pdf#page=13) |
| 6 – al doilea pliu | [p.14](https://patentimages.storage.googleapis.com/83/aa/0b/1aca5a8dc17236/CN216445675U.pdf#page=14) |

Două acționări independente, curele dințate, axe de ghidare, lame tip cadru și mecanisme sub transportor. Verifică alternativa pneumatică menționată în text. Comparație de făcut: masă mobilă, lungimea curelei, rigiditatea lamelor, prevenirea răsucirii, recuperarea la pană de curent și la blocare. Nu presupune că este identic cu MZD-2300.

- [B – CLM integral cu lame](https://www.chuandao.com/en/Products/Ironing_Line_Series/Foler_Series/110.html), [S.towel B](https://www.clmtexfinity.com/products/s-towel-b).
- [B – parteneriatul Texfinity–CLM](https://www.texfinity.com/EN/corporate/news/texfinity_announces_a_joint_venture_with_chinese_clm).
- [B – model MZD-2300Q](https://www.chinax.com/teruish-com/pz635834d-texfinity-towel-folder-mzd-2300q.html), [Permak MZD2300](https://www.permak.com.tr/en/products/feeding-and-folding/permak-mzd2300-towel-folder), [distribuitor Vietnam](https://aat.com.vn/sp/towel-folding-machine-may-xep-khan-tu-dong-clm-texfinity.html).
- [M – catalog public piese Texfinity](https://www.texfinity.com/EN/spare_parts_shop/spare_parts_database/by_machine/towel_folders), [benzi](https://www.texfinity.com/EN/spare_parts_shop/spare_parts_database/belts).
- [T – portal piese CLM / WeChat](https://www.chuandao.com/fwyzc/gmpj/), [pagina chineză utilaj](https://www.chuandao.com/cpzs/ytsbxlsbxl/zdjxl/26.html).
- [B – Kingstar catalog](https://kingstarlaundry.com/download/), [PDF listat, neinspectat](https://kingstarlaundry.com/wp-content/uploads/2026/11/Kingstar-Tower-Folder.pdf), [CLM în rusă](https://www.clm-group.ru/towel-folder-with-mechanical-folding-blades/).
- [T – dosar CLM](https://xinsanban.eastmoney.com/Article/NoticeContent?id=AN202512291810602199&pageIndex=65). Identificatori raportați 201930654774X, 2021233359735, inventor Yan Gang (颜岗); relația exactă cu MZD-2300 de verificat.
- [P – CN223607605U](https://patents.google.com/patent/CN223607605U/zh) / [Patsnap](https://eureka.patsnap.com/patent/CN223607605U): pliere 1/2 și 1/3, mai multe transportoare, lame și transfer; nu aplica la LF fără verificare.
- [P – CN122809266B](https://patents.google.com/patent/CN122809266B/zh): mecanisme și trasee multiple; identificatorul și disponibilitatea trebuie reverificate (rezultat recent din cercetare).

### 3.5 Baiqiang / ARIX MJ18A și MJ18D — reglaj simetric prin biele

- [B – pagina originală MJ18A/MJ18D](https://www.bqlaundry.com/mj18a-mj18d-towel-folding-machine-product/).
- [B – catalog Baiqiang 2025, pp.53–56](https://www.scribd.com/document/993558070/Emily-BAIQIANG-catalogue-2025). Atenție la descrieri chineze/engleze contradictorii privind plierea cu lame vs aer.
- [P – CN202953605U](https://patents.google.com/patent/CN202953605U/zh), [PDF 10 pagini](https://patentimages.storage.googleapis.com/0a/86/11/cda5638928dde6/CN202953605U.pdf), [planșă p.6](https://patentimages.storage.googleapis.com/0a/86/11/cda5638928dde6/CN202953605U.pdf#page=6): motor, biele, cărucioare, șabloane și duze reglabile.
- [P – CN203187998U](https://patents.google.com/patent/CN203187998U/zh), [PDF 15 pagini](https://patentimages.storage.googleapis.com/5b/4d/9e/80ba99fa5466c1/CN203187998U.pdf), [figuri p.7+](https://patentimages.storage.googleapis.com/5b/4d/9e/80ba99fa5466c1/CN203187998U.pdf#page=7): ansamblu, pliere, transmisie, stivuire.
- [P – CN203199767U](https://patents.google.com/patent/CN203199767U/zh), [PDF](https://patentimages.storage.googleapis.com/cb/05/dc/8692746a01f536/CN203199767U.pdf): stivuitor, transportor retractabil, rulmenți unisens.
- [P – CN109733940B](https://patents.google.com/patent/CN109733940B/zh), [PDF p.10 ansamblu](https://patentimages.storage.googleapis.com/9d/f5/33/7635c6e6f56550/CN109733940B.pdf#page=10), [p.11 transmisii](https://patentimages.storage.googleapis.com/9d/f5/33/7635c6e6f56550/CN109733940B.pdf#page=11): transportoare cu motor comun, posibil reper F1.
- [P – CN109761096A](https://patents.google.com/patent/CN109761096A/zh): urmărește citările Jensen, nu concluziona identitate de proiect.

Bielele simetrice pot înlocui un șurub cu filete opuse pentru reglaj. Verifică neliniaritatea cursei, jocul articulațiilor, blocarea la capete și riscul de punct mort. Pentru două poziții manuale și schimbare în gol, un mecanism simplu cu opritoare poate fi suficient; pentru patru formate, confirmă repetabilitatea tuturor pozițiilor.

### 3.6 Sea Lion — curea cu ramuri opuse, reglarea șabloanelor

- [B – ZDMJ1920-1200](https://www.chinasealion.com/list_18/28.html), [versiune ENG](https://m.chinasealion.com/en/list_18/28.html), [download oficial](https://www.sealionlaundry.com/support/download/), [catalog America p.21](https://sealionamerica.com/wp-content/uploads/2022/07/Sea-lion-America-catalog-2022.pdf#page=21).
- [P – CN102605600A](https://patents.google.com/patent/CN102605600A/zh), [planșă PDF p.5](https://patentimages.storage.googleapis.com/a9/d3/e3/5cf99213b66471/CN102605600A.pdf#page=5): un cilindru, curea dințată, cărucioare pe ramuri opuse.
- [P – CN101760949A](https://patents.google.com/patent/CN101760949A/zh), [planșe PDF p.5–9](https://patentimages.storage.googleapis.com/92/12/45/36bd374b2b565a/CN101760949A.pdf#page=5): motor electric și curea, reglaj simetric.
- [P – CN201358392Y](https://patents.google.com/patent/CN201358392Y/en), [CN102561000A](https://patents.google.com/patent/CN102561000A/zh) / [PDF p.6–10](https://patentimages.storage.googleapis.com/75/48/cd/0f4f7dba354889/CN102561000A.pdf#page=6), [CN202089639U](https://patents.google.com/patent/CN202089639U/zh) / [PDF p.6–12](https://patentimages.storage.googleapis.com/d0/4d/f8/47474f6d9ffae6/CN202089639U.pdf#page=6).
- [P – CN205399029U](https://patents.google.com/patent/CN205399029U/zh) / [PDF p.6–7](https://patentimages.storage.googleapis.com/bf/da/ba/3ace1560bc318f/CN205399029U.pdf#page=6), [CN205399030U](https://patents.google.com/patent/CN205399030U/zh) / [PDF p.6–8](https://patentimages.storage.googleapis.com/e9/20/fe/90866ac3a053a4/CN205399030U.pdf#page=6): pliere cu lame/aer, verifică repartizarea modulelor și titularii.
- [P – CN202429664U](https://patents.google.com/patent/CN202429664U/zh) / [PDF p.5–7](https://patentimages.storage.googleapis.com/0e/97/d6/5115d69ee75f64/CN202429664U.pdf#page=5): transportor telescopic.
- [P – CN110029481B](https://patents.google.com/patent/CN110029481B/zh), [CN110055736B](https://patents.google.com/patent/CN110055736B/zh), [CN110067123B](https://patents.google.com/patent/CN110067123B/zh): soluții conexe. [CN110055736A](https://patents.google.com/patent/CN110055736A/zh): impulsuri de aer raportate 4–5 bar / 50–100 ms; verifică, nu adopta ca setare ATF.

**Vederi originale ale reglajului electric:**

![CN101760949A vedere 1](https://patentimages.storage.googleapis.com/1b/74/19/efa978a087db07/H2008101836123E0000011.png)

![CN101760949A vedere 2](https://patentimages.storage.googleapis.com/aa/8f/39/6d60e075f2e947/H2008101836123E0000021.png)

![CN101760949A vedere 3](https://patentimages.storage.googleapis.com/fc/33/4a/bf07d67fd44891/H2008101836123E0000031.png)

[Fig. 1](https://patentimages.storage.googleapis.com/1b/74/19/efa978a087db07/H2008101836123E0000011.png) · [Fig. 2](https://patentimages.storage.googleapis.com/aa/8f/39/6d60e075f2e947/H2008101836123E0000021.png) · [Fig. 3](https://patentimages.storage.googleapis.com/fc/33/4a/bf07d67fd44891/H2008101836123E0000031.png).

Propunere conceptuală proprie (nu desen Sea Lion):

```mermaid
flowchart LR
  A["Actuator / motor cu reținere"] --> B["Ramură superioară curea"]
  B --> C["Cărucior stânga"]
  B --> D["Fulii: curea în circuit închis"]
  D --> E["Ramură inferioară: sens opus"]
  E --> F["Cărucior dreapta"]
  C --> G["Șablon / racord stânga"]
  F --> H["Șablon / racord dreapta"]
```

Pentru prototip: evaluează curea cu tensiune controlată, sistem de blocare sau actuator autoblocant, repere independente, limitatoare și sincronizare reală. Nu confunda curea de reglaj cu benzi de transport. Cu deplasare simetrică, variația deschiderii este de două ori cursa fiecărui cărucior; distanța 156,67→323,33 mm din R39-C ar însemna 83,33 mm deplasare pe parte, dacă aceleași referințe geometrice se aplică. Cursa lamei de pliere rămâne distinctă.

### 3.7 Yamamoto — mecanică și electrică japoneză

- [M – FT10BT manual instalare/service](https://www.onomichi-yamamoto.co.jp/file/manual_dl?file=FT10BT_J_Installation_Operation+and+Maintenance+Instructions_1.1.1.pdf&pk=219).
- [C – FT10BT_2D_CAD.dxf](https://www.onomichi-yamamoto.co.jp/file/manual_dl?file=FT10BT_2D_CAD.dxf&pk=220); [M – desen dimensional PDF](https://www.onomichi-yamamoto.co.jp/file/manual_dl?file=FT10BT_J_Spectications_1.0.0.pdf&pk=221#page=2); [B – pagina FT10BT](https://www.onomichi-yamamoto.co.jp/products/professional_cleaning/folder/ft10bt/).
- [C – FT12B.dxf](https://www.onomichi-yamamoto.co.jp/file/manual_dl?file=FT12B.dxf&pk=217); [M – catalog piese FT12B](https://www.onomichi-yamamoto.co.jp/maintenance/partslist/?m=FT12B).
- [M – FT12B traseu benzi, p.41](https://www.onomichi-yamamoto.co.jp/file/manual_dl?file=FT12B_J_Installation_Operation+and+Maintenance+Instructions_1.0.7.pdf&pk=532#page=41); [p.42 lamă și pârghie cotată](https://www.onomichi-yamamoto.co.jp/file/manual_dl?file=FT12B_J_Installation_Operation+and+Maintenance+Instructions_1.0.7.pdf&pk=532#page=42); [p.43 role și reglaj](https://www.onomichi-yamamoto.co.jp/file/manual_dl?file=FT12B_J_Installation_Operation+and+Maintenance+Instructions_1.0.7.pdf&pk=532#page=43).
- [M/C – biblioteca producătorului](https://www.onomichi-yamamoto.co.jp/download/manual/).

FT10BT: date electrice raportate — 2× motoare lame 100 W, reductor 1:10, Mitsubishi FR-E720 0.1k, motoare transport principale 200 W/secundar 100 W, Omron CP1H-X40DT-D, encodere și senzori capăt. Verifică schema exactă, puterea nominală și transmisia. DXF nu a fost inspectat. FT12B este alt model; mecanismul pneumatic pivotant de p.42 este mai util F1/F2 decât LF.

## 4. P1 — alimentare, tracțiune, pliere alternativă, aer

### 4.1 OLMA / Texfinity / Foltex / Texprofin

- [M – OLMA Technical Support](https://ineedjpe.com/olma-technical-support/).
- [M – reglarea și tensionarea benzilor, fotografii originale](https://ineedjpe.com/wp-content/uploads/2024/08/Olma-Belt-adjustments.pdf).
- [M – reglarea șabloanelor după schimbare encoder](https://ineedjpe.com/wp-content/uploads/2024/08/Ski-adjustment-after-replacing-encoder.pdf).
- [M – layout OBIFOLD](https://drive.google.com/file/d/0B1CqEzSKh1-1YS1DTjY1YUZ1Zmc/view?usp=sharing), [layout OBISTACK](https://www.dropbox.com/s/3v5fqe7o7kw29iz/Lay-out%20OBISTACK.pdf?dl=0); acces/conținut neverificat.
- [B – Foltex MT200 video](https://www.youtube.com/watch?v=gTiEEY71csk), [M – FlexFold AT230](https://www.manualslib.es/manual/45662/Acj-Systems-Foltex-Flexfold-At230.html) (varianta cu aer).
- [B – Texprofin, desen ansamblu p.3](https://836852e6-912a-430a-9843-8e358b45e533.filesusr.com/ugd/f1cbd9_043f512801434a9eaac773066806f7a7.pdf?index=true#page=3), [fotografii tehnice](https://www.texprofin.com/towelfolder). Servo, lame electrice, F1 cu aer / F2 cu lamă și benzi reversibile; înfășurare raportată peste 200°. Verifică traseul efectiv și nu transforma unghiul într-o cerință universală.
- [T – litigiu OLMA/Texfinity/Foltex](https://www.ie-forum.be/artikelen/professionele-vouwmachine-wel-auteursrechtelijk-beschermd-voorzieningenrechter-had-slechts-marginaal): documentează existența proiectului Obifold TLG-2L-2C, nu oferă drept de utilizare. Solicită doar documentație autorizată.
- Coduri benzi raportate în [catalog Texfinity](https://www.texfinity.com/EN/spare_parts_shop/spare_parts_database/belts): OLMA Basic 50×1270, TLG19A 290×5080, TLG24A 290×6040, TOLON1800 290×4725; verifică rolul și materialul.

### 4.2 Brevete pentru alimentare și alternative longitudinale

| Sursă | Subiect și utilitate |
|---|---|
| [CN203545288U Sailstar](https://patents.google.com/patent/CN203545288U/zh) · [PDF p.6](https://patentimages.storage.googleapis.com/92/0f/52/ec3490f19ac12e/CN203545288U.pdf#page=6) · [CN103466374A corespondent](https://patents.google.com/patent/CN103466374A/zh) / [PDF](https://patentimages.storage.googleapis.com/d4/54/c1/1bf888f226306c/CN103466374A.pdf) | Vedere generală, nu suficiente detalii de producție. Verifică nomenclatura longitudinal/transversal în original. |
| [CN110438786B](https://patents.google.com/patent/CN110438786B/zh) · [planșe p.9–13](https://patentimages.storage.googleapis.com/ac/d1/16/4ce8e0412a23bb/CN110438786B.pdf#page=9) | Alimentare/întindere și flux. |
| [CN111217192B](https://patents.google.com/patent/CN111217192B/en) · [varianta A](https://patents.google.com/patent/CN111217192A/en) | Corecția poziției prosopului pe transportor, problemă critică R39-C. |
| [CN111115311B](https://patents.google.com/patent/CN111115311B/en) | Alimentare automată. |
| [CN113148355A](https://patents.google.com/patent/CN113148355A/zh) · [PDF 32 pagini](https://patentimages.storage.googleapis.com/aa/34/33/c6a12fe42ab440/CN113148355A.pdf) | Ansambluri 3D de alimentare/pliere/stivuire. [Fig.16 p.30](https://patentimages.storage.googleapis.com/aa/34/33/c6a12fe42ab440/CN113148355A.pdf#page=30), [Fig.17 p.31](https://patentimages.storage.googleapis.com/aa/34/33/c6a12fe42ab440/CN113148355A.pdf#page=31), [Fig.18 p.32](https://patentimages.storage.googleapis.com/aa/34/33/c6a12fe42ab440/CN113148355A.pdf#page=32). |
| [CN113212900A](https://patents.google.com/patent/CN113212900A/zh) | Pliere cu aer, unghi raportat 25–35°, reglaj bară și debit; de verificat. |
| [CN113232955B](https://patents.google.com/patent/CN113232955B/zh) | Bară reglabilă, conductă perforată; alternativă prosoape mici. |
| [CN207046563U](https://patents.google.com/patent/CN207046563U/zh) | Plăci laterale mobile și transportor central. |
| [CN111422674B](https://patents.google.com/patent/CN111422674B/en) | Ansambluri simetrice sincronizate. |
| [CN108328409A](https://patents.google.com/patent/CN108328409A/zh) | Lame pivotante, curele și biele; proiect Tiangong, mai degrabă producție textilă. |
| [CN217436259U](https://patents.google.com/patent/CN217436259U/en) | Benzi răsucite și acționări liniare. |
| [CN116729749B](https://patents.google.com/patent/CN116729749B/zh) | Pliere în ambele direcții. |
| [CN214572868U](https://patents.google.com/patent/CN214572868U/zh) | Prosoape mici; benzi la viteze diferite pentru întindere. |
| [US3980290A](https://patents.google.com/patent/US3980290A/en) | Pliere continuă cu lame/formatoare diagonale; alternativă fără stop/start. |
| [EP0301475A1](https://patents.google.com/patent/EP0301475A1/en) | Lame pivotante, cremaliere/pinioane, sincronizare. |
| [DE1184728B](https://patents.google.com/patent/DE1184728B/en) · [DE1212031B](https://patents.google.com/patent/DE1212031B/en) | Brațe pivotante printre benzi, Kannegiesser. |
| [EP3702517A1](https://patents.google.com/patent/EP3702517A1/en) · [EP2853633A2](https://patents.google.com/patent/EP2853633A2/en) | Metode de pliere, Kannegiesser; verifică relevanța. |
| [JPH0710370A](https://patents.google.com/patent/JPH0710370A/en) · [JP3878117B2](https://patents.google.com/patent/JP3878117B2/en) · [JP2009039443A](https://patents.google.com/patent/JP2009039443A/en) | Soluții japoneze, transportoare și lame pivotante. |

**Planșe originale pentru pliere cu aer:**

![CN113232955B ansamblu](https://patentimages.storage.googleapis.com/f0/22/2e/1979b06219c334/HDA0003070443400000011.png)

![CN113232955B transportor](https://patentimages.storage.googleapis.com/43/f6/9e/7ac8bc074f55e3/HDA0003070443400000031.png)

![CN113232955B orificii aer](https://patentimages.storage.googleapis.com/21/56/1c/0be697d3c2528c/HDA0003070443400000041.png)

[Ansamblu](https://patentimages.storage.googleapis.com/f0/22/2e/1979b06219c334/HDA0003070443400000011.png) · [Transportor](https://patentimages.storage.googleapis.com/43/f6/9e/7ac8bc074f55e3/HDA0003070443400000031.png) · [Duze](https://patentimages.storage.googleapis.com/21/56/1c/0be697d3c2528c/HDA0003070443400000041.png).

**Planșe US3980290A (lame diagonale fixe):**

![US3980290A planșa 1](https://patentimages.storage.googleapis.com/fb/f0/23/d8103946fad291/US3980290-drawings-page-2.png)

[Planșa 1](https://patentimages.storage.googleapis.com/fb/f0/23/d8103946fad291/US3980290-drawings-page-2.png) · [Planșa 2](https://patentimages.storage.googleapis.com/fe/2c/b1/dd6ea58884eef7/US3980290-drawings-page-3.png) · [Planșa 3](https://patentimages.storage.googleapis.com/09/f2/74/f62e01f4b75e38/US3980290-drawings-page-4.png).

**Ipoteză prosoape mici:** aerul de sub racorduri poate fi testat ca asistență sau alternativă la lame, însă masa, rigiditatea și umiditatea frotirului pot produce rezultate inconsistente. Nu elimina mecanica până nu există măsurători pe 500–600 g/m² și tivuri reale. Prosoapele mari/piscină necesită în special sprijin pe toată lățimea și controlul cozii.

### 4.3 Shanghai Weishi ZDT

[B – catalog original chinezesc ZDT-05 / ZDT-06](https://img03.71360.com/w3/6p1o1e/20250804/9064d115f54ce1681c9161626bd44c0d.pdf) · [p.3 desene](https://img03.71360.com/w3/6p1o1e/20250804/9064d115f54ce1681c9161626bd44c0d.pdf#page=3) · [p.4 fotografie mecanism](https://img03.71360.com/w3/6p1o1e/20250804/9064d115f54ce1681c9161626bd44c0d.pdf#page=4) · [ZDT-03](https://img03.71360.com/file/read/www/M00/44/2B/rBwBHmTcdpmAUX8rABdYLaB_88M235.pdf).

Reglaj lățime șabloane și poziție lame. [B – relatarea transferului tehnologic Japonia–China](https://www.sohu.com/a/762162083_121713763). Nu dovedește vânzarea CAD. [P – CN107503101A](https://patents.google.com/patent/CN107503101A/en): role pe suporturi pivotante, acționare pneumatică și amortizare, de studiat ulterior pentru F1/F2.

## 5. P2 — pliere transversală, transmisii, role și stivuire (F1/F2 suspendate)

### 5.1 B&C PF-1 / PF-3

[M – manual original 60 pagini](https://bandctech.com/Manuals/PF-Commercial-Small-Piece-Folder-Manual.pdf). Fotografii și planșe directe: [p.13 stânga](https://bandctech.com/Manuals/PF-Commercial-Small-Piece-Folder-Manual.pdf#page=13), [p.14 dreapta](https://bandctech.com/Manuals/PF-Commercial-Small-Piece-Folder-Manual.pdf#page=14), [p.39 lame/șabloane](https://bandctech.com/Manuals/PF-Commercial-Small-Piece-Folder-Manual.pdf#page=39), [p.50 fotografie transmisie](https://bandctech.com/Manuals/PF-Commercial-Small-Piece-Folder-Manual.pdf#page=50), [p.51 role/motoare](https://bandctech.com/Manuals/PF-Commercial-Small-Piece-Folder-Manual.pdf#page=51), **[p.52 traseu benzi și dimensiuni](https://bandctech.com/Manuals/PF-Commercial-Small-Piece-Folder-Manual.pdf#page=52)**.

Configurație raportată: 1 motor LF, 3 transversale, 1 stivuitor; șabloane 200–410 mm în opt poziții la pas de 30 mm; lame și aer pentru transversal. Verifică modelul PF-1/PF-3 și schema. Extrage tabel motor→fulie→ax→role→benzi, lungimi și lățimi, reglaj tensionare, puncte de service.

### 5.2 Brevete și soluții transversale

| Sursă | Ce se extrage |
|---|---|
| [CN222225545U](https://patents.google.com/patent/CN222225545U/en) | Module repetabile, motor comun pentru alimentare, două grupuri sincronizate prin angrenaje, rolă pe ghidaj cu arc, lamă de jos în sus; fig.4–5. |
| [CN103628293A](https://patents.google.com/patent/CN103628293A/en) | Benzi reversibile, placă de transfer pneumatică. |
| [CN103991749A](https://patents.google.com/patent/CN103991749A/zh) | Module succesive, transfer între niveluri. |
| [CN216514753U](https://patents.google.com/patent/CN216514753U/zh) | Presare și legătură cu stivuitor; citează Sailstar. |
| [CN212220767U](https://patents.google.com/patent/CN212220767U/en) | Presare și stivuire. |
| [CN213230896U](https://patents.google.com/patent/CN213230896U/en) | Transportoare și senzori, de verificat. |
| [CN107419498A](https://patents.google.com/patent/CN107419498A/zh) · [CN111572907A](https://patents.google.com/patent/CN111572907A/zh) · [CN104029871A](https://patents.google.com/patent/CN104029871A/zh) | Mecanisme conexe; verifică titlul, desenul și aplicabilitatea. |
| [US5300007A](https://patents.google.com/patent/US5300007A/en) · [US5435802A](https://patents.google.com/patent/US5435802A/en) · [US5556360A](https://patents.google.com/patent/US5556360A/en) | Chicago Dryer, pliere și transfer fără pierderea pachetului. |
| [M – Chicago Standard](https://www.manualslib.com/manual/2521117/Chicago-Dryer-Air-Chicago-Standard.html) · [Express](https://www.manualslib.com/products/Chicago-Dryer-Air-Chicago-Express-11130916.html) | Service, transmisii, șabloane, senzori și tensionare. |

### 5.3 Recomandări de analiză viitoare, nu implementare în R39-C

- F1 cu transportul LF prelungit, motor comun, transportor reversibil independent: posibil doar dacă plierea și evacuarea LF nu interferează cu preluarea F1; verifică interblocarea, accelerația, timpii și posibilitatea alimentării următorului prosop. Nu prelungi benzile implicit.
- Pentru motoare trifazate: un VFD poate alimenta mai multe motoare compatibile dacă merg simultan în același regim și dacă producătorul permite; dimensionare la curentul total, protecție individuală, fără comutări sub sarcină nepermise. Nu poate inversa independent motoarele. Pentru F1/F2 și LF cu regim diferit, acționări independente sunt preferabile. Encoder pe ax și măsurarea vitezei reale, nu doar frecvența.
- Rolă mobilă pe ghidaj sau basculantă: calculează plaja reală a grosimii pachetului, forța de apăsare, arcuri/limitatoare, alinierea și accesul la deblocare. Verifică dacă rolele sunt antrenate sau pasive. Nu deduce o cotă de presare din fotografii.
- Stivuitor retractabil: traiectorie constantă a benzii, compensarea lungimii, depunere fără tragerea prosopului, secvență de ridicare/coborâre, senzori de stivă. Dacă se folosește unisens, verifică efectul la inversare.
- Nu adopta o dimensiune exactă de motor/ax/lagăr din alt utilaj fără verificarea încărcării, turației, rigidității, toleranței și disponibilității comerciale.

## 6. CAD extern disponibil sau listat — descărcare și verificare înainte de adaptare

**Niciunul dintre proiectele de mai jos nu este confirmat ca proiect complet de fabricație Jensen/ATF-01.** Prețurile, mărimea și formatele sunt cele raportate anterior de platforme, nu oferte actualizate sau fișiere inspectate. Verifică licențele, sursa, integritatea, referințele externe și versiunile înainte de import. Nu publica fișiere terțe în repo public fără drept.

| Prioritate | Link CAD | Utilizare / limită |
|---|---|---|
| P2 | [Shanhu3D 10121563](https://www.shanhu3d.com/model/10121563) | Bed Sheet Folder Machine, gratuit, 9,2 MB, 47 fișiere, SW2018, SLDASM/SLDPRT/DWG/IGS. Ultima stație, nu LF. |
| P2 | [GrabCAD Bed Sheet Folder Machine](https://grabcad.com/library/bed-sheet-folder-machine-1) | Fatih Arici, ultima stație; poate fi același proiect, neconfirmat. |
| P2 | [KaiBa 76753](https://www.sanweimoxing.com/tuzhi/202305/76753.html) | Mecanism cearșafuri, SW2018, acces membri, verifică dacă duplică precedentul. |
| P3 | [D1776 51WCAD](https://www.51wcad.com/jixiejidian/60878.html) · [56DOC 25427](https://www.56doc.com/mechanical/machine/25427.html) | Pliere textile generică, 100 CNY raportat, 5 desene, calcule, PLC. Posibil același proiect; nu cumpăra ambele. |
| P3 | [66Machine](https://www.66machine.com/drawing/shenghuotuzhi/96388294492952099.html) | SW2020, DWG, 25,6 MB, 40 credite; îmbrăcăminte. |
| P3 | [Shanhu3D 10225683](https://www.shanhu3d.com/model/10225683) | 22,85 MB, SW editabil, îmbrăcăminte. |
| P3 | [3DCCW 21254](https://3dccw.com/index/index/detail.html?id=21254&view3d=1) | SW2021/STEP, îmbrăcăminte. |
| P3 | [Lazystones 2454871](https://www.lazystones.com/project/2454871) | SW2017/STEP/STL, 642,41 MB, 20 credite; pliator haine, nu recomand achiziția. |
| P3 | [CadCrowd Concept X2](https://www.cadcrowd.com/3d-models/multi-linen-belt-and-air-jet-folding-machine-layou) | Concept universitar CadQuery/STEP, 4 plieri, 1517×1450×1000 mm raportat, nevalidat. |
| P3 | [CadCrowd Two Servo Bath Towels V2](https://www.cadcrowd.com/3d-models/two-servo-folding-machine-for-bath-towels-24-x-48-) | Concept simplu, 41 piese raportate. |
| P3 | [CadCrowd Cloth Folding Conveyor](https://www.cadcrowd.com/3d-models/cloth-folding-machine-conveyor) | Ansamblu SW prezentat, sursele neconfirmate. |
| P3 | [Foldie PDF, 42 pagini](https://www.derek-nichols.com/Projects/Foldie/FoldieBinder.pdf) | Prototip universitar fizic, calcule p.22, CAD p.32, BOM p.34, fotografii p.38; nu bază industrială. |
| P2 | [3DMecWorks 5108](https://www.3dmecworks.net/items/lifting-and-telescopic-conveyor-belt-mechanism/5108) | Transportor extensibil/ridicare SW2018, stivuitor. |
| P2 | [Shanhu3D 10382221](https://www.shanhu3d.com/model/10382221) | Transportor tablă îndoită, SW2018/STEP/Parasolid, 13,67 MB. |
| P2 | [HongtuCAD 672700](https://www.hongtucad.com/Model/672700) | Transportor retractabil, axe/role/transmisii. |
| P2 | [3DCCW 102246](https://3dccw.com/index/index/detail.html?id=102246) | Transportor telescopic, SW2018, 22,32 MB, 13 credite raportate. |
| P2 | [uMCAD cremalieră](https://www.umcad.com/downloads/two-section-telescopic-conveyor-rack-pinion-drive-version) · [uMCAD lanț](https://www.umcad.com/downloads/two-section-telescopic-conveyor-chain-sprocket-version) | Variante transportor telescopic. |
| P3 | [HongtuCAD 1119772](https://www.hongtucad.com/Model/1119772) · [1204048](https://www.hongtucad.com/Model/1204048) | Pliere/ambalare lenjerie de corp, nu prosoape industriale. |
| P3 | [Shanhu3D 10371897](https://www.shanhu3d.com/model/10371897) | Exemplu pachet industrial cu sute de fișiere; alt tip de utilaj. |

## 7. Alte utilaje comerciale și surse vizuale — filiații OEM

Similaritatea vizuală ori descrierea copiată de comercianți **nu confirmă identitatea proiectului CAD**. Grupurile de mai jos sunt chei de căutare, nu echivalențe garantate.

| Familie | Linkuri tehnice și fotografii |
|---|---|
| Sailstar CETF | [service](https://www.sailstar.com.cn/col.jsp?id=225), [întreținere](https://www.sailstar.com.cn/h-nd-72.html), brevetele din §4. |
| WESST STF1600/STF1800+S | [produs](https://www.wesst.cn/products_40/242.html). |
| Chengde Zhenhong TF800/MJ18D | [produs](https://chengdezhenhong.com/products-1413.aspx). Ghidaje HepcoMotion, Airwork și PLC raportate. |
| Baiqiang MJ18A/ZD-1800 | [MJ18A ofertă](https://www.machinio.com/listings/87105998-wholesale-goods-from-china-automatic-c-folder-hand-towel-folder-machine-in-shanghai-china), [Wuxi Sharing](https://www.sharinglaundry.com/product/towel-folder/). |
| HOOP ZDMJ-D | [OEM Made-in-China](https://hooplaundry.en.made-in-china.com/product/IxGRjTUdjEAm/China-Hoop-Brand-Industrial-Laundry-Folder-Folding-Machine-for-Towel.html), [Vietnam](https://cleanchemvietnam.com.vn/may-gap-khan-tu-dong-hoop-zdmj-d-giai-phap-tang-toc-hoan-thien-do-vai-cho-xuong-giat-khach-san). |
| Flying Fish ZD1200-V/MJZD | [ZD1200-V](https://flyingfishmachinery.en.made-in-china.com/product/vSGJxUKjOphm/China-Full-Automatic-Towel-Folding-Machine.html), [MJZD](https://flyingfishmachinery.en.made-in-china.com/product/XBZnRatlXUkF/China-Industrial-Used-Hospital-Hotel-Laundry-Shop-Garment-Factory-Towel-Folding-Machine.html), [Taiwan](https://www.hty201310.com.tw/laundryironingequipment-30.html), [Haishi](https://yangzhouhaishi.gys.cn/supply/). |
| HOZO HTF-20 / TTD HTF-20 | [HOZO](https://www.hozolaundry.com/towel-folding-machine/), [TTD](https://ttdlaundry.com/machines/ttd/htf-20-multifold-super/). Model și parametri comuni raportați: lățime 1118 mm, 50 m/min, 2 kW, 6 bar; verifică. |
| IMAGE MTF-E/P, Jiezhong STF | [MTF-E/P](https://imagelaundrysystems.com/product/aero-tech_mtf/), [catalog PDF p.2](https://www.accuratethai.com/images/product/26/product.pdf#page=2), [Haifeng STF](https://enhaifeng.en.made-in-china.com/product/cSdxAGPYVTha/China-Laundry-Machine-Auto-Towel-Folder-STF-.html), [Starfish STF1800](https://shop.starfishlaundrymachines.com/industrial-automatic-cloth-stacker.html). MTF-E aer, MTF-P lame; parametri diferiți între STF și MTF. |
| TOLON TTF200 | [M – manual 63 pagini](https://www.scribd.com/document/758347650/Tolon-TTF-Operating-Manual): 9–10 ansamblu, 36–44 parametri, 47–48 senzori. |
| Tolkar Virgo Smartfold | [B – produs](https://www.tolkar.com/tr/urunler/tolkar-virgo-smartfold-havlu-katlama-makinesi/). Dimensiuni raportate 2599×1815 mm, 54 m/min, 2,75 kW, 900–1000 buc/h; reper compactare, nu cote de execuție. |
| Purex TFZ-M2 | [B – Japonia](https://www.purex.co.jp/product/tfz-m2-new/). |
| Toto T1A-S / TF-30K | [T1A-S](https://www.uenoyama.co.jp/screen/screen24/t1a-s/), [TF-30K PDF p.2](https://www.totofolder.jp/en/products/towel-folder/catalog/TF-30K_en.pdf#page=2). TF-30K 932×3110×1420, max. 550×1000 mm, 35 m/min, 1,8 kW; reper W500. |
| NovaStar MU100/MU129 | [MU100](https://americanplantandequipment.com/machine/A-2566), [MU129](https://americanplantandequipment.com/machine/P-8923). Fotografii utilaje, 8 motoare 120 W/8 VFD 150 W raportate la MU129. |
| HJ Weir FoldMaker 66 | [fotografii recondiționare](https://www.fartex.gr/2020/03/refurbfoldingmachinepatras/). |
| Kannegiesser TFM | [produs](https://www.kannegiesser.com/global/en/products/detail/products/flatwork/tfm.html). |
| Algitech PS02 | [produs](https://www.algitech.it/piegaspugna-automatica-ps02-4-banchetti-automatici/), [video](https://www.youtube.com/watch?v=2MO2Ho03IJk). |
| Pizzardi AXIA | [catalog](https://www.acjsystems.com/images/pdf/pIZZARDI_AXIA_pantalla.pdf), [AXIA TX fotografii](https://americanplantandequipment.com/machine/M-7791). |
| Technics Engineering Smart Cube 700F | [video](https://www.youtube.com/watch?v=w3j0tAEO3gY), [BuyKorea](https://buykorea.org/ec/prd/selectGoodsDetail.do?goodsSn=3747609), [KR102660567B1](https://patents.google.com/patent/KR102660567B1/en). |

## 8. Piste de cumpărare a proiectului complet (nu cumpăra fără validare)

Nu s-a identificat o ofertă verificabilă pentru un proiect industrial complet, deja fabricat și testat, de tip Jensen. Site-urile și persoanele juridice de mai jos sunt piste publice, nu furnizori confirmați ai proiectului exact.

| Platformă | URL |
|---|---|
| Biblioteci CAD | [MFCAD](https://www.mfcad.com/), [FBZZW](https://www.fbzzw.cn/), [ForestDim](https://www.forestdim.com/), [KaiBa](https://www.sanweimoxing.com/), [66Machine](https://www.66machine.com/), [Shanhu3D](https://www.shanhu3d.com/), [HongtuCAD](https://www.hongtucad.com/), [51WCAD](https://www.51wcad.com/), [Jishe8](https://www.jishe8.com/), [3DCCW](https://3dccw.com/), [3DMecWorks](https://www.3dmecworks.net/), [uMCAD](https://www.umcad.com/), [Lazystones](https://www.lazystones.com/), [TuHai](https://www.thwenku.com/), [Mouldl](https://www.mouldl.com/), [Taogye](https://www.taogye.com/) (catalog de confirmat). |
| Forumuri | [JMCAD](https://www.jmcad.top/forum.php?gid=76), [MEZBW](https://www.mezbw.com/forum.php?fid=141&mod=forumdisplay), [Jixiequ](https://www.jixiequ.com/), [CNCAD](https://www.cncad.net/forum.php?gid=31), [XDCAD](https://bbs.xdcad.net/forum-100-1.html), [JLC](https://www.jlc-jdgf.com/), [MechWiki](https://mechwiki.com/), [GKBC8](https://www.gkbc8.com/). [Exemplu distribuție Netdisk](https://www.gkbc8.com/thread-13380-1-1.html), alt utilaj. |
| Arhive masive | [299素材网 – pachet industrial 700 GB raportat](https://299sucai.com/zlsc/11810/); index public incomplet, nu conține explicit pliatorul căutat. Cere index complet și licență; nu cumpăra pachet la întâmplare. |
| Transfer tehnologic | [Shizifang](https://www.shizifang.com/), [Tiangong ofertă 964201](https://www.shizifang.com/patent/sell/964201.html), [Zhejiang Sanhe, cerere 2024207987140](https://www.shizifang.com/tpaSupply/likelist.do?ids=1510861&sign=5b037fd7d8b3f58a2efeab785ca182d3), [Hebei University – transfer tehnologic](https://kyc.web.hebust.edu.cn/tzgg/index6.htm). Transfer de brevet ≠ fișiere CAD. |
| Cercetare | [Tiangong teză](https://www.globethesis.com/?t=2431330575953944), [articol tehnic](https://www.fx361.com/page/2019/0415/19445028.shtml), [CNKI](https://www.cnki.net/), [Wanfang](https://www.wanfangdata.com.cn/), [bibliografie Zhou Jie/Xu Xuezheng](https://www.oalib.com/research/6816448). |
| Inginerie contra cost | [ZBJ](https://www.zbj.com/xq/jixiesj/), [EPWK](https://task.epwk.com/jixie/e2/), [Aşuroğlu proiecte de vânzare](https://asuroglumuhendislik.com/satilik-projeler) (niciun pliator validat listat), [Makinecim](https://makinecim.com/). |
| Service/second hand China | [LaundryWorld](https://www.xidishijie.com/), [51Chuli pliatoare](https://www.51chuli.com/zhedieji/), [Baiqiang Guangxi](https://www.51chuli.com/zhedieji/3cf7ppe2bomgifwll1.html), [Baiqiang Hebei](https://www.51chuli.com/zhedieji/3cp7ppe12xbm2wfx368.html). |
| Alte piețe | [Vmasshtabe](https://vmasshtabe.ru/), [Chertezhi](https://chertezhi.ru/), [3DToday](https://3dtoday.ru/), [GrabCAD](https://grabcad.com/library), [CadCrowd](https://www.cadcrowd.com/). |

Căutări de reluat:
- [Baidu: 毛巾折叠机全套机械图纸](https://www.baidu.com/s?wd=毛巾折叠机全套机械图纸), [工业毛巾折叠机生产图纸](https://www.baidu.com/s?wd=工业毛巾折叠机生产图纸), [蝶带式毛巾折叠机图纸](https://www.baidu.com/s?wd=蝶带式毛巾折叠机图纸), [毛折机 SolidWorks](https://www.baidu.com/s?wd=毛折机+SolidWorks).
- [Taobao](https://s.taobao.com/search?q=毛巾折叠机图纸), [Xianyu](https://www.goofish.com/), [1688](https://www.1688.com/), [Bilibili](https://search.bilibili.com/all?keyword=毛巾折叠机机械设计), [WeChat/Sogou](https://weixin.sogou.com/weixin?type=2&query=毛巾折叠机图纸).
- Termeni: 毛巾折叠机, 浴巾折叠机, 毛折机, 布草折叠机, 布草后整理设备, 双刀式毛巾折叠机, 全带式毛巾折叠机, 蝶带式毛巾折叠机, 全套机械图纸, 成熟设备整套图纸, 生产制造图纸, 加工图, 可编辑三维工程图BOM, 整机源文件, 机械装配图, 零部件爆炸图, 技术转让, 测绘图纸, 非标自动化设备, SLDASM SLDPRT SLDDRW STEP DXF.
- Modele: ALPHA T5, Tematic, Butterfly, MJ18A/MJ18D/MJZD-18A, ZD1200-V, ZDT-06, ZDMJ1920-1200, MZD-2300Q, S.towel B, STF/MTF-P, HTF-20, OLMA TLG-2L-2C, VEGA Multifold. Standard chinezesc de investigat: [T/QGCML 1090-2023](https://www.baidu.com/s?wd=T%2FQGCML+1090-2023+多尺寸布草自动折叠机).

Criterii obligatorii de achiziție: dovadă autorizare și licență de fabricație, video al utilajului funcțional, capturi cu carcasa ascunsă, arbore ansamblu, listă completă de fișiere, piese parametrice, desene de execuție cu toleranțe, tablă desfășurată/DXF, BOM, pneumatică/electrică, software dacă licențiabil, procedură de montaj și reglare. Preferă un extras de probă și verificarea ansamblului înaintea plății. Nu solicita documentație internă fără acordul titularului.

## 9. Plan de lucru actualizat pentru Codex — LF-AIR20

1. Citește decizia activă A–E de la început și promptul asociat. Arhivează R39-C și folosește o revizie parametrică nouă. Nu relansa dezvoltarea lamelor culisante.
2. Prioritizează studiul geometric al celor 4 profile fixe, distribuția benzilor și interferențele cu profilul inactiv; dacă există conflict, compară alternative fixe înainte de orice mecanism mobil.
3. Proiectează alimentarea centrală și distribuția jeturilor în ambele jumătăți; verifică debitul și secvența distinctă pe perechea mic/mare. Califică elementele sub presiune.
4. Folosește sursele industriale ca referință pentru traiectoria materialului, tracțiune, șabloane, transport, reglaj, role și eventual F1/F2. Menține inventarul Jensen și catalogul de piese la nivelul disponibil, fără a bloca LF-AIR20. 
5. Livrează calcule + secțiuni + CAD + BOM diferențial + plan probe reale + registru surse și riscuri. F1/F2 rămân suspendate până la calificarea LF, cu documentația păstrată. 
6. Nu comanda componente și nu marca proiectul apt de fabricat: validarea pe material real și siguranța sunt obligatorii.

**Concluzie:** cercetarea industrială rămâne utilă; abordarea LF-AIR20 este decizia de proiectare curentă, nevalidată fizic. Proiectul industrial complet extern rămâne neidentificat.
