# Direcție activă Codex · LF-AIR20 · 16.12.2026

**Decizia utilizatorului:** înlocuiește lamele longitudinale R39-C cu patru profile pătrate 20×20 mm fixe, alimentate pneumatic la mijloc, perechi pentru W500/W700, benzi fixe pe toată lățimea utilă și șabloane reglabile. Jeturi secvențiale; profile fără ridicare. 

**[Prompt de execuție actualizat](proiect/R39/PROMPT_CODEX_AUDIT_INDUSTRIAL.md)** · **[Audit consolidat actualizat, inclusiv toate sursele industriale](proiect/R39/AUDIT_SURSE_INDUSTRIALE_2026-12-16.md)** · [Audit funcțional](AUDIT_FUNCTIONAL_MECANIC_R39_C_2026-12-16.md).

CAD existent R39-C rămâne referință istorică. Proiectează o revizie nouă, verifică P0: profil inactiv, distribuția benzilor/rosturi, tracțiune și debit uniform al profilelor, siguranță pneumatică. F1/F2 rămân suspendate până la calificarea LF. Nu se comandă sau debitează piese pe baza studiului. Înregistrările de mai jos sunt istorice și nu prevalează asupra acestei decizii.

---

# Continuare și verificare independentă · R39-C · 16 decembrie 2026

**Etapa activă este [plierea longitudinală fără role presoare](proiect/R39/README.md).** Șase benzi centrale, două racorduri scurte, două lame portante și șabloane libere la ieșire. F1 și F2 rămân suspendate. Nu se debitează și nu se comandă piese după această revizie.

[Secțiuni interactive](proiect/R39/Sectiuni.html) · [GLB pentru 50 × 90](proiect/modules/LF39/LF39C_500_feed.glb) · [STEP comprimat](proiect/R39/R39C_LF_500_STEP.zip) · [Tracțiune](proiect/R39/tractiune/Schiuri.md) · [Service](proiect/R39/Service_Girbau.md) · [Pregătire atelier](proiect/R39/atelier/Atelier.md)

Prioritatea este măsurarea aderenței pe ambele mese, a frecării sub șabloane și a forței necesare susținerii cozii. La 50 × 90 cm rezerva calculată este mică. La ±20 mm abatere modelul nu atinge precizia cerută. Înregistrările de mai jos sunt istorice.

---

# Continuare și verificare independentă · R38 · 15 decembrie 2026

**Audit independent R38 pentru R39 — prioritate P0:** [lame portante, transfer pasiv, depunere prin avans și revenire liberă](AUDIT_R38_PENTRU_R39_2026-12-15.md). Evaluați această variantă înainte de continuarea proiectării LF; R38 rămâne referință, nu eliberare la fabricație.

**Etapa activă este exclusiv plierea longitudinală. F1 și F2 rămân suspendate.** Nu este o versiune pentru execuție. Nu folosiți listele de debitare din reviziile precedente pentru acest modul.

[Decizia și rezultatele](proiect/R38/README.md) · [Simulare HTML de descărcat](proiect/R38/Simulare_LF38.html) · [GLB 50 × 90](proiect/modules/LF38/LF38_500_feed.glb) · [STEP comprimat](proiect/R38/R38_LF_500_STEP.zip) · [Cote pe formate](proiect/R38/Retete.csv) · [Surse](proiect/R38/Surse_LF.md) · [Riscuri](proiect/R38/Riscuri.md)

Două poziții manuale ale rampelor la 33 mm distanță, lame pregătite înainte de alimentare și ghidaje reglabile. Cele patru formate au fost studiate în secțiune. Rămân de rezolvat centrarea robustă la ±20 mm, păstrarea tivului, rigiditatea și eliberarea după cele două mișcări. Rezultatele sunt digitale. [Metoda și limitele](proiect/R38/Metoda.md)

[Arhiva R37 A1](proiect/R37/Prim_exemplar/README.md) separă configurația simplificată de vechiul studiu cu F2. Nu se construiește un banc separat.

---

## Istoric R36 · instrucțiuni depășite

### Continuare și verificare independentă · R36

**Audit independent nou pentru R37:** [AUDIT_R36_PENTRU_R37_2026-12-14.md](AUDIT_R36_PENTRU_R37_2026-12-14.md). Citește și compară variantele înainte de modificarea mecanicii; documentul conține priorități P0/P1 și probe de acceptare.

Citește [auditul primit](AUDIT_R35_PENTRU_R36_2026-12-14.md), [răspunsul tehnic cu limite](proiect/docs/R36_Audit.md), [registrele](proiect/Atelier/) și [rezultatele controlului](proiect/docs/R36_Control.md). Revizia de comparație este 516c2b51. Folosește numai BOM_R36 pentru configurația curentă. R35 se păstrează pentru trasabilitate. X700 este centrul, +Y este direcția spre spate, Z vertical. SCAD și STEP sunt în mm, GLB în metri.

## Întrebări pentru următoarea revizie

1. Recalculează preluarea la 500 mm cu șablon, compresie, alunecare laterală, rotație și cusătură. Se pot coborî aripile fără să pierdem cursa lamelor și spațiul de retur? Este necesară o centrare mai strictă?
2. Păstrează F1 cu lamă. La 50 × 90, evacuare directă. La 70 × 140, 90 × 180 și 100 × 200, preluare +Y, o singură inversare −Y cu J40 și evacuare 50. Verifică dacă indexarea 47 → 49 schimbă punctul de pliere și dacă 32 pierde tracțiunea prea devreme. Compară cu o geometrie 48 reproiectată. Separă cotele din brevet de ipotezele CAD.
3. Verifică în mod independent compensarea 37, arcurile, sincronizarea vitezelor și cedarea reală F1. Calculează debitul jetului cu datele electrovalvei și ale rețelei reale. Nu deduce debitul din numărul de orificii.
4. Dimensionează din reacțiuni reale o casetă 34 din tablă de 3 mm cu rame locale la lagăre și motor. Controlează gabaritul de montaj, răsucirea, oboseala, dilatarea axială și demontarea. Păstrează minimum 10 mm între tambur și lagărele exterioare.
5. Închide registrul comercial, prinderile, protecțiile și validarea pe banc înainte de eliberare. Notează pentru fiecare constatare fișierul, măsurătoarea, ipoteza și proba de confirmare.

[Reproducerea verificărilor](proiect/README.md). Accesul la repository este separat de accesul aplicațiilor terțe. Nu include secrete sau acreditări în fișiere.
