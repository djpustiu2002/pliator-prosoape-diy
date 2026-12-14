> **Referință istorică.** Verifică [modificările R36](R36_Audit.md) înainte de utilizare. Pentru F2 contează [sensurile și J40](R36_Control.md).

# R25 · Montaj pneumatic pe pereții exteriori

> **R35.** Acest document păstrează și soluții din etapele anterioare. Pentru piesele active, prinderi și dimensiuni au prioritate [starea actuală](../../STATUS.md), [registrul de atelier](../Atelier/BOM_R35.csv), [rampele](../modules/Longitudinal/README.md) și [pivotarea 31/32](R35_Pivoti_coaxiali.md).

Corpurile cilindrilor rămân la vedere, cu acces la racorduri, debit și bolțul de demontare. Bolțul neted din spate lucrează într-o furcă și se reține axial. Furca se leagă de tabla structurală, ranforsată local și sprijinită pe cadru. Universal Joint U de la tijă intră între urechile brațului, cu bolț în dublă forfecare și distanțiere care apasă numai pe inelul interior. La punctele de strivire ale brațului sau la transmisiile pe lanț se folosesc apărători locale. [Catalog AirTAC Universal Joint](https://as-jp.airtac.com/upload/Joint-202501071131008786.PDF#page=4)

## Repartizarea acționărilor

| Modul | Acționare | Stadiu |
|---|---|---|
| Alimentare înclinată | Motoreductor și encoder pentru transport continuu. Cilindru pentru ridicarea ansamblului de presare unde reglajul o cere. | Se verifică predarea pe masa longitudinală. |
| Longitudinal stânga/dreapta | Două acționări pneumatice liniare. Curse utile din R23 aproximativ 264–348 mm. Ghidaje la ambele capete ale fiecărei lame. | Rămân de ales cilindrii, sincronizarea și reglarea cursei după lățime, în montajul pe întreaga lungime. |
| F1, caseta reglabilă 6 și opritorul 11 | SC32×50 candidat pentru cursa scurtă a casetei. Opritor 11 pneumatic cu presiune separată și tampon mecanic portant 12, conform brevetului. | De integrat pe traseele R23 împreună cu ghidajele și opritoarele. |
| F1, limba 16 și levierul 17 | SC32×50, Universal Joint F-M10X125U, braț de probă 80 mm, poziții −10°…+10°. Centrarea rămâne legată de levierul 18. | Limba din inox introduce pliul. Circuitul ei pneumatic deservește cilindrul. Se măsoară timpul de răspuns, forța la vârf, cedarea casetei la presiune redusă și capturarea pe prosop. |
| Transversal, rola 35 | 2 × AirTAC SC40X50S cu F-M12X125U la tijă, distribuitor comun, debite echilibrate și arbore transversal de sincronizare. | Brațe directe la capetele arborelui. Un disc cu trei poziții și bolț pneumatic de indexare asigură blocarea pozitivă a arborelui. |
| Compensator 37 | Două elemente elastice captive cu reglaj, ghidaj vertical și traverse. | Suporturile sunt modelate. Arcurile 3D sunt anvelope până la măsurarea pretensionării și alegerea reperelor. |
| F2, presoarele 31 și 32 | Presare elastică ori pneumatică la presiune redusă, pe ghidaj. Jetul 39 declanșează pliul. | R24 a calculat rosturile. Ghidajele presoarelor și montajul jetului se definitivează pe datum comun. |
| Benzi 19, 20, 34 și evacuare | Motoreductoare electrice, 20 și 34 reversibile. Encoderul 34 și fotocelulele confirmă poziția și predarea. | Contactul dintre bandă și material cere rotație continuă și control de viteză. Pachetele folosesc aceeași ieșire 50. |

[Brevetul Jensen, fig. 1–5](https://patents.google.com/patent/US5540647A/en#description) · [Longitudinala R23](../referinte/Longitudinal_evidenta.md) · [Rosturile F1/F2 R24](../referinte/Transversal_evidenta.md)

## Montarea modulului cu SC32×50

1. Verifică cilindrul magnetic SC32X50S, tijă Ø12, filet M10×1,25, corp 45 × 45 mm și alezaje M6 pe pătrat de 33 mm. Capul sferic de tijă F-M10X125U are alezaj Ø10 H9. Măsoară interaxul complet retras cu accesoriile montate. [Catalog SC](https://airtacmexico.com/files/serie-SC.pdf#page=3) · [Fișa articulației](https://www.airtacs.com/products/airtac-universal-joint-f-m10x125u)
2. Prinde placa pe montanți structurali și aliniază lagărul 6205. Prinde consola bolțului din spate în patru puncte. Fantele verticale permit reglajul după interaxul efectiv.
3. Montează brațul dublu, capul sferic și bolțul Ø10. Reglează opritoarele, confirmările de poziție și debitul la evacuarea aerului.
4. Verifică interaxele **248,31–289,72 mm**, adică **41,41 mm cursă utilă**. La suportul nominal, un minim de 3 mm rezervă la capetele cilindrului cere un interax repliat **242,72–245,31 mm**. Cuplul de proiect la retragere este cel puțin **21,3 Nm** la 5 bar și coeficient 0,8. Măsoară cuplul cerut de organul F1 la contactul cu textilele înainte să aloci definitiv reperul.

[Model GLB SC32](../modules/Pneumatic/R25_SC32_Brat_+00.glb) · [Audit și DXF](../modules/Pneumatic/R25_Audit_SC32.json) · [Sursa CAD](../modules/Pneumatic/R25_SC32_brat.scad)

## Montarea modulului 35–37

Pașii de mai jos păstrează referința R26 cu trei poziții comandabile. Pentru rețetele curente folosește [montajul R27 cu un cilindru și două opritoare](../modules/Transport34/R27_Montaj_SC50.md).

1. Montează rolele 34, pereții perforați și portlagărele. Arborele comun al pivoților are Ø25 și fusuri de capăt Ø20 la brațele cilindrilor. Suporții sunt exteriori pe placa locală de 5 mm și se prind fiecare cu 4 × M8. Ambele lagăre trebuie coaxiale înainte de strângerea finală. Legăturile cu pană, reținerea axială și cordoanele sudate rămân de cotat în desenele de atelier.
2. Montează perechea SC40×50, corp de 50 × 50, distanță între fețele corpului 143 mm și găuri M6 pe pătrat de 37 mm. Furca posterioară proprie are axul la 28 mm față de corp și bolț Ø12. Capul F-M12X125U intră pe filet M12×1,25 și primește la braț al doilea bolț Ø12. [Catalog SC40](https://sa-es.airtac.com/upload/SCT---Cilindro-estandar-202304200519090696.PDF#page=2) · [Articulația M12](https://www.airtacs.com/products/airtac-universal-cylinder-joint-f-m12x125u)
3. Centrul pivotului este Y2880,96 / Z392,83. Bolțul spate este Y2880,96 / Z112,83. Brațul rolei are rază 90 mm, iar brațul cilindrului 28 mm. Pozițiile 47 și 48 păstrează coordonatele rolei R24. În 49, 35 se parchează sub tangenta de evacuare fără contact cu banda. Arborele comun are minimum **35,68 mm** joc față de bandă.
4. Măsoară interaxul repliat cu toate accesoriile. Cursa cerută este **43,65 mm**, la interax **252,92–296,57 mm**. Cu minimum 2 mm la fiecare capăt, interaxul repliat admis este **248,57–250,92 mm** pentru prinderea nominală. Egalează lungimile celor două tije înainte de blocarea contrapiulițelor.
5. Montează căruciorul vertical al rolei 37 la Y2529,09. Excursia de compensare R31 este **5,34 mm**, iar lungimea neutră a buclei este **3.627,37 mm**. Reglează arcurile după măsurarea pretensionării și asigură ghidajele și arcurile captive la capete. Cu rola 35 retrasă, măsoară săgeata ramurii libere de aproximativ 994 mm sub sarcină. Jocul nominal la gol față de rolă este 15,43 mm. [Audit 34 R31](../modules/Transport34/R31_Audit_extensie_34.json)
6. La 6 bar, perechea SC40 oferă aproximativ **1,13 kN la avans** și **0,95 kN la retragere**, pentru un coeficient preliminar de 0,75. Necesarul maxim din model este aproximativ **0,85 kN** cu pretensionarea inițială, masa excentrică și frecarea presupuse. Măsoară presiunea dinamică și forța pe tijă înainte de proba la viteză.
7. Montează discul de indexare Ø136 × 8 mm pe capătul axului, cu centrul găurilor de indexare la raza de 55 mm. Bolțul Ø12 traversează discul și intră în al doilea ghidaj. Cele două ghidaje transmit sarcina radială către suport. Cilindrul compact AirTAC ACQ32×20 este candidat pentru mișcarea axială a bolțului. În verificarea rigidă, bolțul are 2 mm joc axial față de disc la retragere și cel puțin 6 mm de ghidare pe diametrul complet în ghidajul din aval la extindere. Calibrează cuplajul, confirmările bolțului și senzorul unghiular. Arborele se mișcă după oprirea benzii 34 și confirmarea retragerii bolțului. [Catalog AirTAC ACQ](https://airtac-samux.com/wp-content/uploads/2024/05/JIS-Cylinder-ACQ-Series-202402270321500666.pdf#page=14) · [Disc de indexare, DXF](../modules/Transport34/R25_Disc_indexare35_8mm_prototip.dxf) · [Verificarea indexării](../control/R25_indexare35.py)

[Poziția 47](../modules/Transport34/Transport34_47_montat.glb) · [Poziția 48](../modules/Transport34/Transport34_48_montat.glb) · [Poziția 49](../modules/Transport34/Transport34_49_montat.glb) · [Audit CAD](../modules/Transport34/Audit_34_integrat.json) · [Placă exterioară 5 mm, DXF](../modules/Transport34/R25_Placa_exterioara35_5mm_prototip.dxf) · [Sursa CAD](../modules/Transport34/R25_Modul_34.scad)

## Verificarea ciclului

Pentru 50 × 90 se indexează 49 și se urmărește evacuarea. Pentru 70 × 140, 90 × 180 și 100 × 200 se indexează 47, se urmărește jumătatea pachetului F1, se confirmă inversarea pentru jetul 39, apoi se oprește banda înainte de indexarea la 49. Distanța de la fotocelulă la linia F2 și întârzierea jetului se calibrează cu marcaje pe prosop. [Secvența executabilă și verificările offline](../control/R31_secventa_F2.py)

Auditul geometric are **362 de poziții ale traseului, nouă poziții 3D ale modulului 34 și șapte poziții 3D ale brațului SC32**, cu zero interferențe volumetrice peste 0,5 mm³ în corpurile incluse. Arcurile de compensare, cuplajul cilindrului de indexare și proba cu presoarele 31 și 32 se închid după măsurarea componentelor și sarcinilor. Racordurile dintre module, protecțiile și plierea efectivă la ritmul dorit se confirmă după integrare. DXF-urile sunt planuri pentru prototip. Găurile cu toleranțe se finisează după debitare și se verifică împreună cu piesele cumpărate.
