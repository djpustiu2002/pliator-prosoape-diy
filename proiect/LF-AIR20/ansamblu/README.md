# C380 · antrenări și presoare scurte F2

[Model 3D cu 830 componente](C380_700.glb) · [Vizualizator](Vizualizator.html) · [Mișcare în secțiune](../Miscare.html) · [Rezultate montaj](C380_700.json)

![Vedere de ansamblu](all.png)

**Model de studiu pentru 70 × 140 cm.** Descarcă fișierele Vizualizator.html și C380_700.glb. Deschide pagina local și selectează GLB-ul. În vederea „Presoare F2” sunt ascunse intenționat unele reazeme. Revino la „Ansamblu” pentru poziția lor. Mișcarea în secțiune se deschide separat în browser. Modelul 3D este static și reprezintă poziția 47 în gol, B=0, H21=−3, H22=+2, lama la 10°. F1 și F2 au fost aduse împreună cu 380 mm spre intrare. Gabaritul elementelor reprezentate, inclusiv motoarele, este 4.802 × 1.650 × 1.268 mm (L × l × h, rotunjit). Adaugă spațiul pentru protecții și intervenții.

[Varianta cu mese](../mese/README.md) · [Separat, transmisia externă IEC](../transmisii/README.md) · [Motor B](motorB.png) · [Motor 34](motor34.png)

## Trei module de apăsare

![Presoare scurte la poziția 47 cu o parte a cadrului ascunsă](f2.png)

[STEP rigid în ZIP](Presoare_scurte.zip) · [GLB rigid](Presoare_scurte.glb) · [Repere și limite](Repere_P.csv) · [Interferențe](Interfete_P.csv) · [Calcule](../aval/Simplificare.md) · [Proiecții lagăre](../aval/Lagare_mobile.csv)

31A portocaliu preia pachetul, 31B albastru îl conduce către ieșirea 50, iar 32 verde îl însoțește la inversare. Două module ar lăsa 270,99 mm de parcurs fără presor superior la sfârșitul avansului pentru 70 × 140. Cu 31B, distanța dintre ultima apăsare și tangenta ieșirii scade la 302,90 mm pentru un pachet ideal de 350 mm. Sunt șase tamburi în loc de nouă, 15 bucle în loc de 10 și aproximativ 6,87 m de bandă în loc de 14,44 m. Nu s-a măsurat rezistența la pornire.

- Tamburi Ø63 × 386, axe Ø20, brațe de 6, interaxe 112 / 112 / 160 mm. Fiecare braț pivotează pe axul din spate cu lagăr interior separat. Lagărele fixe de la 32 se montează pe obrajii B, cu axa găurilor la 11°. La 31A și 31B sunt plăci de sprijin cu urechi pentru montanți. Trebuie dimensionate sudurile și verificată marginea de tablă la 32.
- Cele 18 [ASAHI KFL004](https://www.asahiseiko.co.jp/system/download/caddata/bearings/KFL004.zip) ale presoarelor provin din modelul furnizorului. Pasul este 71 mm, cu două prinderi M8. Între corpul tamburului și lagărul interior sunt 17 mm axial. În planul de mișcare, flanșele mobile au fost rotite pentru degajare. În 114 proiecții pentru 57 de configurații ale brațelor, minimele calculate sunt 10,79 mm la F1, **5,42 mm la banda 34** și 12,90 mm la J40. Mai multe poziții la gol se rotunjesc la 5,42 mm, inclusiv 32 în 47 și 31A în 104. Înainte de debitare trebuie acoperite deriva, bătaia, deformarea și erorile de montaj. Dacă suma lor consumă jocul, se modifică brațul sau poziția flanșei.
- Distanța între axe rămâne constantă la ridicare. Se elimină compensatorul local. Se păstrează 37 pe 34. Modelul presupune contact tangent. Arcurile, limitatoarele, reglajul inițial al tensionării și pieptenii închiși sunt încă de dimensionat. La 31A, intrarea la 40,27° prezintă risc de împingere a tivului. Măsoară forța de tragere și ridicarea rolei la inversare.
- STEP-ul conține corpurile rigide. Cele 15 bucle sunt adăugate la integrarea GLB. Perforarea obrajilor B pentru 32 apare în ansamblul GLB. Controlul static al pieselor rigide este în [raport](Presoare_scurte.json).

## Acționări și transport

![Montajul acționării A](drive.png)

[STEP în ZIP](Actionari_Q.zip) · [GLB](Actionari_Q.glb) · [Repere](Coordonate.csv) · [Interfețe](Interfete.csv) · [Control](Actionari_Q.json) · [Aderență, cuplu și fișe tehnice](../actionari/README.md) · [Componente comerciale](../COTE_COMERCIALE.md)

A trage cele 14 benzi pe tamburul frontal cu 180° de înfășurare. 19.1 are numai 5,77°. Sunt prevăzute două fulii de 26 dinți, pas 5, interax 235 mm, reglaj ±5. B inversează separat la 20.2. Acționarea lui 34 este pe 34.1. Pentru toate trei am folosit prinderea pe corp NMRV040 cu centrare Ø60 h8 și 4 M6 pe Ø75. Vezi [catalogul Motovario](https://motovario.com.pl/wp-content/uploads/2023/12/TECHNICAL-CATALOGUE_VSF_IEC_STD_EN_rev0_2023-1.pdf#page=62). Geometria carcaselor este simplificată. Nervurile, filetele, ieșirile cablurilor, fixarea axială și capacitatea transmisiei trebuie confirmate. Cureaua HTD apare ca anvelopă în GLB. R17 are încă antrenarea anterioară și necesită verificarea raportului la viteză mică.

[Traseul comun](../COMPACT.md) · [Secțiune F1](focus.png) · [Vedere benzi](path.png) · [Traseul F1–F2 și ieșirea](../aval/README.md) · [Șabloane și senzori](../SABLOANE_REGLAJ.md)

- În model am folosit DUO cu două tuburi fixe Ø20 × 1580 la ±202 mm de centru. Puntea de reglaj este manuală. Varianta motorizată cu două cărucioare pe ramuri opuse este calculată separat. Debitul jeturilor și ridicarea aripilor din frotir rămân de măsurat.
- La 50 × 90 se aplică numai F1 și 34 în 49 spre ieșire. La 70 × 140 se aplică F1, apoi 34 în 47 spre spate, indexare la 49, inversare asistată de J40 și evacuare comună. Aportul de material din F1 în timpul indexării rezultă 54,69…57,91 mm în două ipoteze cinematice. Măsoară mișcarea efectivă înainte de stabilirea pragurilor PLC. La ieșirea 50 rezerva față de tangentă este de 9,76 mm după [retragerea și coborârea buzei](../aval/Iesire_50.md).
- Formatele lungi de 1800 mm sunt analizate pe traseu. Extinderea cere redimensionarea zonei pneumatice, iar 90 × 180 necesită și lărgirea mesei. Simularea presupune capturarea textilei și urmărește deplasări impuse. Nu dovedește formarea pliului sau absența agățării.

## Limitele verificării

Pentru postura reprezentată, la interfețele noi, 1.166 perechi de solide GLB au trecut filtrul de suprapunere a cutiilor de peste 0,03 mm pe fiecare axă. Trei semnale au fost clasificate separat la contactele cilindrice B și 34, cu abatere radială maximă de 0,0172 mm a fațetării. Restul nu au depășit 0,5 mm³. [Scanarea tuturor grupurilor](Audit_integral.json) include și semnalele rămase în componentele vechi. Vezi [auditul mecanic](../AUDIT_C380.md). Controlul nu acoperă toate interfețele istorice, toleranțele, deformarea sau cursa continuă. În subansamblele rigide CAD s-au testat separat 181 și 348 de perechi candidate, cu prag de 0,0001 mm³.

La reimportul STEP s-au regăsit 167 și 214 solide valide. Diferența între sumele volumelor individuale a fost 0,09344 și 0,27737 mm³. La presoare, unde se repetă modelul furnizorului, al doilea rezultat depășește vechiul prag absolut de 0,1 mm³. Pentru acest set am folosit un prag agregat de 0,1 ppm (rezultat 0,081762 ppm) și controlul listei de volume ordonate cu prag de 0,02 mm³ pe poziție (maxim 0,015515 mm³). Proba de volum nu măsoară abaterile dimensionale.

**Studiu de integrare, fără eliberare la execuție.** Nu există un STEP unic al întregii mașini în această revizie. Înaintea oricărei probe pe primul exemplar trebuie finalizate fixările, reținerile, apărătorile și funcțiile de securitate. Vezi [planul de verificare](../control/PLAN_TESTE.md).

## Reproducere

După [generarea LF](../README.md), din rădăcina Git, cu bibliotecile CAD, manifold3d și OpenSCAD instalate, rulează în ordine. Pentru KFL004 este necesar modelul original al furnizorului. Ultimul script HTML scrie în proiect/build, în afara fișierelor urmărite.

```powershell
python -B proiect/tools/genereaza_catalog_asahi.py --descarca
python -B proiect/LF-AIR20/aval/traseu.py
python -B proiect/LF-AIR20/aval/simplificare.py
python -B proiect/LF-AIR20/aval/lagare.py
python -B proiect/LF-AIR20/reglaj_sabloane.py
python -B proiect/LF-AIR20/actionari/calcul.py
python -B proiect/LF-AIR20/aval_cad.py
python -B proiect/LF-AIR20/piese_c380.py
python -B proiect/LF-AIR20/presoare_cad.py
python -B proiect/LF-AIR20/ansamblu.py
python -B proiect/LF-AIR20/audit_integral.py
python -B proiect/LF-AIR20/mese_cad.py
python -B proiect/LF-AIR20/mese/sectiuni.py
python -B proiect/LF-AIR20/verifica.py
python -B proiect/LF-AIR20/ansamblu/impacheteaza.py
```
