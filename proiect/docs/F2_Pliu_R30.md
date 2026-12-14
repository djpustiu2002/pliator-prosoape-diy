# F2 R30 · Inversare, grosime și poziția jetului

## Inversarea cu tuburile scoase

Am modelat prosopul de piscină de 100 × 200 cm pornind de la predarea F1 R29. După F1, lungimea este 1.000 mm, iar mijlocul pentru al doilea pliu se află la 500 mm de capăt. Pachetul de probă are 36 mm în șase straturi. Am scos ambele tuburi din secțiunea de probă și am verificat atât avansul pachetului existent, cât și culoarul pentru o cută deja introdusă.

Rola 35 este în poziția 47. Banda 34 aduce pachetul spre 31, se oprește la reper și pornește spre 32. La cei 500 mm de bandă din probă, centrul tivului din față este la Y2386,94. Pachetul are 2,02 mm marjă sub 31 pe această deplasare, la reglajul de 25 mm. La deschiderea maximă a lui 32, rămân aproximativ **113 mm** pe Y între verticala ieșirii F1 și începutul presorului. Parcurgerea acelei distanțe la 180 mm/s cere aproximativ **0,64 s**, după accelerare și cu aderență ideală. Pachetul de 36 mm poate trece în acest sens în forma cu șase straturi, inclusiv la reglajul intermediar de 24 mm al presorului 32, unde are aproximativ **4,27 mm** rezervă normală. În acest scenariu pachetul se translatează și nu se formează pliul. O cută presupune introducerea controlată a mijlocului și alimentarea ambelor brațe în timp ce banda 34 își schimbă sensul.

Modelul verifică secțiunea și mișcarea impusă de benzi. O cută accidentală rămâne posibilă la diferențe de frecare și viteză. Locul, direcția și repetabilitatea ei depind de prinderea materialului. Brevetul folosește un impuls de la 39 exact la inversarea spre 32. Pentru piesa de 1.000 mm, după deplasarea nominală de 500 mm, F1 poate încă alimenta al doilea braț. Acest interval cere sincronizarea celor două module și confirmarea prinderii. La deschiderea maximă, banda 34 are circa 351 mm între începutul lui 32 și ultima tangentă. Un pachet final de 500 mm poate depăși sprijinul cu circa 149 mm dacă fotocelula este chiar la gura 32 și controlul așteaptă eliberarea ei completă înainte de inversarea spre evacuare. Verifică poziția fotocelulei, sprijinul capătului și encoderul. [Brevet Jensen, secvența pliurilor](https://patents.google.com/patent/US5540647A/en#description) · [Referința PLC](../control/R25_secventa_transversala.py)

## Trecerea unui pachet în 12 straturi

Am deplasat o anvelopă circulară de grosime impusă pe conturul activ al benzii 34. Trecerea sprijinită se calculează în secțiunea Y/Z, perpendicular pe contur. La evacuare, am verificat toată zona acoperită de 31 până la Y2100. Modelul rotunjit ține pachetul pe suprafața de sus la discontinuitatea dintre role din dreptul lui Y2531–2537. Un tiv liber se verifică separat.

| Sector | Retragere presor maximă pe Z | Joc minim normal | Pentru scenariul rigid de 72 mm | Rezervă pentru 54 mm |
|---|---:|---:|---:|---:|
| 47 → +Y, captare sub 32 | 40 mm | 59,09 mm | Cere 12,91 mm de compresie | 5,09 mm |
| 49 → −Y, evacuare sub 31 | 40 mm | 56,21 mm | Cere 15,79 mm de compresie | 2,21 mm |

72 mm reprezintă două pachete nominale de 36 mm. Grosimea reală la tiv și sub apăsarea benzilor se măsoară. Pentru 2 mm rezervă geometrică pe ambele trasee, pachetul comprimat trebuie să fie de aproximativ **54,2 mm sau mai subțire**. La 56 mm, pe sub 31 rămân circa 0,21 mm. Poziționarea jetului rezolvă introducerea în dreptul gurii și degajarea tubului. Jocul de trecere al pachetului este determinat de rolele și presorul de la fiecare capăt. [Rezultate pe grosimi](../modules/Presoare/Audit_pliu_F2.json)

## Poziția jetului 39

Pe traseul 47 → 32, am ridicat axa tubului Ø18 la **Y2833,5/Z545,5 mm** pe F1-A, cu perforațiile orientate spre **+Y, 26° în jos** față de orizontală. La verticala ieșirii F1 a prosopului de piscină, axa jetului ajunge la Z526,83 mm, la aproximativ 33,6 mm de la gura duzei. Poziția inițială la 45° orienta axa în banda 34. Poziția R30 păstrează axa liberă până la Y2895. Am ajustat poziția ca să degajez și portlagărele inferioare ale lui A.

La proba cu șase straturi și cădere decalată cu până la 8 mm pe Y, exteriorul tubului are minimum **3,28 mm** până la anvelopa textilului. Față de piesele din secțiunea verificată, inclusiv portlagărul A, rămân minimum **3,17 mm** de la corpul țevii. Verificarea direcției la 22°, 26° și 30° atinge în toate trei cazurile înălțimea pachetului în dreptul F1. Unghiul de 26° este cota de montaj a probei. Calibrarea impulsului se face la confirmarea sensului +Y și a mijlocului marcat, urmărind comprimarea și prinderea sub 32. Calculul urmărește axa jetului. Debitul, răspândirea și forța pe frotir se determină pe banc.

Brida 39 este pereche T6, cu găurile Ø9 la Y2799/Z568 și Y2810/Z552. Obrazul fix A are trecere Ø21 la Y2833,5/Z545,5. Garda la șurubul portlagărului este inclusă în conturul bridei. Păstrează tubul cu 19 perforații Ø1,2 mm la pas de 22 mm și blochează rotația după reglarea unghiului. Traseul activ 47/49 are o singură bară de aer, 39. Tubul 40 aparține variantei de referință cu poziția 48. [Cote comune CAD](../modules/Presoare/F2_Jeturi.scad) · [DXF brida 39](../Atelier/DXF/F2-JET39-SUP.dxf)

## Ghidaje și patine

| Piesă | Dimensiuni verificate, mm | Montaj R30 |
|---|---|---|
| HIWIN MGN15R | Secțiune 15 × 10, lungime 150, pas 40, găuri la 15/55/95/135 de la capăt. Ø3,5 străpuns și lărgire Ø6 adâncime 4,5. | Fața șinei la X440. Șurub M3×10 pentru placa de 5, verificat la cap și la ieșirea din filet. |
| HIWIN MGN15H | 58,8 × 32, înălțime de ansamblu 16. Corp central 43,4, față de prindere la X456, patru M3 în grilă 25 × 25, adâncime 4. | Șurub M3×8 pentru placa mobilă de 5, cu 3 mm de angajare în patină. Cele două capete ale șinei păstrează cel puțin 15,03 mm față de patină la capetele cursei verificate. |

Modelul folosește dimensiunile de montaj din catalog. Canalele de rulare și detaliile interne sunt schematizate. La refacerea ansamblului, capul unui șurub al patinei 31 a intrat în traversă. Am ridicat traversa la Y2330/Z701 și am refăcut obrazul 31 din aceeași geometrie. [Catalog HIWIN, ghidaje miniaturale](https://hiwin.com/wp-content/uploads/2026/08/HIWIN-Linear-Guideway-Catalog-1.pdf#page=91) · [Model parametric](../modules/Presoare/F2_Ghidaje_MGN.scad)
