# Pliul longitudinal · Ce putem prelua de la producători

**Alegerea pentru studiu** este plierea cu două lame orizontale, șabloane reglabile și sprijin lateral ridicat, reglabil pe format cu masa goală. Măsurarea centrului și a înclinării rămâne necesară. Aerul folosit pentru acționarea cilindrilor este separat de eventualele jeturi care ating direct prosopul.

## Ce descrie JENSEN

[Jenfold Tematic Pro, broșura JENSEN, p. 3, §3–5](https://www.tullislaundry.co.za/wp-content/uploads/2020/05/Jenfold_Tematic_Pro_A4_EN.pdf#page=3) confirmă plierea longitudinală cu lame orizontale peste un șablon reglabil. Lățimea se poate selecta pe categorie sau detecta cu fotocelule. Lungimea se măsoară în stația longitudinală. Jetul menționat la §6 aparține plierii transversale. Broșura permite compararea principiului de lucru. Identitatea detaliilor interne cu brevetul de mai jos rămâne nedemonstrată.

[Jensen AG Burgdorf, EP0505318B1, descrierea fig. 1–4](https://patents.google.com/patent/EP0505318B1/en#description) explică mecanica mai precis.

1. Centrul 6 susține mijlocul sub șabloanele 9 și 10. Lateralele 7 și 8 sunt mai sus, se suprapun în proiecție cu centrul și transportă marginile pe benzi. Șabloanele sunt susținute dinspre intrare, cu ieșirea liberă.
2. Înainte de intrarea în stație se reglează simetric șabloanele și se apropie lamele 11 și 12 până la distanța inițială constantă *b* față de șablonul vecin. Unghiul de 30–60° este cel al **textilului în secțiune transversală** față de planul central, între șablon și lamă. Panta de urcare în sensul transportului este o altă mărime.
3. Reglarea lateralelor are loc numai la trecerea între extremele domeniului. Fig. 3 arată antrenarea întârziată prin piesele 43 și 44. Fig. 4 arată ghidarea lamelor la ambele capete și cilindrii 59 și 60. Un reglaj manual între loturi este o adaptare DIY.
4. Cu prosopul complet în stație se opresc benzile. Lamele pliază succesiv. Transportul reîncepe după revenirea ambelor la poziția inițială. Brevetul nu furnizează timpi pentru materialele noastre.

## Ce se schimbă față de R37

- [LF_29.scad](../modules/LF37/LF_29.scad) permite o fază de apropiere a lamei cu produsul pe masă. Pentru a urma secvența Jensen se verifică separat intrarea cu lama **deja pregătită**, inclusiv racordul din față și tivul. Distanța de 32 mm din R37 și grosimea șablonului sunt cote proprii.
- [Secțiunile R37](../docs/R37_Margini.csv) dau la 500 × 900 mm și decalaj 20 mm, fără rotație, 17,21 mm de contact pe banda de 25 mm în pregătire. Cu 1° rămân 9,32 mm. Afirmația de pierdere completă a contactului din R36 nu se transferă automat în R37. Rezerva geometrică nu garantează aderența.
- [Comparația R37](../docs/R37_Variante.md) arată de ce mutarea lateralelor impune verificarea returului și a tamburilor comuni. Suprapunerea în plan este posibilă la niveluri diferite numai dacă benzile, rolele și suporturile au volume libere pe întregul traseu. Reglarea între loturi se face sincron la cele două capete, cu blocare și control al paralelismului.
- **Captura și precizia sunt două criterii diferite.** La lățime nominală W, fără rotație sau grosime, cu muchiile șabloanelor la ±W/6 și centrul prosopului deplasat cu d, reflexia geometrică trimite tivul stâng la W/6 − d și pe cel drept la −W/6 − d. Chiar cu acoperire integrală, eroarea față de muchia opusă este |d|. Se verifică ambele capete ale fiecărui tiv. Pentru piese oblice se cere realiniere sau compensare, urmată de remăsurare.

## Alternativa cu jeturi

| Sursă | Mecanism descris | Implicație pentru o masă plană |
|---|---|---|
| [US3502322A, fig. 1–2, 4–7](https://patents.google.com/patent/US3502322A#description) | Două linii de reținere, fante între benzi, perdele de aer de jos și deflectoare arcuite deasupra. Impulsurile pot fi succesive. | Precedent pentru eliminarea rampelor. Deflectoarele întorc curentul peste linia pliului. Rămâne de demonstrat ridicarea unui tiv greu din frotir. |
| [US5300007A, fig. 7–14 și 21](https://patents.google.com/patent/US5300007A/en#description) | Margini ridicate, bare 30 ajustabile, șabloane 28 și grilă permeabilă 40 pentru ghidare și evacuarea aerului. | Păstrează denivelarea. Grila limitează revenirea marginii și aerul prins între straturi. |
| [JP3822529B2, fig. 1–3](https://patents.google.com/patent/JP3822529B2/en#description) | Benzi laterale 21 pe plăci înclinate 23 și 25, apăsătoare 27, suflare prin spațiul G, poziții decalate în lungime. | Păstrează rampele și susținerea mecanică a marginilor. |
| [US5921908A, fig. 4–8](https://patents.google.com/patent/US5921908A/en#description) | Camere sub lateralele înălțate, ridicare cu aer în sus și transfer prin flux lateral, reglaj simetric. | Separă desprinderea de răsturnare. Ambele necesită verificări distincte. |

Pentru varianta plană, greutatea aripii uscate este doar o limită statică inferioară. La 500–600 g/m², o treime din 50 × 90 cm cântărește 0,74–0,88 N, iar o treime din 90 × 180 cm cântărește 2,65–3,18 N. Calculul folosește *mg = gramaj × W × L × 9,81 / 3*, cu gramajul în kg/m² și dimensiunile în metri. Trebuie măsurate efectul porozității, distribuția presiunii sub material, rigiditatea tivului, pierderile până la duze și repetabilitatea așezării. Presiunea indicată la regulator nu reprezintă presiunea pe prosop.

**Limita deciziei**. Sursele susțin selecția mecanismului. Cotele, timpii, frecarea și precizia pe prosoapele reale rămân de confirmat la primul exemplar. Nu se transferă performanțele comerciale în proiectul DIY.
