# A1 · Fișa de execuție și montaj a reglajului 34.3

**Două urechi de jug și două console fixe.** Toate cotele sunt în mm. Geometria reproduce [locked37 și takeup](../../../modules/Transport34/R25_Modul_34.scad), cu 34.3 blocată în producție. Materialul S355JR, toleranțele și îmbinările de mai jos sunt propuneri pentru primul exemplar. Înainte de execuție trebuie închise îmbinările structurale și verificat accesul sculelor în ansamblul echipat.

![Profile cotate și acces la piulițe](Cote.svg)

## Repere și orientare

| Reper | Buc. | Dimensiuni X × Y × T | Poziție locală Ø13 străpuns | Masă unitară estimată | Fișiere |
|---|---|---|---|---|---|
| A1-37-JUG | 2 | 58 × 32 × 22 | 18 × 16 | 0,298 kg | [DXF](DXF/A1-37-JUG.dxf) · [STEP](STEP/A1-37-JUG.step) |
| A1-37-CONS | 2 | 40 × 38 × 12 | 20 × 19 | 0,131 kg | [DXF](DXF/A1-37-CONS.dxf) · [STEP](STEP/A1-37-CONS.step) |

DXF 1∶1, plan XY, originea în colțul de coordonate minime, grosimea pe +Z în STEP. Cotele includ prelucrarea finală. Masa folosește 7850 kg/m³. **A1-37-JUG este urechea laterală a jugului**, distinctă de obrazul T34-OBRAZ-ROLA37. Pe dreapta se întoarce piesa executată după același desen, cu oglindirea poziției față de X700. Distanța de la centrul găurii la fața de legătură cu jugul trebuie să fie 40 pe ambele părți.

| Reper | Stânga, X | Dreapta, X | Centru Y | Intrados / extrados Z |
|---|---|---|---|---|
| Consolă | 330…370 | 1030…1070 | 2529,085 | 264 / 276 |
| Ureche jug | 332…390 | 1010…1068 | 2529,085 | Z37−196 / Z37−174 |
| Tijă | ax 350 | ax 1050 | 2529,085 | 110 / 310 |

La Z37 = 345,875 urechea ocupă Z149,875…171,875. Montantul stâng de susținere ocupă X320…330 și are baza la Z105. Muchia urechii ajunge la numai **2 mm de montant**. Axa tijei este la 20 de fața acestuia, iar șaiba Ø24 lasă 8. Față de bucșa Ø30 centrată la Y ±34 față de ax, proiecția urechii lasă 3 pe Y. Capătul tijei de sus ajunge la X356 pe stânga, iar fusul tamburului începe la X370. Între proiecțiile lor rămân 14 pe X. Pe dreapta se verifică aceleași rezerve în oglindă.

## Prelucrare și control dimensional propus

1. Debitați cu adaos potrivit procedeului. Aduceți la cotă fața de sprijin a șaibei, fața opusă și muchia de legătură. Propuneri de toleranță pentru lungime și lățime ±0,15, grosime ±0,10, planeitate și paralelism al fețelor de reazem 0,05 pe piesă.
2. Centrați găurile după fața de legătură și planul median Y. Țintiți 40 ±0,10 până la fața jugului și 20 ±0,10 până la montant, centru pe Y la ±0,10 față de planul median. Finisați după asamblarea în dispozitiv la Ø13 +0,15/0, cu abaterea perpendicularității axei de cel mult 0,05 pe grosime. Debavurați, cu ruperea muchiei 0,2…0,3 în afara rosturilor.
3. Verificați axele găurilor superioară și inferioară cu un dorn rectificat Ø12,5, pe toată cursa jugului. Limitați deplasarea transversală relativă între axe la 0,20 după îmbinare. Confirmați culisarea fără împingere laterală a tijei. Măsurați după acoperire un joc ureche–montant de minimum 1,5 pe întreaga cursă. Acest criteriu de proiect include distorsiunile de montaj.
4. Mențineți locașurile șaibelor plane și curate. Verificați lipsa proeminențelor spre bucșe, montant și chei. Fața portantă a șaibei rămâne integral pe placă în poziția nominală, cu o rezervă transversală de 4 pe ureche și 7 pe consolă.

## Îmbinările și transmiterea forței

La stânga, consola se leagă pe fața X330 de montantul de 10, pe zona nominală 38 × 12. Urechea se leagă pe X390 de blocul portbucșe al jugului pe zona 32 × 22, la același nivel cu acesta. Pe dreapta planurile de legătură sunt X1070, respectiv X1010. Se propune legătură sudată în dispozitiv, pregătirea rosturilor înainte de sudare și finisarea fețelor funcționale după răcire. Montați bucșele, ghidajele și lagărele după lucrările termice. Protejați alezajele la finisare.

La 1 kN vertical pe tijă, brațele de 20 și 40 dau momente la rădăcină de 20 Nm pe consolă și 40 Nm pe ureche. Aproximarea de consolă cu secțiune dreptunghiulară plină, σ = 6 M / (b T²), dă 21,93 și 15,50 MPa. Sunt valori nominale de comparație. [Calculul benzilor](../../../docs/R37_Benzi.md) indică aproape 1 kN static pe parte la 0,40% alungire. Reacțiile reale pot fi mai mari sau asimetrice. Dimensionarea rostului, încărcarea dinamică, materialul pieselor pereche, solicitările de oboseală și procedeul de sudură trebuie verificate înainte de stabilirea secțiunii cordonului. Modelele STEP individuale au muchii nominale, fără cordoane sau șanfren de sudare.

## Montajul și accesul la cheie

Sunt necesare două tije M12×200 pas 1,75, 12 piulițe M12 ISO 4032 clasa 8, SW18, înălțime 10,8 și opt șaibe ISO 7089 Ø13/24 × 2,5. [Codurile și fișele comerciale](../../../docs/R37_Benzi.md) sunt comune reglajului manual. Fiecare tijă traversează două plăci. La fiecare placă se montează o șaibă și o piuliță jos, o șaibă, o piuliță și o contrapiuliță sus. La Z325, sub piulița cea mai joasă rămân 5,7 de filet. Capătul de jos al tijei este la 5 de bază. La Z371 rămân 29,6 între pachetele centrale.

Pentru verificarea preliminară am folosit două chei fixe [BGS 34218](https://www.bgstechnic.com/en/Products/Hand-Tools/Spanners/Open-End-Spanners/Single-Sizes/Single-Open-End-Spanner-DIN-894-18-mm.html). Producătorul indică deschidere 18, fălci la 15°, lungime 155 și cap lat de 35, cu dimensiune axială 5,8. Modelul de acces este o aproximare în XY cu un disc Ø35 pentru cap și o anvelopă de lățime 16 cu capete rotunde pentru mâner. Am proiectat montantul și ambele bucșe pe același plan. Axele locale pozitive sunt Y spre spate și X spre centrul utilajului pe fiecare parte.

| Control geometric local | Rezultat |
|---|---|
| Introducerea capului dinspre +Y, la 1 spre exterior până la Y local +5, apoi centrare | 1,5 minim între discul cheii și obstacole |
| Cap centrat pe M12 | 2,5 față de montant |
| Mâner rotit de la −19° la +11° față de +Y, pas 0,25° | 121 poziții, joc minim 2,77 |
| Două chei centrate pe piulițe adiacente | 5 între planele exterioare apropiate ale cheilor |

Lățimea capului nu definește profilul complet al fălcilor. Verificați introducerea, așezarea, întoarcerea cheii și contrarea cu a doua cheie la fiecare dintre cele șase piulițe pe tijă. Includeți cordoanele reale, apărătorile și spațiul mâinii. Anvelopa calculată nu demonstrează accesul pentru toate orientările hexagonului. Dacă profilul real atinge montantul sau bucșa, verificați o cheie mai compactă înainte de acceptarea montajului.

Cu energiile izolate și jugul sprijinit mecanic, fixați tijele la console și reglați ansamblul simetric. Z365 este poziția propusă de introducere a benzilor. La montaj folosiți [cota calculată pentru setul măsurat](../../../docs/R37_Benzi.md), controlați ambele capete ale axului și păstrați diferența între lagăre în limita de studiu de 0,20. Blocați reglajul, marcați pozițiile și verificați din nou după strângere. Cuplul și metoda finală de blocare se stabilesc după verificarea îmbinării și a finisajului filetelor.

## Trasabilitate

[Generatorul](../../../tools/reglaj37_a1.py) verifică prezența cotelor din sursa SCAD și recitește fiecare DXF și STEP. Verifică unitatea mm, conturul închis, gaura, validitatea BRep, volumul și centrul de masă. [Raportul numeric](Control_1la1.json) cuprinde rezultatele, inclusiv anvelopa de acces. Fișierele pot fi regenerate cu `python -B proiect/tools/reglaj37_a1.py`, din rădăcina proiectului, cu bibliotecile CAD instalate.
