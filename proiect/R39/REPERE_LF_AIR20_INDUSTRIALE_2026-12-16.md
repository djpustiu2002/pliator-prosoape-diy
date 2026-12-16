# ATF-01 / LF-AIR20 — Repere dimensionale industriale și poziționarea barelor de aer
**16.12.2026 · supliment la auditul consolidat · document de studiu, NU desen de execuție.**
Obiectiv: documentare pentru patru profile fixe 20×20, alimentare mediană, două perechi pentru 500×900 și 700×1400, benzi fixe, șabloane reglabile. Datele industriale sunt referințe, nu cote direct transferabile. Coduri: C = citit explicit din document; D = conversie/calcul; E = ipoteză proprie de studiu; N = necunoscut/nedemonstrat. Nu deduce cote prin scalarea unui brevet sau a fotografiilor.

## 1. Prioritate P0 — Chicago Dryer Air Chicago Express (catalog piese 3039-034)
Cel mai apropiat benchmark pentru bare multiple cu suflare longitudinală. Catalogul indică patru bare, două de fiecare tip LOW/HIGH. LOW/HIGH sunt denumiri OEM, corelate cu alimentări de presiune joasă/înaltă; **nu confirmă două înălțimi Z, două lățimi de prosop sau alimentare mediană**. Nu atribui perechile Chicago direct celor două formate ATF.
- [p.19 — ansamblu șabloane și reglaj](https://www.manualslib.com/manual/2483342/Chicago-Dryer-Air-Chicago-Express.html?page=19)
- [p.20 — ansamblu explodat al pliului primar](https://www.manualslib.com/manual/2483342/Chicago-Dryer-Air-Chicago-Express.html?page=20)
- [p.21 — listă piese, bare, suporturi, deflectoare, distribuție](https://www.manualslib.com/manual/2483342/Chicago-Dryer-Air-Chicago-Express.html?page=21)
- [p.37 — ansamblu pneumatic rezervor](https://www.manualslib.com/manual/2483342/Chicago-Dryer-Air-Chicago-Express.html?page=37)
- [p.39 — reglare/distribuție pneumatică](https://www.manualslib.com/manual/2483342/Chicago-Dryer-Air-Chicago-Express.html?page=39)
- [manual service p.34 / tipărit 7-24, fig. 7-18 și 7-19: alinierea barelor cu șabloanele](https://www.manualslib.com/manual/1990251/Chicago-Dryer-Air-Chicago-Express.html?page=34). Orificiile trebuie să fie orientate puțin deasupra orizontalei; manualul nu dă unghiul în grade. Unghi prea jos sau presiune prea mare → fluturare; prea sus sau presiune insuficientă → pliu incomplet. Unghiul se reglează prin rotire în coliere la Chicago. Pentru profilul pătrat ATF, compară probe fixe cu fețe/duze orientate diferit, nu proiecta automat sistem mobil.

| Reper | Cod OEM | Cant./dimensiune originală | Conversie SI | Stare |
|---|---|---:|---:|---|
| Air bar LOW | 0209-079 | 2 × 55 in | 1397 mm | C/D |
| Air bar HIGH | 0209-073 | 2 × 74 in | 1879,6 mm | C/D |
| Ski longitudinal | 1819-148 | 95,5 × 2 in | 2425,7 × 50,8 mm | C/D |
| Ski table | 3401-078 | 14,5 × 84,5 in | 368,3 × 2146,3 mm | C/D |
| Deflector stg./dr. | 1807-035 / 1807-036 | 1 + 1 | — | C |
| Reservoir LOW/HIGH | 0207-036 / 0207-037 | distincte | — | C |
| Valve 24V | 0202-080 | 4 în ansamblul P1 | — | C |
| Racorduri și regulator | vezi p.21,39 | 1/2 NPT nominal la anumite conexiuni | nu echivalează cu diametrul de curgere | C |
| Rezervor ansamblu pneumatic | 0207-250 | 5 US gal | 18,93 L | C/D |

Lungimile sunt ale pieselor, nu neapărat lungimea perforată. Secțiunea barei, numărul, pasul și diametrul găurilor, poziția transversală X, înălțimea Z, distanța față de șablon, poziția alimentării și numărul de linii de găuri nu sunt cotate explicit în documentația verificată. Verifică figura 7-19 înainte de orice modelare; nu presupune unghi din grafică. Catalogul nu demonstrează că 20×20 este suficient pentru debitul țintă.

## 2. Brevete ale arhitecturii cu jet de aer și șabloane
- [US5300007A — text și figuri](https://patents.google.com/patent/US5300007A/en), [PDF original cu desene](https://patentimages.storage.googleapis.com/e9/eb/37/dde9791a638584/US5300007.pdf); urmărește fig. 9–15. Banda centrală (20), benzi laterale (21/23/25) ridicate pe suporturile (32), ghidaje/runners (28) cu intrare curbată, placă (29) și distribuitor (30) sub placă; grilaj permeabil la aer pentru limitarea ridicării și captarea aripii. În exemplul brevetului, distanța dintre grilaj și plăcile/runners de suport este 3–3,5 in, adică 76,2–88,9 mm, NU între țeavă și bandă; nu impune acest gabarit ATF fără teste. Brevetul descrie traseu lateral ridicat, diferit de masa plană ATF. Două suflări succesive pot fi realizate într-un interval sub 0,5 s în exemplul descris; nu este timp garantat pentru frotirul Rotex.
- [US5556360A — text și desene](https://patents.google.com/patent/US5556360A/en), [PDF original](https://patentimages.storage.googleapis.com/fb/4c/bc/488fe8382570c2/US5556360.pdf). Exemplu de câmp de pliere 72 in = 1828,8 mm; viteză exemplificată 160 ft/min = 48,77 m/min; aproximativ 200 ms între jeturi în exemplul de control. Date de arhitectură și cronologie, nu specificație ATF.
- [CN113212900A](https://patents.google.com/patent/CN113212900A/en), [PDF original](https://patentimages.storage.googleapis.com/b2/92/17/a8bae92ad9eaee/CN113212900A.pdf), fig. 1–5, și [CN113277189A](https://patents.google.com/patent/CN113277189A/en), fig. 16–17. Variante cu jet liniar (fantă sau șir de orificii), element de presare la linia de pliu, structură reglabilă, senzori de poziție și transport pe benzi. Planul jetului formează 25–35° față de planul de sprijin în realizarea brevetată; lungimea jetului acoperă zona de pliat. Geometria diferă de Chicago; NU înlocui indicația Chicago aproape orizontală cu unghiul CN și nu prezenta brevetul ca test comercial pe frotir greu.

## 3. Foltex FlexFold AT230 — referință directă pentru reglajul șabloanelor și aer pulsat
[Manual original disponibil public, PDF](https://www.acjsystems.com/images/pdf/docs/manuales/FOLTEX_Manual_Flexfold_AT230.pdf). Vezi date tehnice (p.8 tipărită), capitol reglaj/folding side, setări rețete p.24–25 și secțiunea air pressure. Cotele și timpii sunt valori publicate, nu recomandare de presiune pe profil improvizat:
- Lățime șablon reglabilă 140–400 mm. Setări de lățime simetrice sau diferență de cel puțin 15 mm, exemplu 175/205 mm pentru valoarea medie 190 mm. Diferențierea este utilă ca variantă de studiu dacă prima aripă se suprapune incorect; nu o impune ca geometrie inițială.
- Impulsuri ON 30 ms, OFF 30 ms (setări de fabrică); durată totală de suflare parametrizabilă separat. PLC: diferențiază ON, OFF, durată totală, pauza între aripi; verifică timpii fizici ai supapelor și formarea jetului. Mod continuu pentru comparație.
- Furtun alimentare Ø interior 13 mm; consum publicat global al utilajului 20 m³/h, condițiile de măsură neexplicitate; presiune de alimentare 6–12 bar; regulator LF publicat 4–6 bar, transversal 3,5–4,5 bar. Nu atribui debitul mediu numai LF, nu-l confunda cu debitul instantaneu, nu aplica presiunea de catalog unui profil necalificat.
- Format maxim 2280×1200 mm; capacitate maximă declarată 1000 buc./h. Moduri de oprire și ghidaj în funcție de calitatea plierii; opțiunea Quality menține ghidajele până la transferul corect în transversal. Copiază ideea de control, nu mecanica fără verificare.

## 4. Electrolux Towel Folder 1.3, SN14945 — repere de poziționare și desene de ansamblu
[Manual OEM PDF, cap. V §5.5](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN14945_GBFR.pdf?version=1754606585#page=34), [§5.6 șablon](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN14945_GBFR.pdf?version=1754606585#page=35). Desene numerotate pentru mecanism LF și șablon reglabil simetric, acționat sincron. Utilajul oprește banda, suflă pulsatoriu în sus și mută țevile împreună cu șabloanele spre centru; apoi evacuează în crossfold. ATF păstrează țevile fixe: referința nu validează această diferență de mecanism. Manualul conține reglaje distincte pentru durata impulsurilor, pauză, durată suplimentară, decalaj între stânga/dreapta, presiune și lățime. Prioritate pentru schema PLC și poziționarea relativă duză-aripă-șablon, nu reconstruirea mecanismului mobil. Nu transfera cote mecanice din alte seriale Electrolux cu lame.

## 5. Coordonate proprii ATF și livrabile CAD
Convenție: X transversal de la centru, Y transport, Z=0 pe fața superioară a benzilor de transport (confirmă în CAD). Pentru o rețetă cu treimi egale, X_pliu = ±W/6:
| W nominal | X linie pliu stg./dr. | W pachet ideal LF |
|---|---|---|
| 500 mm | −83,33 / +83,33 mm | 166,67 mm |
| 700 mm | −116,67 / +116,67 mm | 233,33 mm |

Dacă rețeta finală cere altă suprapunere, folosește lățimea reală între linii de pliu, nu W/3 arbitrar. Aceste cote sunt D, **nu axele barelor**. Pentru fiecare latură X_axă bară = X_pliu ± offset exterior d din geometria eliberării jetului. d500 și d700 pot diferi; nu presupune că sunt egale. Distanța între axe de pliu pe aceeași latură este 33,33 mm în exemplul treimilor; la d identic, rost geometric între cele două profile exterioare de 20 mm este 13,33 mm, înainte de toleranțe și urmărirea benzii. Nu încape banda veche de 51 mm acolo. Model parametric: Z_față profil = Z_față șablon + Δz; nominal Δz≈0 conform deciziei proprietarului, de validat față de grosime/tiv și spațiul de trecere. Z_axă = Z_față profil−10 mm numai pentru profil 20 mm fără piesă de acoperire; nu confunda fața superioară cu axa orificiilor. Axele Y active și lungimile ajustate la lungimea reală a prosoapelor, la oprire și capetele racordate. Alimentarea mediană este soluție proprie, nu confirmată la OEM. 

**Comenzi Codex (înainte de proiect de execuție):**
1. Folosește [registrul CSV](REPERE_LF_AIR20_COTE.csv) ca punct de plecare; completează cu dimensiuni confirmate și pagini, documentează necunoscutele. Deschide fig. 7-19 Chicago și fig. 9–15 US5300007, desene Electrolux §§5.5/5.6; întocmește comparație original CAD, marcând explicit dimensiuni cunoscute/parametrice/necunoscute. Nu scana/republica volume proprietare; folosește linkuri și schițe originale.
2. Livrează plan de sus și secțiuni transversale X-Z (W500/W700) cu toate cele 4 profile active/inactive, față benzi, față șabloane, contact textil, aripi înainte/după pliu, linia duzelor, traseul jetului, offseturi și posibilă retenție permeabilă. Cotarea X/Y/Z separată. Secțiuni longitudinale Y-Z prin capete, racord mediu, elemente de prindere, retur curele, gabarite. Tablou de interferențe pentru toate combinațiile și toleranțe, inclusiv prosop mare peste barele mici inactive și prosop mic excentric. Nu prelua automat cotele din Chicago.
3. Califică geometria pe stand reprezentativ înainte de perforarea barelor definitive: unghi aproape orizontal cu mică înclinare ca Chicago, intervale din audit 15–25° exploratoriu, variantă 25–35° numai dacă geometria CN se justifică. Nu transforma niciun interval în cotă de fabricație. Variante de ghidaje și deflector numai dacă măsurătorile cer. Verifică uniformitatea pe întreaga lungime, jet pulsat/continuu, primul pliu la al doilea jet și tracțiunea cu bare închise. Nu efectua probe presurizate necalificate; respectă auditul de siguranță.
4. Menține celelalte documente și cercetarea Jensen/F1/F2 în repo. Aceasta este documentație suplimentară, fără aprobări de execuție și fără modificare implicită a CAD-ului R39-C.
