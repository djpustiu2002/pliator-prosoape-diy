# C380-M · 19.12.2026 · după auditul din 18 decembrie

[Audit și decizii](proiect/LF-AIR20/AUDIT_C380.md) · [105 repere OEM](proiect/LF-AIR20/oem/README.md) · [Mese și secțiuni](proiect/LF-AIR20/mese/README.md) · [Transmisii și BOM](proiect/LF-AIR20/transmisii/README.md) · [Cicluri 50 × 90 și 70 × 140](proiect/LF-AIR20/ciclu/README.md)

[GLB cu mese](proiect/LF-AIR20/mese/Mese_C380.glb) · [Montaj de referință și STEP pe module](proiect/LF-AIR20/ansamblu/README.md) · [Presoare F2](proiect/LF-AIR20/aval/Simplificare.md) · [Șabloane](proiect/LF-AIR20/SABLOANE_REGLAJ.md)

**Studiu, fără aprobare de execuție sau achiziție.** Joc calculat flanșă–34 de 5,42 mm. Lungimea actuală este 4.802 mm. Transmisia externă A se studiază separat. Rămân de rezolvat compactarea, aderența, fixările, protecțiile și semnalele din scanarea integrală. Rezultatele sunt digitale.

# LF-AIR20 · transport comun și reglaje · 17.12.2026

**[Dosar activ](proiect/LF-AIR20/README.md)** · [Variante cu 2 și 4 țevi rotunde](proiect/LF-AIR20/COMPARATIE_VARIANTE.md) · [Compactare și PLC](proiect/LF-AIR20/COMPACT.md) · [Mișcare locală](proiect/LF-AIR20/Miscare.html) · [Audit](proiect/LF-AIR20/AUDIT_TEHNIC.md)

Pliere longitudinală pneumatică la oprire. Modele LF independente pentru 50 × 90 și 70 × 140 cm. Lungimea maximă solicitată de 1800 mm intră în studiul C380. Coada poate ieși în mers în ipoteza transportului controlat. F1 păstrează lama transversală. F1 și F2 alimentează sincron. Cutele strict estetice se înregistrează separat. Fără aprobare pentru execuție, achiziții sau probe sub presiune.

## Istoric

Toate direcțiile anterioare de mai jos se citesc în contextul reviziei lor. [Promptul de referință](proiect/LF-AIR20/../R39/PROMPT_CODEX_AUDIT_INDUSTRIAL.md) este completat de studiul noilor cerințe de compactare.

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
