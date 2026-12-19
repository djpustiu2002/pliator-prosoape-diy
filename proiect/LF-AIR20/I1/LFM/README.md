# LFM-C · două șabloane, un motor și o curea dințată

**C380-I1 · studiu de integrare.** Motorul mută simultan cele două șabloane în sensuri opuse, numai când transportul este oprit și mașina este goală. Nu există indexare manuală de format. **Reglajul rămâne inhibat** până când o probă fizică demonstrează că patinele trec peste rosturile benzilor. Nu există ridicător în acest model. Nu se autorizează achiziția, execuția sau funcționarea.

[STEP W700](LFM_700.step) · [STEP W500](LFM_500.step) · [Plan cotat](Plan.svg) · [BOM cu statutul fiecărei piese](BOM.csv) · [Inventar W700](Repere.csv) · [Verificări](Verificari.json) · [Interfață de control](interfata.json) · [Ansamblu W700 cu E50](../Integrare/README.md)

![Planul reglajului și secțiunea saniei stângi](Plan.svg)

## Ce este confirmat în catalog și ce nu

**Niciun model CAD original de furnizor nu este inclus în LFM-C.** Codurile de mai jos sunt repere dimensionale reale, nu confirmări de compatibilitate a pieselor din STEP. Cele 46 de rânduri din [BOM](BOM.csv) acoperă o singură dată toate cele 141 de solide. Un rând fără cod confirmat este fie proiect propriu, fie anvelopă de integrare ori fixare nominală. Nu se comandă după acești cilindri, dinți sau contururi.

| Reper | Date documentate | În model și ce mai trebuie închis |
|---|---|---|
| Curea | [Gates PowerGrip HTD 800-5M-15, manual 17183, p. 40 tipărită](https://www.gates.com/content/dam/documents-library/catalogs/light-power-and-precision-manual.pdf#page=42): 800 mm primitivi, 160 dinți la pas 5, lățime 15 mm. | Dinții poligonali și grosimea sunt convenții de verificare. Nu folosiți profilul pentru frezare. Confirmați secțiunea, cordul, tensiunea, alungirea și capacitatea sub sarcină. |
| Două roți | [Gates P20-5M-15, tip 6F, p. 49](https://www.gates.com/content/dam/documents-library/catalogs/light-power-and-precision-manual.pdf#page=51): 20 canale, diametre primitiv/exterior/flanșă 1,253/1,208/1,375 in. Alezaj 0,250…0,500 in, livrare la minim, șuruburi 8-32. | Ø exterior 30,683, flanșe Ø36 în loc de 34,925, Ø12 numai prin **realezare** de la pilotul livrat Ø6,35, în limita de catalog Ø12,70, butuc propriu cu două M4. Confirmați secțiunea furnizorului, flanșele, reținerea și cuplul transmis. Nu confundați HTD cu GT. |
| Lățime utilă | Pentru 5M cu flanșe, adaosul recomandat este 1,50 mm, deci 16,50 mm utili pentru această curea [Gates, tabelul 23](https://www.gates.com/content/dam/documents-library/catalogs/light-power-and-precision-manual.pdf#page=80). | CAD corectat: între fețele H131,25 și H147,75 sunt **16,50 mm**, adică 0,75 pe parte la centrare. Flanșele de 1,25 mm sunt propuse, nu cote Gates. Nu interpretați W din catalog drept joc liber. Verificați piesa comercială înainte de montaj. |
| Motor, reductor, frână, codor | **Niciun fabricant sau cod confirmat.** | Motor 56 × 56 × 50, reductor 56 × 56 × 48 cu ieșire Ø12, pilot Ø38, 4 × M5 pe pătrat de 47, frână Ø53 × 25, codor Ø42 × 15. Sunt spații rezervate, nu cote de achiziție. Refaceți consola și verificați arborele conform grupului real. |
| Ghidaje, reazeme și măsură | **Modele comerciale nealese.** | Șine 280 × 15 × 13 cu blocuri de 62 × 34 × 20, rulmenți stilizați 12 × 28 × 8, capete de citire, origini, limite și conector fără cotare de furnizor. Lipsesc cablajele și elementele de protecție. |

[Manualul Foltex FlexFold AT230, p. 37](https://www.acjsystems.com/images/pdf/docs/manuales/FOLTEX_Manual_Flexfold_AT230.pdf#page=37) menționează verificarea curelei transmisiei de reglaj. Nu specifică soluția de prindere pe ramuri opuse: aceasta este propunerea I1. Alte repere și diferențe sunt în [matricea comercială](../Comerciale/Matrice.csv).

## Geometrie și reglaj

X crește spre dreapta, s în sensul benzii A, t = s + 408, H este normal pe A. Panta de 0,512° și [cartușul LF](../LF/model.py) se păstrează: patină de 40 × 2,5 cu lungime proiectată 2.186, bloc superior, talpă la H20. Patina în formă liberă ajunge la H5, **nu** înseamnă că rămân 5 mm sub ea sub greutatea proprie. Vezi [calculul LF pentru contact](../LF/README.md). Tuburile DUO rămân la X498 și X902.

Pentru W măsurată transversal în intervalul închis 500…700 mm, `g = W/3 − 10` este deschiderea **între muchiile exterioare**. `Xs = 700 − (g/2 − 20)`, `Xd = 700 + (g/2 − 20)`. Distanța dintre fețele interioare este `g − 80`. Cererile din afara intervalului sunt respinse.

| W × L, mm | X stânga | X dreapta | g exterior | Între fețe | Statut |
|---|---:|---:|---:|---:|---|
| 500 × 900 | 641,667 | 758,333 | 156,667 | 76,667 | Referință fără F2 |
| 600 × — | 625 | 775 | 190 | 110 | Origine și probă în gol, fără rețetă de pliere |
| 700 × 1.400 | 608,333 | 791,667 | 223,333 | 143,333 | Referință cu F2 |

**Transmiterea.** Axele X525 și X875 sunt la t60. Roata stângă se cuplează direct la ieșirea reductorului. Interaxul nominal `C = (800 − 20 × 5)/2 = 350 mm` ignoră pretensionarea. Fiecare roată cuprinde 180°, adică 10 pași. La deschidere ramura +t trage sania stângă spre −X, cea de −t trage sania dreaptă spre +X. Fiecare clemă are 13 locașuri la pas 5 și strângere deasupra și dedesubtul benzii. Numărul de locașuri nu constituie o sarcină admisibilă. Cele două șine la 114 între axe, cu câte un bloc pe fiecare sanie și șină, preiau momentele, nu cureaua.

**Montaj și fazare.** Pentru pregătirea unui banc izolat, montați bucla cu roțile înaintea închiderii consolei și fixării fălcilor. Palierul drept are două fante 24,6 × 6,6, două blocări M6 și tirant separat. O retragere ipotetică de 8 mm reduce traseul cu 16 mm; rămân 7 mm față de capătul șinei. Nu este demonstrat că bucla trece peste flanșe cu ambele roți montate. Confirmați montajul fără forțarea cordului, tensiunea cu metoda furnizorului, lungimea de filet a tirantului, reținerea axială și accesul la blocări. Nu folosiți tirantul drept singurul mijloc de blocare. După tensionare, calați fiecare clemă separat în fantele de fază ±3 mm la X625/775; intervalul acoperă jumătatea de pas de 2,5. Verificați și extremitățile patinelor; nu trageți de ele pentru poziționare.

**Curea sau șurub?** În atelier cureaua elimină arborele lung cu filete stânga/dreapta, cele două piulițe și alinierea lui cu ghidajele. În schimb cere două roți, două cleme profilate, palier reglabil, calibrarea tensiunii și frână. Are sens ca prim prototip dacă sunt disponibile roți și cleme compatibile, nu pentru că s-a demonstrat un preț sau un număr de piese mai mic. La cursa de 33,333 mm pe fiecare parte, o roată de 100 mm/rot face 0,333 rot, față de 8,333 rot pentru un șurub cu avans 4 mm/rot. La 5 mm/s: 3 față de 75 rot/min la ieșire. Durata ideală este aceeași, 6,67 s fără rampe, referențiere și reblocare.

La raportul ipotetic 10:1 și 200 pași întregi/rot motor rezultă 30 rot/min la motor și `100/(10 × 200) = 0,05 mm` pe sanie, deci 0,10 mm la g. Cei 667 pași pentru o cursă completă introduc +0,0167 mm pe parte. **Nu sunt precizia realizată.** Jocul la inversare, deformarea dinților și alungirea sunt semnificative pentru poziționare [Gates, pp. 63–64](https://www.gates.com/content/dam/documents-library/catalogs/light-power-and-precision-manual.pdf#page=65). Într-un exemplu pur geometric, o deformare unitară de 0,1% pe 350 mm înseamnă 0,35 mm, peste bugetul unei sănii.

### Estimări de sarcină, nu selecție de motor

- Măsurați rezistențele de pornire și mers `Fs, Fd` pe ambele părți, inclusiv patina pe rosturi. Pentru regim constant `Mieșire = (Fs + Fd) × 0,0159155 m`. Dacă ar fi 10 + 10 N rezultă 0,318 N·m; la 20 + 20 N, 0,637 N·m. Cu `i=10` și randament **presupus** 0,8, motorul ar cere 0,040 și respectiv 0,080 N·m, înainte de accelerări, frecări suplimentare și rezervă. Un șurub cu pas 4, la 40 N însumați, ar cere `40 × 0,004/(2π × ηș) = 0,0255/ηș N·m` la arbore. Nu este demonstrată autoblocarea niciunei soluții.
- Pretensionarea egală `T0` pe ramură dă aproximativ `2T0` radial pe axă în repaus. La 30 N ipotetici pe ramură rezultă 60 N, nu o recomandare de tensionare. La consolă de 38,5 mm până la centrul primului reazem motor, momentul ar fi 2,31 N·m. Verificați separat încărcările la pornire, arborii, rulmenții, presiunea în dinți, rezistența la sărire și alunecarea în cleme. Testați frâna la sarcina externă maximă, inclusiv fără alimentare. La 40 N, cuplul ideal reflectat la motor înainte de marje este 0,064 N·m. Frâna nu reține o sanie desprinsă de curea.
- Un efort lateral ipotetic de 5 N la t2086 dă 10,43 N·m și o pereche de reacții de circa 91,5 N la 114 mm între șine. O rotație parazită de 0,1 mrad adaugă 0,209 mm la vârf. Verificați clasa de joc, rigiditatea traversei, planeitatea, reacția stâlpilor și abaterea capetelor în ambele sensuri; doi cititori pe sănii nu măsoară încovoierea patinelor.

## Verificări și condiții de acceptare

[Verificarea geometrică](verifica.py) recitește ambele STEP. La fiecare: **141 solide valide, 9.870 perechi**, filtrare pe limite și intersecții volumice la candidați, fără suprapuneri peste 0,0001 mm³, 226 contacte, nicio piesă izolată. Cureaua atinge cele două roți și toate cele patru fălci. Coliziunile inițiale între șine și blocuri, curea și roți, curea și fălci au fost corectate în geometria de studiu; nu s-au exceptat perechi de la test. Rezultatele privesc două poziții nominale, nu angrenarea continuă sau marjele de fabricație.

[Inserția W700](overlay.glb) și [manifestul](overlay.json) înlocuiesc 13 noduri din [Mese_C380](../../mese/Mese_C380.glb). Pe întreaga cursă până la opritoare, 141 anvelope × 1.152 piese păstrate = 162.432 comparații în X/t/H. Numai traversa atinge cei doi stâlpi. Anvelopa de translație a săniilor lasă 36 între ele, 4 lateral pe t la fereastră, 19 între sanie și curea, peste 18 între falca stângă și ramura opusă și 25,5 între falcă și flanșă la fază extremă. Aceste cote sunt limite geometrice pentru piese rigide, nu o simulare dinamică. Scoaterea cartușului susținut, cu M6 retrase, a fost estimată geometric prin H−1, t+215 și H+110; se păstrează cel puțin 4 până la baza veche și 15 pe t față de traversă. Verificați separat accesul sculei, masa, suportul temporar și cablajul, cu energiile izolate.

**Înainte de admiterea reglajului:**

1. Cu personal calificat, pe banc protejat, fără articol, măsurați forțele și urmăriți fiecare vârf pe toată cursa, în ambele sensuri. Verificați inclusiv W540, 576, 588 și 624 unde muchiile trec peste rosturi. Din cei 40 mm ai patinei, 34…40 se proiectează pe benzi. Proiecția nu exclude agățarea la rost, îmbinare, săgeată sau scame. Lipsa probei ori agățarea blochează reglajul; revizuiți descărcarea sau adăugați un ridicător înainte de o nouă calificare.
2. Verificați originea independentă la X625/775 prin trecere, nu prin lovirea opritoarelor. Limite optice sau magnetice de proces la S606,8/643,2 și D756,8/793,2. Opritoare mecanice la centre S605/645 și D755/795. Rămân numai 1,8 mm între limită și opritor; măsurați cursa de oprire cu toate întârzierile și toleranțele. Aceste dispozitive nu constituie un sistem de protecție certificat.
3. Cereți cuplu înainte de eliberarea frânei, reblocare confirmată la imobilizare, apoi recitire după scoaterea cuplului. Criteriu de studiu pe 200 ms: ±0,25 mm la fiecare sanie și centru, ±0,50 mm la g. Verificați separat ambele vârfuri și deriva în timp. Pierderea alimentării, alunecarea sau nepotrivirea cu codorul impun inhibare fără repornire automată. [Controlul este exclusiv offline](../Control/README.md).
4. Închideți proiectarea apărătorilor pentru curea, roți și punctele de strivire, accesul la întreținere, evacuarea scamelor și retragerea cablurilor. Validați independent plierea și predarea către 34 și E50 pe loturi reale; un rezultat geometric nu califică procesul.

## Reproducere

Din rădăcina depozitului, Python 3.13, build123d 0.13.0, trimesh 5.2.5, NumPy 2.5.5. Fără `-O`. Generatorul folosește sursele LF existente pentru cartuș, nu instalează puntea manuală. Prima comandă Python este numai citire. Cele următoare refac exporturile, planul și rezultatele; revizuiți BOM și interfața la modificări de proiect.

```sh
p=proiect/LF-AIR20/I1/LFM
python -B "$p/verifica.py" --check
python -B "$p/lfm.py"
python -B "$p/desen.py"
python -B "$p/verifica.py"
```
