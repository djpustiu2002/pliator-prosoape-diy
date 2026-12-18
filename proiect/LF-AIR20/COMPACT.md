# LF și F1 pe benzi comune · ipoteza C380

[Mișcare interactivă locală](Miscare.html) · [Secțiune](Compact.svg) · [Poziții](Compact.csv) · [Trasee](Bucla19.csv) · [Monitorizare](Monitor_aval.csv) · [Reglaje](Reglaje_compact.csv)

![Secțiune și ieșirea cozii](Compact.svg)

[Montajul 3D C380](ansamblu/README.md) folosește B=0 și W700. Valorile la B=−12 din secțiunea SVG reprezintă cazul cu cea mai scurtă distanță. Calculul pe format folosește Y2446,8 / 2452,8 / 2456,8 pentru W500 / W700 / W900.

## Ce scurtăm

Lungimea maximă solicitată este 1.800 mm. Pentru gabarit analizez inclusiv 900 × 1.800 din [rețetele vechi](../R39/Retete.csv), ca ipoteză. Lățimea maximă rămâne de confirmat. Păstrez planul mesei LF, funcțiile A/B din [F1](../modules/F1/README.md) și evacuarea activă. Aduc F1 și F2 împreună spre alimentare, fără a muta între ele lama, B sau jetul 40. Datele de mai jos sunt studiu de integrare local. Fișierele F1/F2 și ansamblurile STEP separate LF rămân nemodificate de acest studiu.

Pe mijloc, benzile LF continuă peste 19.1, 19.2 și coboară pe 19.3. Revin prin 19.4, 19.5 și o rolă nouă de contraflexiune, apoi merg direct până la tamburul din față. Dispar transferul textil peste rostul LF–19.1 și motorul separat pentru acel tronson în ipoteza acționării comune. **Caseta B cu 20 păstrează o acționare reversibilă independentă**. Din punctul de vedere al prosopului, cele două ramuri intră în fantă împreună. Un singur arbore rigid pentru A și B ar împiedica inversarea selectivă. La preluarea F2 este necesară sincronizarea cu 34 pe direcția locală a articolului. Inversarea ulterioară și J40 rămân în [auditul aval](../../AUDIT_FUNCTIONAL_MECANIC_R39_C_2026-12-16.md).

Benzile laterale se întorc mai devreme pe tamburul propus la Y1861,29, Z920,22. Rola poate fi comună pe lățime dacă centrul este doar tangent la ambele ramuri și vitezele periferice coincid. O alternativă este sprijinul lateral separat. Rola nouă pentru returul central are Y2016,29 și Z862,20. Coordonate din reperul istoric al utilajului, cu Z față de podea. Lungimile pe fibra neutră la reglaj zero sunt aproximativ 6.746 mm central și 4.999 mm lateral. Verifică diametrul minim la contraflexiune și compensarea diferenței de alungire.

Am preluat din [codul F1](../modules/F1/geometrie.py) centrele și orientările, inclusiv prelungirea de 170 a lui B. Sursa veche menționează Y2472,64 la ieșirea LF, iar [LF39](../modules/LF39/LF_29.scad) dă 2460,64 la zero. În ruta comună am eliminat dependența de această interfață, fără a media cotele. Ghidajul 19.1 are numai circa 5,77° înfășurare. Nu conta pe el ca unic tambur de tracțiune. Tamburul frontal are 180° în model. Tensiunile, momentul și antrenarea pe ramura încărcată rămân de calculat cu benzile reale.

## Condiția de ieșire în mers

Centrul longitudinal se mută în acest studiu de la Y770 la 650. Șabloanele se termină la 1678. Pentru corp de 1980 și două capete de 125, zona de gabarit este −465…1765. Se păstrează 80 mm de la axul frontal până la începutul racordului. Refă nasul șablonului astfel încât să fie coborât înainte de coada de la −250. În modelul de 1.400 mm coborârea se termina la −100, deci acel profil nu se transferă direct.

Se folosește poziția minimă în Y a lamei pe domeniul unghiular. Pentru B la −12 și scurtare 380, Y = 2446,8. Aproximarea în proiecție plasează coada la 1546,8 și frontul la 3346,8. Până la axul final B la 3481,52 rămân aproximativ 134,7 mm. Traseul real în material și porțiunea de contact la buze trebuie măsurate.

| Scurtare mm | Rest pe șablon nominal | Rest majorat | Rezervă pe coborâre cu pierdere 10% | Spațiu la tamburul lateral |
|---:|---:|---:|---:|---:|
| 120 | 0 | 0 | 278,6 | 325,9 |
| 300 | 51,2 | 86,6 | 192,0 | 145,9 |
| **380** | **131,2** | **166,6** | **112,0** | **65,9** |
| 420 | 171,2 | 206,6 | 72,0 | 25,9 |
| 450 | 201,2 | 236,6 | 42,0 | −4,1 |

Majorarea exploratorie de 35,35 mm însumează 10 la centrare Y, 2,5 din lungime, 7,85 la rotație de 1° și 15 rezervă pentru traseu. Tangenta 19.2–19.3 are 309,51 mm. Rezerva este 0,9 × 309,51 minus restul majorat. Am păstrat 380 pentru acces și loc de frânare. La 420 rămân doar 25,9 lângă tambur. La B=0 distanța între axele extreme trece de la 4418,52 la 4038,52 mm. Gabaritul exterior depinde și de motor, stivuire, acces și apărători.

În [simulare](Eliberare.csv) coada alunecă axial, cu șabloanele blocate și libere la ieșire. La pierdere de 10% iese după 185,06 mm, depășește senzorul Y1713 după 223,95 mm. La 50% încă rămâne material pe șablon la capătul tangentei. Dacă întârzierea afectează o singură jumătate, decalajul poate fi circa 22,4 mm la confirmare chiar și în primul caz. **Eliberarea și precizia se judecă separat.** Frecarea statică, compresia, schimbarea direcției la buze, acțiunea lamei, forța de tragere și volumul disponibil la F2 pot schimba rezultatul. Modelul presupune captură la începutul coborârii.

## Reglaje din PLC

[Programul de calcul](plc_compact.py) are patru ipoteze de format și 180 de combinații. [Monitorul](miscare.py) verifică 18 scenarii. Sunt contracte de proces, fără legături la echipament. Valorile sunt ipoteze pentru verificări offline.

1. Selectează în gol poziția șabloanelor, perechea sau zona pneumatică, ON, OFF, duratele pe aripi și pauza. Confirmă fizic pozițiile și starea ramurilor. Reglarea manuală pe lot cere confirmare independentă. Nu atribui PLC-ului o mișcare de șablon fără actuator.
2. Originea de măsură este fotocelula R17 la X700 Y−700. Impulsurile R17 și A trebuie corelate la predare. Față de vechiul reper Y−360, diferența de 340 mm ar deplasa punctul de oprire. Anticiparea = v × latență + v²/(2a). Cu 160 mm/s, 40 ms și 800 mm/s² rezultă 22,4 mm. La 700 × 1400 fără corecție, pragurile de frânare sunt 2028,12 mm de la intrare la LF și 1780,4 mm de la relansare la F1. Calibrează ambele cu encoder și verifică alunecarea pe material.
3. Cu A și B sincronizate la avans, poziționează mijlocul. La captură, B inversează și A alimentează în continuare. Urmărește materialul la cele două margini ale șabloanelor, cu memorie de trecere ocupat → liber încă dinainte de captură. Pentru articole scurte coada poate fi deja liberă. Nu retrage șabloanele în interiorul pachetului.
4. Criteriul de studiu la 260 mm cere coada confirmată. Cu 33 mm frânare mai rămân 16,51 mm teoretici. Se refuză rețetele care depășesc distanța calculată. La pierderea preluării sau blocaj intervine oprirea de proces. Nu prelungi timpul în orb. Aceste distanțe nu dimensionează oprirea de siguranță.
5. Pentru front constant prea lung, micșorează avansul de indexare aproximativ cu jumătate din diferența dintre capete, după verificarea sensului și a repetabilității. O eroare de transport repetabilă de −1% ar cere matematic un factor 1/0,99 pe transportul respectiv. Verifică apoi viteza la contact și integrala diferenței. Fără compensare din mers a unui tiv agățat. O cută interioară fără efect asupra pliului sau gabaritului se înregistrează P2.

Controlul [LF separat](control/SECVENTA.md) cu Y2530 este pentru testul digital al modulului independent. **Nu se combină direct cu C380.** În varianta comună predarea începe înainte de eliberarea cozii. Rezervă F1/F2 înaintea relansării, păstrează disponibilitatea aval până la evacuare, ține blocată intrarea următoare și verifică liniile de contact, presorul 21 și sincronizarea la inversare.

## Integrare încă deschisă

Cele 30 de contururi centrale testate în [Bucla19.csv](Bucla19.csv) sunt secțiuni pe fibra neutră, fără grosimea completă, cadre, lagăre, traverse, returul lateral sau mecanismul de tensionare. Noul front comun schimbă raportul de tensionare. Benzile 19 vechi sunt 5 × 80 pe pas 94. Varianta DUO ar avea 6 × 42 + 2 × 26 central, pe alte axe. Verifică amprentele sub 21 și în coborâre cu 20, pieptenii închiși, rigiditatea axelor și posibilitatea montajului. Reproiectează reazemele care cad la noile stații, verifică ghidajele, rulmenții, motorul, cablarea și interfețele F2. La 900 mm lățime masa LF din STEP este îngustă. Este necesară lărgire la intrare și o nouă soluție pneumatică. Nu există un STEP de utilaj C380 calificat.
