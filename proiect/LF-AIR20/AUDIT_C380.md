# C380 · verificarea montajului și decizii după audit

[Promptul din 18 decembrie](../../AUDIT_C380_OEM_TRANSMISII_MESE_BOM_2026-12-18.md) · [Montaj de referință](ansamblu/README.md) · [Scanare integrală](ansamblu/Audit_integral.json) · [Comparația LF](COMPARATIE_VARIANTE.md)

**Decizie înaintea modificării configurației.** Păstrăm C380 cu cele trei reductoare drept reper. Nu se aprobă debitare sau cumpărare. Se separă schimbările de montaj de variantele de transport. Contactele geometrice și dimensiunile din cataloage nu certifică prinderea prosopului. Un pliu ratat, răsucirea sau o agățare blochează avansarea. O cută interioară fără efect asupra funcției se contabilizează separat.

## Rezultatele cerute în §7

| Verificare | Rezultat | Consecință |
|---|---|---|
| [OEM și surse](oem/README.md) | 105 înregistrări, cu statut și pagină. Originalele Girbau și Electrolux au putut fi verificate. Jensen HPU lipsește, Chicago este parțial. | Nu deducem transmisia din coduri izolate. |
| [Mese portante C380-M](mese/README.md) | 1.845 perechi candidate pentru schimbări, fără volum comun peste prag. 91 de prinderi inferioare LF. | Variantele de reazem F1 și evacuare necesită detaliere. |
| [Motor A și eforturi](transmisii/README.md) | Două trepte identice 24/60 intră în transfer. 24/75 și 20/40 eliberează nominal 4,81 mm în secțiunea critică. | Păstrăm ultima variantă pentru verificare cu piese de furnizor. Aderența la B și 34 devine insuficientă în cazul sever. |
| [Contact, traseu și timpi](ciclu/README.md) | Pentru W500, lățime comună minimă 19–21 de 82,67 mm la abateri de centrare în intervalul ±20. Pentru W700 se indexează 47 → 49, cu inversare și J40. | Prinderea directă W500 în 49 fără jet rămâne ipoteză. La 40 m/min plafonul ideal exclusiv este 593 / 527 buc/h. Pragul actual de oprire nu admite această viteză. |
| [Componente candidate](transmisii/BOM_candidat.csv) | Cote și modele disponibile pe subansamble. Lipsesc oferte documentate și o parte din modelele de furnizor. | Fără comandă. Verifică fiecare interfață, apoi planul de 100 de cicluri pe format, descris în dosarul de cicluri. |

Citirea ansamblurilor se face separat. C380 și C380-M reprezintă configurația DUO cu W700. Referința cu patru țevi rămâne în studiul longitudinal. Varianta IEC este analizată prin suprapunere de volume, fără să înlocuiască motorul în ansamblurile complete.

## Comparația arhitecturilor

| Subiect | Evaluare și decizie |
|---|---|
| A, 19.1 | Pentru transportul comun A păstrăm tamburul din față, înfășurare 180° față de 5,77°. R17 are propriul motor pentru 28. B trebuie să inverseze în timp ce A continuă. Motorul și transmisia B se deplasează solidar cu caseta. 34 este și evacuare și organ activ F2. 35 schimbă traseul, 37 preia variația. Nu rezultă un al cincilea motor separat pentru F2. Presoarele presupun antrenare prin contact. |
| Motorizare | Pentru 30 m/min și Ø59,4 sunt necesare 160,76 rot/min. i20 la 68,5 rot/min oferă numai 12,78 m/min. La 1.400 rot/min o singură treaptă i8 cu 24 dinți ar cere 192 dinți pe ieșire, diametru primitiv 305,58 mm la pas 5. Calculul inițial cu două trepte 24→60 este păstrat ca termen de comparație. Datele de montaj motivează treptele diferite din tabel. |
| Lungime | În C380 de la Y−1050 până la capătul piesei mari centrate pe F1, Y2452,8+700, sunt deja 4.202,8 mm fără rolele de capăt. Mutarea motorului din spate nu este suficientă. Pentru maximum 4.000 mm, aducerea liniei F1 la cel mult Y2250, chiar fără rezervă terminală, ar lăsa numai 572 mm de la șablon la lamă. Coada de 700 mm ar mai avea 128 mm de parcurs pe șablon la captură. Pentru 3.700 mm ar mai avea 428 mm, peste tangenta de 309,51 mm disponibilă pentru control. Verifică o punte LF scurtată și profil de frânare diferit înainte de a muta stațiile. |
| Paturi | R17 are 10 benzi și 10 plăci existente cu un joc de aproximativ 0,42 mm. A are deja 14 fâșii de 4 mm, pe trei zone. Comparăm trei tăvi demontabile cu întoarceri în jos, cu spațiul median de racordare păstrat. Pe 34 tronsonul 34.1–34.2 rămâne fix. Tronsonul 34.4–34.5 și ramura după 34.5 se deplasează. Un pat fix sub acestea intersectează cursa sau pierde sprijinul. Păstrăm libere fanta F1, zona pivotantă și intrarea în 34. |
| Format | W500 pleacă direct pe 34 în 49 spre ieșire, fără impuls J40 și fără a doua împăturire. W700 avansează pe 34 în 47 înainte de indexare și inversare cu J40. Comutarea pe alt traseu necesită decizia proprietarului. |
| Aer | Păstrăm referința cu patru țevi și DUO în paralel. DUO are 2 benzi în plus în centru. La ±202, rezerva minimă în modelul de contact LF scade de la 4,01 la −2,85 mm în ipoteza de săgeată de 12 mm. Paturile sub benzi nu acoperă canalul jeturilor. Plierea longitudinală la 500 g/m² și la 600 g/m² rămâne de demonstrat. |

## Corecții aplicate în modelul de referință

1. **R17.** Vechiul capac intersecta suporturile, un fus și lagărele. Am înlocuit construcția cu o carcasă locală demontabilă pe trei coloane. Am deplasat ambele fulii și cureaua cu −5 pe X, am trecut la capete înecate la motor și am inclus cele patru șuruburi B14. Am degajat reazemul la senzor și am rectificat conturul guseelor. Verifică rigiditatea capacului, acoperirea la toate reglajele, spațiul cheii, lungimea de angajare a fuliei, accesul la gresor și răcirea R17.
2. **Motor A.** Consolă cu reglaj ±5, șaibe de capăt și șuruburi M6 pe cele două fulii. Modelul de studiu folosește Ø18 pe ambele butucuri și retragerea fusului cu 0,3. Sensul corpului spre +Y. Verifică montarea penei, alunecarea pe fante și reținerea fusului prin reductor.
3. **Motor B.** Fusul și arborele sunt o piesă în trepte Ø18/20. Șuruburile înecate ajung acum la X447, cu șaibe și piulițe pe interiorul peretelui de 8. Montează mai întâi placa și distanțierele. După instalarea reductorului orientat spre +Y capetele sunt mascate. Pentru cele patru M6 rămân 26 mm până la perete. Confirmă accesul cu bit scurt, poziția cutiei de borne, cursa și raza cablului. Placa și motorul nu trebuie să împiedice revenirea.
4. **Motor 34.** Orientat spre −Y. Am înlocuit trecerea Ø62 cu centrare nominală Ø60,02, refăcut fusul Ø25 cu pană 8 × 7 × 22, locașul butucului și atașarea celor două semicapace cu opt șuruburi M5 și distanțiere de 1. Confirmă toleranța pilotului după sudură, butucii și blocarea axială la inversare. Filetele sunt anvelope simplificate. Grupurile PAM sunt considerate preasamblate.
5. **Presoare.** Diametrul Ø63 a fost ales prin comparație. La Ø55 / 60 / 63 / 65 / 68 jocul dintre bucla 31A și F1 este 9,37 / 6,87 / 5,37 / 4,37 / 2,87 mm. Simultan marja teoretică pe raza flanșei Ø55 spre 34 crește cu jumătate din creșterea diametrului tamburului. Ø63 echilibrează cele două. Aceasta este o cotă proprie. [Cele 57 de configurații](aval/Brate.csv) și [114 poziții de lagăr](aval/Lagare_mobile.csv) dau 5,37 și 5,42 mm la limitele relevante. Verifică greutatea și apăsarea suplimentară, unghiul de atac, tensionarea și oboseala.
6. **Evacuare.** [Șorțul 50](aval/Iesire_50.md) primește o rezervă de 9,76 mm la tangentă, dar lungimea liberă crește la 32,61 mm. Tivul moale se poate curba în rost. Lonjeroanele se prelungesc cu 100, tălpile sunt integral sprijinite și primesc câte două M8 cu tuburi anti-strivire la X395 și 1005, Y1524 și 1595. La punțile LF am înlocuit tijele scurte cu prinderi traversante. La Q am completat reazemele și piulițele. Trebuie verificată introducerea bucșelor în profilul deschis înainte de sudarea capetelor.

## Citirea scanării

Interfețele noi și ansamblul integral au verificări distincte. La [interfețele noi](ansamblu/C380_700.json) am separat explicit cele trei contacte cilindrice pe plase, cu abaterea radială înregistrată. [Verificarea integrală](audit_integral.py) descompune și piesele istorice. În postura statică W700 sunt 2.529 de solide, 6.969 de perechi candidate și 104 volume comune mai mari de 0,5 mm³ după filtrul de cutii. Anterior erau inclusiv interferențe între capacul R17 și receptoare de peste 12.000 mm³. Pragul este de analiză numerică, fără semnificație de toleranță de execuție.

- Cele opt volume de circa 111,51 mm³ sunt la tijele de fixare R17 în zona filetelor receptoarelor. Confirmă găurile pilot, pasul și angajarea. Patru suprapuneri de circa 33,89 mm³ sunt la plăcile înclinate de cadru. Trebuie potrivită suprafața de reazem.
- Apar 30 de perechi inserție–fus la F1, plus alte suprafețe cilindrice, capete, racorduri și corpuri comerciale. Separă contactul intenționat și discretizarea de o interferență reală folosind solidele originale. Niciun semnal nu se închide exclusiv pe motiv că volumul este mic.
- Testul de vecinătate la 0,25 mm grupează 2.527 solide. Două elemente din F1 · lama 07 rămân separate. Verifică fanta, bucșa, oprirea axială și cursa înainte de a le accepta. Vecinătatea nu demonstrează existența unei îmbinări rezistente. Scanarea nu acoperă cablurile, vibrația sau deformarea materialului.

**Blocaje la execuție.** Închide acționările, ghidarea și opritoarele, rezistența la efort, accesul la montaj, protecțiile și oprirea sigură. Efectuează verificările din [planul pentru primul exemplar](control/PLAN_TESTE.md) după integrarea protecțiilor, izolării energiilor și depresurizării. Fără punere în funcțiune pe baza acestor calcule.
