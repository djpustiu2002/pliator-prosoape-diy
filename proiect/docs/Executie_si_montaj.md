> **Referință istorică.** Verifică [modificările R36](R36_Audit.md) înainte de utilizare. Pentru F2 contează [sensurile și J40](R36_Control.md).

# Execuție și montaj pe datum comun

> **R35.** Acest document păstrează și soluții din etapele anterioare. Pentru piesele active, prinderi și dimensiuni au prioritate [starea actuală](../../STATUS.md), [registrul de atelier](../Atelier/BOM_R35.csv), [rampele](../modules/Longitudinal/README.md) și [pivotarea 31/32](R35_Pivoti_coaxiali.md).

[Vederi de montaj și criterii de verificare pe etape](Etape_de_proiectare.md)

## Referința mecanică

Brevetul Jensen documentează alimentarea 28, masa longitudinală 29, caseta fixă 5 și caseta mobilă 6, centrarea lamei 16 prin levierul 18, traseul în L prin 19 și 20, presoarele 21/22, buclele 31/32/34, compensarea 35–37, jeturile 39/40 și evacuarea 50. În R26, acestea folosesc același sistem de cote. La masa longitudinală, broșura și manualul Tematic Pro completează construcția cu aripi, șabloane și lame.

Figurile sunt schematice. Lungimile buclelor și dimensiunile de fabricație sunt determinate în proiect din ansamblurile la scară, cu diametre de role și cote de racord explicite. Compensatorul 37 rămâne ghidat vertical cu arcuri reglabile. Presoarele 31 și 32 folosesc role pe brațe articulate și compensare locală a lungimii benzilor. [Brevet Jensen, fig. 1–5](https://patents.google.com/patent/US5540647A/en#description) · [Planșa trasată](../referinte/Jensen_fig5_trasata.png) · [Tematic Pro](https://www.tullislaundry.co.za/wp-content/uploads/2020/05/Jenfold_Tematic_Pro_A4_EN.pdf#page=3)

## Ordinea de asamblare

1. **Cadru și tălpi.** Marchează X700 și un plan de bază pentru Z. Sub masa longitudinală pune patru tălpi înclinate de 116 × 68, cu găurile comune Ø9 la 86 × 36. Sub F1, poziționează tălpile A la Z628 și B la Z654. Folosește o singură piesă pereche drept șablon de găurire și măsoară diagonalele înainte de sudare. Tălpile de ancorare au patru Ø13. Profilele tăiate și întreaga structură se prezintă la probă înainte de sudarea finală. [Model cadru](../modules/Cadru/Cadru_comun.scad)
2. **Alimentare 28.** Sudează separat receptorul din placa frontală, contraplacă, talpă și cele două nervuri ale fiecărei părți. Ambii receptori prind alimentarea demontabilă la Y−575 prin câte patru M8. Reglează tamburii A și B și montează fotocelula de lungime la X700. Consola traversei de predare a fost retrasă la Y−592…−588, iar placa de transport ajunge la Y−571. [Cote alimentare, motor și senzori](../modules/Alimentare/R17_Alimentare_atelier.md)
3. **Longitudinala 29.** Aliniază capul cu axa Y−559/Z898,60 și coada cu axa Y2472,64/Z922,90. Curăță și rotunjește muchiile aripilor și degetele de predare. Verifică mai întâi golul dintre banda centrală, șabloane și aripi pe un prosop de 500 mm decalat. Înainte de pliere, ambele capete ale lamei trebuie să ajungă în aceeași poziție. [Desene și racorduri LF](../modules/Longitudinal/README.md)
4. **F1.** Prinde A în fața plană a tălpilor fixe. Montează caseta B pe cele două șine de 840 mm, aliniază tamburul din spate și reglează presoarele 21/22. Măsoară buzele în centru și la margini. Verifică vârful lamei peste mijlocul rostului la deschidere mică, medie și mare. Probează predarea cu benzi goale, prosop pliat longitudinal și tiv gros. [Montajul R29](F1_Ciclu_R29.md)
5. **Bucla 34, rola 35 și compensatorul 37.** Montează pereții de 5 mm și portlagărele în dispozitiv. Orientează varianta de perete cu patru găuri în plus către motorul M34. Introdu tamburii, verifică cele cinci benzi și abia apoi închide suporturile. Montează cilindrul exterior, pârghia și opritoarele R27. Reglează 47 și 49 la interaxul măsurat și verifică jocurile cu furtunurile în loc. [Montaj SC50](../modules/Transport34/R27_Montaj_SC50.md) · [Montaj acționare 34](../modules/Transport34/M34_Montaj.md)
6. **Presoarele și evacuarea.** Montează 31 pe suporturile fixe, iar 32 pe interfața casetei B. Montează rolele pe brațe și verifică ce joc rămâne la fiecare opritor. Ridică fiecare braț manual și măsoară forța de revenire după montarea benzilor. Poziționează rampa 50 sub coroana buclei inferioare, apoi calibrează jetul 39 cu prosopul marcat la mijloc. Confirmă aceeași ieșire pentru ambele rețete. [Montaj 31/32/50](../modules/Presoare/README.md)
7. **Punere la punct.** Verifică toate cursele la viteză redusă, apoi stabilește timpii de frânare, întârzierile jeturilor, pretensionarea, presiunea și repetabilitatea. Confirmă interblocarea apărătorilor și izolarea energiilor înaintea probelor cu material. Verifică evacuarea efectivă în 6 și 12 straturi, inclusiv prosopul ud sau cu tiv voluminos.

## Fișiere pentru atelier

Registrul de repere leagă grosimea și cantitatea de DXF și STEP. DXF-urile normalizate sunt în mm la scară 1:1, fără compensare de tăiere. Orginea locală este în colțul de gabarit; raportul păstrează coordonata originală pentru verificarea în ansamblu. Cercurile complete sunt exportate analitic unde geometria sursă permite identificarea lor. Pentru fante și contururi sudate urmează cotele din fișa modulului.

Un cerc pilot de filet sau conturul unei treceri sunt distincte de alezajul final. Finisează zonele de centraj, umerele, canalele de pană și filetele după debitare și sudură. Pentru abkant, stabilește desfășuratul după raza și compensarea măsurate la scula atelierului. Fișierele STEP ale pieselor plate redau semifabricatul la grosimea din registru. Piesele marcate „prototip” cer verificarea la montaj înainte de un lot de execuție.

[Registru de control DXF și STEP](../Atelier/Control_1la1.json)

Pentru acționarea R27, montează reperele T35. Reperele TR35 marcate „referință R26” aparțin configurației cu trei poziții folosite la comparația în 48.
