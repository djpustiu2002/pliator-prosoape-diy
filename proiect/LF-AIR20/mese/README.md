# C380-M · susținerea benzilor active

[Ansamblu GLB cu mese](Mese_C380.glb) · [Secțiuni 1:1, mm](Sectiuni_C380M.dxf) · [Cote în mașină](Paturi.csv) · [Controlul static](Montaj.json) · [Săgeată și traseul 34](Control.json) · [Referința C380](../ansamblu/README.md)

![Paturi și culoarele pentru aer, cu benzile ascunse](paturi.png)

**Variantă de studiu, 1.165 noduri în GLB.** Vederea „Mese” ascunde benzile. Vederea „Ansamblu” readuce inclusiv reazemele și acționările de referință. Cele șase tăvi apar cu auriu. În DXF, pe fiecare rând, în stânga apare proiecția locală cu axa lungă în direcția de rulare, iar în dreapta secțiunea transversală. Cercurile indică centrele prezoanelor pe dos. Colțurile sunt teoretice. Pentru debitare lipsesc razele, desfășurarea verificată la abkant și fixările definitive.

## Criterii de amplasare

| Zonă | Modificare | Ce rămâne de verificat |
|---|---|---|
| Intrare R17 | Se păstrează cele zece plăci. Ridicare calculată de 0,42246 mm pe verticală, 30 de cale în trei rânduri. | Măsurarea efectivă a golului, set de cale potrivit, fixarea lor și poziția barierei. |
| LF | Trei tăvi pe 13 traverse, sub toate cele 14 benzi. Lățimi 163 / 360 / 163, lungime 2.334,09, întoarceri în jos H12. Plan continuu cu înclinarea transportorului de 0,512°. Două culoare libere de câte 40 pentru țevile fixe. | Fitingurile, planeitatea și agățarea tivului la capete. Limitele Y−510 și 1824 lasă zone neacoperite până la role. |
| F1A | Y2200…2350. Traversă la 2264. Pozițiile anterioare 2230, 2294, 2320, 2337 intrau în presor, lagăr sau transfer. | Un singur reazem cere blocare la rotație și verificarea consolei de 86 mm la capăt. Păstrează liberă fanta lamei. |
| F1B | Y2600…3420. Începutul de la 2570 atingea transferul, traversa de la 2640 atingea presorul. Noua traversă este la 2685. Se deplasează solidar cu B. | Prinderea în obraji, cursa și accesul la reglaj. |
| Evacuare 34 | Lățime 460, Y1730…2050. Capetele au fost retrase din zona 31B. | Reazemul final până la capătul în consolă de 145 mm. Contactul sub presor se verifică separat. |

Tăvile LF au grosimea de studiu de 1,5. Cele 13 profile 20 × 30 × 2 au 7 prinderi inferioare fiecare, cu 91 prezoane M5 × 50, distanțiere, bucșe anti-strivire, șaibă și piuliță reprezentate simplificat. Găuri de trecere Ø5,8, joc radial ideal 0,4. O abatere cumulată a poziției găurilor și prezoanelor de 0,4 epuizează acest joc. Se propune control în dispozitiv la ±0,10 pe fiecare coordonată per piesă. Verifică după sudare, inclusiv deformația feței. Pentru montaj se introduc întâi bucșele în profil, apoi se fixează capetele, se montează tăvile și se strâng de jos înaintea închiderii benzilor. Verifică dacă scula și traseul de extragere încap cu returul instalat. Talpa de capăt, sudurile și accesul de service nu sunt închise. La A/B/34 apar secțiunile de sprijin, fără găurirea și blocarea finală a suporturilor. Tăvile necesită intrări racordate, debavurate și testate din ambele sensuri unde se inversează.

## Limitele verificării

- În postura W700, 47, B=0, sunt 1.845 perechi de solide testate între modificări și ansamblu sau între piesele noi. Nicio suprapunere detectată peste 0,5 mm³ după filtrul de 0,03 pe cele trei axe. Rezultatul exclude conflictele deja prezente între piesele vechi și nu acoperă cursa continuă.
- [Controlul geometric](sectiuni.py) citește profilul superior al lui 34 din sursa SCAD la nouă poziții, cu pas longitudinal de 1 mm. Pe 34.1–34.2 rezultă 0,001…0,002 mm până la dosul benzii. Este convenția numerică pentru contact. La Y2500 fața superioară variază de la 442,54 la 508,28. Menținem zona mobilă fără pat fix. Nicio placă nouă în canalul vertical.
- Rigiditate orientativă calculată pe fâșie de 1 mm simplu rezemată, oțel E = 210.000 N/mm². Greutate proprie plus 1,8 kg/m² de bandă și 0,6 kg/m² textil. Încărcarea suplimentară de 20 sau 40 N este concentrată la mijloc pe 304 mm lățime. Săgeata este 5qL⁴/(384EI) + PL³/(48EI). Pe 260 mm tabla de 1,5 dă 0,140 mm fără presor și 0,956 mm la 40 N. La 2 mm dă 0,076 și 0,420 mm. Pe 180 mm la 40 N dă 0,304 și 0,132 mm. Pentru LF fără apăsare centrală păstrăm 1,5 ca studiu. La presare alegerea se reface cu reacțiunea măsurată. Calculul nu acoperă console, răsucire, suduri, flambaj sau apăsarea locală de la tiv.
- Compară tabla netedă și fâșiile UHMW-PE numai după confirmarea dosului benzii. Monitorizează temperatura, curentul, scamele, uzura și forțele de pornire și de mers. [Studiul acționărilor](../transmisii/README.md) folosește intervale ipotetice.

Reproducere din LF-AIR20 cu Python, NumPy, trimesh, manifold3d și ezdxf. Rulează în ordine `python -B mese_cad.py`, `python -B mese/sectiuni.py` și `python -B mese/sectiuni.py --check`. Încheie cu `python -B ansamblu/impacheteaza.py` pentru cele două pagini locale.
