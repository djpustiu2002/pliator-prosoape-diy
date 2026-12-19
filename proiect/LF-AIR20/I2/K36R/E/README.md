# E · alimentare independentă | ATF-01, K36R

**Studiu mecanic pentru integrare offline. Nu este o eliberare în fabricație.** Import unic `E.step` la originea comună, fără scalare sau transformare; arbore plat cu ID-urile din `E.csv` (UTF-8, separator `;`). Coordonate în mm. Niciun cost atribuit. Toate componentele comerciale sunt **REZERVARE**, inclusiv optica, rulmenții, benzile și motoreductorul. Nu sunt modele OEM calificate. Șuruburile au filet nominal cilindric; clasa, toleranțele, prestrângerea, adezivii și sudurile trebuie specificate înainte de execuție.

## Integrare și mișcare

- Extremități X143…1190, Y−905…79, Z0…964. X700 centru. Mase laterale până la Y19, nasurile obrajilor până la Y42, palierele terminale la Y44,5 în X262…280 / 1120…1138 de la Z870. Traversarea sub E rămâne liberă la nivelul evacuării Z550. Cele patru tălpi cu 2×Ø13 sunt pentru ancorare în pardoseală, nu în șasiul K36. Verificați pardoseala, ancorele, calarea, poziționarea reciprocă și accesul la curățare. Puntea aparține exclusiv lui E.
- T1 motor la Y−845 și T2 liber fix la Y28, Z918,5; ambele Ø60, înfășurare 180° fără contraflexie. 13 benzi PU/textil 51×1,5 montate pe aceleași axe X ca A, pat inox 3 mm susținut pe 6 rigle și racordat la ambele extremități. Plan Z950. Lungimea neutră montată 2×873 + π×61,5 = 1939,208 mm, nu lungimea de comandă. Se cere confirmarea diametrului minim admis, rezistenței joncțiunii, alungirii sub sarcină și săgeții reale.
- `miscare.json` identifică exact piesele rotitoare, inclusiv pana, dar nu anvelopa motorului sau rulmenții convenționali. Pentru s = ∫vE dt, ramură activă +Y, unghi −s/30,75 rad pe +X, faza benzilor s/L modulo 1. Exemplu pur cinematic: la 500 mm/s, 155,3 rot/min și 0,266 s de la frontul pregătit la axa T2, fără rampă. Motor propriu cu encoder, alezaj Ø18 și pană 6; reacție pe bolț cu braț 81,5 mm. O forță tangențială totală ipotetică de 50 N cere ~1,54 N·m la arbore și 25 W mecanici la această viteză, fără pierderi sau accelerație. Nu reprezintă dimensionarea finală.
- Barieră prezență Y−105, gardă Y−38, axele X la Z952. Fasciculele sunt instrumentație de proces, nu sisteme de protecție. Confirmați optic inclusiv textile subțiri, tivuri, opacități, abateri de centrare și semnalul la murdărire. Când E stă: front la prezență, gardă liberă. Sunt 740 mm disponibili până la axa din amonte: la articol mai lung, coada atârnă în exterior; ghidarea, protecția operatorului și tragerea din această poziție cer probă. Nu presupuneți stocarea integrală a articolului pe E.
- Pregătire în paralel numai pentru același lot. Lansare doar la confirmarea articolului, LF complet liber, gardă inițial liberă, condiții de siguranță și sincronizare îndeplinite. La transfer rampa se coordonează cu A, vE=vA până la ieșirea cozii; folosiți encoderul pentru distanța rămasă după eliberarea gărzii (66 mm până la T2, 117 până la capătul punții), plus marjă de probat. Gardă ocupată prematur sau secvență neplauzibilă: inhibare și diagnostic. La schimbare de format goliți și E înaintea reglării motorizate. Fără acționări fizice, logică de siguranță sau validare PLC.

## Construcție și acces

Cele două sănii ale lui T1 au ferestre longitudinale ±11, domeniu analizat ±10 în Y (ΔL = −2ΔY). Motorul, bolțul de reacție, săniile și șuruburile de împingere urmează reglajul. Reglare egală pe ambele părți cu M8 și contrapiuliță; se slăbesc apoi se strâng cele două blocaje M8 ale fiecărei sănii. T2 nu participă la reglaj. Palierele se închid axial prin umerii alezajelor și obraji, fusurile prin opritoare înecate; există rezerve pe partea stângă. Suprafețele de lipire Ø54×23 și îmbinările sudate sunt reprezentate prin contact fără cordoane depășind conturul.

Pieptene la Y−400: 13 ferestre închise de 52,4×5, dinți 1,6, intrări simetrice R0,75 pe dinți și R2 pe buze. Joc lateral 0,7 pe fiecare cant; pe verticală 2 dedesubt și 1,5 deasupra returului rectiliniu nominal. În mentenanță izolată și detensionată se susține talpa, se desfac cele 4 M6 verticale și se coboară talpa cu dinții; traversa superioară are alte 4 M6 prin obraji. Înlocuire propusă prin tragerea benzilor deschise și închiderea la cald, nu prin traversarea cadrului sudat cu inele închise. A se proba deriva, uzura, săgeata și trecerea joncțiunii. Un ghid nu corectează neparalelismul tamburilor.

## Transfer și rigiditate

Buza lustruită X300…1100, Y44…79, Z947,1…949,6, R1,85 sus / R0,55 jos, acoperă complet în proiecție rostul Y59,5…63,5. Coboară cu 0,4 față de planul transportului. Nu există o fantă deschisă vertical între benzi, dar există jocuri de funcționare sub muchii: trebuie încercate tivuri umede, subțiri, răsucite și cu bucle. Reazem continuu: buză → inimă inox Y60,75…62,25 → riglă la Z875 → trei console X330/700/1070 → E_Traversa_3 → obraji. Nicio atingere cu A. Distanță minimă exactă la fiecare anvelopă Ø63: **1,25 mm la inimă, 1,4705 mm la buză**. Rigla inferioară păstrează 12 mm față de E.

Predimensionare elastică, nu FEA sau încercare. În `verifica.py` se presupun E=193 GPa, fâșie efectivă 51, inimă încastrată 1,5×72,1, forță orizontală 5 N și 20 N verticali la excentricitatea maximă 17,5. Se adună efectele în același sens: δ(u)=Hu²(3h−u)/(6EI)+Mu²/(2EI), M=350 N·mm. Rezultă 37,15 MPa la bază, 0,554 mm lateral sus, **0,218 mm la înălțimea axelor**; local buza coboară 0,0028 mm. Grinzi simplu rezemate cu forță centrală PL³/(48EI): la 100 N pe 370 mm rigla coboară 0,0054 mm; la 180 N pe 820 mm traversa coboară 0,126 mm cu I redus la 85.000 mm⁴. Aceste sarcini de calcul sunt ipoteze, nu limite admisibile. Nu includ torsiunea consolelor, efectele termice, jocul lagărelor sau deformarea tamburilor. Ca filtru de proiect, scăzând deplasarea laterală maximă inclusiv din jocul minim, rămân 0,696 mm pentru restul abaterilor laterale; impuneți un buget cumulat sub 0,40 mm și măsurați la rece, la cald și sub tensiune înainte de acceptare. Sudarea fără deformarea inimii și calarea relativă a celor două șasiuri sunt critice.

## Reproducere și control

Din acest director, în serie, build123d 0.13.0:

```sh
export OPENBLAS_NUM_THREADS=1
python -B E.py
inspect interference E.step --margin 2 --attach-tol 0.001 > StaticE.json
python -B verifica.py
```

`repere.py` conține primitivele și tamburul motor preluate local din I2/Transport; nu se scrie în etalon. `StaticE.json`: 103 solide, 195 contacte la 0,001, zero intersecții, erori de distanță sau repere izolate. `Verificari.json`: reimport STEP, identitate CSV, validitate, filtre AABB cu suprapunere strict pozitivă și volume comune OCCT la prag 10⁻⁵ mm³. Din 5.253 perechi interne, 259 candidați, zero coliziuni. Pentru T1 la ±10: 168 candidați la fiecare extremă, zero coliziuni. La AB citit local (amprentă în JSON), 16 candidați din 31.724, zero coliziuni; identificarea instanțelor AB folosește și indicele. Reexecutați după modificări AB. Prismă liberă testată X335…1065, Y−920…79, Z0…730 cu distanța minimă 5. Aceste verificări discrete nu înlocuiesc auditul global, încercarea textilelor, verificarea protecțiilor și probele de anduranță.
