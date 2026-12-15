# A1 · patru acționări de transport la 100 mm/s

**Recomandare pentru primul exemplar**. Un motor comun pentru alimentarea 28 și LF 29, câte unul pentru 19+21 și 20+22, unul pentru 34+31. Presoarele se ridică pasiv, cu benzi antrenate prin lanț exterior. A și B rămân independente pentru inversarea lui B la F1. După singurul pliu transversal, 34 merge doar spre −Y prin 31 și evacuează pe 50. O piesă la un moment dat. Rola 35 lipsește, iar 37 se reglează manual și se blochează la 49, Z nominal 345,875 mm. Nu este necesară o acționare a poziției 34.

[Calcul Python](actionari.py) · [36 de cazuri și 9 variante Forbo](Actionari.json) · [Secvența A1](comanda.py). Ipotezele de sarcină nu sunt rezultate de exploatare. Dimensionarea rămâne preliminară. Nicio comandă, intervenție sau pornire nu este autorizată de acest studiu.

## Rapoarte, viteze și modificări necesare

Turația țintă a tamburului este 6 000/(π × D neutru) în rot/min, cu D neutru în mm. Raportul de viteză al axelor este numărul dinților conducătorului împărțit la cel al condusului. Turațiile secundare din tabel includ raportul propus.

| Ramura conducătoare → secundară | D neutru mm | Dinți | rot/min efective | Eroare medie secundară |
|---|---|---|---|---|
| LF 29 față → 28 D | 59,400 / 52,500 | 26 / 23 | 32,153 / 36,346 | −0,088% |
| 19.1 → 21.2 | 59,400 / 59,400 | 20 / 20 | 32,153 / 32,153 | 0% |
| 20.2 → 22.2 | 59,400 / 56,400 | 20 / 19 | 32,153 / 33,845 | −0,053% |
| 34.1 → 31.1 | 59,369 / 59,400 | 20 / 20 | 32,169 / 32,169 | +0,052% |

- **LF și alimentare**. Propun transmisie sincronă 1:1 de la reductor la tamburul LF, în locul proiecției cu fulii Ø50/56. Lanț deschis de la LF la D, în același sens, interax calculat 284,97 mm. D este la Y−808/Z789. La pas ipotetic 9,525, calculul aproximativ 2C/p + (Z1+Z2)/2 + [(Z1−Z2)/(2π)]²p/C dă 84,34 pași. Studiază 86 cu ghidaj reglabil. Axa LF se termină la X113, D la X−89. Prevede extensie sprijinită, lagăr exterior, plan comun și carcasă. Nu încărca în consolă fusul LF cu întreaga extensie. Eliminarea motorului separat 28 cere actualizarea plăcii și carcasei R17. Encoderul 28 B poate compara predarea cu encoderul LF.
- **F1 și 31**. Presorul angajează lanțul din exteriorul buclei pentru rotație inversă. Folosește doar cele trei ramuri aplicabile din [schița comparativă R37](../../docs/R37_Transmisii.svg). La 21 ghidajul propus se suprapune în proiecție cu bolțul lamei. Mută planul întreg în afara anvelopei sau reproiectează ghidajul înainte de execuție. Verifică deplasarea axială, rigiditatea și protejarea fusurilor prelungite, compensarea minimă geometrică la 21/22 de 4,07/1,45 mm plus montaj și uzură. La 31.1 axa rămâne fixă. Verifică transmisia cuplului prin capace și fusuri. Efectul poligonal geometric la 20/19 poate varia aproximativ între −1,33% și +1,28%, chiar la eroare medie mică. La 100 mm/s pinionul de 20 angrenează la aproximativ 10,7 Hz. Verifică deplasarea efectivă a materialului și jocul la inversarea lui 20.

## Cuplu la ieșirea reductorului

Cazurile acoperă 500×900, 700×1400 și 900×1800. Tabel pentru W900, cel mai greu caz uscat. Forțele sunt rezistențe echivalente pe fiecare ramură în scenariul superior. Cuplurile includ o rezervă de calcul 1,5. Raportul final compară numai cu 34 Nm nominal de catalog.

| Grup | Forțe bază / secundar, N | Redus / mediu / superior, Nm | Raport catalog / superior | Diferență tensiuni lanț la condus, N |
|---|---|---|---|---|
| 29 + 28 cu Forbo 0,40% | 34,58 / 36,36 | 1,07 / 2,16 / **4,05** | 8,39 | 27,29 |
| 29 + 28 la 10…30 N | 30,01 / 36,36 | 0,95 / 1,95 / 3,81 | 8,92 | 27,29 |
| 19 + 21 | 33,22 / 20,02 | 0,68 / 1,33 / 2,53 | 13,44 | 19,53 |
| 20 + 22 | 33,89 / 24,47 | 0,76 / 1,48 / 2,79 | 12,18 | 23,85 |
| 34 + 31 | 39,96 / 30,15 | 0,97 / 1,81 / 3,36 | 10,12 | 29,42 |

**Pentru ofertare se folosește rândul de 4,05 Nm la LF.** Cu [Forbo 900103 la 0,40%](../../docs/R37_Benzi.md) rezultă 55 N pe fiecare laterală și 396 N pe fiecare centrală, 902 N total pe o ramură. În ipoteza statică rezultanta pe tambur este de ordinul 1,8 kN, separat de solicitările transmisiei. La μ pe rampă 0,30, cele două laterale cer 10,08 N suplimentar, în loc de 5,50 N la 30 N/bandă. La μ pe tambur 0,10 și contact 167,68°, plafonul ideal exclusiv pe cele două laterale este 4 × 55 × tanh(μβ/2) = 31,96 N. Diferența rămasă de 21,89 N acoperă doar o parte din celelalte sarcini dacă acestea se concentrează pe laterale. Verifică repartizarea pe fiecare pistă. În JSON, grupul Forbo_040 recalculează cele trei formate și cele trei niveluri.

În analiza de sensibilitate am variat accelerația 0,3…0,7 m/s², frecarea echivalentă 0,02…0,08 Nm/tambur, flexarea și ghidajele 3…12 N/buclă, randamentul unei transmisii 0,85…0,95, masa textilă 500…600 g/m² și masa benzilor menținută la 1,8 kg/m². Masa echivalentă include ΣI/r² pentru țevi, capace și fusuri. F = m echivalent × a + Σ(Mf/r) + pierderi + m textil × (a + g sin α). La 28 și LF am încărcat conservator fiecare ramură cu masa completă a aceleiași piese. La rampele LF se adaugă 2T[exp(μα)−1] pentru deviația totală 0,292 rad, cu μ 0,10…0,30 și T 10…30 N pe laterală. Cuplul este F bază × r bază + F secundar × r secundar × raport / randament. La LF se împarte încă o dată la randamentul transmisiei primare.

Nu sunt incluse prinderea tivului, rezistența la formarea pliului, glisarea pe suprafețele plane sub apăsare, material ud, inerția motorului, reductorului și lanțului sau șocul la schimbarea sensului. Fiecare 10 N suplimentari la raza 29,7 adaugă 0,297 Nm înainte de rezerva de calcul și pierderi. Pentru inerția necunoscută J la motor se adaugă la intrare J × i × a/r. Verifică regimul termic și opririle reale. Marja de catalog ridicată impune limitarea efortului după caracterizarea sarcinii, fără a folosi limita de curent ca protecție a operatorului.

## Aderență și presiune de contact

La W900, scenariu mediu, μ textil 0,30, pragul simplificat N ≥ 1,5F/μ dă la 21, 22 și 31 respectiv **2,23 / 2,23 / 13,89 N** pentru rezistența proprie a textilei cu presor antrenat. Dacă prosopul trebuie să antreneze și presorul liber, pragurile devin **55,09 / 67,66 / 93,67 N**. Pentru 31, intervalul activ este 8,86…24,18 N, liber 39,88…250,33 N la μ textil 0,40…0,20. Sunt limite idealizate pe o interfață, fără credit pentru greutate. Nu sunt valori de reglaj al arcurilor. La W500, grosimea ipotetică 15 mm depășește garda de repaus de 11,16 cu numai 3,84 mm. Sub această gardă dispare contactul indiferent de motor. Pe panta finală de 15,47°, fără presor, μ minim = (a/g + sin α)/cos α ajunge la 0,351. Verifică susținerea până la 50.

Pentru μ bandă–tambur 0,10…0,30 și β de contact în radiani, suma ideală a tensiunilor pe ramurile slabe trebuie să atingă F/[exp(μβ)−1]. La scenariul superior rezultă pentru 29/28/19/20/34 circa 88/88/139/91/120 N în seria inițială și 102 N pentru 29 în cazul Forbo. Pentru 31 rezultă 89 N dacă poate prelua toată rezistența textilei. Controlează individual fiecare bandă, inclusiv cele înguste LF și diferențele de lungime. Compară sarcinile radiale din tensiunile ambelor ramuri, reacțiile lanțului și consola cu limitele lagărelor și fusurilor.

## Selecție comercială condiționată

**La echipare nouă** propun același raport i40 la cele patru grupe. [Motovario VSF IEC Standard, tabel 5.1, p. 96](https://my.motovario.com/uploads/pdf_static/TECHNICAL%20CATALOGUE_VSF_IEC_STD_EN_rev0_2017.pdf#page=96) listează NMRV040 cu motor 63B, patru poli, 0,18 kW, 33 rot/min, 34 Nm și factor de serviciu 1,3 la 50 Hz. [Configurație mecanică Motovario 6651207](https://www.motovario.com/eng/my-products/6651207) ca reper pentru IEC63 B14 și ieșire Ø18. Este o referință de catalog, fără confirmarea codului complet și a livrabilității. La sarcina nominală proporționalitatea turației ar indica circa 48,7 Hz. Închide reglajul pe viteza reală a benzilor. La alimentare monofazată 200…240 V, [Schneider ATV320U02M2C, tabel p. 16](https://iportal.se.com/Contents/docs/ALTIVAR%20MACHINE%20ATV320%20VARIABLE%20SPEED%20DRIVES_CATALOGUE.PDF#page=16) este candidat de 0,18 kW și 1,5 A continuu. Confirmă tensiunea, curentul motorului și regimul înainte de selecție.

**Dacă există deja echipamente**, păstrează i20 la F1 și LF cu raport extern 1:1 numai după verificarea răcirii și cuplului la aproximativ 24 Hz, respectiv [M34 existent i25, 0,25 kW](../../modules/Transport34/M34_Montaj.md) la aproximativ 28,7 Hz. M34 necesită convertizor adecvat motorului său. Pentru i40 se reconfirmă flanșa FA și pilotul Ø60 la F1, placa LF cu găuri Ø6,6 pe cerc Ø75, amprenta motorului 63 față de 71 la 34, montajul și cuplajul ROTEX 24 Ø18/25 cu apărătoare. Modelele curente nu includ noile transmisii.

Sursele de geometrie sunt [28](../../modules/Alimentare/R17_Alimentare.scad), [LF37](../../modules/LF37/LF_29.scad), [F1](../../modules/F1/trasee.scad), [31](../../modules/Presoare/R35_Traseu.scad) și [34](../../modules/Transport34/R31_Date_traseu34.scad). Recalculare din rădăcină cu Python 3 și Shapely 2 prin `python -B proiect/R37/Prim_exemplar/actionari.py`.

