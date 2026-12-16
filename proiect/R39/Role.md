# LF39-C · Tamburi și sprijinul benzii centrale

[Calcul reproductibil](role.py) în Python cu NumPy. [Cote CAD](../modules/LF39/LF_29.scad) și [montarea lagărelor ASAHI](../modules/Catalog/KFL.scad). Toate valorile sunt de studiu.

## Ce câștigăm prin eliminarea pistelor laterale

La aceeași forță pe unitatea de lățime, R38 însuma 354 mm de bandă (2 × 152 + 2 × 25). LF39-C însumează 306 mm (6 × 51). Scăderea geometrică este **13,56%** în reacțiunea longitudinală produsă de pretensionare. Noul material de 51 mm are grosime și rigiditate necunoscute. Comparația nu se transferă automat la furnizorul propus. Dacă produsul k₁% × ε crește peste 354/306 = 1,157 din valoarea veche, economia dispare. Cele șase îmbinări și urmărirea individuală pot schimba costurile. Fără oferte echivalente nu este justificată o economie în bani.

[Catalogul Forbo, p. 16, ref. 900103](https://www.forbo.com/media/document/d9664ea6-ac93-41ac-9661-1cda0b11dc43#page=16) este exclusiv referința istorică pentru k₁% = 5,5 N/mm și t = 1,4 mm. Oferta Ningfei nu oferă în datele disponibile aceste două caracteristici. Pentru fiecare bandă T = 51 × k₁% × ε, cu ε în puncte procentuale. Două ramuri aproape paralele pe fiecare tambur și împărțire simetrică dau Ry = 6 T pe lagăr, înainte de efectele elastice.

| k₁% ipotetic, N/mm | ε, % | T, N | Ry, N | Săgeată Y față / spate, mm | Tensiune nominală de încovoiere față / spate, MPa |
|---:|---:|---:|---:|---:|---:|
| 2 | 0,30 | 30,6 | 183,6 | 0,180 / 0,026 | 12,5 / 7,5 |
| 5,5 | 0,40 | 112,2 | 673,2 | 0,659 / 0,096 | 45,4 / 27,3 |
| 8 | 0,50 | 204,0 | 1 224 | 1,198 / 0,175 | 82,4 / 49,7 |
| 10 | 0,60 | 306,0 | 1 836 | 1,797 / 0,262 | 123,6 / 74,5 |

În scenariul de referință, R38 avea Ry = 778,8 N și săgeți Y de 0,746 / 0,104 mm, aproximând și benzile laterale paralele pentru comparație. Cuplând scurtarea celor două ramuri la încovoierea ambilor tamburi, LF39-C dă T = 106,66 / 106,08 / 105,77 N de la exterior spre centru, în oglindă. Rezultă Ry = 637,0 N și săgeți Y de 0,623 / 0,091 mm. Această estimare liniară omite fluajul, frecarea și efectul cusăturilor.

**Model de grindă.** Oțel presupus, E = 210 GPa, 7 850 kg/m³. Reazeme la X221 / 1179 și 439 / 961 prin planul median estimat al corpului KFL004. Manta Ø58/53 pe 902 / 458 mm, dopuri de 8 mm, arbore Ø20 continuu. În zona dopurilor am presupus legătură rigidă. S-a utilizat rigiditatea mantalei singure între dopuri, iar la capete cea a arborelui. Integrare pe jumătate simetrică cu pas 0,25 mm și verificare la 0,125 mm. Tensiunile din tabel includ încovoierea prin greutate proprie și încă 20 N vertical. Nu includ torsiune, efecte locale la suduri, șocul îmbinării, transmisia în consolă, rotația sub încovoiere sau oboseala. Nu rezultă aprobarea lagărelor ori arborelui la sarcini combinate.

## Presor și placă de sprijin

În calculul separat pe tambur, 20 N aplicați la mijlocul unui singur tambur adaugă 10 N vertical pe lagăr. Săgeata verticală cu greutate proprie crește de la 0,0181 la 0,0285 mm în față ori de la 0,0017 la 0,0034 mm în spate. Pe porțiunea dreaptă, forța se transmite predominant în placa de alunecare.

La placa 374 × 2,6 mm, luând întreaga lățime portantă din oțel, fosta consolă Y−508…−20 a modelului inițial are calculat 4,61 mm din greutate proprie și încă 6,74 mm dacă 20 N se aplică la vârful liber. **LF39-C adaugă sprijin la intrare.** Traversele încep la Y−482 și Y−316. Până la axa primului reazem rămân 37 mm în consolă, cu aproximativ 0,0002 + 0,0029 mm în aceleași ipoteze. La cei 166 mm dintre primele două reazeme rezultă 0,0064 + 0,0166 mm în ipoteza unei sarcini de 20 N la mijloc. Traversa care începe la Y349 are axa la Y360. Pentru deschiderea simplu rezemată de 450 mm rezultă 0,35 + 0,33 mm, iar la 180 mm rezultă 0,009 + 0,021 mm. O traversă tubulară 22 × 10,2 × 2 mm, între X521,5 și X878,5, ar adăuga 0,057 mm sub 20 N central. Aceste scenarii alternative nu se însumează cu încărcarea integrală a tamburului. Placa poate ceda suplimentar local dacă sarcina acționează pe o bandă îngustă. Sarcina punctuală de 20 N este un caz comparativ. Configurația C folosește șabloane și nu are presor cu rolă.

## Jocuri și lungimi de bandă

- Gulerul KFL004 în față ajunge până la X236 (plan X213 + 8 + 15). Manta începe la X249, joc nominal 13 mm. În spate, șurubul interior ajunge la X459,3, iar mantaua începe la X471, joc axial nominal 11,7 mm. Pentru a păstra 10 mm rămân numai 3 și respectiv 1,7 mm pentru toate abaterile cumulate, inclusiv migrare, cordon sudat și dilatare. Verificarea este simetrică. Se controlează axial ambele extremități după montaj și pe toată întinderea.
- Montanții X519…524 și X876…881 lasă câte 5 mm până la pistele exterioare. Între piste sunt 6 / 6 / 12 / 6 / 6 mm. Devieri individuale opuse de 3 mm consumă complet intervalul minim. O abatere totală pe muchie de cel mult 2 mm ar lăsa 2 mm între vecini și 3 mm până la montanți. Aceasta este o țintă de urmărire. Un pieptene cu dinte de 2 mm ar consuma restul între vecini și necesită buget separat.
- Cu C = 3 005,7365 mm și axa neutră presupusă la jumătate din grosime, L = 2C + π(58 + t). La t = 1 / 1,4 / 2 / 3 mm rezultă 6 196,83 / 6 198,08 / 6 199,97 / 6 203,11 mm. L liber = L/(1 + ε/100), înainte de corecțiile pentru deformare și îmbinare. La ε = 0,40% și t = 1,4 mm ar fi 6 173,39 mm, valoare de comparație. Domeniul actual Y−6…+1 mm schimbă L cu −12…+2 mm, comun celor șase piste. Nu corectează diferențe individuale. Pentru pretensionare de 0,40%, scurtarea maximă de 12 mm nu destinde complet o bandă cu alungire de aproximativ 24,7 mm. Se verifică montajul cu îmbinare desfăcută sau cu reglaj extins.
- Intradosul benzii pe linia tangentă este Z29 și placa are fața Z28,8. Cei 0,2 mm se consumă la contact. Planul superior este Z29 + t, astfel încât la schimbarea grosimii se recalculează înălțimea lamelor, a nasurilor și a șabloanelor. Verificați diametrul minim admis al tamburului, îmbinarea, toleranța, k₁%, alungirea, masa și frecarea pe frotir și pe placa de alunecare înaintea oricărei comenzi.
