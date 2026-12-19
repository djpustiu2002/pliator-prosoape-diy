# ATF-01 · LF-AIR20

**Revizie de studiu.** Mecanism longitudinal cu jeturi, fără lame longitudinale sau presoare centrale. Prima lamă transversală F1 se păstrează. [Audit tehnic](AUDIT_TEHNIC.md) · [Comparația variantelor](COMPARATIE_VARIANTE.md) · [Date industriale](REGISTRU_SURSE.md) · [Brevete](BREVETE.md)

## C380-M · 19.12.2026 · după auditul din 18 decembrie

[Audit și decizii](AUDIT_C380.md) · [105 repere OEM](oem/README.md) · [Mese și secțiuni](mese/README.md) · [Transmisii și BOM](transmisii/README.md) · [Cicluri 50 × 90 și 70 × 140](ciclu/README.md)

[GLB cu mese](mese/Mese_C380.glb) · [Montaj de referință și STEP pe module](ansamblu/README.md) · [Presoare F2](aval/Simplificare.md) · [Șabloane](SABLOANE_REGLAJ.md)

**Studiu, fără aprobare de execuție sau achiziție.** Joc calculat flanșă–34 de 5,42 mm. Lungimea actuală este 4.802 mm. Transmisia externă A se studiază separat. Rămân de rezolvat compactarea, aderența, fixările, protecțiile și semnalele din scanarea integrală. Rezultatele sunt digitale.

## Montaj C380, 70 × 140 cm

[Dosarul de integrare](ansamblu/README.md) · [GLB](ansamblu/C380_700.glb) · [Presoare scurte](aval/Simplificare.md) · [Antrenări](actionari/README.md) · [Șabloane](SABLOANE_REGLAJ.md)

![Ansamblu C380](ansamblu/all.png)

## Calea compactă

[Analiza LF și F1 cu benzi comune](COMPACT.md) · [Mișcare interactivă, deschide local în browser](Miscare.html) · [Reglaje PLC offline](Reglaje_compact.csv)

![Calculul eliberării cozii](Compact.svg)

## Modele independente LF la h5

| Configurație | Plan și secțiuni | Model colorat | STEP în ZIP | DXF studiu mm |
|---|---|---|---|---|
| 4 țevi, 500 × 900 | [SVG](Sectiuni_500_h5.svg) | [GLB](model/LF_500_h5.glb) | [STEP](model/LF_500_h5.zip) | [DXF](model/LF_500_h5.dxf) |
| 4 țevi, 700 × 1400 | [SVG](Sectiuni_700_h5.svg) | [GLB](model/LF_700_h5.glb) | [STEP](model/LF_700_h5.zip) | [DXF](model/LF_700_h5.dxf) |
| 2 țevi, 500 × 900 | [SVG](duo/Sectiuni_500_h5.svg) | [GLB](duo/DUO_500_h5.glb) | [STEP](duo/DUO_500_h5.zip) | [DXF](duo/DUO_500_h5.dxf) |
| 2 țevi, 700 × 1400 | [SVG](duo/Sectiuni_700_h5.svg) | [GLB](duo/DUO_700_h5.glb) | [STEP](duo/DUO_700_h5.zip) | [DXF](duo/DUO_700_h5.dxf) |

Aceste modele folosesc Y770. Integrarea C380 la Y650 și extinderea la 1800 sunt studii de traseu. Nu sunt incluse în aceste STEP. Fără aprobare de execuție sau cumpărare.

[BOM diferențial](BOM_DIFERENTIAL.csv) · [Aer](aer/CALCUL_AER.md) · [Schemă](aer/SCHEMA_PNEUMATICA.md) · [Control](control/SECVENTA.md) · [Plan probe](control/PLAN_TESTE.md) · [Registre de risc](RISCURI.csv)

## Regenerare din rădăcina Git

Python 3.12 fără optimizarea -O. Pentru C380 se folosește Shapely 2.1.2 și sursa F1 din acest depozit. Pentru CAD s-au folosit cadquery-ocp 8.0.1.1.0, ezdxf 1.4.5, trimesh 4.12.2 și numpy. Folosește un mediu dedicat separat de cerințele istorice. În PowerShell se pot executa comenzile de mai jos. Scripturile regenerează numai fișiere în acest dosar.

```powershell
$env:PYTHONIOENCODING="utf8"
Set-Location proiect/LF-AIR20
python -B geometrie.py
python -B contact.py
python -B contact.py --check
python -B aer/calcul_aer.py
python -B aer/calcul_aer.py --check
python -B control/test_secventa.py -v
python -B control/test_secventa.py --csv
python -B pereche.py
python -B compact.py
python -B miscare.py
python -B plc_compact.py
python -B sectiuni.py
python -B cad.py
python -B cad.py --duo
python -B verifica.py
```

[Geometrie](geometrie.py) · [Contact](contact.py) · [Pereche](pereche.py) · [Trasee](compact.py) · [Reglaje](plc_compact.py) · [CAD](cad.py) · [Grafica](sectiuni.py). [Instrucțiunea GitHub](../R39/PROMPT_CODEX_AUDIT_INDUSTRIAL.md) și [R39-C](../R39/README.md) rămân referințe. Arhivele STEP se reimportă în timpul generării. Marcajele temporale din exporturi pot varia.
