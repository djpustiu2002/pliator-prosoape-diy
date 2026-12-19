# F1 · montaj, probe geometrice și limite

[Principiu și ferestre](README.md) · [Schemă editabilă](F1.svg) · [Cote și materiale](piese.csv) · [Control pe STEP](control.json)

## Montaj nominal, mm

- Cele patru picioare P01 se sudează pe lonjeroane la Z680, centre X240 / 1160 și Y2590 / 3030. Sub Z950, în repaus, ocupă doar X225…255 și 1145…1175. Portalul sudat se așază pe P08 și se fixează prin patru M8×12, acces vertical Ø18, pătrundere 9. Se verifică planeitatea după sudare și coaxialitatea urechilor. [Model](model.py)
- Ax mort R04 între brațe; două M6×18 strâng distanțierele și inelele interioare pe umeri. Butuc stâng fix, drept cu rezervă axială 0,5; fixarea fără târârea inelului exterior, lipirea și ajustajele trebuie calificate. Pivoți R03 M10 cu umăr Ø12×8, joc diametral nominal 0,10 în bucșele POM-C și rezervă axială 0,25; talon la 1,25 sub punte în gol. Axele rolelor sunt paralele cu X. [Verificare](verifica.py)
- Patru [NSK 6001DDUCM](https://www.nsk.com/engineering/products/bearings/ball-bearings/deep-groove-ball-bearings/single-row-deep-groove-ball-bearings/6001dducm-apn.html) Ø12/28×8, umăr ales Ø15; model de interfață, nu STEP original, etanșări ilustrative. Piesa întreagă oscilează în animație; rotația relativă a inelelor nu este modelată.
- Propunere [SMC MGPM25-140Z, catalog pp. 432–434, 449](https://ca01.smcworld.com/catalog/en/actuator/MGP-Z-E/6-2-2-p0423-0494-mgp_en/data/6-2-2-p0423-0494-mgp_en.pdf): cursă intermediară cu distanțier pe baza de 150, corp montat cu patru M5×45 la 34×120 pe P07, placă mobilă cu patru M6×40 la 78×26. Reconstrucție dimensională, nu CAD original; fără mecanism intern, canale complete, fitinguri, senzori sau blocare la cădere. Confirmați codul, cursa reală, masa, găurile, poziția racordurilor, viteza și sarcinile admise cu furnizorul înaintea oricărei comenzi.
- Limba L02 din aluminiu 320×180×4 (X540…860), R8 lateral și R1,95 la vârf, intră 20 în L01, patru M5×20. Canal nominal 4 pe 4: jocul de asamblare, debavurarea și finisajul antiagățare se stabilesc pe eșantion. Găurile filetate sunt reprezentate la diametrul nominal, fără elice sau toleranțe.

## Ce s-a verificat

[STEP reimportat](control.json): 77 solide valide, 2.926 perechi, 103 contacte, fără suprapuneri volumice ori componente deconectate. Gabarit în gol X220…1180, Y2542,5…3077,5, Z680…1427,5. Patru contacte pe [cadru K36](../K36/Cadru.csv). S-au verificat separat [15 benzi A conform contractului](control_contract.json) și [13 benzi A în K36 după DUO](control.json), cu 9 pe B. Pe cele 20.482 perechi F1–A/B din K36 s-au folosit anvelope conservative și măsurători locale, nu un calcul textil.

| Verificare | Rezultat nominal și limită |
|---|---|
| Ambele role, fiecare `h=0…15`, 61 poziții și anvelope continue | Oscilație maximă 6,081°, derivă spre canal 2,390; Y total 2541,962…3078,038. Brațele rămân la minimum 15 peste Z950. |
| Reazem pe 7 benzi per linie | Cel puțin 4,96 de la linia de contact până la capătul plan al patului. Tubul rigid e doar la 1 deasupra benzii, adică grosimea PU; nu este marjă de uzură garantată. |
| [Cursă și demontare independente](curse.json) | Cursă de lucru 140, control de gabarit la 141,5, nu cursă comandată. Joc limbă–manta ≥44,61; sub lamă parcată 60. Culisele cilindrului sunt contacte intenționate. |
| B cu lama jos | Contrapatul B și zona dreaptă a limbii se suprapun pe verticală cu 22,1. La `b=14` jocul gol este 1, la 15 apare contact, la 18 apare coliziune. Limita 14 privește numai corpurile rigide, nu autorizează strângerea textilelor. Cu lama sus, anvelopa B acoperă 0…24. |

**Service fără material, energii izolate, sarcini susținute, B deschisă.** [Trasee verificate](control.json): scoateți cei doi pivoți ai unei linii, ridicați grupul paralel cu 0,7, apoi translatați 300 spre −Y la 21 sau +Y la 22; rezervă internă 0,25. Cu actuatorul sus susținut și cele patru M5 ale limbii scoase, ieșirea directă pe X lovește grinda. Traseul corectat, în **incremente**: Z−28, Y−32, Z+66, X+670. Jocuri minime 6 / 2 / 9 / 9 față de celelalte piese, exceptând ghidarea în L01 la primul pas. Accesul pentru scule, mâini, cabluri și carcasele viitoare nu este integral probat. La demontarea portalului, masa estimată pe dispozitivul de ridicare este 29,72 kg.

## Eforturi și siguranță

Din [mase](mase.csv) și momentele față de pivot: 1,768 kg mobile pe linie, normală statică 13,87 N. Pentru `μ=0,25…0,45`, tracțiune brută 3,47…6,24 N, înainte de inerție (până la 0,99 N la 1,5 m/s²) și frecare în lagăre. [O treaptă rigidă de 8](role.csv) ar cere la înaintare circa 10,5 N pe 21 și 15,5 N pe 22. Acest caz defavorabil depășește aportul local: ridicarea și absența înclinării trebuie demonstrate pe tivuri deformabile, nu presupuse.

[Sarcina externă estimată a cilindrului](efort.json) este 1,30 kg. La 0,4 MPa forțele ideale sunt 196 / 165 N, nu valori de reglaj. Săgeata estimată a lamei la 10 N lateral este 0,12…0,23 mm în model de consolă; nu include înclinarea ghidajelor. **Pierderea aerului nu garantează menținerea lamei sus.** La pierderea alimentării, blocaj, dezacord al ghidajelor sau pierderea prizei, secvența trebuie inhibată fără autorepornire. Sunt necesare reținere mecanică evaluată a axei verticale, protecții la strivire, gestionarea energiei reziduale, resetare deliberată și probe calificate. Nici talonul brațelor, nici software-ul de studiu nu sunt funcții de siguranță certificate.

## Reproducere din F1

Python 3, build123d 0.13. Verificările citesc local STEP sau `.step.xz`; `--contract` folosește `../Transport`, implicit se citește `../K36`. Simularea citește [ciclurile comune](../Control/cicluri.json). Nu folosiți `-O`. La modificarea geometriei regenerați și arhiva; nu suprascrieți ansamblul K36 cu vechea casetă contractuală.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B model.py                  # F1.step și piese.csv
python -B verifica.py               # control.json
python -B verifica.py --contract    # control_contract.json
python -B efort.py                  # efort.json, mase.csv, role.csv, ferestre.csv
python -B miscare.py                # miscare.json; grupuri și capete de fază
python -B curse.py                  # opțional, necesită inspect CAD din Adam
xz -k -f -6 F1.step
```

Pentru animație: [interfata.json](interfata.json) descrie transformările în mm și radiani, [miscare.json](miscare.json) listează etichetele. Subgrupurile `rot_21/22` primesc întâi rotația proprie, apoi oscilația cu cadrul mobil. La 22, avansul benzii față de sol este `B−b`, nu `B`. Înălțimea h trebuie impusă din scenariul de contact, nu din comanda cilindrului.
