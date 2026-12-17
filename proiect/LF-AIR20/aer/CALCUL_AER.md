# LF-AIR20 · Debit, alimentare și impulsuri

**Studiu numeric. Nicio presiune de lucru, gaură, piesă comercială sau probă sub presiune nu este autorizată.** Rezultatele sunt estimări calculate din ipoteze. Valorile absolute folosite pentru comparație nu provin dintr-o calificare mecanică.

**Rezultatul principal.** În cazul W700 cu țeavă Ø20, alimentarea centrală reduce pierderea axială estimată de la 22,31 la 2,67 mbar. În același scenariu, traseul scurt cu racord de trecere 10 mm ar pierde aproximativ 694 mbar. Depășește singur bugetul ipotetic de 500 mbar al ansamblului valvă–flexibil–racord. Păstrăm alimentarea mediană. Înainte de a decide diametrul barei, trebuie măsurată restricția acestui traseu și verificat gabaritul alternativelor. Creșterea presiunii nu este propusă ca remediu.

## Reproducere

Din rădăcina depozitului, cu Python 3.10+ fără dependențe externe, prima comandă regenerează cele patru CSV, a doua recalculează fără scriere și compară integral datele.

```powershell
python proiect/LF-AIR20/aer/calcul_aer.py
python proiect/LF-AIR20/aer/calcul_aer.py --check
```

[Cod](calcul_aer.py) · [Distribuție pe ramuri](distributie.csv) · [Alimentare și Cv](alimentare.csv) · [Impulsuri](impulsuri.csv) · [Ciclul de control](ciclu_control.csv) · [Schemă](SCHEMA_PNEUMATICA.md)

CSV folosesc virgula ca separator și punctul zecimal. Precizia fișierului servește regresiei numerice. Presiunile absolute sunt în Pa în ecuații și bar abs în seriile de timp. Diferențele de presiune sunt în mbar. L20 desemnează litri de aer uscat la 293,15 K și 101 325 Pa. Pentru aceeași presiune de referință, L la 0 °C = L20 × 273,15/293,15. Pentru FAD se cer condițiile reale de aspirație și datele compresorului la presiunea de refulare calificată.

## Ipotezele de studiu

| Format | Lungime prosop | Tub modelat | Domeniu axial al ieșirilor virtuale față de mijloc | Număr total | Arie geometrică totală |
|---|---:|---:|---:|---:|---:|
| W500 | 900 mm | 1080 mm | ±490 mm | 22 | 38,88 mm² |
| W700 | 1400 mm | 1580 mm | ±740 mm | 32 | 56,55 mm² |

Aceste geometrii virtuale presupun ieșiri echidistante echivalente Ø1,5, fără ieșire pe axa racordului. Axa fiecărui jet este orientată spre centru, ușor în sus. Calculul masic nu stabilește unghiul sau captarea textilului. Primele și ultimele jeturi se află cu 40 mm dincolo de capetele unui articol nominal centrat. Aerul respectiv intră în consum, eficacitatea sa rămâne necunoscută. Am inclus întregul tub în volumul pneumatic, fără a scădea intruziunea capacelor sau racordului. Ø exterior 20/22/25 mm și perete 1,5 mm dau diametre interioare 17/19/22 mm.

Seria separată din [auditul R39, §C](../../R39/AUDIT_SURSE_INDUSTRIALE_2026-12-16.md) folosește 36 ieșiri virtuale în celule egale pe 900/1400 mm, cu diametre echivalente 1/1,5/2 mm. Pentru 1400 mm, Ø20, alimentare mediană, rezultă 931/2094/3718 L20/min pe o singură bară. Această serie reproduce sensibilitatea ariei. Nu definește geometria CAD.

## 1. Distribuția axială

Aer ideal, R = 287,05 J/(kg·K), γ = 1,4, T = 293,15 K. Referința numerică din audit este p₀ = 4 bar **absolut** local la intrare în bară, Cd = 0,70 și descărcare la atmosferă. Modelul ia presiunea locală drept presiune totală în calculul fiecărei ieșiri. Relația izentropică limitează debitul la cazul sonic. [NASA Glenn, Mass Flow Choking, ecuațiile 10 și 19](https://www.nasa.gov/aeronautics/aeronautics-stem/bga/mass-flow-choking/).

```text
r* = (2/(γ+1))^(γ/(γ−1)) ≈ 0,5283
r  = max(p_aval/p_amonte, r*)
ṁ  = Cd A p_amonte √{ [2γ / ((γ−1)RT)] [r^(2/γ) − r^((γ+1)/γ)] }
ṁ  = 0 dacă p_aval ≥ p_amonte
p_i² = p_(i−1)² − f (ΔL_i / Di) RT (ṁ_axial,i / A_tub)²
```

Ultima relație integrează frecarea Darcy la temperatură constantă pe fiecare segment. Folosim f = 0,025 ipotetic. În fiecare iterație, debitul axial este suma debitelor încă de evacuat până la capătul închis. Recalculăm fiecare ieșire la noua presiune, până la o variație maximă sub 10⁻¹³ kg/s. Alimentarea mediană rezolvă separat cele două jumătăți A/B. Alimentarea unilaterală păstrează aceleași poziții fizice ale ieșirilor și aceeași presiune la intrare. Δp se referă la ultima ieșire. Indicatorul de uniformitate este max |Qᵢ / Q_mediu − 1| în procente.

| Format | Ø ext. mm | Volum bară L | Q central L20/min | Δp central mbar | Δp unilateral mbar | Abatere centrală % |
|---|---:|---:|---:|---:|---:|---:|
| W500 | 20 | 0,245 | 1280 | 0,85 | 7,30 | 0,013 |
| W500 | 22 | 0,306 | 1280 | 0,49 | 4,19 | 0,008 |
| W500 | 25 | 0,411 | 1280 | 0,23 | 2,02 | 0,004 |
| W700 | 20 | 0,359 | 1861 | 2,67 | 22,31 | 0,044 |
| W700 | 22 | 0,448 | 1862 | 1,53 | 12,83 | 0,025 |
| W700 | 25 | 0,601 | 1862 | 0,74 | 6,18 | 0,012 |

La W700 Ø20, presiunea dinamică axială maximă ρv²/2 este 7,12 mbar central și 28,28 mbar unilateral. Recuperarea statică prin decelerare ar putea chiar schimba sensul gradientului. Modelul omite această recuperare, turbulența la ramificație, aspirația aerului ambiental, contrapresiunea textilului și variația Cd. Abaterile foarte mici indică numai efectul frecării. O singură ieșire extremă cu aria efectivă înjumătățită dă **49,2%** abatere W700 Ø20. Presiunea de linie singură nu detectează calitatea distribuției.

## 2. Racord, furtun și electrovalvă

Pentru comparație se pornește de la debitul tuturor ieșirilor la p₀ uniform, puțin mai mare decât cel calculat cu frecare. Considerăm virtual 0,50 bar disponibili de la intrarea valvei până la bară. Traseul de după valvă are flexibil ID13 mm lung de 0,20 m, pierderi locale ΣK = 2 în afara racordului și racord cu Cd = 0,70. Aceste pierderi definesc aproximativ o singură restricție. Se rezolvă ecuația debitului pentru p₂ necesar la ieșirea valvei.

```text
(CdA)_echiv = 1 / √[(f L/D + ΣK)/A_flex² + 1/(Cd A_racord)²]
x = min(0,5, 1 − p₂ / p₁)
Q_std [L/min] = 6950 Cv p₁ [bar abs] (1 − 2x/3) √(x/T)
```

Ecuația empirică pentru aer este din [Swagelok MS-06-84, pp. 3 și 5](https://www.chicago.swagelok.com/hubfs/Valve%20Sizing.pdf?hsLang=en#page=3). Modelul aproximează std L ≈ L20. Verifică separat temperatura și presiunea de referință ale furnizorului. Pragul simplificat x = 0,5 este propriu acestei relații de valvă. Când p₂ necesar depășește p₁, nicio valoare Cv nu acoperă bugetul. Diametrul nominal de filet nu dă secțiunea liberă.

| ID racord mm | CdA echiv. mm² | Δp aval W500 mbar | Cv staționar W500 | Δp aval W700 mbar | Cv staționar W700 |
|---|---:|---:|---:|---:|---:|
| 10 | 46,31 | 326 | 3,66 | 694 | imposibil în buget |
| 13 | 63,10 | 175 | 2,74 | 372 | 6,15 |
| 16 | 73,36 | 129 | 2,58 | 274 | 4,71 |

În amonte de valvă se adaugă un traseu ipotetic de 1 m cu ΣK = 2. Din relația Darcy în p², incluzând ΣK lângă fL/D, rezultă pentru W700 încă 869/282/114 mbar la ID10/13/16 mm. Aceste valori presupun p₁ menținut la valvă. Verifică în plus căderea la vârful de umplere prin filtru, regulator, debitmetru, distribuitor comun, dispozitivul de evacuare de siguranță și rețeaua partajată. Cere curbele reale de debit și timpii de deschidere/închidere pentru fiecare sens P→A și A→R, inclusiv amortizorul. Un Cv de menținere nu garantează formarea unui jet într-un ON scurt.

## 3. Regim tranzitoriu și consum

Pentru fiecare bară integrăm un volum izoterm concentrat egal cu tubul plus flexibilul aval, inițial la atmosferă. Presiunea de alimentare la valvă rămâne ideal constantă la p₀ + 0,50 bar. Cv = 4 pe ambele sensuri este o ipoteză independentă pentru comparație. La ON, debitul prin valvă și restricție este egal, cu presiunea intermediară rezolvată prin bisecție. La OFF, modelul 3/2 evacuează și prin valvă. Duzele descarcă în ambele stări.

```text
dp/dt = RT (ṁ_intrare − ṁ_duze − ṁ_evacuare) / V
Consum articol = ∫(ṁ_intrare,S + ṁ_intrare,D) dt / ρ_referință
```

Folosim 501 puncte de interpolare în presiune și integrare Euler la 0,05 ms. Comparăm consumul cu pasul de 0,1 ms, verificăm bilanțul de masă și limităm evacuarea ultimului pas la masa disponibilă peste atmosferă. Tabelul presupune două ferestre egale de câte 300 ms, succesive, cu 100 ms de observare după fiecare. Valorile 30/30 ms au doar rol comparativ, documentate la [Foltex FlexFold AT230, DFF17401444, mai 2017, p. 25 tipărită](https://www.acjsystems.com/images/pdf/docs/manuales/FOLTEX_Manual_Flexfold_AT230.pdf#page=26). Varianta 30/15 izolează efectul duratei OFF.

| Ø20, ID racord 10 | ON/OFF ms | ON cumulat/aripă ms | Jet L20/aripă | Evacuare prin valvă L20/aripă | Consum L20/articol |
|---|---:|---:|---:|---:|---:|
| W500 | continuu | 300 | 6,46 | 0,49 | 13,91 |
| W500 | 30/30 | 150 | 3,21 | 2,01 | 10,44 |
| W500 | 30/15 | 210 | 4,64 | 2,38 | 14,04 |
| W700 | continuu | 300 | 8,35 | 0,51 | 17,72 |
| W700 | 30/30 | 150 | 3,80 | 1,66 | 10,92 |
| W700 | 30/15 | 210 | 5,56 | 2,00 | 15,12 |

La W500, 30/15 consumă chiar mai mult decât continuu în acest model. La W700 primul ON de 30 ms atinge doar 2,72/2,49/2,20 bar abs pentru Ø20/22/25 față de 4 bar abs în calculul staționar de referință. Volumul mai mare încetinește umplerea. Presiunea uniformă instantanee este o simplificare. La 343 m/s, o undă parcurge cei 740 mm până la ultima ieșire în circa 2,2 ms. Întârzierile valvei, răcirea și oscilațiile longitudinale nu sunt simulate.

Separat, [datele de regresie ale controlului](../control/secventa.py) au ON/OFF 40/20 ms și ferestre S/D 160/220 ms, urmate de 150/80 ms. Obținem 120/160 ms de comandă activă și 9,07/9,98 L20 pe articol W500/W700 pentru Ø20, racord ID10. Pentru spațiul rezervat în CAD, varianta Ø20 cu trecere ID13, rezultă 10,07 / 11,71 L20. Scriptul citește timpii din modelul de control. Modificarea lor cere refacerea verificărilor și a tabelelor. Cazurile 300 ms din comparație sunt independente de validarea rețetelor controlerului.

## 4. Compresor și tampon

Scenariu de comparație la 10 articole/min, fără alți consumatori sau scurgeri. Pentru W700 Ø20 ID10, 30/30, rezultă 109 L20/min mediu și un vârf de umplere de 2196 L20/min. La o fracție disponibilă de funcționare 0,75, echivalentul minim pe durata de încărcare este 146 L20/min. În cazul continuu acesta devine 236 L20/min. Aceste rezultate depind de alimentarea idealizată și nu dovedesc plierea. La dimensionarea finală se adaugă cererile simultane, pierderile și capacitatea de refacere între articole, apoi se verifică FAD și regimul permis de producător.

Pentru un eveniment de două aripi fără aport din rețea, aproximația izotermă dă V_tampon = consum_articol × p_atm / Δp_tampon. La o variație virtuală de 0,25 bar rezultă 44,25 L pentru W700 30/30 și 71,81 L continuu. Dacă există aport în timpul suflării, integrează deficitul maxim cumulat dintre consum și aport. Verifică și timpul de refacere, egal cu deficitul de aer liber împărțit la debitul net disponibil între articole. [DOE, Improving Compressed Air System Performance, ediția 3, fișa 6, p. 43](https://www.energy.gov/sites/prod/files/2016/03/f30/Improving%20Compressed%20Air%20Sourcebook%20version%203.pdf#page=48).

Aceste volume nu includ răcirea rapidă ori rezerva necesară regulatorului. Modelul de tampon este separat de simularea cu p₁ menținut. **Necesitatea unui tampon rămâne deschisă.** Verifică mai întâi sursa existentă și traseul scurt. Dacă deficitul persistă, analizează un recipient certificat, protejat și golibil separat conform [schemei](SCHEMA_PNEUMATICA.md).

## 5. Confirmări înainte de decizie

- Înainte de energizare specialistul califică sistemul sub presiune, protecțiile și procedura de încercare. Nicio probă fizică nu a fost făcută aici.
- Pe stand calificat, sincronizează comanda, starea valvei, PT0, PTi, PT−, PT+, debitul și filmarea. Compară fără material și pe frotir 500–600 g/m², uscat și cu umiditate măsurată, la ambele formate și cu tivurile reale. Include barele inactive.
- Măsoară debitul sau impulsul de forță în puncte repetabile la mijloc, sferturi și extremități. Folosește aceeași fereastră de integrare și raportează separat timpii de creștere și stingere. Pragul exploratoriu de ±10% din audit trebuie corelat cu prinderea aripii, menținerea primului pliu la al doilea jet și repetabilitatea pachetului.
- Înregistrează consumul integral pe articol, refacerea după serii, zgomotul, condensul, scamele, scăpările și semnele de oboseală. Compară pierderile și gabaritul înainte de trecerea la alte secțiuni. Nicio configurație nu este declarată aptă pe baza calculului.
