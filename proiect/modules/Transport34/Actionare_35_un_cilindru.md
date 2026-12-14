# Rola 35 cu un cilindru exterior

În fotografiile utilajului de cearșafuri se văd două pârghii montate pe **doi arbori diferiți**. Fiecare are un cilindru articulat la suport și un cap sferic la braț. Fotografiile documentează prinderea; pozițiile, cuplul și schema pneumatică ale utilajului fotografiat nu se pot deduce din ele.

Pentru cele patru rețete proiectate, rola 35 are nevoie de **47** pentru al doilea pliu cu marginea la exterior și de **49** pentru evacuare. Poziția **48** permite un alt sens al marginii la al doilea pliu și rămâne opțiune distinctă. Cu două poziții, propun un cilindru și două opritoare mecanice reglabile, cu senzori care confirmă direct poziția arborelui. Bolțul de **indexare** din R26, discul și micul cilindru ACQ pot dispărea din această variantă. Bolțurile de **articulație** rămân la talpa cilindrului și la capul sferic. [Brevet Jensen, fig. 5](https://patents.google.com/patent/US5540647A/en#description)

## Comparația pe traiectoria rolei

Cuplul la arbore este forța înmulțită cu distanța perpendiculară de la axă la linia de acțiune a tijei. În calcule, brațul efectiv se schimbă pe toată cursa. Am păstrat sarcinile estimate și traiectoria 35/37 din model și am recotat pârghia. Cuplul maxim reconstituit din sarcinile modelate este de **20,57 Nm**. Forțele disponibile includ coeficientul preliminar 0,75 și sunt evaluate la retragere, unde tija reduce aria activă.

| Variantă | Poziții | Pârghie | Cursă utilă | Forță maximă cerută | Disponibil la 5 / 6 bar |
|---|---|---:|---:|---:|---:|
| R26, 2 × SC40×50 | 47 / 48 / 49 | 28 mm | 43,65 mm | 853 N total | 792 / 950 N total |
| 1 × SC40×75 | 47 / 49 | 55 mm | 65,65 mm | 399 N | 396 / 475 N |
| **1 × SC50×75, montaj oblic** | **47 / 49** | **50 mm** | **59,97 mm** | **432 N** | **619 / 742 N** |
| 1 × SC63×100, prindere nominală R26 | 47 / 48 / 49 | 50 mm | 81,48 mm | 663 N | 1.051 / 1.261 N |

Un singur SC40×50 la pârghia R26 ar furniza circa 475 N la 6 bar în retragere față de cei 853 N necesari în model. Pârghia mai lungă reduce forța cerută, dar consumă cursă. Varianta SC40×75 cu braț de 55 mm ajunge la limita de forță în jur de 5 bar. Din calcule aleg pentru proiectarea următoare **SC50×75 cu braț de 50 mm**, care oferă circa 1,43 ori sarcina estimată la 5 bar. Forța reală și șocurile la capăt se măsoară pe banc. [Catalog AirTAC SC, desen și dimensiuni](https://baoanjsc.com.vn/TaiLieu/Xy-lanh-Airtac-SC-series-catalogue%2028032018061808.pdf#page=3)

## Cotele variantei oblice

- Pivotul rolei rămâne la **Y2880,965 / Z392,831**. Cota de studiu a articulației posterioare este **Y2718,465 / Z111,373 mm**, oblic la 30° față de verticala prin pivot și la 325 mm de el. Prinderea transmite sarcina într-o consolă sprijinită pe lonjeron.
- Rotația necesară pentru 49 și 47 este **74,35°**. Pârghia are 50 mm între axă și ochiul de tijă, iar brațul efectiv minim este **36,23 mm**. Interaxul util cilindru–pârghie este **297,47–357,44 mm**.
- La cursă nominală de 75 mm și câte 3 mm rezervă, interaxul complet retras al cilindrului echipat trebuie să fie între **285,44 și 294,47 mm** pentru această consolă. Catalogul indică 225 mm pentru cilindrul de bază retras, înaintea furcii și capului sferic. Măsoară interaxul echipat înainte să fixezi găurile consolei. Candidat cu magnet, furcă F‑SC50CB și cap sferic **F‑M16X150U**, filet M16×1,5 și alezaj Ø16. [SC50×75 cu furcă](https://www.airtacs.com/products/airtac-sc-standard-air-cylinder-double-acting-sc50x75scbn) · [Capete sferice AirTAC](https://eu-fr.airtac.com/upload/F-Joint-202403131110049276.PDF#page=2)
- La o singură acționare, arborele transversal transmite cuplul și către brațul opus. Verifică rigiditatea lui, legăturile cu pană și diferența de poziție a celor două capete ale rolei sub sarcină. Opritoarele preiau efortul mecanic în 47 și 49. Confirmarea arborelui și monitorizarea presiunii permit oprirea benzilor la pierderea poziției. Starea mecanică la evacuarea aerului se validează separat.

Pentru trei poziții comandabile, 47 ar fi între capetele de cursă ale unui singur cilindru. Un cilindru obișnuit are nevoie de un dispozitiv de poziționare suplimentar pentru acest punct. În R26, acesta este bolțul de indexare. Varianta SC63 din tabel verifică numai forța și cursa și rămâne de repoziționat pentru interaxul real al cilindrului echipat.

### Legătura cu ansamblul

În vederea montată R26 apar cele două SC40 și indexarea deja auditată. Varianta cu un cilindru are cotele de studiu de mai sus. Consola, opritoarele și racordurile vor fi verificate pe cursă în același ansamblu, după confirmarea interaxului și a gabaritului piesei comerciale. [Etapa 05 montată](../../Ansamblu/Etape/05_Bucla_34.glb) · [Calcul comparativ](Compara_actionare_35.json)
