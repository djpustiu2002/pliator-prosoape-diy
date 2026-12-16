# R39-C · Pliere longitudinală fără role presoare

> **Actualizare decizie 16.12.2026:** R39-C rămâne baza CAD istorică; următoarea revizie se proiectează LF-AIR20, cu 4 profile fixe 20×20 mm alimentate la mijloc, fără lame longitudinale. Urmează [promptul actualizat](PROMPT_CODEX_AUDIT_INDUSTRIAL.md) și [decizia activă din auditul consolidat](AUDIT_SURSE_INDUSTRIALE_2026-12-16.md). Restul acestui README descrie numai geometria veche deja existentă, nu arhitectura nouă.

> **Pornire Codex:** [Prompt executabil pentru audit și dezvoltare](PROMPT_CODEX_AUDIT_INDUSTRIAL.md). Citește integral promptul și auditul asociat înainte de lucru.

> **Referință pentru Codex:** [Audit consolidat surse industriale, brevete, manuale și CAD – 16.12.2026](AUDIT_SURSE_INDUSTRIALE_2026-12-16.md). Cercetare externă; nu autorizează fabricația și nu schimbă deciziile R39-C.

**Studiu de prim exemplar, 16 decembrie 2026. Nu este eliberat pentru fabricație.** Înlocuiește configurațiile B și B2. F1 și F2 rămân suspendate. Obiectivul imediat este să transportăm frotirul pe lame, să depunem cele două margini și să eliberăm pachetul fără a-l trage înapoi.

[Secțiuni interactive](Sectiuni.html) · [Simulare 2D](cadere/Monitor.html) · [STEP fațetat, arhivă](R39C_LF_500_STEP.zip) · [Pregătirea fabricației](atelier/Atelier.md) · [Surse CAD](../modules/LF39/LF_29.scad)

| Format | Alimentare 3D | Deschidere la h = 5 mm | Cursa unei lame | μ minim comun de studiu |
|---|---|---:|---:|---:|
| 50 × 90 cm | [GLB](../modules/LF39/LF39C_500_feed.glb) | 156,67 | 188,67 | 0,615 |
| 70 × 140 cm | [GLB](../modules/LF39/LF39C_700_feed.glb) | 223,33 | 255,33 | 0,574 |
| 90 × 180 cm | [GLB](../modules/LF39/LF39C_900_feed.glb) | 290,00 | 322,00 | 0,561 |
| 100 × 200 cm | [GLB](../modules/LF39/LF39C_1000_feed.glb) | 323,33 | 355,33 | 0,550 |

La 50 × 90 puteți compara pozițiile [stânga avansată](../modules/LF39/LF39C_500_left.glb) și [dreapta avansată](../modules/LF39/LF39C_500_right.glb). GLB și STEP reprezintă LF, cu interfețele lui. Nu includ restul mașinii, textilul sau role centrale de apăsare.

## Decizie

1. **Preluare.** Alimentatorul R17 are benzi proprii. În LF sunt șase benzi de 51 mm pe tamburi comuni. Cele două margini urcă prin racorduri scurte de 240 mm direct pe lame. Nu mai mutăm benzi laterale și nu folosim rampe lungi. La schimbarea formatului, racordurile au un șurub cu filete opuse. Se deplasează numai în gol și rămân fixe în timpul pliului.
2. **Pliere.** Prosopul intră pe sub două șabloane subțiri, fixate în amonte. Benzile se opresc. Lama stângă înaintează deasupra șablonului și trebuie să lase tivul să cadă înainte de revenire. Abia după revenirea ei completă se deplasează lama dreaptă, mai sus cu un strat. Nu există rolă, montant sau legătură transversală în calea depunerii. La h = 5 mm suprafețele lamelor sunt la +27 și +32 mm față de benzi.
3. **Ieșire.** Se reiau benzile numai după eliberarea ambelor lame. Pachetul alunecă în lung și iese de pe capetele libere ale șabloanelor. Transferul efectiv către F1 este o verificare ulterioară.
4. **Reglaj.** [Cele 12 configurații](Retete.csv) combină patru formate și h = 3, 5, 8 mm. Comanda simetrică a șabloanelor, intrarea șurubului și cursele celor două actuatoare sunt reprezentate în CAD. Se schimbă profilul racordului și cotele pe verticală la schimbarea h. Automatizarea completă între articole diferite necesită încă mecanismele de oprire, referințele și măsurarea poziției reale. Nu comandați cilindrul numai pe timp.

## Ce susține decizia

- [Manual Girbau FT-M](Service_Girbau.md) · [Manual Electrolux și Chicago](Service_online.md) · [Brevet Jensen](Jensen.md) · [Comparația mecanică](Comparatie.md). Jensen are și sprijin lateral antrenat. C este o adaptare de studiu cu lame portante. Fotografiile nu dau coeficientul frotir–bandă. [Banda Ningfei indicată](https://www.alibaba.com/product-detail/New-Design-Rubber-Non-slip-Folding_1600744582318.html) este un reper de lățime. Materialul, rigiditatea, grosimea, îmbinarea și frecarea trebuie confirmate pe codul cumpărat.
- **[Calculul fără role](tractiune/Schiuri.md#alimentarea-fără-role-pornire-lină)** folosește 250 mm așezați inițial, coada susținută ideal, accelerație 0,08 m/s², rezistență reziduală 0,10 N, μ pe lame 0,20 și sub șablon 0,10, transfer util 75%, coeficient de rezervă 1,30. Pragul din tabel este calculat pentru ambele mese cu același μ, pe grila de grosimi, gramaje 500 și 600 g/m² și lungimi nominale ±5 mm. La μ = 0,70 minimul pentru W500 e +0,086 N cu frontul la Y−100. La 0,55 este −0,065 N. La μ = 0,40 pe alimentare și 0,70 pe LF, toate patru pierd rezerva. Rețineți că o parte din avantajul de aderență se consumă la urcarea pe racord și pe patina fixă.
- [Încovoiere și contact](tractiune/Flexie.md). Greutatea șablonului ajută doar dacă talpa alunecă ușor. Modelul elastic indică încărcări concentrate pe tiv și frecare cu banda goală. [Tamburi și placă](Role.md) · [Acționarea lamelor](Actionare.md). Au prioritate susținerea cozii și reducerea frecării. Dacă tracțiunea nu ajunge, alternativa de comparat este transportul lateral antrenat pe principiul Jensen.
- [Simulare transversală a aripilor](cadere/README.md). Pentru secțiunea încărcată, 72 din 72 de aripi la centru sau ±3 mm au revenit liber și au rămas în limita de studiu de 10 mm. La ±20 mm, 0 din 48 au îndeplinit ambele condiții. Centrul fix și prima aripă imobilă după depunere sunt ipoteze. Aceste rezultate nu sunt cicluri complete pe prosop real. Simularea nu descrie trecerea tivului prin gură sau deplasarea axială la ieșire.

## Control și audit

[retete.py](retete.py) verifică limitele nominale la 144 perechi de reglaje, fără dinamică de actuator. [Filtrul geometric](Filtru.csv) acceptă 108 din 540 de poziții, cu 132 căi de oprire simulate prin semnale artificiale. Se limitează abaterea cumulată de muchie la 3 mm și oprirea la Y770 ±10 mm. La ±20 mm se cere realiniere înainte de intrare. Nu s-a proiectat încă o centrare automată. Acesta este un model offline, fără ieșiri pe utilaj și fără funcții de securitate certificate.

- [175 de poziții CAD](Audit_CAD.json), inclusiv schimbări de lățime, 6 pași pe lamă, trei grosimi și extremele întinzătorului. 7.258 de comparații unice între grupele alese, zero interferențe peste 0,5 mm³. Prag de suprapunere a cutiilor de încadrare 0,01 mm. R17 și cadrul sunt repere contextuale pentru interfețele selectate. Nu este o baleiere continuă sau un audit al tuturor cablajelor și fixărilor.
- [Control intern](Audit_intern.json) cu 9.878 perechi candidate. Am corectat suportul cilindrului, capătul șinei, pozițiile flanșelor și clemele de curea. Rămân 12 suprapuneri în reprezentarea fațetată între cei doi arbori și patru inserții KFL004 la trei poziții ale întinzătorului. [Controlul în originalul ASAHI](Ajustaj.json) cu OpenCascade dă 0 mm³ la Ø19,98 și Ø20,00 și 12,889 mm³ la Ø20,02. Asta explică diferența între modelul nominal și fațete. Nu prescrie ajustajul de producție. Scriptul audit_cad.py semnalează intenționat alertele brute prin cod de ieșire 1. Analiza lor este separată în [ajustaj.py](ajustaj.py).
- [STEP](Control_STEP.json) recitit prin muchii, volume și inventar, 344 solide. Reprezentarea este fațetată, destinată analizei. Folosiți [catalogul ASAHI](../modules/Catalog/README.md) și desenele furnizorilor pentru pregătirea prelucrărilor.
- [BOM preliminar](atelier/BOM_studiu.csv) · [13 profile de studiu](atelier/Profile.csv) · [registru de riscuri și măsurători](atelier/Control.csv). Desenele nu autorizează debitarea. În special, racordurile, talpa șabloanelor, suportul cozii, prinderile traverselor, senzorii, protecțiile și sincronizarea lamelor rămân deschise.

Pentru refacere din depozit rulați retete.py, role.py, tractiune/schiuri.py, tractiune/flexie.py și procedura din cadere/README.md. CAD folosește OpenSCAD, utilitarele din proiect/tools și catalogul ASAHI local generat cu genereaza_catalog_asahi.py. Cu biblioteca OCP disponibilă se rulează ajustaj.py și export_lf.py. Raportul reprezintă starea probelor la 16.12.2026.
