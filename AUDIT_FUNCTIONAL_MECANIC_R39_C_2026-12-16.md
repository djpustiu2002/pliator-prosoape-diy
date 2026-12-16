# ATF-01 — Audit funcțional, mecanic și de constructibilitate
**Cerințe pentru următoarea revizie Codex | 16.12.2026**  
Bază: R39-C, commit `dbefb557eb8d200b3a4a8e4bf113101079b57d71` (09:17 EET), și documentația F1/F2 R36.  
Statut: cerințe de proiectare și verificare; nu constituie aprobare pentru fabricație. **Actualizare:** vezi [decizia activă LF-AIR20](proiect/R39/AUDIT_SURSE_INDUSTRIALE_2026-12-16.md) și [promptul Codex](proiect/R39/PROMPT_CODEX_AUDIT_INDUSTRIAL.md). F1/F2 rămân în backlog până la calificarea LF; secțiunile lor rămân cerințe pentru integrarea ulterioară.

## 1. Obiectiv și reguli de decizie

Realizarea unui utilaj industrial pentru prosoape de frotir 500–600 g/m², cu alimentare manuală, pliere longitudinală în trei, unul sau două pliuri transversale și evacuare automată. Formatele de studiu existente: 500×900, 700×1400, 900×1800 și 1000×2000 mm. Se prioritizează formatele uzuale 500×900 și 700×1400; celelalte rămân în domeniul de verificare al proiectului. Conform deciziei utilizatorului din 16.12.2026 se schimbă arhitectura LF în LF-AIR20; restul modulelor și principiile de verificare se păstrează. Fiecare modificare trebuie justificată prin eliminarea unui risc funcțional, simplificarea execuției sau mentenanței.

Clasificarea fiecărui rezultat:
- **P0 — funcțional / siguranță:** blocare, agățare, imposibilitate de pliere, pierdere de tracțiune/control, coliziune reală, deteriorare, montaj imposibil, protecție insuficientă. Se rezolvă înainte de probele relevante.
- **P1 — calitatea produsului / fiabilitate:** dimensiune finală în afara toleranței convenite, repetabilitate, uzură, ritm, reglaje. Se califică distinct, nu se confundă cu un blocaj mecanic.
- **P2 — estetic:** decalaj între margini interioare, asimetrie vizuală fără efect asupra tranzitului sau dimensiunii acceptate. Nu blochează dezvoltarea mecanică.
- **NEVALIDAT:** ipoteză neconfirmată fizic. Nu se declară defect demonstrat și nici acceptat.

La fiecare constatare se indică revizia, reperul, poziția, formatul, dovada, consecința, soluția minimă, criteriul de acceptare și metoda de verificare. Nu se schimbă arbitrar cerințele utilizatorului.

## 2. Alimentare și transport longitudinal comun
- Masă plană cu benzi fixe distribuite pe lățimea utilă, inclusiv sub șabloane și sub aripi; fără benzi laterale repoziționabile, fără rampe laterale portante mari. Refolosește alimentarea și LF cu motor comun și traseu continuu dacă se validează. Reproiectează distribuția și lățimile benzilor pentru cele patru profile 20×20, fără să forțezi benzile existente de 51 mm în rosturi prea mici.
- Verifică tensiunea, diametre efective, raze minime, traseu retur, schimbarea benzilor, coada prosopului, capete de profil racordate, frecarea sub șabloane, contactul centrului cu benzile și transferul de la alimentator. Recalculează tracțiunea de la zero: vechile +0,086 N / −0,065 N la W500 pe R39-C nu se transferă. Măsoară pe materiale cumpărate și tiv real.
- Encoder și senzori de format/centrare/ocupare; confirmă zona liberă înainte de schimbarea șabloanelor. Verifică fluxul articolelor succesive și sincronizarea cu F1/F2 când se reia integrarea.

## 3. Plierea longitudinală — LF-AIR20, decizie activă
- Patru profile pătrate FIXE 20×20 mm exterior, două pe latură, perechi pentru 500×900 și 700×1400. Alimentare pneumatică individuală la mijlocul fiecărui profil către ambele capete. Profil neted cu intrare/ieșire racordată, fața superioară aproximativ la nivelul feței superioare a șablonului; duze spre interior, ușor în sus, sub marginea prosopului. Fără ridicarea barelor, fără lame culisante, cilindri lungi sau patine de pliere. 
- Șabloane superioare reglabile, libere în aval. Selectează perechea corectă și suflă secvențial: stânga, pauză, dreapta; inițial cu benzi oprite. Evacuare după confirmarea plierii/pachetului liber. Validează prima aripă să nu fie răsturnată de al doilea jet. Supape independente și presiune/debit calificate. 
- P0: barele inactive pot împinge centrul prosopului mare sub șablon și lua contactul cu benzile; la axe de treimi egale și offset identic, doar ~13 mm liber între profilele vecine. Verifică ambele formate cu tiv și presiune reală, toate barele active/inactive, geometria racordului de alimentare central sub masă, traseul benzilor și accesul. 
- **Analiză obligatorie detaliată:** [audit industrial actualizat, decizia LF-AIR20 A–E](proiect/R39/AUDIT_SURSE_INDUSTRIALE_2026-12-16.md): geometrie, calcule de sensibilitate pentru profil/orificii/debit, distribuitor median, control, documentație, probe și criterii. Parametrii pneumatici nu sunt validați și nu se eliberează fabricația. Studiază 900×1800 și 1000×2000 ca extindere, nu compatibilitate implicită cu numai patru profile.
- Rezultatele de depunere și revenire ale lamelor R39-C rămân în istoric, nu criterii de acceptare pentru LF-AIR20. Lama transversală F1 este o componentă distinctă și nu se elimină din acest motiv.

## 4. Transfer LF → F1

- Reintegrează noul LF cu F1 real la cote comune. Verifică poziția tangentelor, decalajele pe înălțime, rosturile, capetele șabloanelor, îmbinările benzilor și toate muchiile expuse. Nicio prindere nu trebuie să iasă în calea materialului.
- Pachetul trebuie susținut și preluat activ înainte de a pierde tracțiunea din LF. Folosește racorduri/buze simple din tablă netedă, cu muchii rotunjite, dacă sunt necesare; verifică și posibilitatea de agățare în rost la prosopul mic.
- Sincronizează vitezele liniare la contact; validează cu material real, nu doar cu encoderul motorului. Asigură frânarea la linia primului pliu fără tensionarea cozii rămase în LF.

## 5. F1 — casetă elastică, intrare apropiată și lamă

Decizie utilizator: se folosește caseta mobilă pe patine (caseta B a ansamblului F1; identifică după funcție și confirmă numerotarea în CAD). Nu se introduce o rolă cu actuator propriu pentru deschiderea rostului.

- În repaus, rolele superioare și buzele celor două transportoare sunt apropiate la minimum funcțional, prin opritor mecanic reglabil, fără contact nedorit între benzi/piese. În R35/R36 rostul buzelor era 24–52 mm; nu se consideră această plajă automat adecvată pentru noua soluție. Dimensionează rostul minim prin trecerea liberă a lamei cu material și prin capacitatea de preluare la alimentare.
- Caseta mobilă se poate deplasa pasiv sub forța lamei/materialului; două arcuri simetrice reglabile sau o soluție echivalentă mențin apăsarea și readuc caseta la opritor după eliberarea pachetului. Nu este necesar un actuator suplimentar de deschidere. Calculează pretensionarea, rigiditatea, cursa, forța la grosimea maximă, reacțiile patinelor, paralelismul și prevenirea blocării la sarcină excentrică. Verifică forța minimă pentru tracțiune și limita superioară pentru introducerea și retragerea lamei. Păstrează opritor de cursă maximă; confirmă că transmisia nu împiedică deplasarea casetei.
- Verifică dacă apropierea suficientă a rolelor se poate obține cu tamburii actuali; dacă nu, remodelează local caseta/rolele și buzele cu piese standard. Nu reduce diametrul sub limita benzii. Controlează rostul real la tangente, nu doar interaxul rolelor.
- Secvență: alimentare cu ambele transportoare în sens de tranzit → oprire la mijloc → comenzi coordonate de pliere cu cele două benzi spre rost → coborârea rapidă controlată a lamei → captură între benzi → retragere imediată a lamei → transport în jos către F2. Limitează avansul înaintea capturii, astfel încât marginile să nu cadă prematur în rost.
- Lama trebuie să aibă muchie netedă, rotunjită, fixări în afara traseului, opritor inferior și confirmarea poziției sus/jos. **Nu se acceptă evitarea prinderii lamei exclusiv prin viteză.** Verifică adâncimea de inserție, anvelopa completă a lamei, jocul disponibil la grosimi extreme, frecarea și forța la retragere sub sarcină. Dacă este necesar, limitează temporar viteza benzilor până la degajarea lamei, fără pierderea capturii. Un senzor de captură în canal și confirmarea poziției sus fac tranzițiile măsurabile.
- Alege cilindrul și mecanismul după forță minimă din geometria reală, inerție, cursă, debit, amortizare, timpi și sarcină pe opritor. Reglare independentă a debitului pe cele două sensuri; evacuare rapidă doar dacă este necesară și compatibilă cu amortizarea și siguranța. Nu prescrie încă o viteză arbitrară; măsoară pe prototip timpul de captură/retragere și avansul textil în acel interval.

## 6. F2 — predare activă, inversare și jet

- Păstrează rola 35, acționarea pneumatică a schimbării geometriei 47/49, compensatorul 37, presoarele mobile 31/32 și jetul J40. Schimbarea locală a înălțimii traseului de circa 58–59 mm este intenționată, nu defect în sine. Verifică traseul real și lungimea utilă a materialului în timpul mișcării, cursa compensatorului, tensiunea benzilor, garda și confirmarea pozițiilor.
- **Elimină din logica R36 cerința de cedare pasivă a F1 la al doilea pliu.** Prosopul poate rămâne parțial în F1. F1 rămâne acționat activ și coordonat cu F2: ambele ramuri livrează material spre linia de pliere, cu viteze liniare efective echivalente în regim stabil. Verifică separat accelerațiile, variația traseului 47→49, alunecarea și debitul de material în timpul tranzitoriului; turațiile egale nu garantează sincronizarea materialului.
- Recepție prosop mare: 34 către spatele mașinii (+Y), reper de mijloc corectat pentru cădere, alunecare și frânare; oprire/indexare sincronizată la 49; inversare 34 (−Y) și reluarea coordonată a F1 spre pliu; impuls J40 în fereastra în care materialul este ghidat către zona de captură; rolele 31/evacuarea preiau pachetul. Verifică variația lungimii materialului înainte de a fixa profilul exact de oprire/repornire. Nu presupune că 32 trebuie să păstreze contactul după ce și-a îndeplinit funcția; verifică doar dacă materialul rămâne controlat.
- Prosop 500×900: un singur pliu transversal, traseu direct conform rețetei existente, fără inversare sau jet J40. Lungimi finale ideale: 450 / 350 / 450 / 500 mm pentru cele patru formate, respectiv. Calculează gabaritul real și toleranțele; lățimea după LF depinde de format și rețetă.
- Dimensionează arcurile, rolele mobile și cursele pentru tivuri și pachetul maxim real. Verifică forța de intrare, paralelismul, tensiunea și tracțiunea. Păstrează ridicarea pasivă a rolelor presoare de către material, nu introdu actuator fără motiv demonstrat.
- Verifică jetul real: distribuție pe lățimea utilă, presiune/debit, timp de răspuns, reglaj unghi, captură și consum. Poziționarea razei în CAD nu validează plierea textilului. Evacuarea trebuie să fie confirmată prin senzori înainte de resetarea 49→47 și de următorul articol, dacă traseul nu permite suprapunere.

## 7. Construcție simplă, cadru și montaj

- Cadru din țeavă rectangulară/square standard, cu traverse și reazeme din profile standard. Tablele fixe se prind **direct pe țeavă prin șuruburi** ori pe o traversă/bucată de țeavă sudată unde este necesară o suprafață de reazem. Preferă debitare CNC/plasmă pentru contururi, îndoire simplă și găuri finisate conform toleranței.
- Nu folosi suporți strunjiți, distanțiere speciale, flanșe sau console compuse dacă o prindere standard sau o bucată de profil rezolvă funcția. Strunjirea rămâne justificată la axe, fusuri, tamburi și alte repere cu cerințe de concentricitate/ajustaj. Nu elimina elementele cu funcție reală de rigiditate, aliniere sau protejare a rulmentului.
- Pentru fiecare șurub în țeavă stabilește soluția reală: filet direct numai dacă grosimea peretelui și rezistența/angajarea filetului sunt suficiente; alternativ piuliță nituită, piuliță sudată, placă filetată accesibilă sau șurub traversant. La șurub traversant verifică strivirea pereților; manșon anti-strivire doar unde este necesar. Nu modela filete imaginare în pereți subțiri.
- Verifică planeitatea și paralelismul reazemelor de ghidaje după sudură; folosește suprafețe/șine de montaj rectificate sau reglabile numai unde toleranța furnizorului le cere. Nu prinde o șină de precizie direct pe o țeavă deformată fără justificare. Prevede ordinea sudurilor și repere de referință, acces pentru burghiu, tarod și scule.
- Păstrează module demontabile, acces la motoare, cilindri, lagăre și benzi, fără tăierea sudurilor. Protecțiile se prind demontabil și nu împiedică întreținerea după izolarea energiei.

## 8. Cerință obligatorie — toate piesele comerciale reale în CAD, 1:1

- Unitate unică **mm, scară 1:1** în toate sursele și exporturile. Desene 2D cu cote reale, DXF de execuție 1:1 și STEP în mm. Nu folosi scalare vizuală sau corpuri de substituție la eliberarea desenelor.
- Fiecare patină, șină, lagăr, rulment, motor/reductor, cilindru, senzor, racord, profil, curea, fulie, piuliță, șaibă, șurub, inel de siguranță și arc are producător/standard exact, cod, variantă, fișă tehnică datată, sursă și geometrie verificată. Modele STEP oficiale preferate; dacă lipsesc, modelează după desenul cotat și verifică dimensiunile cu furnizorul. Dacă informația este incompletă, marchează componenta NEVALIDATĂ și blochează desenul dependent. Un model generic de catalog nu este suficient.
- Verifică în special găurile de prindere, interaxele, poziția fețelor de referință, lungimea patinei, limitele curselor, filetul util, grosimea capului, șaibelor și piulițelor, locașul imbusului, zona netedă, razele și lungimea de ieșire. Modelele comerciale trebuie să includă conectori, porturi, accesorii și gabarite reale ale variantei achiziționate. Filetele pot fi reprezentate simplificat pentru performanță CAD, cu diametre, adâncimi, standard și angajare corecte; nu este necesară modelarea elicei fiecărui filet.
- Modelează sau verifică explicit volumele de acces pentru chei fixe/tubulare, imbus, șurubelnițe, chei dinamometrice, ungere, introducerea și scoaterea șurubului și a piuliței, extragerea axului, patinei, motorului și schimbarea benzii. Verifică orientarea sculei și cursa necesară, nu numai existența unui spațiu liber lângă cap. Simulează ordinea reală de asamblare/dezasamblare și traseul de scoatere fără demontări inutile.
- Verifică toate racordurile pneumatice, razele minime ale furtunurilor/cablurilor, lanțurile portcablu, ventilarea și accesul la borne. În mișcare, cablurile și furtunurile trebuie să rămână în afara zonelor de prindere și frecare.
- Realizează un registru unic al îmbinărilor: ID, repere unite, tip/standard, diametru și pas, lungime, grosimi stivă, filet util/angajare, toleranțe, cuplu conform componentelor și condiției de montaj, acces sculă, metodă de blocare, verificare rezistență și stare. Nu confunda absența interferențelor în CAD cu validarea îmbinării.

## 9. Validare CAD și documentație atelier

- După calificarea LF, reintegrează într-un ansamblu complet masa, LF-AIR20, F1, F2, evacuare, cadru, transmisii, fixări și protecții. Păstrează geometria existentă verificată unde nu se schimbă. Arhivează reviziile vechi; indică explicit care surse sunt active.
- Verifică baleierea curselor și combinațiilor admise (inclusiv poziții intermediare, extreme de grosime și întinzătoare), joc minim cu toleranțe cumulate, deformare, bătaie și rosturi ale benzilor. Separă contactele intenționate de interferențe reale și erorile de discretizare. Nu declara verificat întregul utilaj din teste pe câteva poziții. Modelele textile trebuie să includă tiv și grosime reală, compresibilitate, alunecare și tranzitul continuu; marchează ipotezele modelului.
- Verifică rezistența/rigiditatea cadrului, suporturilor, ghidajelor, arborilor, transmisiei, arcurilor și cilindrilor sub sarcina reală; include inversări, solicitări excentrice, oboseală și efectul sudurii. Calculează motorul la forța totală, pierderi, inerție, accelerație, frânare și regim de funcționare. Fără supradimensionări nejustificate, fără alegerea grosimii tablei doar după aspect.
- Livrează: ansamblu STEP și surse CAD parametrice; subansamble și vederi explodate; BOM cu coduri și cantități; listă profile cu lungime/unghi/găuri; DXF și desene de execuție cu toleranțe, îndoiri, suduri, filete și finisaje; registru îmbinări; instrucțiuni de montaj, reglaj și demontaj; scheme și rutare electrică/pneumatică; raport interferențe și simulare secvență. Fiecare ID trebuie să coincidă în CAD, BOM și desen. Nu autoriza debitarea din fișiere fațetate sau cote neconfirmate.

## 10. Matrice de acceptare și probe

| Etapă | Criteriu funcțional obligatoriu | Metodă |
|---|---|---|
| Alimentare/LF | Prosopul avansează fără pierderea tracțiunii, răsucire sau agățare | Model actualizat + măsurare aderență și probe textile |
| LF | Ambele pliuri se formează prin jeturi secvențiale, fără ridicarea centrului, agățare pe profile sau desfacerea primei aripi | Secțiuni CAD + probe textile, filmare/marcaje, presiune și debit dinamic la mijloc/capete |
| LF→F1 | Transfer complet fără cădere prematură sau tiv prins | Verificare rost/tangente + probă |
| F1 | Caseta se deschide elastic; lama iese liber; pliul rămâne capturat | Cursă/forță/arcuri + secvență instrumentată |
| F2 simplu | Tranzit fără inversare/J40 | Secvență și probă W500 |
| F2 dublu | F1/F2 livrează activ; 35/37 funcționează; J40 formează pliul | Model cinematic și sincronizare + probă filmată |
| Evacuare | Pachet complet evacuat și mecanism resetat fără blocaj | Confirmare senzori și probă |
| Cicluri succesive | Fără coliziune între articole, fără comandă incompatibilă | Simulare PLC + probă cu două, apoi loturi |
| Construcție | Piese comerciale reale, montabile/demontabile și rezistente | Audit 1:1, scule și verificări de sarcină |

Înainte de energizare: evaluare de risc, apărători, interblocări, oprire de urgență, izolare electrică/pneumatică și energie stocată, prevenire repornire, procedură sigură de deblocare. Validarea siguranței este distinctă de PLC de proces.

După verificarea statică și acceptul de siguranță, efectuează probe în gol și apoi textile la viteză redusă, pe toate formatele, grosimi/tivuri reale, centrat și cu abateri progresive până la ±20 mm și rotire ±1°. Urmărește poziția pliului, alunecarea, curentul, presiunea, timpii, blocajele și eventualele deteriorări. Propunere de prag de calificare inițială: 100 cicluri consecutive fără blocaj/intervenție pe fiecare format, apoi cel puțin 1.000 de cicluri mixte fără blocaj periculos; stabilirea țintei de calitate și fiabilitate industrială se face separat, după date reale. Aceste praguri sunt propuneri, nu rezultate sau garanții. La orice blocaj, consemnează cauza și repetă după corecție.

## 11. Ordinea de implementare pentru Codex

1. Reconfirmă ultimul commit și păstrează modificările locale existente; publică o revizie coerentă, fără a suprascrie munca nouă.
2. LF-AIR20: transport cu benzi fixe, patru profile fixe alimentate central, verificări geometrice, calcul aer, probe pe textile și interfață LF→F1. F1/F2 rămân suspendate până la calificarea LF.
3. F1: rost minim, casetă elastică pe patine, arcuri/opritoare, inserție și retragere sigură a lamei.
4. F2: predare activă F1–F2, compensare 35/37, J40 și evacuare, apoi integrare ciclu complet.
5. În paralel cu fiecare modul, simplifică prinderile și înlocuiește modelele generice cu piese comerciale confirmate. Audit final de montabilitate și siguranță.
6. Returnează matrice P0/P1/P2/NEVALIDAT, modificări per reper, comparație înainte/după (număr piese speciale, operații, cost estimativ dacă există oferte), rezultate de verificare și ce rămâne pentru prototip. Nu declara mașina validată pentru fabricație pe baza acestui audit.

## Referințe și limite
- [Commit R39-C](https://github.com/djpustiu2002/pliator-prosoape-diy/commit/dbefb557eb8d200b3a4a8e4bf113101079b57d71)
- [R39-C – decizii](https://github.com/djpustiu2002/pliator-prosoape-diy/blob/main/proiect/R39/README.md)
- [Tracțiune](https://github.com/djpustiu2002/pliator-prosoape-diy/blob/main/proiect/R39/tractiune/Schiuri.md) · [Desprindere](https://github.com/djpustiu2002/pliator-prosoape-diy/blob/main/proiect/R39/cadere/README.md) · [Acționarea lamelor](https://github.com/djpustiu2002/pliator-prosoape-diy/blob/main/proiect/R39/Actionare.md)
- [Audit R36](https://github.com/djpustiu2002/pliator-prosoape-diy/blob/main/proiect/docs/R36_Audit.md) · [Secvență F1](https://github.com/djpustiu2002/pliator-prosoape-diy/blob/main/proiect/docs/F1_Secventa.md) · [Control R36](https://github.com/djpustiu2002/pliator-prosoape-diy/blob/main/proiect/docs/R36_Control.md)

Auditul se bazează pe documentația citită și deciziile utilizatorului. Nu au fost rulate independent simulările CAD, nu s-au verificat fizic componentele comerciale, nu s-au dimensionat definitiv arcurile/cilindrii și nu s-au efectuat probe textile. Cotele și codurile producătorilor trebuie confirmate în următoarea revizie. Nu există încă validare integrată LF-AIR20 + F1/F2, iar LF-AIR20 nu a fost modelat sau probat în această actualizare documentară.
