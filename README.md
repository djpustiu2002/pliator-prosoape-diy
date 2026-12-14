# Pliator de prosoape DIY · R35

[Stare și limite](STATUS.md) · [Dosar tehnic](proiect/README.md) · [Context pentru continuare](CONTINUARE_AI.md)

| Poziția utilajului | Model montat | Detaliu |
|---|---|---|
| Prosop 50 × 90 cm | [Un pliu transversal](proiect/Ansamblu/Utilaj_Maini.glb) | [Tambur comun și rampe](proiect/modules/Longitudinal/LF_500_feed.glb) |
| Pliere | [Utilaj](proiect/Ansamblu/Utilaj_Pliere.glb) | [Lama F1](proiect/modules/F1/Audit_lama_transfer_R35.md) |
| Prosop de piscină | [12 straturi](proiect/Ansamblu/Utilaj_Piscina.glb) | [Braț 32 la limita cursei](proiect/modules/Presoare/R35_Coaxial_32_70.glb) |
| Evacuare comună | [Utilaj](proiect/Ansamblu/Utilaj_Evacuare.glb) | [Braț 31 la limita cursei](proiect/modules/Presoare/R35_Coaxial_31_66.glb) |

Modelele arată pozițiile mecanismelor. [Lista de atelier](proiect/Atelier/BOM_R35.csv) identifică reperele pentru [DXF](proiect/Atelier/DXF/) și [STEP](proiect/Atelier/STEP/). [Fișa de control dimensional](proiect/docs/Jocuri_R35.csv) acoperă capetele tuturor tamburilor.

**Prototip în verificare.** Pentru pregătirea probelor se folosesc raportul de stare și documentele de modul la revizia activă.

## Vizualizare și descărcare

- [Detaliu decupat la intrarea pe rampe](proiect/Ansamblu/R35_Intrare_rampe.glb). Cele două benzi de 100 mm sunt turcoaz.
- Presoarele 31 și 32 montate pentru [prosop mic](proiect/modules/Presoare/Presoare_1.glb), [evacuare](proiect/modules/Presoare/Presoare_4.glb) și [piscină](proiect/modules/Presoare/Presoare_5.glb).
- Ansamblul STEP pentru prosopul mic se află în două volume. Descarcă [001](proiect/Ansamblu/R35_Ansamblu_Maini.7z.001) și [002](proiect/Ansamblu/R35_Ansamblu_Maini.7z.002) în același director și extrage din primul cu 7-Zip. Fișierul fațetat de 791 MB conține 2.978 de solide declarate. Arhiva a trecut testul de integritate. Validarea prin reimport STEP se aplică celor 181 de piese individuale. Pentru ansamblul mare s-au numărat solidele și s-a verificat închiderea fișierului.
