# Prompt de execuție pentru Codex — audit industrial ATF-01

**Instrucțiune de pornire:** citește acest fișier integral și execută sarcinile de mai jos în repository. Nu te limita la un rezumat al auditului.

## Rol și obiectiv

Acționează ca inginer mecanic senior, specialist în utilaje industriale de finisare a textilelor, proiectare CAD, pneumatică, transmisii și automatizare. Obiectivul este să ajungem la o mașină industrială de pliat prosoape robustă, compactă, ușor de fabricat local și întreținut, cu cât mai puține componente speciale, fără a sacrifica fiabilitatea. Folosește soluțiile industriale documentate ca repere de inginerie, nu copia nevalidată a unui produs.

Prosoape prioritare: 500×900 și 700×1400 mm, frotir 500–600 g/m²; păstrează în analiză celelalte formate dacă sunt cerute de revizia activă. Plierea longitudinală trebuie să depună succesiv marginile și să elibereze pachetul fără deformare sau tragere înapoi. Plierea transversală, evacuarea și stivuirea trebuie analizate ulterior în contextul fluxului complet. Configurația finală și dimensiunea pachetului trebuie determinate din rețetele aprobate, nu presupuse identice pentru toate formatele.

## Etapa 1 — sincronizare și audit independent al stării reale

1. Verifică branch-ul, commit-ul curent, git status și instrucțiunile AGENTS.md aplicabile. Nu suprascrie modificările locale ale utilizatorului. Citește README.md, documentele de stare și revizia activă. R39-C era activă la redactarea acestui prompt; dacă există o revizie mai nouă, folosește-o drept bază și explică diferențele.
2. Citește integral [AUDIT_SURSE_INDUSTRIALE_2026-12-16.md](AUDIT_SURSE_INDUSTRIALE_2026-12-16.md), inclusiv anexele, linkurile, imaginile și recomandările. Inspectează fișierele CAD, sursele parametrice, secțiunile, rețetele, BOM, testele, simulările și riscurile existente. Verifică dacă ipotezele auditului sunt încă valabile.
3. Nu accepta automat nicio concluzie anterioară, nici din audit, nici din proiectul propriu. Verifică fiecare ipoteză importantă în documente originale și prin calcule, secțiuni sau măsurători disponibile. Distinge clar între fapt verificat, estimare, inferență, ipoteză și rezultat al simulării. Dacă nu ai acces la o sursă, marcheaz-o indisponibilă, nu inventa informații.

## Etapa 2 — exploatarea efectivă a documentației externe

Deschide și analizează cu prioritate:
- Jensen EP0505318B1, EP1295982A1, manualele ALPHA T5 6F0373 și Butterfly Fox M6D0459; sprijin lateral antrenat, poziția lamelor, ghidaje, șabloane, reglaj, coduri și dimensiuni ale componentelor.
- Electrolux Towel Folder 1.3 SN14945 pp.34–35, SN13587 pp.38 și 102–104, 107; documentație VEGA și desenul 23002051_1. Verifică numerotarea PDF versus pagină imprimată.
- Girbau FT-MAXI pp.51, 53, 55, 59, 61–71 și fotografiile FTQ.
- CLM CN216445675U, toate cele șase planșe; alternative pentru acționare independentă a lamelor.
- Baiqiang CN202953605U, CN203187998U și Sea Lion CN102605600A, CN101760949A; reglaj simetric și mecanisme industriale.
- OLMA: ghidarea și tensionarea benzilor; Yamamoto FT10BT/FT12B: acționări și montaj; B&C PF p.39 și p.50–52: fotografii transmisie, trasee și dimensiuni.
- Celelalte surse relevante din audit în funcție de modul; nu consuma timp pe proiecte casnice sau modele demonstrative irelevante.

Pentru fiecare sursă utilă, notează modelul exact, ediția, pagina/figura, reperele, dimensiunile, interpretarea mecanică și limitele. Verifică vizual imaginile și planșele, nu doar textul extras. Nu scala un brevet pentru a obține cote de fabricație. Nu presupune că două utilaje cu aspect similar au același CAD. Nu redistribui documentație comercială fără drept; păstrează linkuri și analize proprii, iar fișierele externe numai în condițiile licenței. Nu cumpăra proiecte sau componente fără aprobarea proprietarului.

Construiește un registru deduplicat al surselor (CSV sau Markdown), cu stări explicite: accesibil, text verificat, desen verificat, CAD inspectat, inaccesibil, nevalidat. Prioritizează desenele cotate și cataloagele de piese față de broșuri.

## Etapa 2B — reconstrucția sistematică Jensen din catalogul de piese (obligatorie înaintea reproiectării LF)

Nu trata Jensen doar ca inspirație. Reconstruiește digital, cât permite documentația publică și licențiată, fiecare subansamblu relevant pentru plierea longitudinală (LF), apoi compară cu proiectul ATF-01. Începe cu ALPHA T5 / Tematic Pro, manual 6F0373, capitolul VIII, planșele 4–6 și 21–22; verifică separat Butterfly Fox M6D0459, cap. 13.2.5 și paginile 418–421 indicate în audit. Nu combina piese sau cote între modele/versiuni fără verificarea compatibilității. Verifică paginile originale și desenele explodate vizual; auditul este un index, nu o confirmare dimensională.

1. Inventariază fiecare reper din planșele explodate: număr de poziție, cod OEM, denumire, cantitate, material dacă este documentat, dimensiuni, interfețe, rol cinematic, pagină/figură, link și nivel de încredere. Identifică subansamblurile și ordinea de montaj. Marchează explicit planșele lipsă sau neaccesibile.
2. Caută după fiecare cod OEM și echivalent comercial documentat; pentru rulmenți, bucșe, lagăre, axe, role, curele, fulii, cilindri, motoare și ghidaje verifică fișele tehnice și CAD-urile de producător. Nu deduce un cod comercial doar din asemănarea vizuală. Puncte de plecare (valori raportate în audit, obligatoriu de reverificat): ax 426C2630 Ø30×1205, rolă CN5080039 Ø51×2×1200, șablon 426C2570 60×2175, cilindru 5030658 Ø32×360, bucșă 5010096 Ø20, curele 71210850 și 5100054, ghidaj/placă 406C0420/406C0460; pentru Fox, lamele 426D3930/426D0960, șabloanele 406D7810/406D7800, patina 406D1650, fulia 409B0020 și lagărele 5098637/5098638.
3. Reconstituie geometria și lanțul de cote pentru suportul central și lateral, lame, șabloane, ghidaje, transmisii și tensionare, role, lagăre, cilindri, mecanismul de reglare simetrică și prinderile. Verifică în mod special șicanele/ghidajele textile și relația lor cu lamele și benzile, fără a presupune existența sau forma lor dacă planșele nu o confirmă. Folosește secțiuni, fotografii, scheme pneumatice și brevete pentru verificare încrucișată. Determină traseele benzilor și cursele efective; verifică dacă suporturile laterale și șabloanele se repoziționează împreună sau independent.
4. Clasifică fiecare cotă: C = confirmată prin desen cotat sau fișă tehnică exactă; D = dedusă prin lanț de cote documentate; E = estimată din imagine, cu metodă, toleranță și interval; N = necunoscută. Un desen explodat poate fi schematic sau distorsionat; nu scala global imagini, brevete sau vederi în perspectivă. Estimează numai dacă geometria și referințele independente justifică metoda. Nu promova E/N în cote de fabricație.
5. Construiește un ansamblu CAD parametric separat, de referință, Jensen LF (nu modifica modelul ATF-01 în această etapă). Modelează piese cu cote confirmate, proxy-uri parametrice pentru necunoscute, constrângeri, axe și legături cinematice; nu inventa geometrii ascunse. Generează vederi explodate, secțiuni și poziții extreme/intermediare pentru ambele formate de prosop. Verifică coliziuni, aliniere, acces, transmiterea mișcării și anvelopa textilului. Arată explicit ce se poate reconstitui și ce nu.
6. Compară reper cu reper și subansamblu cu subansamblu referința Jensen cu R39-C sau revizia activă. Propune doar modificări motivate prin funcție, simplitate, cost, fiabilitate și fezabilitate locală. Nu copia necritic piese proprietare; verifică drepturile aplicabile înainte de utilizare comercială. Păstrează modulele F1/F2 suspendate conform reviziei active; continuă reconstrucția lor documentară ulterior, după prioritatea LF.
7. Livrabile suplimentare obligatorii: JENSEN_LF_RECONSTRUCTIE.md (surse și mecanică, cu planșe/pagini și linkuri), JENSEN_LF_REPERE.csv (inventarul complet și proveniența), JENSEN_LF_COTE.csv (clasificare C/D/E/N, intervale și metoda), JENSEN_LF_COMPARATIE_ATF.md (diferențe, soluții, decizii și blocaje), model CAD parametric de referință și vederi/secțiuni generate dacă instrumentele permit. Raportează acoperirea reală a reperelor și cotelor, nu un procent inventat. Dacă documentația este incompletă, finalizează porțiunea demonstrabilă și enumeră exact ce trebuie măsurat sau obținut. Nicio cotă estimată critică nu autorizează fabricația.

**Poartă de decizie:** înainte de schimbarea arhitecturii LF, livrează inventarul, reconstrucția documentată și comparația tehnică. Nu confunda fidelitatea vizuală cu validarea funcțională. Continuă etapele următoare numai în măsura în care dovezile și deciziile aprobate permit.

## Etapa 3 — problema critică LF: rezolvă mecanica, nu cosmetica

Reconstituie traseul prosopului în secțiuni transversale și longitudinale pentru fiecare format și fiecare fază. Verifică preluarea de pe alimentator, susținerea cozii, urcarea pe racorduri, aderența benzilor centrale, frecarea pe lame și șabloane, oprirea, depunerea primei margini, revenirea lamei fără tragerea tivului, depunerea celei de-a doua margini, retragerea și evacuarea pe la capetele libere ale șabloanelor. Verifică inclusiv grosimea și tivurile, deformarea după spălare și introducerea excentrică/oblică.

Compară cel puțin aceste arhitecturi:
A. configurația activă R39-C (sau succesoarea ei), cu benzi centrale și lame portante;
B. mecanism cu sprijin lateral antrenat inspirat de Jensen, inclusiv benzi repoziționabile la schimbarea formatului, nu la fiecare prosop; analizează separat pieptenii mobili și ghidarea curelelor;
C. lame cu acționare electrică independentă inspirată de CLM/Yamamoto; tratează acționarea ca subvariantă dacă nu schimbă traseul textilului;
D. pliere cu aer pentru prosoape mici, numai dacă există argumente și teste suficiente; păstrează mecanica drept referință pentru frotir greu.

Pentru fiecare: evaluare a tracțiunii, geometriei, curselor, forțelor, rigidității, masei mobile, reglajelor, uzurii, riscului de blocare, accesului la service, costului estimativ, disponibilității componentelor, complexității de construcție și timpului de ciclu. Nu inventa prețuri verificate; separă estimările de oferte. Verifică distinct reglajul șabloanelor și cursa efectivă a lamelor. Compară șurub cu filete opuse, curea dințată cu ramuri opuse și mecanism cu biele. Preferă piese standard, tablă debitată/îndoită și cadru sudat sau asamblat, cu acces la reglaje.

Dacă varianta activă este corectă, păstreaz-o și documentează de ce. Dacă nu este, propune și modelează alternativa argumentată într-o revizie nouă, fără a distruge baza existentă. Evită adăugarea inutilă de mecanisme, motoare sau actuatoare. Nu pretinde că o simulare textilă simplificată confirmă funcționarea reală.

## Etapa 4 — proiectare, simulare, audit și probe

- Actualizează calculele de tracțiune cu ipoteze explicite și analiză de sensibilitate. Identifică exact măsurătorile fizice necesare: coeficienți de frecare pe ambele mese, rezistența la trecerea tivului, efectul susținerii cozii, forța lamelor. Nu inventa valori măsurate.
- Verifică toleranțele, alinierea rolelor și ghidajelor, planeitatea lamelor, jocurile, fixările, pozițiile senzorilor, spațiul actuatorilor, traseul cablurilor și furtunurilor, zonele de strivire, accesul pentru curățare și deblocare.
- Verifică secvențele cinematice în poziții intermediare și extreme; unde este posibil, verifică întreaga traiectorie și coliziunile, nu doar poziții nominale. Include textilul sau o anvelopă realistă a grosimii în modelul de studiu. Evidențiază limitele modelului.
- Folosește instrumentele CAD și testele existente în repository. Rulează verificările disponibile și raportează comanda, rezultatul, erorile și ce rămâne neacoperit. Nu modifica teste doar pentru a obține rezultat verde.
- Generează desene/section views clare, modele 3D și simulări de studiu pentru variantele relevante; etichetează direcția prosopului, șabloanele, lamele, benzi, role și acționări. Păstrează fișierele native parametrice și documentează reproducerea lor.
- Definește probe fizice etapizate pe prosoape reale și criterii de acceptare propuse: precizia pliului, tracțiune, repetabilitate, lipsa blocajelor, eliberare tiv, timp ciclu, recuperare sigură. Dacă nu ai utilaj fizic, marchează probele ca necesare, nu executate.
- Nu elibera desene de fabricație sau comenzi de piese înainte de validarea critică LF și aprobarea proprietarului. Evaluarea riscurilor mașinii, protecțiile, interblocările și oprirea sigură sunt obligatorii înainte de probe motorizate; controlul funcțional nu înlocuiește funcțiile de siguranță.

## Etapa 5 — F1/F2, transmisie și stivuire

Păstrează modulele F1/F2 suspendate în ceea ce privește integrarea finală până la validarea LF, dacă aceasta rămâne decizia reviziei active. Poți analiza documentar și pregăti alternative fără să modifici interfețele aprobate.

Studiază explicit posibilitatea prelungirii benzilor LF pentru F1, astfel încât doar transportorul reversibil să aibă acționare independentă, dacă fluxul și timpii permit. Verifică sincronizarea vitezelor periferice, raporturile de transmisie, sensurile independente, tensionarea, rolul rolelor presoare și compensarea grosimii. Nu presupune că un singur VFD permite control independent pentru două motoare. Compară cu documentația B&C, Girbau, Yamamoto, CN222225545U și CN107503101A. Pentru stivuitor, compară transportor retractabil și depunere fără deplasarea pachetului, folosind CN202429664U, CN203199767U și modelele CAD relevante, numai dacă sunt licențiate.

## Etapa 6 — livrabile obligatorii în GitHub

Alege un director de audit/revizie nou, compatibil cu structura proiectului, și salvează:
1. AUDIT_TEHNIC.md — verdict independent, probleme ordonate după severitate, referințe exacte, decizii adoptate/respinse și justificarea lor.
2. REGISTRU_SURSE.csv sau .md — documentele verificate, pagini, linkuri, cote, stări și limitări.
3. COMPARATIE_VARIANTE.md — matrice tehnică A/B/C/D, calcule și decizia de arhitectură argumentată.
4. PLAN_TESTE.md — proceduri fizice, criterii propuse și blocaje; nu marca probele fizice ca efectuate.
5. BOM_DIFERENTIAL.csv — numai de studiu, cu componente noi/eliminate, cantități, specificații preliminare și estimări marcate. Nu folosi BOM ca autorizare de cumpărare.
6. Surse CAD, desene și simulări ale variantelor efectiv modelate, cu instrucțiuni de regenerare, raport de verificări și capturi relevante.
7. Actualizează README/STATUS ale reviziei în mod transparent: starea reală, ce este validat, ce nu, linkuri către livrabile și următorul pas.

Nu crea rezultate fictive. Dacă lipsesc informații esențiale, finalizează partea posibilă, documentează blocajul precis și solicită numai măsurătorile/deciziile indispensabile. Nu te opri după simpla listă de sugestii: execută analiza și implementarea digitală justificată în limita accesului și a instrumentelor disponibile, păstrând separarea dintre studiu și fabricație.

La final, verifică git diff, fișierele generate și rezultatele testelor. Fă commit-uri coerente, fără secrete, fișiere terțe neautorizate sau modificări străine. Respectă fluxul de lucru al repository-ului; nu rescrie istoricul și nu forța push. Publică modificările pe GitHub dacă ai acces și acest lucru este permis de fluxul proiectului; altfel raportează exact ce rămâne local. Prezintă utilizatorului linkurile, commit-urile, deciziile tehnice, testele efectuate și blocajele reale.

**Criteriul principal de succes:** o soluție longitudinală demonstrabil mai robustă sau o justificare tehnică solidă pentru păstrarea configurației actuale, cu documentație verificabilă și plan de validare reală. Nu confunda complexitatea CAD, numărul de fișiere ori absența coliziunilor digitale cu funcționarea industrială a utilajului.
