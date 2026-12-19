# ATF-01 C380 · Mese și transmisii din documentația producătorilor

[Auditul cerut, §7](../../../AUDIT_C380_OEM_TRANSMISII_MESE_BOM_2026-12-18.md) · [105 înregistrări OEM](Matrice.csv) · [Cotele interfețelor C380](../COTE_COMERCIALE.md)

**Decizie de proiect.** Se justifică studiul patului LF din tablă și al unor acționări separate pentru cele două inversări. Datele disponibile lasă deschise raportul motor–tambur, antrenarea presoarelor și capturarea W500 direct după F1. Nicio aprobare de cumpărare sau debitare.

În matrice, C identifică datele citite în manual ori în transcrierea lui, E datele din dosarul anterior, P o analogie propusă pentru C380 și N datele nespecificate ori neaplicabile. Ultima coloană este întotdeauna P. Paginile sunt ale PDF-ului sau vizualizatorului. D indică alezajul la lagăre și pinioane. IL și RL rămân cotele din catalog. Conversiile folosesc 25,4 mm/in. Cantitățile se referă la subansamblul citat. Nu se însumează automat variantele, ansamblurile imbricate și listele de schimb.

## Girbau FT-M1211A · varianta L5 la 50 Hz

Am regăsit și recitit `510a42.pdf` din Downloads, 101 pagini, SHA-256 `a5f5b7909e3a816a182a07350bc98ea7a6eecd3cfc78e2ed80204e318b1de616`. Vezi [fișa din proiect](../../R39/Service_Girbau.md). Pagina tipărită = PDF − 4 pentru planșele citate.

- **LF, p. 54–59.** Reperul 2T06929 este o tablă a mesei de 2829 × 440 × 20 mm, grosime 2 mm. Alături apar 2T06926 de 2779 × 120 × 20 mm, grosime 2 mm. Șabloanele 2S04694 și 2S04696 au mecanism separat cu ax Ø25, bucșe 25/35/40, articulații și actuator electric. Geometria contactului cu dosul benzii și coeficientul de frecare rămân de măsurat.
- **Alimentare, p. 46–49.** Motor 10-0178 de 250 W la 680 rot/min și rolă 4M05932. Același cod de fulie 2D01812 apare cu Ø40 la p. 49 și Ø48 la p. 73. Înainte de prelucrare trebuie rezolvate diametrul de lucru și fulia condusă pentru configurația respectivă.
- **Transversal, p. 40, 68–75.** Ansamblul 4M05633 are două motoare 10-0177 cu frână 24 V, trei 10-0178 și cinci fulii bombate Ø48 × 59, alezaj 19. Puterea și turația lui 10-0177 provin din p. 40, cantitatea din p. 73. P. 69 enumeră cinci curele de transmisie T150 de 40 mm și șase role de tracțiune, distincte de cele patru grupe de benzi elastice de 88 mm. Marcajul 51×2×120 al rolei nu definește explicit diametrul activ al fuliei conduse. Asocierea individuală motor–rolă și rapoartele rămân N.
- **Evacuare, p. 95.** Mototambur 10-1209 de 75 W, 0,6 m/s. Raport intern N.

## Electrolux Towel Folder 1.3 · Vega SN14945

[Manualul producătorului](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN14945_GBFR.pdf?version=1754606585) are SHA-256 `ae2dd3d43fcd98521869ac3b39acb36a8e73e954640e310b35e2bdf09b3373d9`. Harta combină [planșele mecanice, p. 109–120](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN14945_GBFR.pdf?version=1754606585#page=109), [schemele de putere, p. 123–125](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN14945_GBFR.pdf?version=1754606585#page=123) și [intrările și ieșirile, p. 137](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN14945_GBFR.pdf?version=1754606585#page=137).

| Reper | Funcție și date documentate | Legătura mecanică și limita |
|---|---|---|
| M14 | Alimentare, 250 W | Unicul motor 950367 din modul, 680 rot/min, curea 950819 și rolă cu fulie 950834. Raport N |
| M3, M4 | Transport LF, respectiv transport între benzi, câte 250 W | Arbore individual N |
| M5, M7 | F1, respectiv F2 cu sensuri comandate separat, câte 250 W | AV5 și AV7 de 370 W. Trei benzi reversibile la două motoare. Antrenarea comună a 14 și 15 pe al doilea grup este o interpretare funcțională. Arbore și raport N |
| M9 | Transport la stivuitor, 250 W | AV9 de 370 W. Raport N |
| M10 | Transportor central | P. 117 arată mototamburul 950697 RL512. Asocierea exactă cu M10 cere confirmare |
| M103 | Reglaj lățime în două sensuri, encoder A/B | Motor de reglaj. Raport și pas mecanic N |

P. 115 arată cinci motoare de 250 W la 680 rot/min, cinci fulii Ø50, cinci curele plate și șase role cu fulie IL624. Numerele de poziție locale diferă de cele din schema funcțională. P. 120 indică lățimi diferite chiar în aceeași grupă, inclusiv 50 și 88 mm. Literele P și C de pe planșă rămân coduri de tip. [Planșele 115–120](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN14945_GBFR.pdf?version=1754606585#page=115)

**Implicație pentru W500.** În §5.7, perechea 14/15 inversează simultan. Tuburile 5 și 13 lucrează inclusiv la trecerea fără pliu, cu timpi diferiți. Denumirea de cuțit din lista I/O nu ajunge pentru a stabili geometria. Ieșirea directă C380 cu jetul F2 oprit necesită confirmarea capturii pe 34, inclusiv la tiv gros, și un senzor de ieșire. [Secvența, p. 36–37](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/OM/OM_Towel_Folder_1.3_SN14945_GBFR.pdf?version=1754606585#page=36)

## Chicago Dryer · Air Chicago Express 3019-120, catalog 3039-034

[Transcrierea manualului, p. 17–21, 26–32, 46](https://www.manualslib.com/manual/2483342/Chicago-Dryer-Air-Chicago-Express.html) confirmă rolă Ø88,9, fusuri de 1 in, mese laterale și centrală, lagăre cu flanșă și întindere cu arc. Textul disponibil indică 15 și 13 dinți în stânga, 22 și 14 în dreapta, cu lanțuri #40 de 90 și 164 zale. Pasul 12,7 mm este echivalența dimensională #40 din audit. Explodatele și schema electrică integrală nu au fost lizibile în această sursă. Fără a identifica pinionul fiecărui motor, roțile libere și eventualele trepte intermediare, nu se poate atribui niciun raport din aceste numere. [Date LF anterioare](../REGISTRU_SURSE.md)

Fișa 6500-449 indică 49,1 m/min și 1,5 kW total. Valorile vizibile pentru principal, descărcare și transportorul 1 dau 0,750 + 0,375 + 0,125 = 1,250 kW. Diferența de 250 W rămâne neatribuită. [P. 46](https://www.manualslib.com/manual/2483342/Chicago-Dryer-Air-Chicago-Express.html?page=46)

## Jensen și echivalențe pentru atelier

Fișierul local Jenfold Tematic Pro A4 este o broșură de șase pagini. Catalogul HPU cu serie identificabilă nu a fost găsit. Conform [analizei Jensen, fig. 3](../../R39/Jensen.md), motorul 20 și curelele 27/28 reglează șabloanele prin șuruburile 26 și 21. Raportul principal și codurile HPU rămân N.

| Funcție OEM | Candidat C380, statut P | Document și limită |
|---|---|---|
| Alimentare 250 W, 680 rot/min | BESEL/Cantoni 2SIEK 80-8B2, B14/2 | [Fișa R17](../../modules/Alimentare/R17_Alimentare_atelier.md). Recalculați raportul pentru viteza C380 |
| Inversări separate și transport | IEC cu transmisie externă de dimensionat. Referință NMRV040 i20 | [Calcule](../actionari/README.md) și [STEP de studiu Q](../ansamblu/Actionari_Q.zip). Nu transferați direct diametrele OEM |
| Pivoți și lagăre | ASAHI KFL004/KFL005, Ø20/25. SKF FYTB 20 TF pe R17 | [Catalog și cote](../../modules/Catalog/README.md), [STEP al presoarelor](../ansamblu/Presoare_scurte.zip). Fusul Chicago de 25,4 mm cere schimbare de interfață |
| Reglaj LF | Reglaj simetric pe lot | [Cote proiect](../COTE_COMERCIALE.md). Cursa, jocul și confirmarea poziției se verifică separat |

Arhivele STEP sunt modelele proprii ale proiectului. Desenele de furnizor, costurile și rapoartele care nu au sursă identificată rămân deschise. Pentru fiecare ax se cer codul montat, diametrele primitive sau numerele de dinți pe fiecare treaptă și măsurarea simultană a turațiilor motorului și tamburului sub sarcină.
