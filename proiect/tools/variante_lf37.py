"""Studiu LF37 reproductibil. Rulare din rădăcină cu python -B proiect/tools/variante_lf37.py."""
import csv
import math as m
from pathlib import Path
import margini_r37 as ref

OUT = Path(__file__).resolve().parents[1] / "docs"
HEIGHTS = (35, 45, 55, 60)
GAPS = (340, 350, 360, 376, 386)
C = m.cos(ref.ANGLE)


def margins(w, h, gap, shift=20, yaw=1, old=False, width_loss=0):
    """Înălțimile lamelor rămân cele nominale în fiecare familie."""
    edge = gap / 2 - w / 6
    step, thick, park = (10, 1.6, 535) if old else (4, 1.4, 520)
    free = ref.available(w, yaw) - shift - width_loss / 2 * m.cos(m.radians(yaw))
    def path(ready, right):
        tip = 32 if ready else max(32, 700 - w / 6 - park)
        points = [(0, 0)]
        if tip < edge:
            points.append((tip, (84.5 if old else 61.5) + 3.5 * right - 30.4))
        points.extend([(edge, h-thick), (edge+step, h)])
        # Cel mai scurt drum dintre punctele enumerate care trece peste obstacole.
        d = [0]
        for j, (x, z) in enumerate(points[1:], 1):
            d.append(min(d[i] + m.hypot(x-u, z-v) for i, (u,v) in enumerate(points[:j])
                         if all((t-u)*(z-v) >= (b-v)*(x-u)-1e-8 for t,b in points[i+1:j])))
        return d[-1]
    return [free - max(path(p, r) for r in (False, True)) for p in (False, True)]


def transition(h, take=0):
    """Excese de lungime la aceleași unghiuri pe tamburii comuni."""
    a, b = 205/C, 582.64/C + take
    def leg(run):
        d = m.hypot(run, h+9)
        angle = m.atan2(h+9, run) - m.asin(9/d)
        return angle, m.sqrt(d*d-81)-run-9*angle
    (up, du), (down, dd) = leg(a), leg(b)
    length = 2*(3005.64/C+take) + m.tau*29.7
    return dict(panta_intrare_grade=m.degrees(up+ref.ANGLE),
                panta_iesire_grade=m.degrees(ref.ANGLE-down),
                avans_intrare_mm=du, avans_iesire_mm=dd, lungime_laterala_mm=length+du+dd,
                decalaj_Z_la_Y_minus527_mm=30.4/m.cos(up)+18/C*m.tan(up)-30.4,
                decalaj_Z_la_Y2410_mm=30.4/m.cos(down)+(50.64/C+take)*m.tan(down)-30.4)


def study(h, g):
    x = 700-g/2-4
    a = dict(H_mm=h, G_mm=g, X_min=x-25, X_max=x, pliu_W1000_mm=g/2-1000/6,
             joc_banda_centrala_mm=514-x, joc_post_ret_mm=509-x, sprijin_retur_min_mm=min(x-25-476,505-x),
             joc_lama_D_mm=30.4+h-1.4-3-65, **transition(h))
    for w in ref.SIZES:
        for phase, value in zip(ref.PHASES, margins(w,h,g)):
            a[f"W{w}_{phase}_mm"] = value
    return a


def fmt(x):
    return f"{x:.2f}".replace(".",",").replace("-","−")


def row(*args):
    return "| " + " | ".join(fmt(x) if isinstance(x,float) else str(x) for x in args) + " |"


def main():
    rows = [study(h,g) for g in GAPS for h in HEIGHTS]
    for w in ref.SIZES:
        for phase, v in zip(ref.PHASES, margins(w,45,386)):
            assert abs(v-ref.sensitivity(w,20,1)[phase+"_min_mm"]) < 1e-8
    for v, target in zip(margins(500,97.5,376,0,0,True)+margins(500,97.5,376,old=True),
                         [14.58,8.51,-13.31,-19.39]):
        assert abs(v-target) < 0.005
    assert abs(transition(45)["lungime_laterala_mm"]-ref.loop()["bucla_laterala_mm"]) < 1e-7
    with (OUT/"R37_Variante.csv").open("w",encoding="utf-8-sig",newline="") as out:
        wr = csv.DictWriter(out,fieldnames=rows[0],delimiter=";")
        wr.writeheader()
        wr.writerows({k:round(v,5) for k,v in a.items()} for a in rows)
    table = []
    for g in GAPS:
        r = study(45,g)
        table.append(row(g, r["pliu_W1000_mm"], r["joc_banda_centrala_mm"], r["joc_post_ret_mm"],
                         *[" / ".join(map(fmt,margins(500,h,g))) for h in HEIGHTS]))
    alt = []
    for w in ref.SIZES:
        g = w/3+40
        end = 700-g/2-10
        alt.append(row(w,*margins(w,97.5,376,old=True),g,end,max(0.,end-514),*margins(w,45,386)))
    yz = []
    for t in (-6,0,1):
        p = transition(45,t)
        yz.append(row(t,p["decalaj_Z_la_Y_minus527_mm"],p["decalaj_Z_la_Y2410_mm"],
                      p["avans_intrare_mm"],p["avans_iesire_mm"],p["lungime_laterala_mm"]))
    small = []
    for s in (-2,0,2,4,5):
        a = study(45,386-2*s)
        small.append(row(s,386-2*s,11-s,6-s,2-abs(s),*margins(500,45,386-2*s)))
    force = []
    for mu in (.1,.3,.5):
        for fraction in (1.,.5):
            n, mass = 5.52,.270
            theta = ref.ANGLE
            demand = n*mu+mass*(.7+9.81*m.sin(theta))
            force.append(row(mu,fraction,demand,demand/((n+mass*9.81*m.cos(theta))*fraction)))
    t = transition(45)
    minw = margins(500,45,386,5,.25,width_loss=5)
    text = f"""# R37 · Alegerea rampelor LF pentru prosopul 500 × 900

**Propunere pentru banc**. Păstrăm rampele fixe H45 G386 cu centrare în amonte. La extremele ±20 mm și ±1° rămân {fmt(margins(500,45,386)[1])} mm de material pe banda laterală de 25 mm în pregătire. Cu ±5 mm și ±0,25°, chiar pentru W real 495 la rețeta 500, calculul dă {fmt(minw[0])} mm rezervă la intrare și {fmt(minw[1])} mm la pregătire, suficient geometric pentru acoperirea celor 25 mm. Obiectivul de centrare include eroarea de măsurare. Rămân de măsurat tracțiunea, devierea benzii și calitatea pliului.

Am folosit denumirile din AUDIT_R36_RECOMANDARI_R37_2026-12-14.md. A înseamnă aer, B înseamnă casete mobile. În AUDIT_R36_PENTRU_R37_2026-12-14.md acestea sunt B și C, iar rampele joase sunt A. [CAD LF37](../modules/LF37/LF_29.scad) · [profil](../modules/LF37/LF_Rampe.scad) · [matrice CSV](R37_Variante.csv) · [secțiuni](R37_Margini.svg) · [calcul](../tools/variante_lf37.py).

## Verificarea celor două audituri

Pe fiecare parte, material disponibil în mm = W real × cos α / 2 − W rețetă / 6 − |decentrare| − L × |sin α| / 2. Scădem cel mai scurt drum peste vârful lamei și muchia aripii până la marginea interioară a benzii. Alegem separat cazul nefavorabil pe fiecare parte și fază. Rezerva semnată se plafonează la lățimea benzii pentru contact. Modelul fără grosime și fără alungire exclude deformarea tivurilor.

R36 H97,5 G376, X402…502. Pentru W500, proiecția pe aripă este 62 mm centrat, dar rezervele sunt doar 14,58 / 8,51 mm la intrare / pregătire. La extreme obținem −13,31 / −19,39 mm. Limita H61,61 din [R36](R36_Margini.json) presupune lama complet degajată. Cu lama dreaptă R36 păstrată la Z88, pregătirea ar da {fmt(margins(500,61.61,376,old=True)[1])} mm în modelul firului, iar tabla coborâtă ar interfera cu ansamblul existent. La G300, linia pliului W1000 ar intra cu 16,67 mm sub fiecare aripă.

| W | R36 intrare | R36 pregătire | G mobil | X capăt interior bandă B | Suprapunere B cu centrala | R37 intrare | R37 pregătire |
|---|---|---|---|---|---|---|---|
{chr(10).join(alt)}

## Ce permit rampele joase

Rezervă W500 în mm la ±20 mm și ±1°, intrare / pregătire. Coloana W1000 este distanța pe fiecare parte de la linia de pliu nominală până la aripă. Jocurile X sunt față de banda centrală X514 și montantul X509 din retur. Valorile negative indică suprapunere în proiecție. La tambur comun și în retur pe același nivel, benzile nu pot ocupa simultan același X.

| G | W1000 | Joc centrală | Joc montant | H35 | H45 | H55 | H60 |
|---|---|---|---|---|---|---|---|
{chr(10).join(table)}

Menținem banda de 25 la 4 mm de muchie, lamele la Z61,5 / 65 și tabla de 3. La H35 intradosul plat este Z61, deci lama D intră cu 4 mm în anvelopa aripii. La H45 rămân 6 mm nominal pe platou. H55 și H60 cresc drumul și înclinarea fără a îmbunătăți capturarea W500. Sunt necesare verificări distincte la racorduri, cu săgeată, tiv și toleranțe. G340…360 cer reproiectarea centrului. G376 lasă 1 mm până la montant și depășește suportul fix al returului.

### Reglaj lateral ipotetic, ambele părți deplasate simetric

| Spre centru | G | Joc centrală | Joc montant | Rezervă pe suport X476…505 | Intrare | Pregătire |
|---|---|---|---|---|---|---|
{chr(10).join(small)}

Suportul X476…505 se află la Z−32,6, cu 2,2 mm sub fața inferioară a returului întins. O deplasare de 2 mm spre centru consumă integral rezerva laterală de proiecție pe acest suport. Migrarea reală și toleranțele reduc și ele cei 2 mm. Chiar și +5 mm lasă acoperire parțială. Evităm un reglaj prin deplasarea liberă a benzii pe tambur. Măsurăm cele două margini în două secțiuni înainte de rampă, estimăm centrul și rotația, corectăm poziția pe alimentare și verificăm din nou. Oprim alimentarea ori respingem înainte de captură dacă eroarea reziduală depășește fereastra probată. Interaxul de 355 al alimentării 28 nu permite observarea completă a unui prosop de 900 înainte de rampă fără extinderea zonei de măsurare.

## Trecerea peste tamburi comuni

Tamburi Ø58 cu fețe X249…1151 și X471…929, bandă stângă X478…503, centru X514…694. La posterior rezerva exterioară este 7 mm. Tamburul R36 X502…898 ar acoperi numai 1 mm. Returul este drept, cu reglaj Y comun. Cele două coturi R20 sunt suprafețe fixe. Urcarea absolută este {fmt(t["panta_intrare_grade"])}°, coborârea {fmt(t["panta_iesire_grade"])}°. La Y−527 și Y2410 indicăm diferențele de nivel între fețele active laterale și centru, în coordonate locale. La Y−340 și Y1878 diferența este 45 mm. Între stații se folosesc tangente și arce.

| Reglaj Y | ΔZ la −527 | ΔZ la 2410 | Drum suplimentar urcare | Drum suplimentar coborâre | Buclă laterală |
|---|---|---|---|---|---|
{chr(10).join(yz)}

La nominal bucla centrală are 6198,08 mm. Diferența de 6,60 mm pe fibra neutră corespunde la 36,7 ms la 180 mm/s între reperele omoloage. Vitezele periferice egale permit un decalaj longitudinal între margine și centru pe pantă. Măsurăm deplasarea marcajelor transversale la intrare, platou și predare. Schimbarea tensiunii comune nu compensează independent diferențele de fabricație ale celor patru bucle. Verificăm pretensionarea, frecarea bandă–tablă la R20, încălzirea și mersul lateral sub sarcină.

## Tracțiune și frecare

Exemplu de sensibilitate pe platou la W500 uscat 270 g, accelerație ipotetică 0,7 m/s². [Modelul șabloanelor](R37_Sablon.md) dă N = 5,52 N pentru strat uniform de 6 mm. Pentru un prosop finit de 900 mm contactul poate fi mult diferit. F = μ șablon × N + m(a + g sin θ). Pragul estimat al coeficientului bandă–textil este F / [f × (N + mg cos θ)], unde f este fracția ipotetică de sarcină normală preluată de benzile active. Fracția de sarcină nu rezultă din lățimea acoperită. Frecarea pe tabla fixă, îndoirea și urcarea locală ar adăuga rezistențe.

| μ șablon | f | F în N | μ minim bandă |
|---|---|---|---|
{chr(10).join(force)}

Pe panta frontală, un element liber apăsat pe bandă numai de greutatea proprie ar necesita μ ≥ {fmt(m.tan(m.radians(t["panta_intrare_grade"]))+.7/(9.81*m.cos(m.radians(t["panta_intrare_grade"]))))} la aceeași accelerație tangențială. Măsurăm separat tracțiunea disponibilă înainte de patinare și forța de tragere prin ansamblu, uscat și umed, cu tiv unilateral. Comparăm la aceeași sarcină și viteză.

## Alegerea arhitecturii

**A · Aer W500.** La intrare W500 centrat acoperă integral X478…503. La extrema nefavorabilă tivul începe la X477,89, deci banda ascendentă îi interceptează încă traseul. O clapă plană ar ocupa X450…616,67 la Z30,4 și apoi s-ar roti spre centru prin aripa X108…507. Pentru bypass trebuie eliberate atât zona de captură cât și volumul de rotație. Pe banc separat propunem punte plană permeabilă cu degajarea rampelor, retenție centrală, grilă superioară și bare independente pe 900 mm. Oprire, ridicare stânga, confirmare așezare, dreapta, confirmare, evacuare. W700…1000 rămân mecanice. La 500…600 g/m² o clapă uscată de 75…90 g cântărește 0,74…0,88 N. Forța distribuită, porozitatea și rigiditatea tivului trebuie măsurate înainte de dimensionarea pneumaticii.

**B · Casete mobile.** G = W/3 + 40 și bandă de 100 la 10 de muchie dau cursa de 83,33 mm pe parte și suprapunerile din tabel. Pentru W500 chiar cu banda R37 de 25 la 4 de muchie, X567,67…592,67 cade integral pe banda centrală. Ar fi necesare zone centrale reproiectate, casete cu retur propriu, ghidaje pereche și blocare confirmată la schimbare fără material. Comparăm transmisia canelată cu lagăre pe casetă și motoare locale sincronizate. Prima cere verificarea culisării sub contaminare, celelalte cer măsurarea vitezei fiecărei benzi.

| Variantă | Piese, cost și montaj relativ | Consum și ritm | Mod de eșec prioritar |
|---|---|---|---|
| Fixă joasă | Cel mai mic adaos mecanic, centrare de integrat | Frecare pe aripi, fără reglaj X pe ciclu | Patinare, migrare, tiv răsucit |
| A | Punte, degajare, grilă și două zone de aer, montaj suplimentar | Două impulsuri și confirmări la W500 | Clapă incompletă, centru deplasat |
| B | Cele mai multe componente și alinieri | Reglaj între formate, acționări suplimentare | Blocare, neparalelism, suprapunere |

Estimările sunt comparative. Pe banc se înregistrează ambele erori de pliu, deplasarea centrului, alunecarea, opririle, timpul, energia și aerul pe ciclu pentru fiecare format, drept și oblic. Se repetă cu material nemarcat. Analiza geometrică nu validează fabricația sau probele motorizate.
"""
    (OUT/"R37_Variante.md").write_text(text,encoding="utf-8")
    print(len(rows), minw)

if __name__ == "__main__":
    main()
