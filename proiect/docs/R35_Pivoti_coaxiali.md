# R35 · Brațele presoarelor și lagărele comerciale

## Mecanism

La 31, brațul tamburului mobil 31.5 pivotează în jurul axului tamburului 31.4. La 32, brațul tamburului 32.1 pivotează în jurul axului 32.4. Fiecare ax comun are doi rulmenți la exterior pentru rotația tamburului și doi rulmenți la interior pentru bascularea brațelor. Corpul lagărului interior este înșurubat de placa mobilă, iar gulerul se strânge pe fus. Axa tamburului 31.4 rămâne la Y2759,268 și Z557,792 mm.

Pentru 32, varianta coaxială la cota veche introducea până la 2,36 mm în anvelopa pachetului de piscină în faza de ridicare. Tamburul 32.4 a fost mutat 260 mm spre spate și 47 mm mai jos, la Y3518,276 și Z521,231 pentru B=0. Traseul refăcut trece verificarea geometrică în faza de captură cu pachetul de control de 72 mm, la o deschidere de 68 mm și cu o marjă geometrică la opritor de 3,20 mm. La 32 s-a adăugat o traversă flanșată la Y3508/Z670. [Auditul de traseu](../modules/Presoare/Audit_R35_coaxial_traseu.json)

## Cote axiale de verificat la montaj

| Reper | Cota de proiect |
|---|---:|
| Fețele țevii tamburului | X507 / X893 |
| Lungimea țevii Ø55 sau Ø58 × 2 | 386 mm |
| Cinci benzi pe fiecare presor | 60 mm lățime, pas 80, muchia primei benzi X510 |
| Margine sprijinită după ultima bandă | 3 mm la fiecare capăt |
| Fața lagărului interior de pe braț | X471, în oglindă |
| Guler KFL004, fața cea mai apropiată de tambur | X494, în oglindă |
| Joc nominal tambur–lagăr interior | 13 mm bilateral |
| Fusurile rolelor cu lagăr interior și ale întinzătoarelor | Ø20, L62, câte două pe tambur |
| Fusurile comune la 31.4 și 32.4 | Ø20, L86, câte două pe tambur |

Portlagărul ASAHI KFL004 are două găuri de montaj Ø10 la pas 71. În obraji și brațe se folosesc găuri de trecere Ø8,6 pentru M8. Ambele lagăre se aliniază cu o bară de calibrare înainte de a strânge șuruburile radiale. Controlează la recepție jocul de 10 mm după montaj și verifică imbusul cu scula pe care o vei folosi în utilaj. [Cotele KFL](../modules/Catalog/README.md)

## Separarea pieselor mobile

Fața interioară a peretelui este la X461, brațul ocupă X465…471 și lagărul este montat direct pe braț. Rămân **4 mm între tablă și braț** la fiecare capăt. Brațul basculează pe rulment în jurul arborelui care se rotește continuu. Solidarizarea brațului cu un astfel de arbore ar antrena brațul odată cu tamburul. O alternativă cu ax de basculare solidar cu ambele plăci ar necesita tambur liber pe un set separat de rulmenți. Varianta R35 păstrează arborele comun și cele patru lagăre.

Cele 4 lagăre ale unui arbore cer aliniere și controlul strângerii axiale, al dilatării și al momentului de pornire. Verifică paralelismul după sudare și măsoară rezistența la rotire înainte și după montarea brațelor. Distanțierele sudate de pe ancorajele fixe susțin caseta. Ele nu sunt pivoții brațelor.

## Fișiere și starea verificării

Vederile R35 prezintă modulele laterale și tamburii cu lagărele montate. DXF-urile R35 ale obrajilor și brațelor sunt piese de prototip în verificare. Pozițiile exacte ale arcurilor, protecțiile și validarea presării la schimbarea sensului se închid pe utilaj.

- [Presorul 31 la repaus](../modules/Presoare/R35_Coaxial_31_00.glb)
- [Presorul 32 la cursă maximă](../modules/Presoare/R35_Coaxial_32_70.glb)
- [Verificarea locală](../modules/Presoare/Audit_R35_coaxial_local.json)
- [Fișierul CAD editabil](../modules/Presoare/R35_Pivot_coaxial.scad)
