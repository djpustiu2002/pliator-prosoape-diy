# Alegerea sistemului longitudinal

**Pentru 500 × 900 și 700 × 1400 merită testată o pereche comună la X ±202 mm.** Este mai simplă mecanic. Varianta cu patru țevi rămâne referință. Pentru lățimea 900 mm nu rezultă suficientă rezervă cu perechea comună. Lungimea maximă 1800 mm și lățimea maximă sunt constrângeri diferite.

| Variantă | Diferența constructivă | Decizie |
|---|---|---|
| [R39-C](../R39/README.md) | Aripi depuse cu lame, ghidaje, acționări și cursă de revenire | Istoric. Frecarea calculată acolo nu se transferă |
| [4T](Sectiuni_500_h5.svg) | 2 × 1080 și 2 × 1580 la ±160 și ±202. Selectăm 2 din 4 valve | Referința cerută pe GitHub, 266 corpuri pe configurație |
| [DUO](duo/Sectiuni_500_h5.svg) | 2 × 1580 fixe la ±202. Adăugăm câte o bandă de 26 pe locul fiecărei țevi mici | 196 corpuri. Îmbunătățește sprijinul central. Necesită verificarea jeturilor expuse la W500 |
| DUO cu zone | 22 orificii centrale virtuale, câte 5 la capete. Se alimentează extensiile doar la W700 | Calcul separat. Cere separații, distribuție și golire independente. Nu se obține zonare din software pe un tub deschis intern |
| 1800 | Gabarit de 1980 pe lungime, 40 ieșiri ipotetice | Rezervat studiului, fără modificarea pieselor W700 și fără activare în rețetele LF |
| Grilă sau deflector | Limitează zborul sau desfacerea primei aripi | Opțiune condiționată de filmarea defectului. Control de acces, degajare și curățare |
| Plăci sub ramură, aspirație, antrenare atmosferică | Pot reduce scăparea sau stabiliza centrul | De comparat după măsurarea pierderilor. Verifică frecarea suplimentară, scamele, separarea de retur și accesul la senzori |

## Cât aer ajunge sub prosop

[Calcul](pereche.py) · [972 combinații](Comparatie_bare.csv) · [Lungimi și unghiuri](Extensie1800.csv) · [Calcul pneumatic](aer/CALCUL_AER.md)

În tabel sunt valori la centru, h5, 600 g/m² și 23°, cu racord de studiu ID13. S și D au comenzi consecutive. Consum L20 pe articol. Coloana ρ reprezintă raportul între forța calculată pentru echilibrarea gravitației și fluxul axial de impuls de vârf al orificiilor acoperite.

| W | Mecanism | Sub material / total pe parte | L20 | X întâlnire mm | X mijloc aripă mm | ρ centrat | ρ maxim explorat |
|---|---|---:|---:|---:|---:|---:|---:|
| 500 | 4T | 20 / 22 | 10,08 | 149,4 | 164,2 | 0,375 | 0,494 |
| 500 | DUO | 18 / 32 | 11,71 | 189,4 | 164,2 | 0,308 | 0,385 |
| 500 | DUO cu zone | 20 / 22 | 10,08 | 189,4 | 164,2 | 0,240 | 0,316 |
| 700 | 4T | 30 / 32 | 11,71 | 178,4 | 230,8 | 0,921 | 1,127 |
| 700 | DUO | 30 / 32 | 11,71 | 189,4 | 230,8 | 0,791 | 0,966 |
| 700 | DUO cu zone | 30 / 32 | 11,71 | 189,4 | 230,8 | 0,791 | 0,966 |

Pentru DUO W500 rămân 14 ieșiri expuse pe partea comandată. Se consumă cu aproximativ 16% mai mult decât la 4T W500. Verifică zgomotul, curenții de aer, capetele textile și protecția înaintea oricărei probe. Zonarea este sensibilitate ideală, fără volumele și restricțiile suplimentare ale valvelor. Pentru DUO simplu cele două ieșiri fizice corespund S și D pentru ambele dimensiuni. Patch-ul PLC de producție nu este definit. În modelul de control separat rămân patru ieșiri cu feedback independent.

Metodă. Număr axele de duză care intersectează proiecția dreptunghiului rotit. Aproximăm fața inferioară pe tangenta de la ultima bandă până la țeavă, respectiv planul dintre două coroane pentru 4T mare. Prima întâlnire cu jetul stabilește brațul b. Greutatea aripii G produce moment G × lățime aripă / 2. Forța axială cerută în această ipoteză este moment / (b × sin α). Fluxul de impuls este debit masic × viteză izentropică la ieșire, limitată la regim sonic, cu presiunea tranzitorie din model. Se folosește maximul, deci nu se verifică durata necesară ridicării. Pasul 0,1 ms explică diferențe de ordinul miimilor de litru față de integrarea mai fină a aerului.

Un raport 0,97 ar cere aproape tot impulsul proiectat în ipoteza simplificată. Nu este probabilitatea de succes. Modelul nu include presiunea pe suprafața aripii, devierea jetului, expansiunea în exterior, aerul antrenat, pierderile prin frotir, deformarea, inerția sau rigiditatea tivului. Peste 1 bilanțul de impuls direct nu se închide în ipoteza respectivă. Sub 1 încă este necesară măsurarea. La W700 centrat cu DUO, trecerea la 25° reduce raportul calculat la 0,726. Nu se alege unghiul doar după acest criteriu.

### Extinderea la 1800 mm

Cu două bare de lungime 1980 la ±202 și 25°, 700 × 1800 ajunge la 0,840 centrat și 0,986 pe aripa lungă la +20 mm. La 900 × 1800 rezultă 2,393 centrat. Mutarea jetului la ±300 pentru acest format reduce raportul la 0,753. Este o poziție exploratorie care intră în culoarul benzilor actuale și nu acoperă W500. Pentru W900 studiază o a doua pereche exterioară sau reglaj mecanic în gol, cu alt pat de benzi. Nu rezolva lipsa brațului prin creșterea automată a presiunii ori a timpului. Nu selecta încă o bară universală pentru 500…900.
