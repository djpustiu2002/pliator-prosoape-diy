# Proiectarea și montajul pe etape

> **R35.** Acest document păstrează și soluții din etapele anterioare. Pentru piesele active, prinderi și dimensiuni au prioritate [starea actuală](../../STATUS.md), [registrul de atelier](../Atelier/BOM_R35.csv), [rampele](../modules/Longitudinal/README.md) și [pivotarea 31/32](R35_Pivoti_coaxiali.md).

Fiecare vedere GLB adaugă modulul nou peste piesele deja montate, în aceleași coordonate. Selectează în vizualizator piesa care te interesează și ascunde modulele din față pentru a urmări rezemarea, șuruburile și traseul benzilor. Datum-ul este X700 la centrul prosopului, +Y în direcția alimentării și Z de la pardoseală. Vederile sunt instantanee de poziție, iar probele de mai jos verifică materialul și comportarea sub sarcină.

| Etapă | Reper Jensen și model montat | Verificare înainte de închiderea etapei |
|---|---|---|
| 01 · Cadru și fețe de montaj | Dispunerea stațiilor din fig. 1. [Cadru și tălpi](../Ansamblu/Etape/01_Cadru.glb) | Prezintă tălpile pereche și verifică toate axele găurilor cu șuruburile montate. Măsoară planeitatea fețelor, diagonalele și cotele după sudură. Fiecare suport trebuie să aibă cale de rezemare până la cadru. |
| 02 · Alimentarea înclinată | Rep. 28, fig. 1. [Cadru cu masa operatorului și transmisia](../Ansamblu/Etape/02_Alimentare_28.glb) | Benzile sunt accesibile la așezarea prosopului. Verifică preluarea cu toate curelele reglate, trecerea dintre role și concordanța semnalului fotocelulei cu encoderul. Verifică separat măsurarea lățimii și montarea senzorilor aferenți. |
| 03 · Două pliuri longitudinale | Rep. 29, fig. 1. Secțiunea aripi–șabloane–lame se preia din documentația Tematic Pro. [Masa de alimentare și masa longitudinală montate](../Ansamblu/Etape/03_Longitudinala_29.glb) | Centrul prosopului intră sub șabloane, marginile rămân pe aripi. Lama stângă pliază și revine, apoi lama dreaptă pliază și revine. Controlează gura de ieșire în aval, rigiditatea șablonului și sincronizarea capetelor lamelor. |
| 04 · Primul pliu transversal | Rep. 5–22, fig. 1–4. [F1 montat la ieșirea longitudinalei](../Ansamblu/Etape/04_F1.glb) | Verifică reglajul vertical al presoarelor, preluarea peste buzele R29 și poziția tivului înainte și după inversare. [Montajul și simularea F1](F1_Ciclu_R29.md) |
| 05 · Transportorul inferior reversibil | Rep. 34–37, pozițiile 47 și 49, fig. 5. [Transportorul, motorul și apărătoarea montate](../Ansamblu/Etape/05_Bucla_34.glb) | Măsoară tensiunea fiecărei benzi în cursă și la opritoare, cursa rolei 37 și repetabilitatea pozițiilor rolei 35. Verifică cilindrul exterior, pârghia, capul sferic și accesul la șuruburile prin care se fixează peretele. |
| 06 · Al doilea pliu și evacuarea comună | Rep. 31/32, 39/40 și 50, fig. 1 și 5. [Utilaj montat, traseul pentru prosopul de mâini](../Ansamblu/Utilaj_Maini.glb) | Probează predarea directă în 49 după un singur pliu și capturarea sub 32 în 47 la al doilea pliu. Verifică revenirea în 49, trecerea la 50, reglajul forței presoarelor și interblocările înainte de ciclul automat. |

[Brevet Jensen US5540647A, fig. 1–5](https://patents.google.com/patent/US5540647A/en#description) · [Jenfold Tematic Pro, detaliul longitudinal, p. 3](https://www.tullislaundry.co.za/wp-content/uploads/2020/05/Jenfold_Tematic_Pro_A4_EN.pdf#page=3)

Lonjeroanele inferioare și urechile cu Ø8,5 ale transportorului 34 intră în vederea cadrului de la prima etapă. Aceste lonjeroane susțin montanții F1 și ai presorului 31, precum și tălpile șorțului 50. În etapa 05 apar pereții 34, tamburii, benzile și mecanismele. La montaj verifică separat contactul tălpilor cu lonjeronul și accesul pentru sudură și șuruburi, inclusiv pe partea opusă motorului.

[Montaj R27 cu un cilindru oblic în etapa 05](../modules/Transport34/R27_Montaj_SC50.md) · [Stația LAT de măsurare a lățimii la alimentare](../modules/Latime/README.md)

## Compararea pozițiilor în ansamblul complet

| Vedere | Ce urmărești |
|---|---|
| [Mâini 50 × 90 cm](../Ansamblu/Utilaj_Maini.glb) | Lățime 500 mm, F1 în rostul mic, bucla 34 în 49 pentru predare către 50. |
| [Preluare din F1 în 47](../Ansamblu/Utilaj_Pliere.glb) | Prosopul de piscină înainte de inversarea spre 32, cu rola 31.5 ridicată de cele șase straturi. |
| [Capturare sub 32 în 47](../Ansamblu/Utilaj_Piscina.glb) | Prosopul de piscină după al doilea pliu, cu rola de intrare 32.1 în poziția ridicată. |
| [Evacuare de piscină în 49](../Ansamblu/Utilaj_Evacuare.glb) | Pachetul se întoarce către evacuarea 50, iar rola 31.5 cedează la cele 12 straturi. |

Auditul caută intersecții de volum între modulele CAD în aceste poziții. Verificările locale urmăresc cursa și piesele din același modul, inclusiv piesele care partajează axa. Absența unei intersecții CAD stabilește o condiție geometrică la poziția măsurată. Urmărirea prosopului moale, rigiditatea sub sarcină și repetabilitatea poziționării se măsoară la probă.

[Audit pe etape](../Ansamblu/Etape/Audit_etape.json) · [Audit ansamblu](../Ansamblu/Audit_interfete.json) · [Audit F1](../modules/F1/Audit_CAD.json) · [Audit 34](../modules/Transport34/Audit_34_integrat.json) · [Audit 31/32/50](../modules/Presoare/Audit.json)

## Prima probă care decide geometria

Începe la racordul **28 → 29 → F1**. La prosopul de 500 mm centrat, fiecare aripă oferă nominal 50 mm de sprijin, respectiv minimum 30 mm la un decalaj de 20 mm. La pornirea pliului, vârful lamei este prepoziționat la circa 32 mm de linia de pliu. Jocul nominal minim calculat pentru degetele de transfer și role este de 0,48 mm. Măsoară jocul cu piesele strânse, benzile întinse și tamburul rotit complet. Urmărește capetele prosopului drept și decalat în secțiunea de pliere, apoi scoate pachetul de sub șabloane prin capătul liber. Dacă se agață sau cade, revino la cotele aripii, ale șablonului și ale racordului înainte să definitivezi fantele și opritoarele.

| Prosop | Pliuri transversale | Dimensiune teoretică după pliere |
|---|---:|---:|
| 500 × 900 mm | 1 | 166,7 × 450 mm |
| 700 × 1.400 mm | 2 | 233,3 × 350 mm |
| 900 × 1.800 mm | 2 | 300 × 450 mm |
| 1.000 × 2.000 mm | 2 | 333,3 × 500 mm |

Înregistrează pentru fiecare probă dimensiunea, abaterea laterală, grosimea tivului, poziția semnalelor și distanța pliului față de mijloc. Corectează modulul la care apare abaterea, regenerează vederea de la etapa lui încolo și repetă același caz. Lungimile buclelor sunt cote de proiect bazate pe trasee și diametrele modelate. Comanda benzilor se face după măsurarea ansamblului și acordul cu furnizorul asupra pretensionării.

[Cote LF și rețete](../modules/Longitudinal/LF_Interfete_si_retete.json) · [Instrucțiuni de montaj](Executie_si_montaj.md) · [Benzi și aprovizionare](Benzi_si_aprovizionare.md) · [Repere 1:1](../Atelier/Control_1la1.json)
