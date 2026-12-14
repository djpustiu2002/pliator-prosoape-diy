# Continuare și verificare independentă · R36

**Audit independent nou pentru R37:** [AUDIT_R36_PENTRU_R37_2026-12-14.md](AUDIT_R36_PENTRU_R37_2026-12-14.md). Citește și compară variantele înainte de modificarea mecanicii; documentul conține priorități P0/P1 și probe de acceptare.

Citește [auditul primit](AUDIT_R35_PENTRU_R36_2026-12-14.md), [răspunsul tehnic cu limite](proiect/docs/R36_Audit.md), [registrele](proiect/Atelier/) și [rezultatele controlului](proiect/docs/R36_Control.md). Revizia de comparație este 516c2b51. Folosește numai BOM_R36 pentru configurația curentă. R35 se păstrează pentru trasabilitate. X700 este centrul, +Y este direcția spre spate, Z vertical. SCAD și STEP sunt în mm, GLB în metri.

## Întrebări pentru următoarea revizie

1. Recalculează preluarea la 500 mm cu șablon, compresie, alunecare laterală, rotație și cusătură. Se pot coborî aripile fără să pierdem cursa lamelor și spațiul de retur? Este necesară o centrare mai strictă?
2. Păstrează F1 cu lamă. La 50 × 90, evacuare directă. La 70 × 140, 90 × 180 și 100 × 200, preluare +Y, o singură inversare −Y cu J40 și evacuare 50. Verifică dacă indexarea 47 → 49 schimbă punctul de pliere și dacă 32 pierde tracțiunea prea devreme. Compară cu o geometrie 48 reproiectată. Separă cotele din brevet de ipotezele CAD.
3. Verifică în mod independent compensarea 37, arcurile, sincronizarea vitezelor și cedarea reală F1. Calculează debitul jetului cu datele electrovalvei și ale rețelei reale. Nu deduce debitul din numărul de orificii.
4. Dimensionează din reacțiuni reale o casetă 34 din tablă de 3 mm cu rame locale la lagăre și motor. Controlează gabaritul de montaj, răsucirea, oboseala, dilatarea axială și demontarea. Păstrează minimum 10 mm între tambur și lagărele exterioare.
5. Închide registrul comercial, prinderile, protecțiile și validarea pe banc înainte de eliberare. Notează pentru fiecare constatare fișierul, măsurătoarea, ipoteza și proba de confirmare.

[Reproducerea verificărilor](proiect/README.md). Accesul la repository este separat de accesul aplicațiilor terțe. Nu include secrete sau acreditări în fișiere.
