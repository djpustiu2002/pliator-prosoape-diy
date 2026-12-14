# R35 · Starea proiectului

14 decembrie 2026 · Revizie de prototip pentru verificare și probe. Folosește [registrul R35](proiect/Atelier/Control_1la1.json) și [lista pieselor](proiect/Atelier/BOM_R35.csv) pentru identificarea pieselor active. Modulele pot conține studii din revizii anterioare. Modelele mai vechi nu sunt alternative de debitare pentru R35.

| Verificare | Rezultat | Ce trebuie confirmat la prototip |
|---|---|---|
| [Jocuri axiale](proiect/docs/Jocuri_R35.md) | 39 tamburi, 78 capete, 82 lagăre de tambur. Minim nominal 12 mm la guler și 11,6 mm cu șuruburi și plăci incluse. | Asigură cel puțin 10 mm după toleranțe, dilatare, deplasare axială și deformare. La 34 bugetul cumulat este de numai 1,6 mm. |
| [Rampe LF](proiect/modules/Longitudinal/Audit_rampe_R35.json) | Tambur comun L902, două benzi laterale de 100. La 50 × 90 cm sprijinul este 40 mm pe fiecare parte la centrare, minimum 20 mm la ±20 mm abatere. | LF-20 are 0,99 mm față de bandă, LF-22 are 0,81 mm față de gabaritul fuliei. Controlează îmbinarea, săgeata și trecerea tivului. |
| [Plăci longitudinale și șabloane](proiect/modules/Longitudinal/LF_Audit_geometric.json) | 36 poziții, patru lățimi, curse distincte stânga/dreapta. Șaua LF-23 leagă patina posterioară de suportul actuatorului. | Verifică forța și rigiditatea, găurile după articolul de catalog, opritoarele și sincronizarea capetelor. |
| [Lama F1 și buzele](proiect/modules/F1/Audit_lama_transfer_R35.md) | 24 stări CAD, 60 combinații la transfer, 243 eșantioane de cursă. Suporturi coborâte, bolț P16 reținut. Minime sub tangente A 1,54 mm și B 1,55 mm. | Verifică la asamblare îndoirea, poziția lamei la inversare, canalul inelului și jocurile. Distanța deget–rolă la intrarea în F1 este de numai 0,57 mm. |
| [Pivotarea F2](proiect/docs/R35_Pivoti_coaxiali.md) | Ax comun cu patru lagăre la fiecare presor. Placă la 4 mm de perete și 13 mm între guler și tambur. Prinderea Y2655/Z680 este întoarsă și are cap jos. | Centrează coaxial, controlează blocarea și efortul la pornire. Confirmă pretensionarea, arcurile, cursa și sensul de preluare. |
| [Pachetul în F2](proiect/modules/Presoare/Audit_R35_coaxial_traseu.json) | Geometria acceptă anvelopa de 72 mm cu deschidere de 68 mm la 32. Jetul 39 repoziționat lasă 3,48 mm la șase straturi și 4,37 mm la formarea prematură a celor 12 straturi. | Măsoară grosimea sub presiune, probează debitul și impulsul real cu frotir. |
| [Utilaj montat](proiect/Ansamblu/Audit_interfete.json) | Patru configurații GLB reimportate, 251 noduri fiecare. Fără suprapuneri raportate între module la pragul de 0,5 mm³. | Sunt instantanee și perechi selectate, fără deformare, fără simulare pneumatică sau textile dinamice. |
| [Atelier](proiect/Atelier/) | 115 contururi DXF și 181 modele STEP individuale, controlate prin reimport. Lista de atelier cuprinde 293 piese de tablă și 250 de piese de prelucrat. | STEP-urile tablelor reprezintă semifabricatele plane. Lista nu include toate organele de asamblare, protecțiile și subansamblele electrice. |

## Ordinea următoarelor verificări

1. Controlează fizic șabloanele de găurire și lagărele comandate. Confirmă concomitent montarea și scoaterea benzilor și accesul la șuruburile radiale. Înainte de debitarea seriei, închide ajustajele, penele și posibilitatea tensionării.
2. Pe stand protejat, verifică racordul LF-05, LF-22, LF-18 și LF-20 cu muchii și tivuri reale. Marchează prosopul transversal. Calculele arată o diferență geometrică a avansului lateral de circa 4,66 mm. Măsoară deplasarea colțurilor și mersul benzii. Pe F1 jos și 34 există doar 1 mm de sprijin lateral până la marginea tubului.
3. Verifică F1 cu 50 × 90 cm, apoi trecerea spre ieșirea comună fără al doilea pliu. Confirmă inversarea pentru 70 × 140, 90 × 180 și 100 × 200 cm. Măsoară la fiecare presor frecarea și revenirea. În calculul ilustrativ cu μ 0,3, accelerație 0,3 m/s² și rezistență 0,02 N·m pe tambur, sarcinile normale minime sunt 42,2 N la 31 și 36,86 N la 32. Valorile se schimbă cu banda și sarcina reală.
4. Înainte de probe motorizate, trebuie finalizate acționările, protecțiile, funcțiile de siguranță și evaluarea riscurilor. Logica offline verifică ordinea comenzilor. Nu este program de siguranță pentru punerea în funcțiune.

## Referință și adaptări

[Brevetul Jensen US5540647A](https://patents.google.com/patent/US5540647A/en#description) descrie inversarea cu jetul 39 la al doilea pliu. R35 păstrează lama la F1. Cele două benzi scurte de urcare, geometria lagărelor și detaliile de racord sunt soluții proprii. [Catalogul ASAHI](https://www.asahiseiko.co.jp/product/bearings/index/kfl.html) furnizează modelele KFL004/KFL005. [Lagărele utilizate](proiect/modules/Catalog/Lagare_R35.csv) includ 8 SKF la masa operatorului și 76 ASAHI la celelalte module de transport și presare. Cei doi rulmenți ai pivotului 36 sunt suplimentari față de cele 82 de lagăre de tambur.
