# Recepția prototipului

Dosarul de atelier fixează configurația care intră la montaj de probă. Recepția consemnează cotele pieselor construite, reglajele și comportarea utilajului înainte de eliberarea pentru producție.

| Probă | Ce se măsoară | Rezultatul necesar pentru a închide etapa |
|---|---|---|
| Recepție piese și cadru | Cotele fețelor, axele găurilor pereche, diagonalele cadrului, alinierea și bătaia tamburilor după sudură | Piesele intră pe prinderi fără forțare, cu șaibe și acces la strângere. Ansamblurile rotative se verifică împreună cu toleranțele lagărelor și ale benzilor. |
| Alimentare 28 și racorduri | Diferența reală de nivel la cele două pieptene, jocul pe un tur complet al tamburilor și decalajul semnalului de lungime | Materialul intră pe 29 și ajunge la F1 fără să prindă tivul. Verifică separat prosopul de 500 mm cu margine lăsată. |
| Șabloane și lame 29 | Calarea la rădăcină, jocul la intrare și ieșire, sincronizarea capetelor la forța pneumatică de lucru | Centrul rămâne sub șabloane, marginile se preiau pe aripi. Pachetul se eliberează pe capătul liber și ajunge drept la F1. |
| Lățime și lungime | Abaterea față de etaloane, prosop decalat sau oblic, retur optic pe alb, negru, uscat și umed | Identificatorul piesei, măsurarea și rețeta confirmată aparțin aceluiași prosop. Semnalul invalid inhibă ciclul de pliere. |
| Rola 35 și compensator 37 | Cursa reală, presiunea dinamică, poziția celor două capete ale rolei, tensiunea tuturor celor cinci benzi | Pozițiile 47 și 49 se repetă fără depășirea cursei cilindrului, șoc în opritori sau slăbirea benzilor. Se verifică starea mecanică după evacuarea aerului. |
| F1 | Preluarea pe B, trecerea tivului în sens invers, grosimea pachetului în șase straturi, cursa și forța de cedare a casetei, avansul benzilor până la contactul limbii și până la captură | Buzele predau colțul lăsat și ghidează tivul la întoarcere. Limba de inox introduce pliul, B rămâne în domeniul reglat și fotocelula confirmă capturarea. Se verifică inclusiv prosopul de piscină la capătul benzii B. |
| F2 și evacuare 50 | Grosimea pachetului în 12 straturi, linia de pliu F2 și impulsul jetului 39 | Traseul cu un pliu și traseul cu două pliuri livrează la aceeași ieșire. Se verifică pachete cu tiv înalt, alimentare decalată și caz de blocaj, în condiții controlate. |
| Antrenarea presoarelor | Cuplul de rupere din repaus, efortul în mers, forța normală la ambele capete, alunecarea pe material și la inversare | Rezerva de tracțiune este măsurată în ambele sensuri, inclusiv la marginea garniturii și la trecerea îmbinării prin ghidaj. Perechea de arcuri permite intrarea pachetului gros și prinde pachetul subțire. [Metoda de probă](Audit_functional_si_siguranta.md) |
| Protecții și ciclu automat | Acces la zonele de antrenare, oprirea și repornirea controlată, izolarea aerului și a energiei electrice, comportarea la defect | Se validează pe utilaj funcțiile de siguranță și accesul pentru deblocare și mentenanță. Se consemnează timpul de oprire și starea mecanismelor după oprire. |

[ISO 12100, evaluarea riscurilor](https://www.iso.org/standard/12100) · [ISO 4414, sisteme pneumatice](https://www.iso.org/standard/44790.html) · [ISO 14118, prevenirea pornirii neașteptate](https://www.iso.org/standard/66460.html)

## Fișa unui ciclu

Notează revizia mecanică și software, identificatorul prosopului, lățimea măsurată, lungimea, grosimea tivului, starea materialului, presiunea minimă în ciclu, vitezele benzilor, poziția rolei 35 și confirmarea ieșirii. Măsoară diferența între marginile treimilor și abaterea pliului transversal față de marcajul trasat la mijloc. Măsoară timpul de la intrare la ieșire și intervalul între două prosoape consecutive. Repetă la ritmul nominal stabilit după reglaj.

Proba începe cu 500 × 900 mm și o singură înjumătățire. Testează apoi 700 × 1.400, 900 × 1.800 și 1.000 × 2.000 mm cu două înjumătățiri. La început testează fără material, cu protecțiile și regimul de probă stabilite. După ce rezultatele unei etape sunt reproductibile, treci la următoarea folosind același reper de măsură și același eșantion de prosop.

[Montaj pe etape](Etape_de_proiectare.md) · [Montaj și fișiere de atelier](Executie_si_montaj.md) · [Starea reviziei](../../STATUS.md)
