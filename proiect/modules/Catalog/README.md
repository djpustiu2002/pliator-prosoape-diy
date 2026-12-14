# Referințe ASAHI KFL la cote de catalog

| Model | Fus | Corp în planul de montaj | Găuri de montaj | Distanță maximă de la fața de montaj | Gulerul inelului interior |
|---|---:|---:|---|---:|---:|
| KFL004 | Ø20 | 90 × 55 | Ø10 la pas 71, șuruburi M8 | 23 mm | Ø27, planul șuruburilor la 19 mm de bază |
| KFL005 | Ø25 | 95 × 60 | Ø10 la pas 75, șuruburi M8 | 24,5 mm | Ø31,7, planul șuruburilor la 20 mm de bază |

Modelul producătorului are două solide. Al doilea include gulerul și cele două șuruburi imbus la 120°. Montajul pornește de la planul **Z = −8 mm** al modelului original. Măsurătorile provin din reimportul celor două fișiere STEP. [Pagina ASAHI KFL și modelele originale](https://www.asahiseiko.co.jp/product/bearings/index/kfl.html) · [Desenul de catalog](https://www.asahiseiko.co.jp/system/download/datasheet/bearings/B01_32_152_153.pdf)

`python proiect/tools/genereaza_catalog_asahi.py --descarca` pregătește local fișierele STEP și plasele STL pentru OpenSCAD. Necesită OCP. Funcția `kfl004(q,x,phase,sign)` plasează centrul în YZ la `q`, cu fața de montaj la `x` și gulerul în sensul `sign` pe axa X. Funcția `kfl005` folosește aceeași convenție.

La recepție măsoară jocul până la guler după strângere, inclusiv șaibele, piulițele și eventualul vârf de șurub care depășește carcasa. Asigură acces radial la ambele locașuri imbus pentru montaj și întreținere. [Manual ASAHI pentru unitățile Silver](https://www.asahiseiko.co.jp/system/download/technote/bearings/manual_silver_tomeneji_e.pdf)
