# LF39-B2 · Unde trage fiecare presor

Configurație B2 retrasă · [Alimentare R17](../../modules/Alimentare/R17_Alimentare.scad) · [Calcul](preluare.py) · [Model de frecare](transport.py) · [Comparația anterioară cu două role](Continuitate.md)

**Decizie de proiect.** Cinci puncte de apăsare acoperă geometric traseul de la P0 până la ieșirea din șabloane. Pentru prosoapele lungi este necesar sprijin la intrare înainte de a conta pe P0. Se recomandă alimentarea dintr-un suport larg cu rezistență mică, fără tragere de pe podea. Nu rezultă preluarea automată de pe masa goală. Acționările și eforturile în textile trebuie confirmate.

## Suprapuneri utile în mm

P0 pe tamburul R17 la −625. P1 la −305. P2 și P3 la 360 și 1120. P4 la 1900. La alimentare se acoperă succesiv P0–P3. P2 și P3 se ridică înainte de cursa lamelor, cu avansul oprit. După confirmarea retragerii ambelor lame, P2 și P3 trebuie să revină pe pachetul de 3h înaintea repornirii. P4 se reglează la 3h și preia pachetul la 102 mm după capătul șabloanelor. P1 e liber la oprire.

Se scad 5 mm din lungime și 12 mm la fiecare capăt pentru tiv și erori geometrice. Cei 2 mm peste tivul presupus de 10 mm acoperă proiecția pe lățimea rolei la ±1° și decalajul de montare nominal în sistemul înclinat. Centrul nominal este la Y770 cu abatere admisă de ±10 mm. Pentru ultima pereche trebuie verificată și scurtarea efectivă prin încrețire.

| W × L | P0–P1 | P1–P2 | P2–P3 la transport liber | P3–P4 după pliu | P2 peste coadă la reluare | Front peste P3 la reluare |
|---|---:|---:|---:|---:|---:|
|500 × 900|551|206|111|91|15.5|75.5|
|700 × 1400|1051|706|611|591|265.5|325.5|
|900 × 1800|1451|1106|1011|991|465.5|525.5|
|1000 × 2000|1651|1306|1211|1191|565.5|625.5|

La 500 mm, P2 și P3 sunt simultan acoperite pe 75,5–95,5 mm înainte de oprire, iar după oprire P2 mai poate lucra doar 15,5–35,5 mm. La 0,15 m/s, 15,5 mm înseamnă 103 ms. Nu este suficient să presupunem că P3 a coborât în mers. Se cere confirmare în staționare înainte de reluare. De la ieșirea cozii din șablon până la pierderea contactului util cu P4 mai sunt aproximativ 90 mm. Preluarea de către F1 rămâne o interfață separată.

## Contactul la P0 și problema cozii

Panta R17 este atan(38,5/355) = 6,19°, lungimea pe plan 357,08 mm, la reglajul nominal. Cele zece benzi de 95 mm la pas 111 lasă între cele centrale 16 mm. Rola Ø40 × 60 suprapune câte 22 mm pe bandă la P0, față de câte 24 mm la P1–P4. La 6 N utili ipotetici pe o rolă rezultă 0,136 N/mm la intrare și 0,125 N/mm pe LF, cu distribuție uniformă. Degetul fix dintre benzile R17 este la Z928,8 sub presor. Verificați dacă materialul se afundă în gol și freacă de el.

Cu raza CAD 27,03 și cota axului 929 − 27 cos α, vârful R17 ajunge la Z929,19. Reperul P0 este Z929, diferență de circa 0,19 mm, înainte de corecția poziției efective pe cerc. Verificați reglajul elastic pe ansamblu, inclusiv îmbinarea. Nu s-a atribuit o forță acestor zecimi de mm.

Ipoteze de pornire din transport.py, μ bandă 0,40, μ tablă 0,20, accelerație 0,20 m/s², rezistență suplimentară 0,30 N, coeficient de rezervă 1,30 și rulare 0,03 P. S-au parcurs h = 3, 5, 8 mm și mase de 500 și 600 g/m². P reprezintă apăsarea utilă cumulată, după trecerea tivului. Marja inițială fără apăsare este evaluată chiar când ar deveni utilizabil P0. Maximele de forță sunt pe intervalul în care P0 lucrează singur. Coada liberă este o penalizare gravitațională ipotetică pe întreaga lungime excedentară.

| W | Acoperire minimă R17 la ±20 mm | Coadă liberă inițial, mm | Marjă fără P0, coadă liberă / sprijinită, N | P0 necesar cu coadă liberă, N | P0 necesar cu coadă susținută ideal, N | Lungime verticală admisă teoretic cu 6 N la P0, mm |
|---|---:|---:|---:|---:|---:|---:|
|500|84.0%|531|-2.30 / -0.29|6.36|1.34|497|
|700|84.0%|1031|-5.79 / -0.29|16.05|1.56|354|
|900|84.4%|1431|-10.14 / -0.31|28.10|1.84|273|
|1000|85.6%|1631|-12.78 / -0.31|35.40|1.97|244|

O coadă mai lungă decât înălțimea disponibilă de circa 890 mm ar atinge podeaua. În acest caz greutatea suspendată integral nu este un caz fizic realizabil și frecarea pe podea sau în coș este necunoscută. Lungimea teoretic admisă este un plafon după ce P0 apasă, fără rezistența de trecere peste marginea mesei. Înainte de P0 este necesară susținerea materialului. Chiar cu această susținere ideală, o marjă negativă indică nevoia de a poziționa automat sau manual articolul dincolo de P0 la oprire, cu rolele degajate și mașina asigurată împotriva pornirii. Alternativa este antrenarea suplimentară la intrare. Introducerea se face cu rola degajată sau descărcată. Nu se presupune că tivul va ridica singur un presor preîncărcat.

## Eforturi pe traseu și evacuare

Primele două coloane de forță presupun coadă perfect susținută înaintea mesei. Ultimele trei testează mersul după pliere. O singură rolă cu apăsare utilă de 6 N este folosită ca ipoteză de comparație. Bugetul suplimentar este rezistența la înaintare care poate fi adăugată păstrând rezerva 1,30. Dacă două role apasă împreună se însumează solicitările structurale.

| W | P maxim până pierde P0, N | P maxim după P0 până la oprire, N | P maxim la extragere, N | Buget minim cu 6 N, N | Buget cu P4 la ieșirea cozii, N |
|---|---:|---:|---:|---:|---:|
|500|2.29|2.32|1.92|1.13|1.72|
|700|3.27|3.30|2.74|0.91|1.85|
|900|4.48|4.53|3.81|0.61|1.93|
|1000|5.11|5.17|4.36|0.46|1.97|

**Metodă și limite.** Calcul la pas de 1 mm, pe lungimile nominale. Se compară μN cu 1,30 ori suma rezistențelor. Apăsarea cerută este deficitul pozitiv împărțit la (μ − 1,30 × 0,03). La intrare se consideră proiecția pe pantă a greutății porțiunii de pe R17, greutatea cozii nesprijinite și panta LF de 0,46°. Pe intervalul de 80 mm de transfer nu se creditează tracțiune. Se includ frecarea pe tablă, urcarea buzei și a nasurilor prin variația înălțimii pe lungimea acoperită. Se folosește porțiunea activă de sub centru la 6 × 51. Acuratețea nu este de 1 mm pe textile deformabile.

La evacuare se presupune că greutatea părților laterale pliate este susținută de șabloane până la Y1798 și produce frecare. Porțiunea ieșită se consideră sprijinită pe LF numai până la Y2460,64. F1 nu contribuie. Nu se cuantifică presarea proprie a șabloanelor, deformarea, întinderea articolului, tivurile sau pierderea aderenței la muchii. Aceste rezistențe trebuie să încapă în bugetul rămas.

Acest bilanț este longitudinal. Pentru momentul de girație rămâne aplicabilă analiza la nas din [Continuitate](Continuitate.md). Se cer ambele margini în toleranța ±3 mm pe lungime. Testul ±20 mm privește strict acoperirea R17. Distanța de la ultima bandă până la prima, libertatea articulațiilor, protecția punctelor de prindere și sincronizarea vitezelor periferice rămân de verificat pe primul exemplar înainte de introducerea textilelor. Măsurați forța de alimentare până la P0, apăsarea pe fiecare rolă, alunecarea și vârful de forță la ieșirea de pe șabloane.

Reproducere în directorul curent prin `python -B preluare.py`.
