"""LF39-B. Reproduce Continuitate.md from the local traction model."""
import sys
sys.dont_write_bytecode=True
import itertools as it
import math
from pathlib import Path
import transport as t

P1,P2,EXIT,END=-305.,360.,1798.,2460.64
def envelope(r):
    # Reject the first 10 mm of cloth for engaging a pressure roller.
    # Margin before engagement, at mm resolution. Credit a projected width
    # limited to the actual six tracks until the slope is reached.
    w,L=r["W"],r["L"]
    mass=r["m_kg"]
    mu,ml,fr,acc=t.CASES[r["caz"]]
    wt=mass*t.G
    bl=r["acoperire_mm"]/w
    vals=[]
    for y in range(-571,int(P1)+11):
        fed=min(1.,max(0.,(L-628-y)/L))
        lf=max(0.,(y+545)/L)
        avail=mu*wt*t.CT*(fed+bl*lf)
        drag=r["rezistenta_N"]-wt*t.CT*ml*(1-r["g_mm"]/w)*(1-(y+571)/L)
        vals.append(avail-t.FOS*drag)
    return min(vals)

def report():
    txt=['''# LF39-B · Continuitatea tracțiunii

Calcul de sensibilitate cu [modelul de frecare](transport.py), fără probă fizică. Coordonate Y în mm. P1 la −305 conform studiului istoric B2, P2 la +360. Am păstrat și comparația cu −330. P1 se rotește liber. P2 se ridică înainte de prima lamă și rămâne sus până la întoarcerea ambelor lame. Contactul geometric singur nu demonstrează antrenarea.

## Continuitate geometrică

Fiecare rolă Ø40 × 60 este centrată pe X700. Sub ea lucrează 24 + 24 mm de bandă, cu 12 mm fără bandă. Între șabloanele de 40 mm rămân cel puțin 72,67 mm. Axul de 67 mm are numai 2,83 mm pe parte, de verificat cu jocurile reale, paralelismul și cursa verticală. Deplasarea transversală a prosopului nu mută axul. Nici la ±20 mm și ±1° prosopul întins nu pierde acoperirea centrală. Plasarea pliurilor este o altă problemă.

La oprire centrul se află la Y770. Coloanele de mai jos dau deplasarea disponibilă în mm. Calculul minim rezervă 10 mm pe capăt pentru tiv, admite lungime cu 5 mm mai mică, eroare de oprire +20 mm și rotație ±1°. Pentru proiecția pe Y am scăzut conservator 50 tan(1°) pe capăt și am folosit lungimea proiectată. Zona de contact efectivă poate cere rezervă suplimentară.

| W × L | P1 și P2 nominal | Ambele minim | Ambele minim la −330 | P2 după pliu nominal | P2 după pliu minim | Rezervă X până la marginea rolei, desfăcut |
|---|---:|---:|---:|---:|---:|---:|''']
    phi=math.radians(1)
    for w,L in t.LENS.items():
        eff=(L-5)*math.cos(phi)-20-100*math.tan(phi)
        edge=w/2-50-L/2*math.sin(phi)
        assert eff>P2-P1 and edge>0 and P2-t.STOP+eff/2-20>0
        txt.append(f'|{w} × {L}|{L+P1-P2:.0f}|{eff+P1-P2:.1f}|{eff-330-P2:.1f}|{P2-t.STOP+L/2:.0f}|{P2-t.STOP+eff/2-20:.1f}|{edge:.1f}|')
    txt.append('''
La 0,15 m/s, chiar formatul minim oferă peste 1,3 s pentru preluarea succesivă. P1 nu mai apasă la oprire. P2 poate recoborî pe pachet numai în staționare, după confirmarea retragerii lamelor, cu opritor și limitare a forței adaptate grosimii de până la 3h plus tiv. Sunt necesari nominal încă 2h, până la 16 mm peste poziția de alimentare. La 500 mm, rezerva minimă calculată este prea mică pentru a conta pe această reluare dacă tivurile nu coincid. P2 nu poate susține întreaga evacuare.

## Forțe înainte de pliere

Ipoteze de pornire din transport.py, μ bandă 0,40, μ tablă 0,20, accelerație 0,20 m/s², rezistență reziduală 0,30 N, coeficient de rezervă 1,30 și rezistență la rulare 0,03 P. Se verifică 500 și 600 g/m², h de 3, 5 și 8 mm. Am inclus urcarea buzei și corecția −2,75 mm. P este suma forțelor normale **efectiv transmise** la benzi. Fiecare presor trebuie să poată lucra singur.

| W | Lățime activă sub centru, mm | Marjă înainte de P1, N | P până la ±3 mm drept, N | P până la ±20 mm și ±1°, N | P în cazul dificil ±3 mm drept, N |
|---|---:|---:|---:|---:|---:|''')
    for w,L in t.LENS.items():
        def grid(sc,off,rot):
            return [t.case(w,h,t.HEIGHT[h],gsm,x,y,sc,51,rise_delta=t.H_LIP-2.75)
                    for h,gsm,x,y in it.product(t.HEIGHT,(500,600),off,rot)]
        batch=grid('pornire',(-20,-3,0,3,20),(-1,0,1))
        tight=[r for r in batch if abs(r['dx'])<=3 and not r['yaw']]
        hard=grid('dificil',(-3,0,3),(0,))
        peak=lambda a:max(r['P130_cu_moment_N'] for r in a)
        aa=[r['acoperire_mm'] for r in batch]
        txt.append(f'|{w}|{min(aa):.1f}–{max(aa):.1f}|{min(map(envelope,batch)):.2f}|{peak(tight):.2f}|{peak(batch):.2f}|{peak(hard):.2f}|')
    txt.append('''
P provine din bilanțul de efort longitudinal și moment de girație pentru articolul desprins de alimentare pe nasul de urcare. Cazul dificil presupune μ bandă și tablă 0,30 și rezistență suplimentară 0,60 N. Nu rezultă un reglaj universal. Verificați reacțiunea reală și tasarea înainte de alegerea arcurilor. Dacă ambele role sunt apăsate simultan, reacțiunile pe placă se cumulează.

Înainte de P1 am eșantionat frontul de la −571 până la −295 din mm în mm. Tracțiunea alimentării este idealizată pe toată lățimea până la −628, apoi se creditează doar benzile centrale după −545. Frecarea laterală este proporțională cu porțiunea intrată. Am păstrat întreaga penalizare de urcare, fără moment, fără înclinarea mesei amonte și fără rezistența de deschidere a rolei. Marja este capacitatea minus 1,30 ori cererea. Un rezultat pozitiv rămâne condiționat de alimentarea amonte.

**Intrarea sub rolă.** Dacă o treaptă rigidă de 8 mm trebuie să ridice o rolă R20 direct de pe bandă, raportul geometric între împingere și apăsare poate atinge √(2Rh−h²)/(R−h) = 1,33. Frotirul se deformează, dar o preîncărcare mare de la primul contact poate bloca tivul. Prevedeți o poziție de intrare cu sarcină redusă și aplicarea forței după trecerea tivului. P2 poate fi ridicat până la sosire. P1 rămâne de verificat, inclusiv forța sub propria greutate.

## Evacuare după pliere

Estimare la 500 g/m², μ 0,40. Ultimii 1 438 mm dintre eliberarea P2 și ieșirea cozii din șablon se parcurg fără presor local. În tabel se acordă tracțiune numai porțiunii de pachet de pe LF, cu distribuție uniformă între benzi și goluri. La ieșire rămân 662,64 mm disponibili până la tambur. Se ignoră ajutorul F1. Bugetul pentru rezistențe suplimentare este μmg₀ cosθ × f × a/g / 1,30 − m(g₀ sinθ + 0,20) − 0,30, unde f este fracția sprijinită, a lățimea activă, g distanța exterioară între șabloane și g₀ accelerația gravitațională. Prima coloană de forță presupune întreg pachetul susținut. A doua e limita la ieșirea cozii. Încărcarea în realitate se poate redistribui pe șabloane.

| W | Sprijin final LF | Buget la reluare, N | Buget final, N | Rezistență suplimentară tolerată la viteză constantă, final, N |
|---|---:|---:|---:|---:|''')
    for w,L in t.LENS.items():
        m=w*L*500e-9
        ratio=min(a/g for g,a,_ in (t.geom(w,h,c,51) for h,c in t.HEIGHT.items()))
        k=.40*m*t.G*t.CT*ratio/t.FOS
        f=min(1,(END-EXIT)/L)
        d=m*(t.G*t.ST+.20)+.30
        txt.append(f'|{w}|{100*f:.1f}%|{k-d:.2f}|{k*f-d:.2f}|{k*f-d+.20*m:.2f}|')
    txt.append('''
Un buget sub zero exclude rezerva cerută în ipotezele respective. Un buget mic poate fi consumat de frecarea pe șabloane și tivuri. Verificați forța de extragere în funcție de deplasare și suprapunerea cu preluarea F1 înainte de a fixa configurația. Pentru o rezistență suplimentară de 1 N la ieșire, un deficit D ar necesita cel puțin 1,30 D / (0,40 − 1,30 × 0,03) N apăsare locală, fără efecte de girație. Un presor la Y360 nu furnizează această apăsare. Testați întâi preluarea sincronizată de către transportorul următor, cu senzori de confirmare și oprire la lipsa avansului. Nu este demonstrată tranzitarea reală.

Reproducere cu Python din directorul curent prin `python -B continuitate.py`. [Ipoteze și algoritm](transport.py) · [Calculul suportului](../Role.md) · [Șabloane](../../modules/LF39/LF_Sabloane.scad).
''')
    Path(__file__).with_name('Continuitate.md').write_text('\n'.join(txt).replace(' \n','\n'),encoding='utf-8')
if __name__=='__main__':
    report()
