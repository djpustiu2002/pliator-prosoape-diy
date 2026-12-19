# C380 · transmisii externe și eforturi

[Lista de studiu](BOM_candidat.csv) · [Calcul](calcul.py) · [Rapoarte](Rapoarte.csv) · [Frecare](Frecare.csv) · [Acționări](Actionari.csv) · [Fusuri](Fusuri.csv) · [Harta OEM](../oem/README.md)

**Decizie de studiu.** Păstrăm alimentarea 28 separată, tamburul din față pentru A și comenzi reversibile independente la B și 34. Motorul B trebuie să urmeze deplasarea casetei. Nu există aici un al cincilea antrenor pentru F2. Rolele presoare presupun contact suficient pentru a fi antrenate de textile sau de benzile inferioare. Trebuie măsurate ridicarea și patinarea. NMRV040 i20 rămâne în [montajul de referință](../ansamblu/README.md), cu o limită nominală de circa 12,78 m/min la 1.370 rot/min. La A continuăm studiul cu două trepte dințate, i = 6,25. Alegerea finală depinde de măsurarea rezistențelor și a ciclului termic.

## De ce am micșorat ultima fulie

- [Varianta cu două trepte 24 → 60](IEC_A_625.glb) are interax 167,545 mm la fiecare treaptă, două curele 550-5M-15. În [ansamblul izolat](IEC_A_625.json), cele 105 perechi din cele 15 volume nu se intersectează. [Montarea virtuală pe C380-M](Incadrare.json) o respinge în toate cele zece poziții încercate. La X215,75, spre +Y, apar 335,98 mm³ între fulia de ieșire și tabla 27, iar cureaua intră în 27 și 28 cu 70,66 și 128,51 mm³.
- [Varianta 5M-A](IEC_A_Compact.glb) pune reducerea mai mare în prima treaptă. 24 → 75 cu Lp600 și 20 → 40 cu Lp500. Același raport total. Interaxe 171,423 și 174,273. Acoperire teoretică 10,17 și 9,42 dinți. [Calculele geometrice](IEC_A_Compact.json) păstrează pasul axial de 36 mm. Carcasa de studiu ocupă o lungime cu 10,61 mm mai mare pe Y. Prima fulie mare se află pe intermediar, departe de masa operatorului.
- [Compararea pe mașină](Incadrare_compact.json) găsește o singură combinație din zece fără interferențele urmărite. Planul curelei finale este la X215,75, axa tamburului la Y−545 Z898,712, intermediarul spre +Y la Y−370,727 și motorul la Y−199,304. La marginea tablei 27, distanța radială proiectată de la axă este √(26² + 28,588²). Scăzând 40 × 5 / (2π) + 2 rămân aproximativ 4,81 mm, înainte de apărătoare, vibrație, toleranțe și bătăi. Deplasarea laterală la X200 lovește deja peretele mesei. Orientarea spre operator este exclusă de benzi.
- [Algoritmul](incadrare.py) înlocuiește doar pe durata verificării vechiul grup A și omite arborele vechi cu accesoriile, fusul și cele două reazeme fictive de ieșire ale studiului. Păstrează tamburul, capacele și lagărele lui în mașină. Filtru de cutii peste 0,03 pe fiecare axă, apoi volum peste 0,5 mm³. La combinația favorabilă două perechi trec filtrul. Înainte de integrare trebuie modelate pana, reținerea pe Ø18, accesul, cele două reazeme reale ale intermediarului, consola prinsă de perete, tensionarea independentă a treptelor și închiderea transmisiei. Niciunul dintre GLB-urile de gabarit nu înlocuiește ansamblul principal.

## Ipoteze și criterii

Se presupun 1,8 kg/m² de bandă de transport, frotir 500 sau 600 g/m², accelerație 0,8 m/s², 40 ms latență și 600 impulsuri pe rotație la tambur. Rezistența de alunecare este μN. La pat, N include greutatea, apăsarea și câte 2T₀ sin δ la fiecare contact cu deviere de capăt. Pe porțiune dreaptă, δ = 0 anulează contribuția pretensionării. Capacitatea de tracțiune folosește 2nT₀ tanh(μtambur θ/2) cu tensiuni simetrice. Coeficientul bandă–textil trebuie măsurat separat. Nu se însumează ramurile ca sarcină simultană pe un singur motor.

| Caz | μ mers / pornire pe pat | μ tambur | Apăsare | Deviație | Alte rezistențe | Inerție echivalentă suplimentară |
|---|---|---|---|---|---|---|
| Redus | 0,10 / 0,14 | 0,35 | 0 N | 0° | 10 N | 0 kg |
| Mediu | 0,20 / 0,28 | 0,25 | 20 N | 1° | 25 N | 2 kg |
| Sever | 0,35 / 0,50 | 0,15 | 40 N | 2° | 60 N | 4 kg |

Pentru 28 se omit apăsarea și inerția suplimentară. La 34.5 în 49 calculul corectat folosește 0° de contact. Segmentul ocolește această rolă. Masa redusă a lui 34 în 49 se reduce la 13,536 kg în [modelul de bază](../actionari/Cupluri.csv).

| 70 × 140, 600 g/m², T₀ 20 N/bandă | Rezervă medie N | Rezervă severă N | T₀ minim teoretic în cazul sever N/bandă |
|---|---:|---:|---:|
| A, 14 benzi | 146,01 | −2,40 | 20,42 |
| B | 29,10 | −55,55 | 45,82 |
| 34 în 47 | 20,06 | −61,63 | 51,72 |
| 34 în 49 | 21,24 | −60,46 | 51,11 |
| 28 | 120,15 | 15,95 | 16,64 |

Pentru numai opt benzi centrale care preiau efortul total la A, rezerva severă este −57,92 N. Pragurile T₀ sunt limite ale ecuației. Creșterea tensiunii poate supraîncărca rulmenții, fusurile, banda și cadrul. Nu seta după tabel. Verifică mai întâi alinierea, coturile la intrarea pe pat, frecarea dosului și acoperirea tamburului.

La 40 m/min, W700 sever, 5M-A dă 69,34 W la mers, 0,945 Nm vârf la motor și 21,21 J pe oprire în cazul calculat. Lanțul 08B-1 cu 18/45 în două trepte dă 2,275 Nm și 94,66 J în aproximația de discuri pline. La B, 08B-1 dă 2,079 Nm peste nominalul de 1,67, comparativ cu 0,730 pentru 5M. La 34 în 47 rezultă 2,090 respectiv 0,740 Nm. Aceste valori depind de masele reale. La 08B-1 sunt 64 de zale pe treaptă. Nu amesteca pinioane ANSI #40 cu 08B. Randamentele ipotetice sunt 0,96 pe treaptă dințată, 0,95 pe lanț și 0,94 pentru 28.

Momentul termic folosește două accelerări și două opriri în șase secunde ca exercițiu local. Modelul nu confirmă răcirea la frecvență mică, capacitatea de suprasarcină a variatorului, rezistorul de frânare sau [ritmul mașinii](../ciclu/README.md). În Fusuri.csv, sarcina radială de transmisie și cea a benzilor sunt listate separat. Tensiunile de încovoiere/forfecare includ un factor ipotetic 2 pentru concentratori pe consola transmisiei. Nu sunt incluse reacțiunile vectoriale ale întregului tambur, durata de viață, canalele reale sau efectul șocurilor.

## Cote și documente

- [ABB 9AKK108196](https://search.abb.com/library/Download.aspx?DocumentID=9AKK108196&LanguageCode=en&DocumentPartId=&Action=Launch), paginile 18, 25 și 32. IM B3, H71, arbore Ø14 × 30, pană 5, patru Ø7 pe 90 axial × 112 transversal. Prima linie la 45 de umărul axului. Interpolarea la 17,75 mm dă 497,67 N în condițiile tabelului. Confirmă codul, montajul și durata înainte de folosire. B14 nu se preia din tabelul B3.
- [Ondrives P24-5M-15F](https://shop.ondrives.com/htd-5m-pulley-5mm-pitch-15mm-belt-width/p24-5m-15f) și [P60-5M-15](https://shop.ondrives.com/htd-5m-pulley-5mm-pitch-15mm-belt-width/p60-5m-15). Găuri pilot 6 și 8. Alezajele finite și canalele cer verificare. La 75/20/40 dimensiunile sunt extrapolate, inclusiv fețele, flanșele și butucul de 28. Corpul motorului și lagărele sunt volume convenționale. Nu sunt disponibile STEP de furnizor confirmate pentru aceste variante. Costurile se completează numai din oferte verificabile.

Reproducere în acest director cu `python -B calcul.py --check`, apoi `python -B gabarit.py --check` și `python -B incadrare.py --check`. Repetă ultimele două cu `--compact`. Modelul de control al mașinii este [C380-M](../mese/Mese_C380.glb).
