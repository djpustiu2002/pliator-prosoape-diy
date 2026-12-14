# R27 · Rola 35 cu SC50 și două opritoare

Poziția **47** păstrează traseul documentat pentru F2, cu marginea la exterior. Poziția **49** deschide intrarea în V către evacuarea 50. Rola 37 compensează lungimea buclei 34. R27 folosește un singur SC50×75, o pârghie și opritoare la capete. Poziția 48 din brevet rămâne disponibilă în modelul anterior ca referință de geometrie. [Jensen US5540647A, fig. 5](https://patents.google.com/patent/US5540647A/en#description)

## Cote pentru montaj

| Interfață | Cotă R27 |
|---|---|
| Pivot arbore 35 | Y2880,965 / Z392,831. Arbore C45 cu zone axiale X244…345 Ø20, X345…1055 Ø25 și X1055…1107 Ø20. Lungime 863 mm. |
| Pârghie | Două plăci T8 la X282…290 și 322…330, distanță 50 mm între axă și centru cap sferic. Butuc de legătură Ø46 cu lățime 32 mm. |
| Cap sferic | AirTAC F‑M16X150U, M16×1,5, alezaj Ø16 H9, inel interior T21. Două distanțiere T5,5 presează inelul interior. Pentru bolț verifică porțiunea cilindrică Ø16 de ajustaj pe toate planele de forfecare, reținerea axială și libertatea unghiulară. |
| Cilindru și furcă | AirTAC SC50X75SCB. Corp 62 × 62 × 168, 4 × M6 la 47 × 47 pe fiecare capac, port 1/4 PT la varianta indicată. Prindere posterioară OEM Ø14, furcă CB cu deschidere 20,3 ±0,1. Urechea R27 are T20 și gaura de finisat Ø14,1. Verifică degajarea urechii față de corp înainte de sudură. |
| Articulație posterioară | X306 / Y2718,465 / Z111,373. Receptor sudabil pe planul X365 al lonjeronului, cu patru M8 la Y2690,465 / 2746,465 și Z87 / 129. Pilot Ø6,8 în receptor, trecere Ø9 în placă. |
| Interax cilindru | Ansamblul retras are interax nominal **308 − e mm**, unde e este angajarea filetului în capul sferic. Pentru **e = 18 mm**, interaxul este **290 mm**. Între opritoare se cere **297,47…357,44 mm**, cu 7,47 mm rezervă la retragere și cel puțin 7,56 mm la avans. Confirmă e și contrapiulița pe piesa oferită. |
| Opritoare 47 și 49 | Limbă T18 pe același capăt de arbore cu pârghia. Axele șuruburilor sunt tangente la raza 65 mm și aliniate cu fețele plane ale limbii. Două blocuri 24 × 26 × 23 prelucrate, pilot Ø10,2 pentru M12×1,75, cu șuruburi reglabile și contrapiulițe. Suportul fix este în afara anvelopei tijei. |
| Receptor opritoare | X1035, Y2946 / 3002 × Z84 / 128, patru M8. Talpă 107 × 84 × 10, două gusee T6, montant T8 cu degajare Ø34. |
| Îmbinări la arbore | Canal de pană nominal de 6 mm în butuc, două pene distincte din semifabricat în zona axială activă. Distanțiere Ø29/20,1 de 11, 3 și 15 mm. Reținere în capăt prin șaibă și șurub M8, cu pilot axial pe modelul strunjit. Cotele ajustajelor și raza umerilor se confirmă după rulmenți și pene. |

[Cote cilindru, p. 3](https://www.seimitsu.in/airtac-pdf/SC-Series-Cylinder.pdf#page=3) · [Furcă CB, p. 10](https://www.seimitsu.in/airtac-pdf/SC-Series-Cylinder.pdf#page=10) · [Cap sferic AirTAC](https://eu-fr.airtac.com/upload/F-Joint-202403131110049276.PDF#page=2) · [Model parametric](R27_SC50_35.scad) · [Lista reperelor](Repere.json)

## Ordinea de montaj și proba

1. Prinde provizoriu receptorii pe lonjeron. Prezintă cilindrul la X365 și opritoarele în oglindă la X1035 și verifică cele patru găuri pereche ale fiecărei plăci. Protejează suprafețele verificate la sudare și controlează deplasarea reperelor după răcire.
2. Centrează arborele și cele două brațe ale rolei 35. Potrivește canalele de pană și distanțierele fără să preîncarci axial rulmenții. Controlează bătaia, jocul și diferența de poziție a capetelor rolei cu comparatorul.
3. Montează cilindrul și capul sferic la interaxul măsurat. Reglează șuruburile de oprire cu cilindrul izolat și deplasarea comandată printr-o metodă controlată. La opritoare, tija are rezervă în ambele sensuri. Verifică contactul plat al fiecărui șurub cu limba.
4. Verifică rotația de 74,35° cu benzile întinse. Controlează gabaritul racordurilor, cablurilor, apărătorilor și punctelor de prindere. Modelele CAD cuprind corpul și articulațiile, iar furtunurile și senzorii de confirmare se așază pe configurația cumpărată.
5. Măsoară presiunea în mișcare și efortul la capăt înainte de probă cu prosop. La 10 bar, maximul teoretic la avans este 1,96 kN. Cu braț de cel mult 50 mm și cuplul modelat de circa 21 Nm, cazul static de dimensionare la opritor este circa 119 Nm, adică 1,83 kN la raza 65. Măsoară șocurile la capăt, verifică cordoanele, filetul, contactul și repetabilitatea poziției sub sarcină.
6. Confirmă mecanic 47 și 49 la bandă oprită. Programează menținerea comenzii curente până la confirmarea opritorului. La pierdere de presiune, permisie sau poziție, referința offline retrage comanda procesului. Verifică mecanic ce face rola la evacuarea aerului și validează funcțiile de siguranță separat de software-ul de pliere.

Arborele rămâne comun. Cu opritoarele lângă pârghie, reacția cilindrului se închide pe aceeași parte a cadrului. În verificarea idealizată, 20,57 Nm aplicat pe întreaga zonă Ø25 × 710 produce circa 0,27° torsiune, echivalent aproximativ 0,43 mm la raza 90. Jocul și deformarea reale depind și de pene, brațe, lagăre și suduri.

[Audit CAD și fețe de rezemare](R27_SC50_Audit.json) · [Utilaj în 49](../../Ansamblu/R27_SC50_Utilaj_49.glb) · [Utilaj în 47](../../Ansamblu/R27_SC50_Utilaj_47.glb) · [Controlul de referință](../../control/R27_pozitii35.py)
