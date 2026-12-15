# R37 · A1 · Arhiva studiului de prim exemplar

**Studiu digital suspendat. Fără comenzi, debitare sau pornire.** Prioritatea după R37 este reproiectarea plierii longitudinale (LF) în R38. F1 și F2 rămân în așteptare. Geometria și calculele din acest dosar descriu strict starea A1. Nicio măsurătoare fizică efectuată.

## Ce ar fi făcut A1

O piesă uscată pe ciclu, transport nominal 100 mm/s, reglaj manual între loturi, două rabatări longitudinale succesive în treimi și **un singur pliu transversal F1**. Dimensiunile sunt ideale, fără corecția grosimii sau a tivului.

| Prosop în cm | Pachet A1 în mm | Obiectiv complet în mm | Ce lipsește |
|---|---:|---:|---|
| 50 × 90 | 166,7 × 450 | 166,7 × 450 | Confirmarea preluării și a tuturor pliurilor |
| 70 × 140 | 233,3 × 700 | 233,3 × 350 | Al doilea pliu transversal |
| 90 × 180 | 300 × 900 | 300 × 450 | Al doilea pliu transversal |

100 × 200 cm apare în comparațiile istorice de stabilitate, în afara celor trei formate calculate pentru A1. La ±20 mm, A1 presupune **repunerea manuală pe axă**, fără demonstrarea unei autocentrări. Tocmai de aceea rezultatele A1 nu închid problema LF.

După F1, banda 34 se deplasează numai spre ieșire (−Y) prin presorul 31. Nu există presorul 32, rola 35, brațul 36, inversarea de pliere F2 sau jeturile 39/40. Rola 34.3 (37) este reglabilă la oprire și blocată în mers. Rămâne necesar aer pentru acționările lamelor studiate. [Jensen US5540647A, fig. 5](https://patents.google.com/patent/US5540647A/en#description) descrie intrarea în V prin 49 și mecanismul variabil 35–37. Suprimarea mecanismului variabil este o ipoteză proprie A1.

## Cum se citește dosarul

- [Calcul mecanic și limite](Mecanica.md) · [registrul de riscuri](Riscuri.md) · [ordinea controalelor pentru primul exemplar](Montaj.md) · [fișa goală de măsurători](Probe.csv).
- [Reper G01](G01_centrare.dxf) · [81 de condiții geometrice LF](Centrare.csv) · [traseu ideal pe formate](Traseu.csv) · [eșantioane cinematice la 20 ms](Secventa_20ms.csv) · [sursă](traseu.py).
- [Acționări](Actionari.md) · [cupluri și aderență](Actionari.json) · [reacțiuni](Reactiuni.csv) · [rigiditate](Structura.json) · [benzi](../../docs/R37_Benzi.md) · [cote, toleranțe și acces la reglajul 37](Reglaj37/Montaj.md).
- [Comandă, protecții și scheme funcționale](Automatizare.md) · [model offline](comanda.py) · [teste de logică](test_comanda.py). Nu există aici un proiect electric de cablat sau un program de siguranță.
- [BOM A1](BOM_A1.csv) conține 155 de coduri și 458 de bucăți de studiu, cu 97 trimiteri DXF și 154 trimiteri STEP. Păstrați structura relativă către [atelierul R37](../Atelier/) și [atelierul anterior](../../Atelier/). [Excluderile](Excluse_A1.csv) separă 35 de poziții. Unele coduri F2 comune rămân necesare presorului 31. [Referințele comerciale](COTS_A1.csv) sunt candidate blocate. LF-CT și interfețele istorice nu stabilesc transmisia propusă în calcul.
- [Vedere GLB](A1_studiu.glb) și STEP fațetat la W500 în poziția de preluare. Salvați ambele volume [001](A1_studiu.7z.001) și [002](A1_studiu.7z.002) în același director și deschideți primul volum cu 7-Zip. [Control STEP](Control_STEP.json) consemnează 2 531 de solide, muchii orientate în perechi, volum și SHA-256. Acesta nu certifică geometria de fabricație. [Control CAD pe șase poziții](Control_CAD.json).

**Limita reviziei.** Configurația funcțională A1 fusese definită pentru comparație. Motorul, transmisia și apărătorile reale, oprirea intermediară a lamelor, supravegherea centrajului, sarcinile și îmbinările lipsesc ori cer reconciliere. Desenele și traseul cinematic ideal nu satisfac criteriul de închidere a reperelor critice. Orice reluare începe cu versiunea LF aleasă și interfețele recalculate. Nu se transferă automat nicio cotă A1 în R38.
