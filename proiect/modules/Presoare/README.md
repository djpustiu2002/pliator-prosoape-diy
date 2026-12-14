> **Referință istorică.** Verifică [modificările R36](../../docs/R36_Audit.md) înainte de utilizare. Pentru F2 contează [sensurile și J40](../../docs/R36_Control.md).

# Presoarele 31 și 32, jetul 39 și evacuarea 50

[R35 · Pivoți pe axul posterior](../../docs/R35_Pivoti_coaxiali.md) · [CAD](R35_Pivot_coaxial.scad) · [Repere](Repere_R35.json) · [Atelier](../../Atelier/BOM_R35.csv)

[Presoare montate · 50 × 90](Presoare_1.glb) · [evacuare](Presoare_4.glb) · [piscină](Presoare_5.glb)

## Interfețe și montaj

1. **Poziționează casetele.** Reperul 31 se fixează pe doi montanți și pe punctele de montaj ale F1-A. Sudează MIG/MAG plăcile 31G1 pe punțile X418–435, apoi verifică planeitatea. Legătura cu peretele fix F1-A folosește Y2655 și Z680/715. Reperul 32 urmează peretele F1-B la Y3070 și Y3280 cu deschiderea B de la −12 la +16 mm. Cotele Y ale prinderii mobile se citesc în poziția B=0. Prinde obrajii presoarelor cu M8×20 în distanțierele sudate Ø16 × 16, filet M8.
   - Pe F1-B, montează șuruburile M8×25 dinspre interior, înainte să montezi consolele pneumatice. La prinderea superioară din spate Y3280/Z744, folosește Bossard BN2100 3808893 M8×25, ISO 10642. Debitează trecerea Ø9 și execută la prelucrare înecul conic 90°, Ø16,65 ±0,05, adâncime nominală 3,83 mm față de gaura Ø9. Suprafața de referință este X427, în oglindă X973. Verifică montarea la nivelul feței înainte să prezinți consola pneumatică. [Fișă Bossard BN2100](https://www.tme.com/Document/b47fc9d7a46e58f4b68c82599248a717/BN2100.pdf#page=2)
   - La Y2655/Z680, capul interior M8×25 ISO 7380-1 are gabarit maxim Ø14 × 4,4. Montează piulița la exterior. Verifică această pereche lângă compensator la 64 și 66 mm ridicare. [Dimensiuni ISO 7380-1](https://cdn.standards.iteh.ai/samples/78699/a175805085534f98983d6c8aa583a5b0/ISO-7380-1-2022.pdf#page=10)
2. **Montează tamburii.** Folosește cele 9 tuburi L386, fețe X507 și X893, capace T8 și cele 18 fusuri Ø20. Aliniază înainte de sudură și controlează bătaia după prelucrare. Fixează KFL004 cu M8 la pas 71. La cele două axe comune montează întâi lagărele interioare ale brațelor, apoi obrajii și lagărele exterioare. Verifică jocul de 13 mm față de guler și 4 mm între plăci, în oglindă.
3. **Verifică bascularea.** La 31.5 pivotul este 31.4 și la 32.1 pivotul este 32.4. Cursa verticală prevăzută este 66 respectiv 70 mm. Șuruburile înecate trebuie să rămână la față. Opritorul pe cerc R42 folosește un miez de oțel și manta POM-C în fanta de 8,6. Controlează trecerea la ambele limite. Filetează M6 în găurile pilot Ø5 din obraji.
4. **Montează compensatoarele.** Bucșa Ø10/8,18 L7,4 se strânge pe metal, cu POM-C Ø12/10,1 L5 și câte o șaibă POM-C Ø19/10,1 T1 pe fiecare față. Verifică alunecarea pe 22,33 mm la 31.3 și 14,86 mm la 32.3. Blocarea compensării ar schimba lungimea cu aproximativ 2,40% și 1,97%. Păstrează compensatoarele până la încercarea benzilor.
5. **Montează benzile.** Cinci de 60 pe fiecare presor, începând la X510, 590, 670, 750, 830. Lungimi neutre 1.348,152 și 1.539,323. La 32, ramura de retur trece prin ferestrele închise de 66 × 25 cu pas 80, pe Y3200…3203. Joc transversal 3 mm pe parte pentru banda centrată. Măsoară și îmbinarea.
6. **Montează tubul 39.** Ø12 × 1 L620, ax Y2825,5/Z541,5. Cele 19 găuri Ø1,2 merg din X502 până la X898 la pas de 22, spre +Y și 36° în jos. Suporturile se prind în F1-A la Y2799/Z546 și Z568. Confirmă materialul, etanșarea, alimentarea și debitul la capete. Șorțul 50 păstrează ieșirea comună.

## Verificări

[Traseul în secțiune și tracțiunea](Audit_R35_coaxial_traseu.json) · [Verificarea locală](Audit_R35_coaxial_local.json) · [Interfețe montate](../../Ansamblu/Audit_interfete.json)

La 31, pretensionarea poate ridica rola de apăsare. Forța de revenire și dispozitivul elastic trebuie stabilite cu benzile reale și cu pachetul de control. Cota de repaus se reglează ca prosopul subțire să fie prins fără ca brațul să atingă piesele rigide pe cursă. Pentru ambele presoare se validează compensarea lungimii pe toată cursa și preluarea cu benzile superioare pornind pasiv din repaus.
