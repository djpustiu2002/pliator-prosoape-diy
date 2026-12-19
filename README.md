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

# Pliator de prosoape DIY · R39-C · 16 decembrie 2026

**Etapa activă este [plierea longitudinală fără role presoare](proiect/R39/README.md).** Șase benzi centrale, două racorduri scurte, două lame portante și șabloane libere la ieșire. F1 și F2 rămân suspendate. Nu se debitează și nu se comandă piese după această revizie.

[Secțiuni interactive](proiect/R39/Sectiuni.html) · [GLB pentru 50 × 90](proiect/modules/LF39/LF39C_500_feed.glb) · [STEP comprimat](proiect/R39/R39C_LF_500_STEP.zip) · [Tracțiune](proiect/R39/tractiune/Schiuri.md) · [Service](proiect/R39/Service_Girbau.md) · [Pregătire atelier](proiect/R39/atelier/Atelier.md)

Prioritatea este măsurarea aderenței pe ambele mese, a frecării sub șabloane și a forței necesare susținerii cozii. La 50 × 90 cm rezerva calculată este mică. La ±20 mm abatere modelul nu atinge precizia cerută. Înregistrările de mai jos sunt istorice.

---

# Pliator de prosoape DIY · R38 · 15 decembrie 2026

**Etapa activă este exclusiv plierea longitudinală. F1 și F2 rămân suspendate.** Nu este o versiune pentru execuție. Nu folosiți listele de debitare din reviziile precedente pentru acest modul.

[Decizia și rezultatele](proiect/R38/README.md) · [Simulare HTML de descărcat](proiect/R38/Simulare_LF38.html) · [GLB 50 × 90](proiect/modules/LF38/LF38_500_feed.glb) · [STEP comprimat](proiect/R38/R38_LF_500_STEP.zip) · [Cote pe formate](proiect/R38/Retete.csv) · [Surse](proiect/R38/Surse_LF.md) · [Riscuri](proiect/R38/Riscuri.md)

Două poziții manuale ale rampelor la 33 mm distanță, lame pregătite înainte de alimentare și ghidaje reglabile. Cele patru formate au fost studiate în secțiune. Rămân de rezolvat centrarea robustă la ±20 mm, păstrarea tivului, rigiditatea și eliberarea după cele două mișcări. Rezultatele sunt digitale. [Metoda și limitele](proiect/R38/Metoda.md)

[Arhiva R37 A1](proiect/R37/Prim_exemplar/README.md) separă configurația simplificată de vechiul studiu cu F2. Nu se construiește un banc separat.

---

## Istoric R36 · instrucțiuni depășite

### Pliator de prosoape DIY · R36

**14 decembrie 2026 · Prototip digital în verificare. Debitarea de serie și probele motorizate sunt blocate.**

[Audit tehnic și decizii](proiect/docs/R36_Audit.md) · [Stare](STATUS.md) · [Ghid pentru analiza independentă](CONTINUARE_AI.md) · [Auditul primit](AUDIT_R35_PENTRU_R36_2026-12-14.md)

| Poziția utilajului | Ansamblu GLB | Detaliu |
|---|---|---|
| Alimentare cu lame retrase | [Intrare](proiect/Ansamblu/Utilaj_Intrare.glb) | [Poziția șabloanelor](proiect/modules/Longitudinal/LF_500_intrare.glb) |
| 50 × 90 cm, un pliu transversal | [Mâini](proiect/Ansamblu/Utilaj_Maini.glb) | [Rampe și bandă centrală](proiect/modules/Longitudinal/LF_500_feed.glb) |
| Recepție +Y după F1 | [Preluare la 32](proiect/Ansamblu/Utilaj_Pliere.glb) | [Lama din stânga](proiect/modules/Longitudinal/LF_1000_left.glb) |
| Piscină, pachet gros, după inversare | [Presor 31](proiect/Ansamblu/Utilaj_Piscina.glb) | [Secțiune prin F2](proiect/docs/R36_F2_piscina.svg) |
| Evacuarea comună 50 | [Evacuare](proiect/Ansamblu/Utilaj_Evacuare.glb) | [Vederi de montaj](proiect/Ansamblu/Etape/) |

**STEP complet** în poziția 50 × 90. Descarcă [volumul 001](proiect/Ansamblu/R36_Ansamblu_J40.7z.001) și [volumul 002](proiect/Ansamblu/R36_Ansamblu_J40.7z.002) în același director, deschide 001 cu 7-Zip. [Control volumetric](proiect/docs/R36_STEP.json). Ansamblul este fațetat, în mm.

[Lista activă de atelier](proiect/Atelier/BOM_R36.csv) · [117 DXF](proiect/Atelier/DXF/) · [184 STEP de reper](proiect/Atelier/STEP/) · [Componente](proiect/Atelier/R36_Comercial.csv) · [Fixări](proiect/Atelier/R36_Imbinari.csv) · [Audit 5 versus 3 mm](proiect/docs/R36_Tabla.csv) · [Dosar și regenerare](proiect/README.md)

La prosoapele mari, 34 preia spre spate, inversează o singură dată cu jetul 40 și continuă spre 50. Următoarea verificare critică este controlul materialului la coborârea rolei 35. Datele R35 și mai vechi sunt referințe istorice dacă diferă de R36.
