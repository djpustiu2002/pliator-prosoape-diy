# C380 · Confruntarea cotelor cu piesele comerciale

Control documentar și măsurare a geometriei în [GLB C380](ansamblu/C380_700.glb). X transversal cu centrul la 700, Y în sensul alimentării, Z de la podea. Dimensiuni în mm. Pentru modulele aval Y se reduce cu 380 față de R36. În postura reprezentată B=0. Piesele fixe de alimentare rămân pe loc. Cotele comerciale de mai jos provin din [registrul de achiziții](../Atelier/R36_Comercial.csv), din desenele și paginile citate în fișele indicate. Cotele unui model din aceeași familie nu permit schimbarea furnizorului fără verificare.

## Constatări cu efect asupra funcționării

1. **Măsurare.** [PLC compact](plc_compact.py) folosește acum bariera Omron R17 la X700 Y−700. La transfer se cere corelarea encoderelor R17 și A. Martorul de coadă la Y1713 are alt rol. Lipsesc confirmarea efectivă a predării și calibrarea.
2. **Viteze.** La 160 mm/s rezultă 51,44 rot/min la 19 și 20 și 51,47 la 34. Vechiul M34 la 56 rot/min ar fi limitat la aproximativ 174 mm/s. [Noul candidat i20](actionari/README.md) oferă nominal 68,5 rot/min. Verifică regimul de inversări, răcirea și vitezele reale la contact.
3. **Poziția A.** Pe [bucla C380](Bucla19.csv), înfășurarea de 5,77° pe 19.1 limitează raportul de tensiuni la 1,031 la μ=0,30. La 180° pe tamburul din față, raportul ajunge la 2,57. A este acum la acest tambur. B inversează independent.

## Matricea interfețelor

| Ansamblu și sursă | Date disponibile | Aplicare în C380 și rezervă |
|---|---|---|
| [Masa R17](../modules/Alimentare/R17_Alimentare_atelier.md), LAG-MO | 8 SKF FYTB 20 TF, fus Ø20, flanșă 112 × 60,5, pas 90, găuri Ø11,5, M10, axial 37,3 | Păstrează găurirea R17. KFL004 are alt pas și alt gabarit. Unificarea cere alți obraji. |
| [Antrenare 28](../modules/Alimentare/R17_Alimentare_atelier.md), MO-M, MO-CT | BESEL/Cantoni 2SIEK 80-8B2 B14/2, 0,25 kW, pilot Ø80 j6, 4 M6 pe Ø100, arbore Ø19 j6 × 40, pană 6 | Fulii propuse Ø50/150 × 28, Habasit TC-35ER de 24 × 2,6, lungime neutră aproximativ 648. Viteza de referință R17 de 660 mm/s cere reevaluarea raportului pentru C380. |
| [Măsurare R17](../modules/Alimentare/R17_Alimentare_atelier.md), MO-PH/ENC/K | Omron E3Z-T81 2M, pas M3 de 25,4. E6B2-CWZ5B 600P/R 2M PNP, pilot placă Ø20,2 și 3 Ø3,4 pe Ø30. E69-C06B Ø15 × 22, axe Ø6 | Senzor la X700 Y−700 și encoder pe B din alimentare. Encoderul nu măsoară independent ramurile A/B din F1 și transportorul 34. |
| [Opțiune de măsurare a lățimii](../modules/Latime/README.md) | LMI 312490A-2-R-01-S de 49 × 85 × 272. APG LL-FH Rev B, 4 Ø9 pe 165,1 × 368,3 | Portal separat, în afara gabaritului C380. În lipsa lui se păstrează selecția manuală pe lot. |
| [Bare și șabloane LF](BOM_DIFERENTIAL.csv), [Chicago PL-9 și PL-11](REGISTRU_SURSE.md) | Chicago listează ghidaje 2425,7 × 50,8 și câte două tuburi de 1397 și 1879,6. Pozițiile exacte și zonele active rămân necunoscute. | DUO propune două tuburi Ø20/17 × 1580 la X498/902, șabloane 40 × 4, reglate pe lot. Fără vechile lame, rampe sau cilindrii lor. Debitul și prinderile sunt în studiu. |
| [F1 și lagăre](../modules/Catalog/README.md), LAG-F1/F2 | ASAHI KFL004 Ø20, față 90 × 55, 2 Ø10 la pas 71, M8, axial 23. Guler Ø27, planul șuruburilor la 19 de bază | 30 la F1, 22 la 31/32 în registrul R36. Numerele nu includ LF și returul Q. Confirmă și accesul la șuruburile la 120°. |
| [Caseta B](../modules/F1/README.md), F1-S/P | HIWIN HGR20R L840, 14 găuri pe pas 60, capete 30. Patru HGW20CC, H30, 4 M6 la 53 × 40 | În GLB șine la Y2630…3470. [Modelul](../modules/F1/F1.scad) are patine simplificate la 63 × 77,5. Lipsesc confirmarea capetelor, gresorului și accesului. |
| [Mișcări F1](../modules/F1/README.md), F1-C/U/11 | 2 AirTAC SC32×50, F-M10X125U cu M10 × 1,25 și bolț Ø10. Opritor ACQ32×20 candidat | B între −12 și +16. Interaxe B 248…276, lamă 255,11…282,98. Cursa geometrică încape în 50. Furca posterioară și lungimea contractată cu articulație cer confirmare. |
| [M-A și M-B](actionari/README.md) | NMRV040 i20 pe corp, Ø60 h8, 4 M6 pe Ø75 la 45°, ieșire Ø18 H8, pană 6, IEC 63 B14 | A prin HTD 26/26, B direct pe 20.2. Confirmă codul, butucii și reținerea axială. |
| [Presoare 31A, 31B și 32](aval/Simplificare.md) | 6 tamburi Ø63 × 386, X507…893, 18 KFL004 | 3 mm pe capăt de la marginea benzii la capătul tamburului. 17 mm de la tambur la lagărul interior. Arcuri și opritoare de dimensionat. |
| [Transportor 34](../modules/Transport34/M34_Montaj.md), LAG-T34 | 16 ASAHI KFL005, fus Ø25, flanșă 95 × 60, pas 75, găuri Ø10, M8, axial 24,5. Guler Ø31,7 | 7 tamburi de 458 între X471…929 și pivot. Rezervă laterală bandă doar 1 pe capăt. Distanța axială nominală până la șurub este 11,6. |
| [Motor 34](actionari/README.md) | NMRV040 i20 / IEC 63 B14, ieșire Ø18, pană 6. KTR ROTEX 24 Ø18/25, Ø55 × 78, butuci 30, interval 18 | Axa Y1663,975 Z561,353. Verifică reținerea fusului Ø18, elastomerul și regimul de inversări. |
| [Indexare 35](../modules/Transport34/R27_Montaj_SC50.md), T35-C/U | AirTAC SC50X75SCB, corp 62 × 62 × 168, 4 M6 pe 47 × 47, CB Ø14. F-M16X150U, M16 × 1,5, Ø16 H9, inel 21 | Pivot Y2500,965 Z392,831. Interax 297,47…357,44 pe cursă de 75, numai pentru ipoteza angajării filetului de 18. Opritoare independente. |
| [Compensator 37](../modules/Transport34/M34_Montaj.md), T37 | Coloane Ø16, bucșe de studiu Ø30/16 × 40, 46 cursă, lungime geometrică disponibilă a arcului 67…113 | Codul bucșei, forța, lungimea la bloc și histerezisul nu decurg din gabarit. |
| [Jet F2 J40](../docs/R37_Aer.md), R36-J40 | Tub proiectat Ø12/10 × 620, 19 orificii Ø1,2 la pas 22, 43° spre −Y | Y2575+B, Z547, deci Y2575 la B=0. J39 inactiv. Festo 8043217 și 567502 sunt comparații pentru J40. [Circuitul LF](aer/CALCUL_AER.md) se dimensionează separat. |

## Amprente verificate pe benzile din ansamblu

Descompunerea solidelor din GLB dă intervalele X ale benzilor. La 19 sunt 6 benzi de 42 la X700 ±24, ±72, ±120 și două de 26 la ±160. La 20 și 34 sunt 5 × 80 pe pas 94 de la muchia X472. La 21/22 sunt 5 × 60 pe pas 94 de la X482. La 31/32 sunt 5 × 60 pe pas 80 de la X510.

Suma intersecțiilor pe X dintre ambele seturi și pachet este o limită geometrică a lățimii de contact. Pentru un interval comun [a,b] se adună max(0, min(b,700+d+g/2) − max(a,700+d−g/2)). Am luat d de la −20 la +20 cu pas 1, g = W/3 − 10 conform [rețetei h5](geometrie.py), presupunând că pachetul păstrează această lățime în aval. Tabelul arată minimele pe cele 41 de poziții, în mm. W900 este extrapolare.

| Pereche | Suprapunere pe fiecare bandă din al doilea grup, fără limitarea textilei | W500 | W700 | W900 |
|---|---|---:|---:|---:|
| 19 și 21 | 15 / 54 / 54 / 54 / 15 | 82,67 | 135,67 | 162 |
| 19 și 20 | 25 / 74 / 74 / 74 / 25 | 117,33 | 177,33 | 222 |
| 20 și 22 | 60 / 60 / 60 / 60 / 60 | 88,67 | 147,67 | 180 |
| 34 și 31 sau 32 | 46 / 56 / 60 / 56 / 46 | 108,67 | 155,33 | 180 |

Secțiunea cu sprijinul comun cel mai îngust este **19–21**. La W500 proiecția minimă acoperă circa 53% din g. Fără măsurarea apăsării, a vitezei relative și a rezistenței la tragere, această suprapunere nu demonstrează capturarea. [Lanțurile propuse în R37](../docs/R37_Transmisii.md) au fost calculate în altă configurație a lui 32. Nu sunt montate în GLB. Cele patru raporturi necesită din nou calcul după alegerea arborelui motor A.

Lungimi [neutre C380](Bucla19.csv) la reglaj zero, 6745,66 pentru 19 și 4999,38 pentru fiecare laterală. La reglaj ±12 lungimea centrală acoperă 6730,43…6761,95. Referințele [R36](../docs/Benzi_si_aprovizionare.md) pentru 20, 21, 22, 31, 32 și 34 sunt 2977,56 / 530,12 / 1405,28 / 1348,15 / 1539,32 / 3627,37. Pentru noile 31A, 31B și 32 înlocuiește lungimile istorice cu 426,32 / 426,32 / 522,32. Selectarea benzii elastice, alungirea, toleranța, contraflexiunea, îmbinarea și deriva rămân deschise. Aceste lungimi nu servesc drept cote de comandă.
