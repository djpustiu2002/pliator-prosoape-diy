# F1 R28 · Ciclul complet și riscul de agățare

Aceasta este analiza reviziei anterioare. Pentru piesele modificate și ultimele rezultate, consultă [R29](F1_Ciclu_R29.md).

Am rulat secțiunile Y/Z ale celor patru bucle de bandă, cele două buze îndoite, cursa limbii și preluarea către banda 34. Traseul este urmărit din momentul predării din longitudinal până când F1 se eliberează. Modelul folosește un traseu cinematic pentru prosop și o aproximație cvasistatică pentru cedarea B. Drapajul, frecarea, aerul, accelerațiile și deformația tridimensională a colțurilor cer măsurători la prototip. [Modelul și intrările](../modules/F1/simuleaza_ciclu.py) · [Rezultatele numerice](../modules/F1/Audit_ciclu_R28.json)

## Ordinea mișcărilor

1. **Alimentare.** B este pe opritor, limba sus, A și B în sensul alimentării. Tivul pleacă de pe A, traversează buza A, rostul și buza B, apoi trebuie detectat pe B.
2. **Centrare.** Encoderul poziționează jumătatea prosopului deasupra rostului. A și B frânează sincron. Ultima parte a prosopului se află încă în amonte de intrarea F1. Masa longitudinală 29 trebuie să urmărească avansul și oprirea lui A cât timp ține aceeași bucată.
3. **Inversare.** A trage înainte, B înapoi. Limba pornește după confirmarea sensurilor opuse și a sincronismului. Criteriul existent urmărește avansul fiecărei benzi înaintea comenzii de coborâre. În scenariul cinematic, vârful limbii ajunge la traseul textilului aproape de −4,25°. Cu o coborâre liniară ilustrativă de 0,32 s și 180 mm/s, benzile parcurg aproximativ 41 mm de la comandă la acel punct. Se măsoară acest avans pe prototip înainte de reglarea vitezelor de captură.
4. **Formare și cedare.** Limba din inox formează pliul. Dacă cele trei straturi de pe partea B ocupă jocul disponibil și efortul depășește preîncărcarea, B se îndepărtează de A. Articulația mută limba lateral cu jumătate din cursa lui B. După confirmarea capturii, limba se ridică, iar semipliurile continuă spre 34.
5. **Tiv și predare.** B aduce tivul din față, în sens invers, până la buza B. Acesta este un al doilea contact cu o margine de tablă, ulterior inițierii pliului. B revine la opritor după eliberarea traseului. În model, 34 preia în poziția 49 pentru prosopul de mâini și în poziția 47 pentru traseul către F2.

Brevetul dimensionează rostul în funcție de grosimea textilelor, permite o deschidere temporară la introducerea materialului și descrie echilibrarea pneumatică la presiune redusă. Buzele îndoite și pozițiile raportate aici aparțin R28. [Brevet Jensen, US5540647A, fig. 2–5](https://patents.google.com/patent/US5540647A/en#description) · [Secvența de control R28](F1_Secventa.md)

## Prosop de mâini 50 × 90 cm

Cu B plecând din **−12 mm**, rostul buzelor este **26 mm** la alimentare. La grosimea de probă de **7,5 mm pe semipliu**, cedarea calculată este **2,48 mm**. Rostul la buze devine **28,48 mm**. La limita inferioară a limbii, jocul pe B este **7,28 mm** și compresia rezultată în aproximație **0,22 mm**, față de **1,46 mm** cu B menținut fix. La 180 mm/s, tivul din față revine la buza B după aproximativ **2,33 s** de deplasare efectivă în sens invers. Lungimea susținută în spatele rostului este de **866 mm** până la ultima tangentă a B, suficientă pentru jumătatea de **450 mm**.

## Prosop de piscină 100 × 200 cm

Am pornit ilustrarea cedării cu B la **+8 mm**, astfel încât să existe cursă disponibilă până la opritorul +16. Grosimea de probă de **18 mm pe semipliu** produce o cedare calculată de **3,42 mm**. Rostul la buze trece de la **46 mm** la **49,42 mm**, iar compresia locală pe B este **0,27 mm**, față de **1,98 mm** cu B fix la +8. Cu B la opritorul +16, rezerva mecanică de deschidere este zero.

La centrare, tivul depășește ultima tangentă a lui B cu **125 mm** în scenariul +8 și cu **121 mm** la opritorul +16. Această porțiune poate urmări rola sau atârna în spate. Revenirea estimată de **5,33 s** presupune că B poate trage din nou capătul înapoi. Secțiunea CAD verificată în axa X700 arată că rola se termină în jurul lui Y3750, iar tivul ar ajunge la Y3835–3839. Pentru susținerea întregii jumătăți, varianta de dimensionat este prelungirea casetei și a aceleiași benzi reversibile cu **160–180 mm utili**, cu rezervă pentru așezare și frânare. Deplasarea tamburului de capăt în continuarea pantei de 2,78° adaugă 7,8–8,7 mm pe verticală. Astfel, textilele păstrează o singură suprafață activă în acea zonă.

La trecerea orizontală, spațiul vertical nominal scade la **11,80 mm** sub presorul 21 și la **6,82 mm** sub presorul 22. Am măsurat secțiunile la pas de 0,25 mm. Pachetul ipotetic de 7,5 mm cere 0,68 mm de compresie sau ridicare pe B. Pentru 18 mm, diferențele sunt **6,20 mm pe A** și **11,18 mm pe B**. Deschiderea casetei deplasează împreună benzile 20 și 22. Degajarea verticală dintre ele rămâne aceeași. Pentru piscina groasă trebuie verificată compresia reală și, dacă aceasta e insuficientă, proiectată o deschidere controlată a presorului. În animație, continuarea ciclului după presor presupune că pachetul a trecut.

## Buzele în ambele sensuri

| Loc urmărit | Tiv pe tangenta nominală | Tiv coborât cu 1 mm față de tangentă | Ridicare necesară dacă tivul urmează rola |
|---|---:|---:|---:|
| Intrare la buza A | +0,19 mm | −0,81 mm, intersectează buza în secțiune | 3,60 mm |
| Revenire pe buza B | +0,32 mm | −0,68 mm, intersectează buza în secțiune | 4,78 mm |

Marjele de la fiecare bandă către propria buză sunt aceleași la ambele formate. B și buza ei se deplasează împreună. Cedarea mărește jocul pentru introducerea pliului. Jocul dintre marginea tivului și buza B depinde în continuare de nivelul lor relativ. După traversarea rostului în sensul alimentării, diferența dintre prelungirea feței A și muchia dinspre bandă a buzei B este **8,73 mm** la formatul mic și **6,88 mm** la cel mare în scenariile ilustrate. Valoarea presupune că tivul își prelungește direcția fără să se lase peste deschidere.

Marjele pentru tiv se raportează la fața lui inferioară. Grosimea intră separat în calculul limbii și al canalului. Valoarea de **1 mm** este o probă de sensibilitate aplicată independent la cele două contacte. Forța echivalentă de preîncărcare de 0,20 N, rigiditatea B de 0,10 N/mm și rigiditatea locală echivalentă a straturilor de 2 N/mm sunt ipoteze ilustrative pentru secțiune. Ele nu sunt forțe totale sau valori de presiune reglabilă ale cilindrului.

Pe banc, se măsoară partea inferioară a tivului în centru și la ambele colțuri, la intrarea peste A și la revenirea peste B. Marcajele pe mijloc și pe capete permit verificarea deplasării înainte de contactul limbii, alunecării la inversare și preluării dincolo de capătul lui B. Se verifică separat timpii de răspuns ai celor două benzi și ai cilindrului, pragul de cedare și eliberarea completă a rostului. Pozițiile și grosimile din scenarii servesc auditului. Referința PLC păstrează rezerva pasivă implicită de 0 mm până la măsurare.
