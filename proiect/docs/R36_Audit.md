# R36 · Raport de răspuns la auditul R35 din 14 decembrie 2026

**Decizie de proiect — debitarea finală, comanda pieselor și probele motorizate rămân blocate.** R36 se păstrează ca bază de verificare. La 50 × 90 cm, marginea poate pierde contactul cu rampa. La formatele mari trebuie demonstrată predarea în timpul schimbării poziției rolei 35. Nicio rețetă nu are accept fizic. Varianta R37 cu rampe joase se studiază în dosar separat.

[Cerințele inițiale](../../AUDIT_R35_PENTRU_R36_2026-12-14.md) pornesc de la R35, revizia `516c2b51b50545f7e1adc3bfd5ff202051cb737d`. Tabelele de mai jos păstrează numerotarea auditului. „Calculat” se referă la ipotezele modelului, „verificat digital” la configurațiile enumerate, iar „deschis” cere încă proiectare sau măsurători. Cotele sunt în mm dacă nu se precizează altfel. X700 este axa textilului. +Y indică spatele mașinii.

## 1 · P0 · Predarea F1 și traseul F2

F1 se formează cu lama 16. Pentru al doilea pliu se folosește secvența alternativă din [Jensen US5540647A, descrierea figurilor 1 și 5](https://patents.google.com/patent/US5540647A/en#description). Jetul 39 este dezactivat în [ansamblul R36](../modules/Presoare/Presoare.scad). Alegerea 47 → 49 este ipoteza mecanică a proiectului. Secțiunile legate în tabel arată transferul și evacuarea. Cursele sunt deplasările minime calculate ale rolelor ridicate de material.

| Secțiune și format în cm | B | Primire 34 și avans nominal | După predare | Cursă 32 / 31 | Lungime finală ideală |
|---|---|---|---|---|---|
| [50 × 90](R36_F2_maini.svg) | −12 | −Y în 49 | Direct prin 31 spre 50, fără jet | — / 6 | 450 |
| [70 × 140](R36_F2_baie.svg) | 0 | +Y în 47 pe 350 | Oprire, 49, o inversare −Y, J40 → 31 → 50 | 18 / 30 | 350 |
| [90 × 180](R36_F2_baie_mare.svg) | +8 | +Y în 47 pe 450 | Aceeași inversare unică | 22 / 38 | 450 |
| [100 × 200](R36_F2_piscina.svg) | +16 | +Y în 47 pe 500 | Aceeași inversare unică | 32 / 62 | 500 |

| Cerință și stare | Dovezi și limite | Ce închide punctul |
|---|---|---|
| 1a · 35 și 37, calculat parțial | [Comparația pozițiilor](R36_J40.json) arată că 48 cere 112,59°, în afara domeniului direct [SC50](../modules/Transport34/R27_SC50_Audit.json) de 2,59°…76,94°. În 47, pachetul final depășește garda la 31 cu 5,78 și 29,78 pentru cele două formate maxime. În 49, la recepție, 32 pierde contactul. | Se păstrează 35 și 37 cu două poziții de lucru. La oprire, 47 → 49 coboară traseul cu 57,81…59,36. Se măsoară deplasarea pliului, tensiunea, cursa 37 și eliberarea de sub 32 pe toată mișcarea. [Cursa geometrică de 46 a lui 37](../modules/Transport34/Audit_reglaj37.json) nu garantează menținerea tracțiunii. Revenirea în 47 se permite după evacuare. |
| 1b · J40, prototip în CAD | [Axa și unghiul](../modules/Presoare/F2_Jeturi.scad) sunt Y2955 + B, Z547, 43° în jos spre −Y. Tub Ø12/10 × 620, 19 orificii Ø1,2 la pas 22, două [suporturi](../Atelier/DXF/F2-JET40-SUP.dxf) și patru M8×16 pe B. [Calculul](../modules/Presoare/verifica_j40_r36.py) dă abateri verticale +8,61 / +3,07 / −6,47 față de mijlocul grosimii în 49. Garda minimă la avans este 8,06. | Se verifică racordurile în cursă, distribuția debitului pe lățime, pierderile, presiunea, durata și întârzierea impulsului pe material. Poziția geometrică a razei nu demonstrează capturarea tivului. |
| 1c · Control, verificat offline | [Secvența nouă](../control/R36_secventa.py), [testele](../control/test_R36.py) și [descrierea](R36_Control.md) acoperă 12 trasee și 33 de scenarii de defect. [F1 istoric](../control/F1_secventa.py) și [F2 R31](../control/R31_secventa_F2.py) nu se folosesc împreună drept comenzi R36. | Se calibrează encoderul la ieșirea F1, ținta E₀ + L/4 cu corecții pentru cădere și alunecare și anticiparea frânării. Se confirmă independent mijlocul inclusiv pe prosop nemarcat, lama ridicată, cedarea F1, 49 blocată și viteza reală −Y înaintea impulsului unic. Se măsoară efortul rezidual al reductoarelor melcate. Rămân de proiectat schemele electrice și pneumatice, amplasarea senzorilor și integrarea PLC. |

## 2 · P0 · Aripi, margini și lame longitudinale

**Cota de 300 rămâne o propunere.** La W1000, treimea centrală de 333,33 ar intra sub fiecare aripă cu 16,67. Vârful stâng X862,67 ar depăși X850 cu 12,67. Ridicarea cu 15 și benzile centrale de 140 cu rost 12 nu dovedesc degajarea returului și a tivului. În [geometria păstrată R36](../modules/Longitudinal/LF_29.scad), golul fix de 376 între X512 și X888 lasă 21,33 de la pliu la muchie și 25,33 de la vârf la muchia opusă. Încap două benzi centrale de 180 cu rost 12 și câte 2 lateral. Adoptarea definitivă a cotei rămâne deschisă.

[Calculul rampei](../modules/Longitudinal/Audit_rampe_R36.json) și [cele 36 de cazuri](R36_Margini.csv) disting proiecția pe aripă de lungimea rămasă peste bandă după urcare. Valorile sunt pe partea cea mai defavorabilă. Cazul extrem combină o deplasare de 20 cu o rotire de 1° în ambele sensuri. O rezervă negativă indică deficit de material. Contactul geometric maxim pe bandă se limitează la 100.

| Lățime | Aripă în plan, centrat / extrem | Rezervă la intrare, centrat / extrem | Rezervă la pregătire, centrat / extrem | Stare |
|---|---|---|---|---|
| 500 | 62 / 34,11 | 14,58 / −13,31 | 8,51 / −19,39 | Deficit, numai cazul centrat și drept trece filtrul dintre cele nouă |
| 700 | 162 / 129,73 | 103,69 / 71,42 | 102,41 / 70,14 | Calculat, tracțiune de măsurat |
| 900 | 262 / 226,22 | 186,72 / 150,94 | 186,72 / 150,94 | Calculat, tracțiune de măsurat |
| 1000 | 312 / 274,47 | 224,96 / 187,43 | 224,96 / 187,43 | Calculat, ieșire de probat |

La W500 centrat se proiectează 52 pe bandă. Fără rotire, doar deplasarea de 20 produce deja un deficit de 5,42 la intrare. [Filtrul de studiu](../control/R36_intrare.py) folosește rezerve de 8 la intrare și 3 la pregătire pentru un tiv ipotetic de 6 în tabel. [Secțiunea R36](R36_Margini.json) are ridicare locală 97,5, pantă absolută 25,56° și diferență de avans 21,81. Cu returul și lamele degajate, limita teoretică a ridicării pentru o rezervă de 8 la abaterea extremă este 61,61. LF-25 lasă doar 3,2 până la lama dreaptă, deci simpla coborâre a ansamblului actual ar provoca interferență.

| Cerință și stare | Dovezi și măsuri rămase |
|---|---|
| 2a · Rampe fixe, modelate | [Buclele continue](../modules/Longitudinal/LF_Rampe.scad) pe tambur comun au benzi X402…502 și X898…998, câte trei role Ø30 × 128 și întindere ±3 pe LF-24. Lungimea neutră variază între 5.037,37 și 5.049,37. Jocuri minime LF-20 de 4,69 și LF-22 de 1,86. Se verifică accesul la reglaj, blocarea, pretensionarea, îmbinarea, încovoierea inversă și grosimea reală. |
| 2b · Lame, deschis | [Rețetele](../modules/Longitudinal/LF_Interfete_si_retete.json) dau curse 194,67 / 261,33 / 328 / 361,33. La L2000 rămân 27,66 în față și 27,29 în spate. Se măsoară oprirea și desincronizarea capetelor. Acționarea centrală la Y772,5 cere verificarea legăturii prin cadru cu ambele ghidaje. MY1B25-400Z rămâne candidat. Alternativa cu tijă de 200 și bielă cere calcul pe întreaga cursă al unghiurilor, forței minime, jocurilor, sarcinilor laterale și punctelor moarte. Se cer opritoare și confirmări pentru ambele poziții la fiecare lățime. |
| 2c · Șabloane, calculat | La deschidere 2.156,07 săgeata proprie estimată este 10,83, compensată prin calare la 0,288°. La 2 N suplimentari rezultă 3,99 vertical sau 1,87 lateral. Se măsoară rigiditatea prinderii, sarcinile și degajarea nervurilor, capetelor și tivurilor, cu extremitatea de evacuare liberă. |

## 3 și 4 · Transfer, apăsare și ritm

| Punct și stare | Constatare și condiție de acceptare |
|---|---|
| 3a · LF–F1, parțial | [Racordul R36](../modules/Longitudinal/LF_Interfete_si_retete.json) dă 1,585 între deget și rolă și 1,162 către bandă. [Buzele F1 din R35](../modules/F1/Audit_lama_transfer_R35.md) sunt la circa 1,54 / 1,55 sub tangente. Se verifică ambele sensuri pe întregul rost 24…52 cu bătaie, îmbinare, grosime și tiv real, fără cădere prematură sau muchie expusă. |
| 3b · 21/22, deschis | Se verifică apăsarea elastică după 41/42 din brevet, adaptarea la trei straturi și tivuri și posibilitatea antrenării locale de la fiecare casetă. |
| 3c · 31/32, deschis | Mobilitatea verticală rămâne pasivă, cu arcuri reglabile simetric. Materialul ridică rolele. [Extremele de 66 și 70](R35_Pivoti_coaxiali.md) sunt poziții de calcul. La pachetul ipotetic de 72 rămân 4,50 la 31 în 49. Se măsoară forța la intrare, presiunea, compensarea benzilor, cursa, cuplul de pornire și tracțiunea. [Estimările de 72 / 61 N](Presoare_numar_role_si_tractiune.md) rămân ilustrative. |
| 3d · Antrenarea benzilor presoare, deschis | Se compară transmisia de la 34 la axe fixe pe fiecare casetă cu motoare separate. Se verifică sensul și viteza liniară la contact pe toată bascularea, cursa B și compensarea. Alunecarea sau întinderea prosopului impun revizuirea soluției. |
| 4a · P1 · Acționare 28 + 29, deschis | [Registrul comercial](../Atelier/R36_Comercial.csv) marchează R36-28-29 blocat. Cronograma presupune mers solidar. Interaxul alimentării de circa 355 nu permite stocarea unui prosop de 900. Se dimensionează motorul la sarcina cumulată și transmisia laterală protejată după diametrele efective, raport, efort radial, pretensionare și acces. Cu F1-A, F1-B și 34 independente, patru motoare principale rămân un obiectiv. |
| 4b · P1 · Frânare, calculat | [La 700 mm/s²](R36_Control.md), pentru 180 / 250 / 300 mm/s oprirea ideală cere 23,14 / 44,64 / 64,29. Se adaugă distanța din latența măsurată. [M34 candidat](../modules/Transport34/M34_Montaj.md) oferă nominal circa 174 mm/s în calcul. Se compară reductoarele melcate și cilindrice la inversări repetate, cu encoder, VFD vectorial, plajă de frecvențe, răcire și bilanț de frânare. |
| 4c · P1 · Ritm, simulat | [Loturile de șase](../control/R36_cronograma.py) indică F1 + 34 drept limită în 12 scenarii. Pasul este 21,66…26,07 s la 180, 16,12…19,78 s la 250 și 13,82…17,19 s la 300. Pornirea următoare cere lame retrase, zonă liberă, rezervare aval și accept 50. Se repetă cu timpi măsurați ai cilindrilor, spațiere reală, lipsă accept și blocaj aval. |

## 5 · P0 · Registre, montabilitate și limitele verificării

| Punct și stare | Evidență R36 | Ce lipsește |
|---|---|---|
| 5.1 · Comercial, blocat | [235 de poziții](../Atelier/R36_Comercial.csv), dintre care 34 candidate și 201 blocate. 156 fără cod sau standard, 231 fără desen sau STEP oficial în câmpul dedicat. | Se descompun grupele în articole, inclusiv protecții, electrice, senzori, pneumatică și fiecare fixare. Se confirmă cantități, cod, variantă, clasă, furnizor, fișă datată și toleranțe. Se modelează variantele exacte cu borne, ventilator, flanșe, butuci, pene, porturi și accesorii la ambele capete de cursă. |
| 5.2 · Îmbinări, blocat | [147 de grupe](../Atelier/R36_Imbinari.csv), toate blocate. 101 fără cuplu și 147 fără filet util documentat. R36-J40 are 7,5 angajare geometrică într-un obraz de 8. R36-M34 are 0,5 de la cap la nervură. | Se confirmă coordonatele, orientarea, standardele și clasele, pasul, porțiunea netedă, adâncimea efectivă, capul, piulița, șaibele, distanțierele, ieșirea și rezistența. Se verifică fundul găurii, blocarea, cuplul și gabaritul sculei în mișcare. |
| 5.3a · Control axial, nominal | [43 de tamburi](Jocuri_R36.md) și [rezultatele pe capete](Jocuri_R36.csv). Minim 11,6 la T34, rezervă 1,6 față de 10. Sprijin rămas de 1 la muchie pe F1 19/20 și T34. Garda discului de rampă este 0,2. | Se cumulează abaterile de sudură, bătaia, dilatarea, deformarea, jocurile lagărelor, migrarea axială și laterală și efectul îmbinării. Se verifică sprijinul inelelor și accesul la ungere. |
| 5.3b · Controale locale, eșantionate | [LF](../modules/Longitudinal/LF_Audit_geometric.json) are 37 de perechi, 52 de poziții inclusiv 16 suplimentare de parcare și încă 4 combinații extreme de întindere. [M34 și J40](R36_Interfete_locale.json) au 150 de controale, cu B la −12 / 0 / 8 / 16. Nicio interferență raportată peste pragul de 0,5 mm³ în aceste teste. | Se parcurg continuu cursele LF, F1, 35, 37 și presoare, inclusiv combinațiile permise de PLC sub sarcină. Pentru fiecare pereche se consemnează contactul intenționat sau interferența, poziția, distanța minimă, toleranța și remedierea. |
| 5.3c · Ansamblu, parțial | [Patru configurații GLB](../Ansamblu/Audit_interfete.json) și [controlul Intrare](../Ansamblu/Audit_intrare.json) cu [modelul suplimentar](../Ansamblu/R36_Intrare_rampe.glb) au câte șase module. [Recitirea STEP fațetat](R36_STEP.json) în configurația Mâini confirmă 3.012 solide, 1.901.676 fețe, muchii orientate în perechi și volume pozitive. Arhiva necesită [volumul 001](../Ansamblu/R36_Ansamblu_J40.7z.001) și [volumul 002](../Ansamblu/R36_Ansamblu_J40.7z.002). | Recitirea nu acoperă controlul global în OpenCascade. Se reimportă ansamblul complet cu fixări și componente confirmate. Se probează introducerea și extragerea șuruburilor, axelor, lagărelor, benzilor și motoarelor, accesul cheilor, razele cablurilor și furtunurilor și demontarea apărătorilor. |
| 5.3d · Atelier și manual, parțial | [BOM R36](../Atelier/BOM_R36.csv) și [controlul pieselor](../Atelier/Control_1la1.json) cuprind 117 repere de placă și 67 de strunjire. [Manualul istoric](Executie_si_montaj.md) indică alte axe LF și jetul 39. Pentru R36 se folosesc axele Y/Z −545 / 898,712 și 2460,64 / 922,802 și numai J40 la dublu. | Se reconciliază fiecare ID cu CAD, fișa finală, [DXF](../Atelier/DXF) și [STEP](../Atelier/STEP). Se completează stările îndoite, desfășuratele la scară naturală, ajustajele, găurile, filetele, razele, sudurile și manualul cu ordine, cantități, scule, cupluri, reglaje, secțiuni, vederi explodate și demontare. |

Pentru revizuirea reazemelor și a transportului se consultă [SKF, pagina 51](https://cdn.skfmediahub.skf.com/api/public/0901d196807026e8/pdf_preview_medium/0901d196807026e8_pdf_preview_medium.pdf#page=51) și [Forbo, pagina 16](https://www.forbo.com/media/document/c9fcc482-cdbf-40d2-ad1e-9474598ee7a7#page=16). Acceptarea fiecărui articol cere documentația variantei livrate.

### Tablă de 3 mm față de 5 mm

**R36 păstrează grosimea de 5 mm la toate cele 28 de plăci analizate.** [Registrul celor 15 tipuri](R36_Tabla.csv), [rezultatele](R36_Tabla.json) și [calculul](../tools/tabla_r36.py) pornesc de la ariile nete. Varianta de 3 mm nu s-a aplicat în CAD.

| Domeniu | Masă la 5 mm | Masă la 3 mm fără ranforsări | Evaluare |
|---|---|---|---|
| Toate cele 28 de plăci | 65,34 kg | 39,20 kg | 26,14 kg economie brută maximă |
| Cei doi obraji T34 | 37,27 kg | 22,36 kg | Cu reborduri de 3,88 kg și dubluri de 1,52 kg rezultă 27,76 kg și economie estimată de 9,51 kg |
| Obraji 31/32 | 18,07 kg | 10,84 kg | Se păstrează 5 pentru înecurile M8 și filetul M6 |

Pentru o fâșie plană de aceeași lățime, reducerea la 3 păstrează 21,6% din rigiditatea la încovoiere. La aceeași sarcină și deschidere, săgeata crește de 4,63 ori și tensiunea de 2,78 ori. Exemplul simplu rezemat la 100 N, lățime 50 și deschidere 150 dă 0,064 față de 0,298 săgeată. Acest exemplu nu dimensionează obrajii.

Studiul T34 presupune două întoarceri de 25 pe lungimea de 1.647 a fiecărui obraz și dubluri de 2 la cele zece reazeme fixe și consola M34. Se păstrează planele de reazem. Înainte de adoptare se verifică îndoirea, flambajul local, oboseala la inversare, sudura, paralelismul axelor, accesul și jocurile cu sarcini reale. Obrajii alimentării se pot evalua ulterior. Pentru piesele scurte economia trebuie comparată cu necesarul de ranforsare și fixare.

## 6 · Protocol de acceptare și riscuri

1. **Înainte de energizare** se închid evaluarea de risc, apărătorile, interblocările, oprirea de urgență, izolarea electrică și pneumatică, disiparea energiei stocate și prevenirea repornirii. Se documentează deblocarea în siguranță și se validează separat funcțiile de protecție, conform planului de evaluare și [recomandărilor HSE pentru mentenanță](https://www.hse.gov.uk/work-equipment-machinery/maintenance.htm). Simularea offline nu asigură protecția operatorului.
2. **La controlul static** se verifică întâi montabilitatea și cursele cu energiile izolate. După acceptul de siguranță se măsoară în gol sensurile, urmărirea benzilor, forțele arcurilor, curenții, timpii de oprire și confirmările. Se testează pierderea encoderului, senzorii blocați, poziția 35 neconfirmată, lipsa presiunii și blocarea evacuării.
3. **La probele textile** se folosesc toate cele patru formate, uscate și umede, 500–600 g/m², cu tiv uzual și voluminos. Se începe centrat. Se verifică apoi ±20 și ±1° inclusiv combinat, pe banc protejat, după tratarea deficitului W500. Se înregistrează lățimea reală, umiditatea, grosimea sub presiune, tracțiunea, alunecarea și abaterea tivului marcat la ieșirea LF.
4. **La predare și pliere** se corelează imaginea marcajului median cu encoderul, momentul cedării F1, pozițiile 35/37, cursa 31/32 și impulsul J40. Se măsoară abaterea pliurilor, orientarea tivului și eliberarea completă la 50. Se respinge orice prindere, pierdere a controlului textilelor, inversare suplimentară sau jet la rețeta simplă.
5. **Pentru anduranță și recepție** se repetă ciclurile la vitezele aprobate în urma probelor, cu spațiere reală și întreruperi aval. Pentru fiecare lot se raportează ciclurile încercate și reușite, blocajele pe stație și la 1.000 de cicluri, timpii mediani și percentila 95, erorile de pliere, temperatura și uzura. Se stabilesc înaintea probelor toleranțele de produs și pragurile de acceptare. [Fișa de recepție](Receptie_prototip.md) se completează cu revizia, instrumentele, măsurătorile și decizia fiecărei probe.

Eliberarea pentru fabricație cere închiderea punctelor deschise, concordanța documentației cu piesele și rezultatele fizice semnate. Documentele R35 și încercările digitale R36 rămân trasabile separat.
