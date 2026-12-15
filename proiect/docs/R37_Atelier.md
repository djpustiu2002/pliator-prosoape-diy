# R37 · Repere de atelier

**Studiu geometric, fabricație blocată.** [Lista de atelier](../R37/Atelier/BOM_R37.csv) cuprinde 187 de coduri, 564 de bucăți, 119 desene DXF și 187 modele STEP. Lista acoperă reperele din baza R36 și modificările LF detaliate aici. Achizițiile, elementele de fixare și validarea îmbinărilor rămân separate.

[Generatorul](../tools/atelier_r37.py) pornește din [BOM R36](../Atelier/BOM_R36.csv). Se rulează cu `python -B proiect/tools/atelier_r37.py` din rădăcina proiectului, cu bibliotecile CAD instalate. Căile din coloanele desen și solid sunt relative la directorul CSV. Păstrați și directorul proiect/Atelier pentru cele 171 de coduri comune. Am verificat existența tuturor fișierelor referite. Pentru cele 9 DXF și 16 STEP generate în R37, [controlul](../R37/Atelier/Control_1la1.json) include datele geometrice. La recitire se verifică unitățile, contururile și auditul DXF, respectiv validitatea BRep și diferența de volum STEP sub maximul dintre 0,01 mm³ și o milionime din volum.

## Ce s-a schimbat

- Din cele 184 de coduri R36 se retrag șapte. LF-19, LF-20 și LF-24 dispar odată cu axul, rola, brida și discul de reținere ale rampei. Se elimină și rulmenții 61802 asociați din necesarul LF.
- Șase coduri sunt înlocuite. LF-02 și LF-18 își păstrează numerele, cu geometrie proprie R37. LF-23R și LF-25R preiau șaua posterioară și suportul returului. Axul posterior Ø20×570 și tubul Ø58×2,5 lung de 458 înlocuiesc lungimile 524 și 396.
- Zece coduri noi completează lista. LF-26 și LF-27 sunt șablonul plan și șaua frontală. LF-28, LF-29-S/D și LF-30…34 sunt coduri propuse aici pentru masa centrală, console, cale, legături, traverse, portșabloane și lonjeroane din [sursa LF37](../modules/LF37/LF_29.scad).
- LF-09 are același contur de 46 × 30,4 mm ca în R36. Varianta LF-09R de 179 mm nu corespunde geometriei active. LF-03 păstrează R8.

## Cote și operații de confirmat

| Reper | Ce rămâne deschis |
|---|---|
| LF-02, ax și tub | Ajustaje, reținere axială, bătaie, scule și alinierea celor două lagăre întoarse. Fața X471…929 lasă 7 mm la exteriorul benzii laterale. |
| LF-18 | STEP plan. Confirmați dezvoltarea pe probă cu R interior 17, K 0,42 și tabla de 3. Piesele se montează în oglindă. Măsurați planeitatea, frecarea și încălzirea pe R20 exterior. |
| LF-23R, LF-27, LF-29-S/D și LF-31 | Console propuse monobloc, actuator posterior modelat ca anvelopă. De definit prinderile, rigiditatea și sincronizarea capetelor. |
| LF-25R și LF-30 | Suportul returului are 2,2 mm nominal pe verticală și 2 mm lateral pe parte. Măsurați săgeata, migrarea și uzura. |
| LF-26 și LF-33 | Semifabricatul CFRP drept are două găuri Ø6,6. Înecările din CAD sunt operații separate. Ø6,1×16 din portșablon reprezintă spațiul șurubului. Stabiliți filetul sau inserția, pilotul și rezistența la strivire și delaminare. |
| LF-28, LF-32 și LF-34 | Materialele noi sunt propuneri. Profilele au colțuri ideale și necesită secțiuni comerciale, raze, planeitate, rigiditate și detalii de sudare. Lonjeroanele se execută în oglindă. |

Lungimile geometrice ale celor două benzi centrale de 180 și două laterale de 25 sunt 6198,08 și 6204,68 mm. Pentru comandă trebuie stabilite pretensionarea, îmbinarea și toleranța de lungime la întinzător comun. [Comparația LF](R37_Variante.md) detaliază aceste limite.
