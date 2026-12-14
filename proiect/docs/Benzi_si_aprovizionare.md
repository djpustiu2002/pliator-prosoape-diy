# Benzi și componente cumpărate

## Benzi de proces

| Modul | Bucăți | Lățime, mm | Lungime geometrică neutră, mm | Observație |
|---|---:|---:|---:|---|
| 28 · Alimentare înclinată | 10 | 95 | ≈1.242 | Patru role, inclusiv rolă de contraînfășurare. |
| 29 · Longitudinală | 2 | 180 | 6.198,08 | La interax nominal. Domeniul verificat de reglaj al tamburului de ieșire este −6…+1 mm. |
| 29 · Rampe | 2 | 100 | 5.043,37 | R36, 5.037,37…5.049,37. Determină lungimea liberă după alungirea benzii alese. |
| 19 · F1A inferior | 5 | 80 | 1.365,89 | Cinci role, inclusiv rolă de contraînfășurare. |
| 20 · F1B inferior | 5 | 80 | 2.977,56 | Cinci role. Ramura activă s-a prelungit 170 mm. |
| 21 · F1A presor | 5 | 60 | 530,12 | Două role, cursă verticală între −6 și +10 mm. |
| 22 · F1B presor | 5 | 60 | 1.405,28 | Trei role, reglaj vertical comun 0–16 mm. |
| 31 · Preluare spre evacuare inclusiv după J40 | 5 | 60 | 1.348,15 | Cinci role, rola 31.5 pivotantă și compensator local. |
| 32 · Primire +Y înainte de inversare | 5 | 60 | 1.539,32 | Patru role, rola de intrare 32.1 pivotantă și compensator local. |
| 34 · Transportor reversibil | 5 | 80 | 3.627,37 | Șapte role. Excursia verticală calculată a compensatorului 37 este 5,34 mm. |

Acestea sunt lungimi măsurate la fibra neutră pe traseul de lucru din CAD. Înainte de comandă se stabilește lungimea neîntinsă după banda aleasă, pretensionare și măsurarea utilajului asamblat. Se verifică diametrele minime de înfășurare și de contraînfășurare, îmbinarea fără muchie și alunecarea pe prosop. Verifică centrarea fiecărei benzi. La rampele R36 axul posterior se reglează ±3 mm pe direcția mesei. [Date LF](../modules/Longitudinal/LF_Interfete_si_retete.json) · [Calcul F1](../modules/F1/Audit_geometric.json) · [Presoare F2](R35_Pivoti_coaxiali.md) · [Audit extensie 34](../modules/Transport34/R31_Audit_extensie_34.json)

## Repere comerciale și interfețe

| Reper | Tip și interfață în CAD |
|---|---|
| Lagăre de transport | 8 × SKF FYTB 20 TF la alimentare, 56 × KFL004 la LF, F1 și F2, 12 × 61802 în rolele rampelor R36, 16 × KFL005 pe 34 inclusiv cei doi pivoți ai axei 36. [Detaliere](../modules/Catalog/Lagare_R35.csv) |
| Motor 28 | BESEL/Cantoni 2SIEK 80-8B2, IM B14/2, 0,25 kW. Față de prindere Ø80, 4×M6 pe cerc Ø100, arbore Ø19. Fulii nominale Ø50/150 și suprafață de 28. |
| Antrenare 29 | NMRV040 i20 PAM63B14, ieșire Ø18. Fulii nominale Ø50 / Ø56, lățime 28. Codurile și desenul de ofertă se confirmă înainte de montare. |
| Motoare F1 și M34 | Familia Motovario NMRV040 cu interfețele fixate în documentația de modul. Dimensiunea flanșei, traseul cablului, viteza și puterea se confirmă separat pentru fiecare arbore. |
| Cilindri F1 | AirTAC SC32×50, Universal Joint F-M10X125U, Ø10 la bolțul tijei; prinderea posterioară în furcă. |
| Cilindru 35 | R27, 1 × AirTAC SC50X75SCB, F-M16X150U la tijă, Ø16 la capul sferic și Ø14 la furca din spate. |
| Opritoare 35 | Două șuruburi reglabile M12×1,75 cu contrapiulițe și blocurile prelucrate R27. |
| Cilindri LF | Candidat SMC MY1B25-400Z. Cursa geometrică maximă 361,33. Opritoarele, ghidarea și sincronizarea sunt componente distincte. |
| Ghidaje LF/F1 | HIWIN HGW15CC/HGR15R la lame LF și HGW20CC/HGR20R la glisarea F1 B. Șinele B se taie la 840 mm, pas 60 mm, cu 30 mm de la capete la centrele găurilor. |
| Senzori 28 | Omron E3Z‑T81 2M, capete fotoelectrice în golul central. Encoder Omron E6B2‑CWZ5B 600P/R, cuplaj E69‑C06B. |

Carcasele turnate, motorul și racordurile au anvelope CAD pentru verificarea I/O mecanic. Folosește desenul configurației de comandă pentru validarea finală a fețelor, arborilor, cablurilor și accesului la scule. [Alimentare și montaj motor](../modules/Alimentare/R17_Alimentare_atelier.md) · [M34](../modules/Transport34/M34_Montaj.md) · [Pneumatică](Montaj_pneumatic.md)
