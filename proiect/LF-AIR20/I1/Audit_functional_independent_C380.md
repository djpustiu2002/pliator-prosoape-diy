# Audit funcțional independent · Pliator de prosoape DIY (C380-M / LF-AIR20)

**Depozit:** [djpustiu2002/pliator-prosoape-diy](https://github.com/djpustiu2002/pliator-prosoape-diy) · **commit auditat:** `9d49c76` (19.12.2026) · **data auditului:** 19.12.2026

**Metodă.** Am ignorat concluziile auditurilor existente din depozit. Am folosit doar cerințele proprietarului (formate, gramaj, lungime, ritm), documentația de proiectare și modelul 3D. Am făcut măsurători proprii pe ansamblul [C380_700.glb](https://github.com/djpustiu2002/pliator-prosoape-diy/blob/main/proiect/LF-AIR20/ansamblu/C380_700.glb) (830 de corpuri, secțiuni pe Y) și calcule proprii de mecanică, frecare, pneumatică și ritm. Nu există nicio probă fizică în proiect și nici în acest audit. Tot ce urmează este analiză, nu validare.

---

## 1. Verdict pe scurt

Mașina are o schemă de proces corectă din punct de vedere industrial: pliere longitudinală cu aer pe masă oprită, apoi pliu transversal cu lamă (principiul Jensen US5540647A) și, la formatul mare, un al doilea pliu prin inversarea transportorului. Partea mecanică „clasică” (cadru, benzi, F1 cu lamă, acționări, lagăre) are șanse bune să funcționeze.

Riscul real se află în fizica procesului, pe care niciun CAD nu o poate rezolva:

1. **Șabloanele de 2 m în consolă nu pot sta la +8 mm deasupra benzilor.** Modelul 3D le arată rigide, dar fizic se așază pe benzi. Comportamentul real al zonei LF este altul decât cel desenat.
2. **Plierea cu aer și extragerea prosopului de sub șabloane nu sunt demonstrate.** Ambele depind de coeficienți de frecare și de geometria jetului care se pot afla doar prin probă.
3. **Arhitectura nu atinge cerințele declarate.** Ritmul calculat este 130…330 buc/h, față de ținta de 600…800. Lungimea este 4,8 m, față de maximum 4 m. La ieșire, pachetele rămân pe tablă.
4. **Nu există un pachet de fabricație coerent.** Lipsesc un STEP unic al mașinii, tipul de bandă, tensionarea, schema electrică și senzorii.

**Recomandarea mea:** nu debitați cadrul și nici F1/F2 până când un banc LF ieftin, la scară 1:1 și cu prosoape reale, nu confirmă plierea și extragerea. Configurația 50 × 90 (LF + F1 + ieșire) este cea mai probabil funcțională și ar trebui construită prima. F2 trebuie tratat ca etapa a doua.

---

## 2. Cum funcționează mașina (cum am înțeles-o din model)

```mermaid
flowchart LR
  OP[Operator<br/>așază prosopul] --> R17[Alimentare 28 / R17<br/>fotocelulă Y-700]
  R17 --> LF[LF: masă cu benzi<br/>oprire, jet S, pauză, jet D<br/>2 țevi Ø20 + 2 șabloane]
  LF -->|aceleași benzi A| F1[F1: lamă + rost A/B<br/>B se inversează]
  F1 -->|50×90| E34[34 în poz. 49 spre ieșire<br/>presoare 31A, 31B]
  F1 -->|70×140| F2[34 în poz. 47 spre +Y, 350 mm<br/>indexare 35, inversare, J40, presor 32]
  F2 --> E34
  E34 --> S50[Tablă de ieșire 50<br/>panta 52/190]
```

- **50 × 90:** LF în treimi (≈167 × 900), F1 pe jumătate (≈167 × 450, 6 straturi), ieșire.
- **70 × 140:** LF (≈233 × 1400), F1 (≈233 × 700), F2 prin inversare (≈233 × 350, 12 straturi), ieșire.

Benzile LF continuă direct în F1 și sunt ramura A a rostului ([COMPACT.md](https://github.com/djpustiu2002/pliator-prosoape-diy/blob/main/proiect/LF-AIR20/COMPACT.md)). Această decizie are consecințe mari asupra ritmului (vezi C4).

---

## 3. Probleme critice înainte de fabricare (P0)

### C1. Șablonul în consolă de 2.056 mm nu își poate păstra cota

**Ce arată modelul.** Am secționat ansamblul pe Y. Șablonul stâng (X588…628, platbandă de 4 mm) are fața inferioară la **8,0 mm** deasupra benzii pe toată lungimea, de la Y−200 la Y1670 (de exemplu Z942,0 peste banda la Z934,0 în Y0, respectiv Z956,9 peste Z948,9 în Y1670). Este o piesă rigidă și perfect dreaptă, prinsă numai în amonte ([SABLOANE_REGLAJ.md](https://github.com/djpustiu2002/pliator-prosoape-diy/blob/main/proiect/LF-AIR20/SABLOANE_REGLAJ.md)).

**Ce spune fizica.** Pentru o consolă sub greutatea proprie, săgeata la vârf este

\[ \delta = \frac{qL^4}{8EI} \]

| Secțiune șablon (L = 2.056 mm) | I, mm⁴ | Săgeată teoretică la vârf |
|---|---:|---:|
| Platbandă inox 40 × 4 (cea din model) | 213 | **673 mm** |
| Platbandă aluminiu 40 × 4 | 213 | 634 mm |
| Țeavă rectangulară inox 40 × 10 × 1 | 1.712 | 50 mm |
| Țeavă rectangulară Al 40 × 10 × 1,5 | 2.276 | 52 mm |
| Profil carbon 40 × 10 × 1,5 (E = 120 GPa) | 2.276 | 18 mm |
| Țeavă rectangulară Al 40 × 20 × 2 | 14.379 | 13 mm |

Nicio secțiune rezonabil de subțire nu ține ±2 mm pe 2 m. În realitate, șablonul se așază pe benzi de la aproximativ jumătatea lungimii. Apasă pe prosop, pe benzi și între prosoape freacă direct benzile în mișcare. Pe lateral se deplasează cu **0,7 mm/N** la vârf, deci o bandă care deviază îl poate trage lateral.

**Consecință.** Jocul de 8 mm desenat pentru trecerea prosopului nu există. Tivul din față trebuie să intre sub o piesă care stă pe bandă. Riscul este ca tivul să se întoarcă sau să se blocheze în punctul de contact.

**Ce trebuie făcut.** Acceptați explicit că șablonul este o piesă **plutitoare care stă pe textil**, și proiectați-l pentru asta. Trebuie să fie ușor (carbon sau aluminiu subțire), cu nas de intrare lung și ridicat și cu fața inferioară lustruită sau acoperită cu PTFE/UHMW. Muchiile de pliere trebuie rotunjite. Altă variantă este o arhitectură în care șablonul este susținut altfel. Ambele se decid pe banc, nu în CAD.

### C2. Extragerea prosopului de sub șablon depinde aproape exclusiv de raportul frecărilor

Prosopul pliat stă cu panoul din mijloc între bandă (dedesubt) și șablon (deasupra), iar aripile stau pe șablon. Simplificat:

\[ F_{tracțiune} = \mu_{bandă}\,(G_{prosop} + N_{șablon}) \qquad F_{rezistență} = \mu_{șablon}\,(N_{șablon} + G_{aripi}) \]

Mai trebuie adăugat efectul de cabestan la muchia de pliere, unde înfășurarea este de 180°: la μ = 0,25, \(e^{\mu\pi} \approx 2{,}2\).

| W700, 600 g/m² (G ≈ 5,8 N) | μ bandă / μ șablon | Tracțiune / rezistență |
|---|---|---:|
| Șablon ușor, N ≈ 5 N | 0,40 / 0,25 | 2,5 |
| Șablon ușor, N ≈ 5 N | 0,30 / 0,30 | 1,6 |
| Șablon inox 40 × 4 așezat, N ≈ 26 N | 0,40 / 0,25 | 1,8 |
| Șablon inox 40 × 4 așezat, N ≈ 26 N | 0,30 / 0,30 | **1,14** |

Când șablonul apasă mult, raportul tinde la μ_bandă / μ_șablon. La 50 × 90 prosopul cântărește doar ≈ 2,2 N, așa că greutatea șablonului domină complet.

**Regula de proiectare care rezultă:** μ bandă–frotir ≥ 2 × μ șablon–frotir, iar șablonul cât mai ușor. Trebuie aleasă o bandă cu fața de prindere (cauciucată sau texturată), nu PVC neted. Tipul benzii nu este specificat nicăieri în proiect.

### C3. Plierea cu aer: principiul este plauzibil, parametrii sunt necunoscuți

**Ce susține fezabilitatea.** Cu 32 de duze Ø1,5 pe bară la 4 bar abs, debitul calculat este ≈ 1.860 NL/min, iar impulsul jeturilor ≈ 16 N pe bară. Aripa W700 de 600 g/m² cântărește ≈ 2 N. Rezerva de impuls este de aproximativ 8 ori. Principiul (masă oprită, jeturi de jos spre interior, șabloane) este folosit industrial.

**Ce nu poate fi stabilit prin calcul:**

- **Distanța jet–textil este aproape zero.** În model, vârful țevii este la +12 mm față de bandă, deci la nivelul feței superioare a șablonului. Prosopul stă direct pe țeavă. Jetul la 23° lovește frotirul de la câțiva milimetri, aproape tangent. Nu este clar dacă ridică aripa ca pe un panou sau doar o umflă local și trece prin țesătură.
- **Aceeași țeavă servește două formate.** În varianta DUO, țeava este la ±202 mm. Asta înseamnă 38% din lățimea aripii (măsurat de la muchia de pliere) la W700 și 72% la W500. Nu poate fi o poziție optimă pentru ambele, deci reglajul X/Z va trebui refăcut la schimbarea lotului.
- **Impulsurile ON/OFF de 40/20 ms** sunt comparabile cu timpul de răspuns al unei electrovalve G1/2 obișnuite (20…50 ms). Bara de 0,36 L nici nu apucă să se umple. În 30 ms ajunge la ≈ 2,7 bar abs, conform propriului model de tranzitoriu din [CALCUL_AER.md](https://github.com/djpustiu2002/pliator-prosoape-diy/blob/main/proiect/LF-AIR20/aer/CALCUL_AER.md).
- **Alimentarea este subdimensionată față de duze.** Aria duzelor W700 este 56,5 mm². Racordul ID13 are un raport alimentare/duze de 2,35, iar ID10 doar 1,39. Regula practică cere ≥ 3…4, adică ID ≥ 16 mm și valva montată direct la mijlocul țevii.
- **Scamele** pot înfunda duzele Ø1,5, amortizoarele și fotocelulele. Nu există o soluție de curățare.

**Concluzie.** Plierea LF este riscul nr. 1 al întregului proiect și se poate califica doar pe banc.

### C4. Ritmul: arhitectura nu poate da 600–800 buc/h

Benzile LF sunt aceleași cu ramura A a lui F1, iar secvența admite un singur prosop în mașină. Când LF stă oprit pentru suflare, F1 stă și el. Nu există suprapunere între articole.

Calculul meu: ocupare exclusivă, a = 0,8 m/s², timpii de suflare și captură din proiect, F1 ≈ 1 s.

| Viteză bandă | W700 (LF+F1+F2) | W500 (LF+F1) |
|---|---:|---:|
| 12,8 m/min (limita NMRV040 i20 la 1.370 rot/min) | ≈ 130 buc/h | ≈ 160 buc/h |
| 20 m/min | ≈ 180 buc/h | ≈ 220 buc/h |
| 40 m/min | ≈ 260 buc/h | ≈ 330 buc/h |

Pentru 700 buc/h ciclul ar trebui să fie 5,1 s. Doar trecerea unui prosop de 1,4 m prin dreptul unui punct, la 40 m/min, durează 2,1 s. **Ținta este imposibilă fără lucru în paralel:** al doilea prosop în LF în timp ce primul este în F1/F2. Asta cere acționări separate pentru LF și F1-A, ceea ce contrazice decizia de „benzi comune”. Motoarele din montajul de referință (NMRV040 i20) limitează în plus viteza la ≈ 12,8 m/min.

**Decizie necesară înainte de proiectare:** fie acceptați ≈ 150…300 buc/h, fie reproiectați decuplarea LF/F1.

### C5. Gabaritul și formatele lungi nu respectă cerințele

- Lungimea modelului este **4.802 mm**, față de ținta de 3,5…3,7 m și maximul de 4 m ([ansamblu/README.md](https://github.com/djpustiu2002/pliator-prosoape-diy/blob/main/proiect/LF-AIR20/ansamblu/README.md)). Geometric, LF trebuie să fie ≥ lungimea prosopului (1,4…1,8 m). La aceasta se adaugă alimentarea, F1 și F2, deci 4 m nu încap fără ca LF și F1 să se suprapună funcțional.
- **900 × 1800 nu încape.** Măsurat în model, între obrajii LF sunt 860 mm (X270…1130), deci un prosop de 900 este mai lat decât masa. La 1800 de lungime, coada mai este încă sub șabloane în timpul plierii F1, ceea ce trage asimetric jumătatea A.

### C6. Ieșirea: pachetul rămâne pe tablă

Tabla 50 are panta 52/190, adică 15,3° (tan = 0,274). Frecarea statică frotir–inox este în mod obișnuit 0,3…0,5, deci după ce coada părăsește banda 34, pachetul **se oprește pe tablă**. Următorul pachet îl lovește. Nu există stivuitor și nici bandă de evacuare. Este nevoie de un transportor de ieșire acționat sau de o pantă ≥ 30°.

### C7. F2 (doar 70 × 140) are cea mai mică maturitate

- Pliul se formează prin inversarea lui 34 în timp ce geometria transportorului se schimbă: rola 35 trece prin pozițiile 47 → 104 → … → 49, iar 37 compensează tensiunea. Între timp, F1 trebuie să mai livreze încă 55…58 mm de material, sincronizat.
- Presoarele 31A, 31B și 32 sunt pasive, iar **arcurile, limitatoarele și forța de apăsare nu sunt dimensionate**. La 31A, unghiul de atac de 40° poate împinge tivul înapoi.
- Pentru jetul J40, debitul și forța nu sunt calculate deloc.
- Jocul minim brat–bandă 34 este **5,42 mm**. Pe un cadru sudat de 4,8 m, toleranțele de montaj, bătaia tamburilor, îmbinarea benzii și flexarea brațelor îl pot consuma ușor. Ar trebui mărit din proiect la ≥ 10 mm.

**Recomandare:** nu fabricați F2 în prima etapă. Cu 34 blocat în poziția 49, mașina pliază deja 50 × 90, iar 70 × 140 poate ieși temporar cu un singur pliu transversal.

### C8. Nu există un set de fabricație coerent

- Nu există un STEP unic al mașinii C380. Modelele LF sunt la Y770, iar integrarea este la Y650 ([LF-AIR20/README.md](https://github.com/djpustiu2002/pliator-prosoape-diy/blob/main/proiect/LF-AIR20/README.md)).
- DXF-urile și BOM-ul din `proiect/Atelier` sunt din revizia R36, deci depășite. Există riscul real să debitați după ele.
- Lipsesc: tipul benzilor, sistemul de tensionare și urmărire pentru fiecare bandă, schema electrică, lista I/O, modelele senzorilor și encoderelor, și dimensionarea sudurilor. Logica PLC există doar ca scripturi Python offline.
- Scanarea proprie de interferențe a proiectului semnalează încă suprapuneri de până la 111 mm³ între masa operatorului și receptoare ([Audit_integral.json](https://github.com/djpustiu2002/pliator-prosoape-diy/blob/main/proiect/LF-AIR20/ansamblu/Audit_integral.json)).

În 5 zile s-au produs peste 10 revizii (R35 → C380), iar fiecare a schimbat arhitectura. Înainte de orice debitare este nevoie de o revizie înghețată, cu un singur model și o singură listă de piese.

### C9. Siguranța (obligatorie înaintea oricărei probe cu energie)

Punctele periculoase sunt lama F1, caseta B acționată de SC32, rola 35 cu manivelă, zonele dintre tamburi și benzi, și energia reziduală din aer (eventualul tampon). Este nevoie de apărători fixe, de oprire de urgență care taie și descarcă aerul și de izolarea energiilor la intervenții. Nimic din acestea nu este proiectat.

---

## 4. Riscuri importante, dar nu blocante (P1)

| Risc | De ce contează | Ce propun |
|---|---|---|
| **Centrarea ±20 mm cu șabloane fixe** | La W700 aripile ies 218 / 258 mm, față de un panou median de 223 mm. Aripa lungă depășește muchia opusă cu ≈ 35 mm și se îndoaie sau se agață. | Ghidaje laterale ori marcaje la alimentare, cu țintă ±5…10 mm, sau detecția lățimii cu fotocelule. |
| **14 benzi înguste pe tamburul A comun** | Buclele au lungimi diferite (≈ 6,7 m central, ≈ 5,0 m lateral) și trec printr-o rolă de contraflexiune. Fără tensionare individuală, fiecare bandă alunecă diferit și deviază lateral. | Benzi elastice (PU) ori tensionare pe fiecare buclă, plus ghidare laterală. Trebuie specificate înainte de debitarea axelor. |
| **Fulii P26 alezate la Ø18 cu pană** | Rămân 3,2 mm de perete sub canal. Cuplul este mic (2…4 Nm), deci problema ține mai mult de prelucrare decât de rezistență. | Butuc mai mare sau bucșă conică (taper-lock). |
| **Consumul de aer** | Mediu mic (≈ 30…60 NL/min la 150…300 buc/h), dar vârful este ≈ 1.860 NL/min timp de 0,1…0,3 s. | Tampon local de 20…50 L, certificat, cu valva lângă bară. Un compresor de atelier ajunge. |
| **Umiditate și prosoape noi față de spălate** | μ și rigiditatea frotirului se schimbă mult. | Includeți ambele stări în probele de banc. |
| **Reglajul motorizat al șabloanelor** | Este complexitate în plus fără câștig la două formate. | Păstrați reglajul manual pe lot, cu opritoare fixe pentru cele două poziții. |

---

## 5. Părți cu șanse mari să funcționeze

| Subansamblu | De ce am încredere | Condiție |
|---|---|---|
| **Cadrul și masa LF cu benzi** | Construcție clasică din profile și tablă, fără mișcări critice. | Înghețarea cotelor după banc. |
| **Transportorul de alimentare 28 / R17** | Transportor simplu cu tambur de 199° de înfășurare și rezervă bună de tracțiune. | Verificarea motorului vechi la turație mică. |
| **F1, pliul transversal cu lamă** | Principiu dovedit (Jensen US5540647A), actuatoare standard (AirTAC SC32), ghidaje HIWIN HGR20 supradimensionate pentru caseta B. Rostul de 20,8…48,7 mm acoperă pachetul de 6 straturi. | Poziționarea prin encoder a mijlocului prosopului peste rost, plus o probă de sincronizare A/B. |
| **Acționările ca rezistență** | NMRV040 i20 dă 20 Nm, față de 2…4 Nm necesari (factor mare). Lagărele KFL004/005 sunt adecvate sarcinilor mici. | Viteza (vezi C4) trebuie aleasă după ritmul dorit. |
| **Distribuția aerului în bară** | Alimentarea mediană pe o țeavă Ø20 dă o distribuție uniformă pe lungime. Pierderea axială este neglijabilă față de restul circuitului. | Racord ≥ ID16 și valva la bară. |
| **Configurația 50 × 90 completă (LF + F1 + ieșire)** | Nu are inversare, indexare 35 sau J40. Este traseul cu cele mai puține necunoscute. | C1–C3 rezolvate pe banc, plus ieșirea acționată (C6). |

---

## 6. Ordinea pe care o recomand

**Etapa 0, banc LF (înainte de orice altă piesă).** O masă de ≈ 2,2 m cu 4…6 benzi, două țevi Ø20 cu găurile date de proiect (plus câteva țevi de rezervă cu altă geometrie), o valvă 3/2 G1/2 pe fiecare latură, un tampon și două șabloane interschimbabile (carbon sau aluminiu). Costul este mic față de mașină. Se măsoară:

- rata de pliere reușită pe 50 de cicluri pentru fiecare format, 500 și 600 g/m², uscat și după spălare;
- forța de extragere de sub șabloane, cu un dinamometru, comparată cu tracțiunea benzii (criteriu: raport ≥ 2);
- presiunea, durata impulsului și unghiul minim care pliază repetabil;
- comportarea la abaterea de ±10 / ±20 mm.

**Criteriu de trecere:** ≥ 95/100 de plieri acceptabile pe format. Dacă bancul nu trece, se schimbă principiul LF înainte de a cheltui bani pe restul.

**Etapa 1:** LF + F1 + transportor de ieșire acționat, pentru 50 × 90. Formatul 70 × 140 iese temporar cu un singur pliu transversal.

**Etapa 2:** F2 (inversare, 35, presoare cu arcuri dimensionate, J40), numai după ce etapa 1 merge stabil.

**În paralel cu etapa 0:** decizia de ritm (C4) și de lungime (C5), pentru că ele schimbă arhitectura acționărilor.

---

## 7. Limitele acestui audit

- Geometria provine dintr-un GLB fațetat al unei singure poziții statice (70 × 140, poziția 47). Nu am verificat fiecare DXF sau fiecare poziție a mecanismelor.
- Coeficienții de frecare folosiți (0,2…0,5) sunt intervale tipice, nu măsurători. Tocmai de aceea concluzia principală este că trebuie măsurați.
- Calculul de ritm este simplificat (accelerare și decelerare trapezoidală, timpi fixi estimați). Ordinul de mărime este însă sigur.
- Nu am evaluat costul, conformitatea CE sau instalația electrică, dincolo de semnalarea lipsei lor.
