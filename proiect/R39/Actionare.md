# LF39-C · Acționarea lamelor portante

**Studiu de cursă, 16 decembrie 2026.** Cilindrul pneumatic fără tijă SMC MY1B25-400Z are suficientă cursă geometrică la b = 36 mm dacă se mută corpul spre exterior. Sunt necesare două opriri reglabile pe fiecare parte și o legătură flotantă cu ghidajele. Nu există confirmarea depunerii complete a prosopului ori a revenirii libere. Analiza nu autorizează achiziția sau fabricația.

## Cote comerciale

Am citit [desenul SMC MY1B-Z, p. 1181, PDF p. 12](https://ca01.smcworld.com/catalog/BEST-5-2-en/pdf/2-p1170-1186-my1b-z_en.pdf#page=12) și [catalogul MY1B, p. 28](https://content2.smcetech.com/pdf/MY1B_Z.pdf#page=29). Dimensiuni în mm pentru varianta de bază cu alimentare standard, fără blocuri opționale de reglaj.

| Reper | Cote pentru verificarea modelului |
|---|---|
| Actuator | A = 110 până la axa mesei la capăt. Z + cursă = 220 + 400 = 620. H = 54 de la bază la fața mesei. |
| Corp între capace | YW = 46, YH = 38,5. Pentru capace N = 30, NW = 53, NF = 40,5. Trebuie spațiu suplimentar pentru racorduri Rc 1/8, tuburi, reglaje și scule. |
| Fixare prin capace | PG = 7, Q + cursă = 606, QW = 42. Patru găuri de trecere Ø5,6 cu lamaj Ø9 adânc de 5,5. La X₀ = 12,5, axele sunt la X19,5 și X625,5, Y = ax ±21. |
| Masă | L × LW = 110 × 42. Cele patru filete M5×0,8 sunt adânci de 9, la ±30 longitudinal și ±15 transversal față de centru. Filetele laterale pentru cuplaj sunt distincte. |

O anvelopă permite controlul spațiului ocupat. Găurile se transferă în planurile de execuție abia după alegerea sensului racordurilor, controlul desenului / CAD al codului furnizat și verificarea accesului.

## Corectarea cursei

[Calculul celor 12 rețete](actionare.py) se rulează prin `python -B proiect/R39/actionare.py`. Pentru h = 3, 5 și 8 mm am evaluat ipoteza de corecție c = 8, 10 și 14 mm. Pentru g = W/3 − c, șablonul stâng are muchia Xs = 700 − g/2. Pornirea lamei este la Xs − 36, iar oprirea de studiu la 1400 − Xs − 4. Centrul mesei se află la 367,5 mm în exteriorul muchiei active. Dreapta se obține prin X → 1400 − X. Cursa activă este g + 32.

| Format | X centru la intrare | X centru la avans maxim | Cursă activă la h = 5 | Domeniul cursei la h = 3…8 |
|---|---:|---:|---:|---:|
| 50 × 90 | 218,17 | 406,83 | 188,67 | 184,67…190,67 |
| 70 × 140 | 184,83 | 440,17 | 255,33 | 251,33…257,33 |
| 90 × 180 | 151,50 | 473,50 | 322,00 | 318,00…324,00 |
| 100 × 200 | 134,83 | 490,17 | 355,33 | 351,33…357,33 |

Primele două coloane de poziții sunt pentru h = 5 mm. Pe toate cele 12 rețete, centrul trebuie să acopere X133,83…491,17. Axa utilă a cilindrului este X₀ + 110…X₀ + 510.

- R38 la X₀ = 37,5 începe la X147,5. Lipsesc 13,67 mm spre exterior pentru cazul extrem.
- Varianta propusă la X₀ = 12,5 începe la X122,5 și se termină la X522,5. Rezervele nominale sunt 11,33 și 31,33 mm. Talpa superioară a consolei trebuie să ajungă în continuare la lonjeronul X60…112. Sunt de verificat ambele reazeme ale plăcii de 620 mm și deformarea sub sarcină.
- Ghidajul R38 de la X98 la X544, cu anvelopă a patinei de 61,4 mm, lasă nominal 5,13 și 22,13 mm. O referință W1000 fără corecție coboară rezerva mică la 1,13 mm. Cursa brută a cilindrului depășește domeniul posibil al patinei la ambele capete. Centrul trebuie limitat mecanic în interiorul X128,7…513,3, păstrând suplimentar marjă pentru toleranțe și oprire.

## Limitări cu efect asupra construcției

Pneumatica produce mișcarea de pliere. Un cilindru simplu cu două poziții finale nu impune de unul singur cele 12 perechi de coordonate. Cele două limite se reglează în sensuri opuse la schimbarea g, câte 1 mm pe limită la fiecare 2 mm de modificare a lui g. La b = 36, poziția mediană a mesei rămâne X312,5. Sunt posibile un mecanism de reglaj cu filete opuse sau două opritoare independente, cu blocare, amortizare și confirmarea poziției reale. Oprirea la timp fix nu confirmă poziția. Dacă muchia trebuie să treacă mai departe pentru desprindere, se recalculează și jocul patinei, al lamei opuse și al șablonului.

[SMC, precauții MY1, secțiunea Mounting, pct. 2](https://content2.smcetech.com/pdf/MY1B_Z.pdf#page=120) cere compensarea nealinierilor Y/Z la legarea pe ghidaje externe. [Cuplajul MY-J25, p. 36](https://content2.smcetech.com/pdf/MY1B_Z.pdf#page=37) este un candidat. Stâlpul rigid de legătură modelat în R38 reprezintă o rezervare de volum. Nu îl fabricați ca prindere rigidă. Conducerea numai din spate a unei lame de peste 2 m poate pune în diagonală ghidajele. Cuplajul flotant nu asigură singur sincronismul față–spate. Trebuie verificată diferența de avans la ambele capete, inclusiv sub frecarea unui tiv excentric.

La o diferență **ipotetică** de 0,5 MPa pe pistonul Ø25, forța ideală este 245 N. Pierderile, masa mobilelor, cuplul de răsucire, energia absorbită de opritoare și debitul efectiv rămân de calculat înaintea alegerii finale. Acest rezultat privește împingerea transversală a lamei. Tracțiunea în direcția transportului rezultă din contactul textilei cu benzile.

## Buget de joc pentru lama portantă

Pentru oțel ipotetic E = 210 GPa, G = 80 GPa și 7 850 kg/m³, tablă T2,5, aripă liberă 357, profil închis 20 × 60 × 2 și deschidere 2060, am considerat greutatea proprie și 600 g/m² pe toată lățimea. Deplasarea transversală de încovoiere pe o fâșie în consolă este 1,47 mm. Profilul dreptunghiular simplu rezemat adaugă 0,87 mm, iar răsucirea idealizată cu ambele capete blocate la torsiune adaugă 0,57 mm la muchie. [Calculul](sageata.py) lasă **2,59 mm din 5,5 mm** înainte de efectele dinamice, abaterile de montaj, tiv, jocul patinelor și deformarea șablonului. Nu este o toleranță garantată. Trecerea la T3 ar duce la aproximativ 2,81 mm în același model și ar adăuga circa 3 kg pe parte pe lungimea calculată. Se verifică prioritar rigidizarea profilului și calitatea legăturii dintre lamă și profil.
