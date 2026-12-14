# Pliator automat de prosoape DIY

Proiectul urmărește o mașină cu masă de alimentare înclinată, detecția dimensiunii, pliere longitudinală în treimi și evacuare comună. Prosopul de 50 × 90 cm primește un singur pliu transversal în F1. Cele de 70 × 140 cm, 90 × 180 cm și 100 × 200 cm primesc două pliuri transversale. F1 folosește lama, iar F2 folosește jetul și transportorul reversibil 34.

## Ordinea de lucru

Continuă în ordinea solicitărilor. Detaliile noi se integrează în sarcina curentă și se tratează fără să abandonezi verificările începute. Păstrează configurația R35 drept referință. După schimbări regenerează piesele, ansamblurile și rapoartele, apoi sincronizează depozitul privat. Consultă [starea R35](STATUS.md) și [lista de atelier](proiect/Atelier/BOM_R35.csv) pentru a separa reperele active de studiile anterioare.

## Fișiere de pornire

- [Starea proiectului](STATUS.md)
- [Dosarul tehnic](proiect/README.md)
- [Verificarea lagărelor și a curselor](proiect/docs/Jocuri_R35.md)
- [Modulul F2 cu pivoți coaxiali R35](proiect/modules/Presoare/R35_Pivot_coaxial.scad)
- [Auditul geometric al traseului R35](proiect/modules/Presoare/Audit_R35_coaxial_traseu.json)
- [Registrul reperelor de atelier](proiect/Atelier/Control_1la1.json)
- [Secvențele F1 și F2](proiect/control/)

## Cerințe active

- Portlagăre romboidale demontabile, prinse în două șuruburi, cu rulment comercial, inel interior prelungit și două șuruburi radiale de blocare a fusului.
- Minimum 10 mm între capătul țevii tamburului și lagăr, guler ori element de fixare fix. Până la lagăr se continuă cu fusul. Benzile trebuie sprijinite complet pe lățimea lor.
- Brațele presoarelor 31.5 și 32.1 se sprijină pe câte două lagăre de la interior, coaxiale cu axul tamburului fix din spate. Perechea exterioară susține tamburul. Mecanismul 35/36 al transportorului 34 are pivot propriu.
- Flanșe cu găuri la capetele traverselor care leagă obrajii. Verifică fiecare pereche de găuri, accesul cheii, profilul tablei și cursa pieselor mobile.

## Reproducerea verificărilor

Sistemul de coordonate este X transversal, Y în sensul alimentării și Z de la podea. Cotele sunt în milimetri. Fișierele GLB transformă cotele în metri. Desenele de atelier sunt în mm la scară 1:1.

1. Pregătește referințele ASAHI KFL004/KFL005 cu `python proiect/tools/genereaza_catalog_asahi.py --descarca`. Scriptul folosește OpenCascade prin OCP. Modelele originale se păstrează în directorul local de construcție.
2. Rulează `python proiect/modules/Presoare/genereaza_coaxial.py` pentru traseul R35 și `python proiect/modules/Presoare/verifica_coaxial.py` pentru verificarea 3D locală.
3. Rulează `python proiect/tools/asambleaza.py --coaxial --destinatie proiect/build/R35` pentru ansamblul R35 și verifică `Audit_interfete.json`. Un export generat în prezența unei interferențe rămâne model de lucru.
4. Rulează fișierele `F1_secventa.py` și `R31_secventa_F2.py` din `proiect/control` pentru verificările offline din control.

Pachetul este un proiect de prototip. Validarea finală cere probe cu prosoape, confirmarea tracțiunii și arcurilor și verificarea protecțiilor. Desenele dintr-o revizie anterioară se citesc împreună cu starea reviziei curente înainte de debitare.

## Acces între aplicații

Selectează depozitul privat [djpustiu2002/pliator-prosoape-diy](https://github.com/djpustiu2002/pliator-prosoape-diy) din conexiunea GitHub a fiecărei aplicații. Fișierul de context și sursele text sunt punctul de pornire. Descărcarea desenelor, a fișierelor CAD binare și rularea simulărilor se fac din copia locală. [GitHub în ChatGPT](https://help.openai.com/en/articles/11145903-connecting-github-to-chatgpt) · [GitHub în Claude](https://support.claude.com/en/articles/10167454-use-the-github-integration)
