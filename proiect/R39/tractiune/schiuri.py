"""R39-C. Longitudinal force envelope and overlap, N, mm. No machine commands."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
from itertools import product
import math
import numpy as np
import transport as t
from preluare import A,BED,IN,END,OUT,coverage

Q=21.56
FIRST=-100
P0,P4=-625,1900
F=t.FOS
DEAD=12
G=t.G
def ov(x,y,a,b):
    return np.maximum(0.,np.minimum(y,b)-np.maximum(x,a))
def ramp(s):
    u=np.clip(s,0.,1.)
    return u*u*(3-2*u)
def ratio(w,h):
    g,a,_=t.geom(w,h,t.HEIGHT[h],51)
    rho=sum(ov(g/2-40,g/2,start,start+51) for start in [6,63,120])/40
    return g,a,rho

def rows(w,h,gsm,dL,stage,hard,slow=False):
    mu,ml,fr,acc=t.CASES['dificil' if hard else 'pornire']
    if slow: fr,acc=.1,.08
    L=t.LENS[w]+dL
    mg=w*L*gsm*1e-9*G
    g,a,rho=ratio(w,h)
    if stage=='in':
        y=np.arange(P0+(0 if slow else DEAD),int(t.STOP+10+L/2)+2,dtype=float)
        x=y-L
        feed=ov(x,y,P0-BED,P0)
        lf=ov(x,y,IN,END)
        bridge=ov(x,y,P0,IN)
        normal=mg/L*(math.cos(A)*feed*coverage(w)+t.CT*lf*a/w)
        drag=mg/L*(feed*math.sin(A)+lf*t.ST+ml*(bridge+lf*(1-g/w)*t.CT))
        riser=sum(t.angle(h))/2-2.75
        dz=t.H_LIP*ov(x,y,t.LIP,IN)/(IN-t.LIP)
        dz+=riser*(ramp((y-t.START)/t.NOSE)-ramp((x-t.START)/t.NOSE))*(1-g/w)
        drag+=mg*dz/L
        rollers=(x<=P0-DEAD).astype(float)
    else:
        x=np.arange(int(t.STOP-10-L/2)-1,OUT+1,dtype=float)
        y=x+L
        f=ov(x,y,IN,OUT)/L
        clear=ov(x,y,OUT,END)/L
        normal=mg*t.CT*(f*a/w+clear*a/g)
        drag=mg*(t.ST+ml*t.CT*f*(1-g/w))
        rollers=(y>=P4+DEAD).astype(float)
    drag+=fr+mg*acc/G
    q=Q*ov(x,y,FIRST,OUT)/1000
    return x,y,normal,drag,q,rho,rollers

def screen(w,hard=False):
    keys=[(.30,.20,.75),(.30,.20,1.)] if hard else list(product((.40,.55),(.10,.20),(.5,.75,1.)))
    out={}
    for h,m,dL,stage in product(t.HEIGHT,(500,600),(-5,0,5),('in','out')):
        x,y,n,d,q,r,press=rows(w,h,m,dL,stage,hard)
        area=q*r
        # phases: early with P0, central feed, extraction before and after P4
        for mu,sk,eta in keys:
            # Positive gain only over belt contact. Full sliding loss underneath.
            force=mu*(n+eta*area)-F*(d+sk*q)
            for tag,mask in [('a',press==1),('b',press==0)] if stage=='in' else [('c',press==0),('d',press==1)]:
                out[mu,sk,eta,tag]=min(out.get((mu,sk,eta,tag),1e9),force[mask].min())
            assisted=force+(mu-F*t.CR)*6*press
            scaled=mu*(n+eta*area)-F*(d+sk*q*eta)+(mu-F*t.CR)*6*press
            req=F*(d+sk*q+6*t.CR*press)/(n+eta*area+6*press)
            for tag,value in [('B',assisted.min()),('A',force.min()),('alt',scaled.min()),('bare',-(F*(d+sk*q)/(n+eta*area)).max()),
                              ('mu',-req.max())]:
                out[mu,sk,eta,tag]=min(out.get((mu,sk,eta,tag),1e9),value)
            if sk==.10:
                need=F*d-mu*n-(mu-F*t.CR)*6*press
                pos=q>0
                needed=((need[pos]/q[pos]+F*sk)/(mu*r)).max()
                out[mu,sk,eta,'eta']=max(out.get((mu,sk,eta,'eta'),0),needed)
                if eta==.75:
                    index=assisted.argmin()
                    if assisted[index]<out.get((mu,'min'),1e9):
                        out[mu,'min']=assisted[index]
                        out[mu,'at']=(h,m,dL,stage,x[index],y[index],q[index])
    return out


def report(data,difficult):
    doc=['''# LF39-C · Tracțiunea sub șabloane

**Rezultat de calcul.** Șabloanele pot prelua tracțiunea centrală dacă alunecă ușor pe frotir și transmit suficientă apăsare benzilor. La intrare există o porțiune fără contact cu șabloanele. P0 și P4 sunt exclusiv comparații de calcul, absente din CAD C. Scenariul cu pornire lentă fără role este analizat separat mai jos. Varianta [B2](Preluare.md) cu P1, P2 și P3 este retrasă din arhitectura C.

## Ipoteze și calcul

Distanța exterioară între șabloanele centrate pe X700 este g = W/3 − c. Pentru grosimi h de 3, 5 și 8 mm, c este 8, 10 și respectiv 14 mm. Fiecare șablon de 40 × 4 mm are ipotetic 3,5 mm oțel și 0,5 mm strat de alunecare dedesubt. La 7 850 kg/m³ greutatea oțelului este 21,56 N/m pe pereche. Se neglijează masa stratului. Aplicarea distribuită q între Y−100 și Y1798 este o ipoteză, fără determinare prin elasticitatea șablonului. Greutatea suspendată de reazem, curbura și efectul tivului pot schimba mult distribuția.

[Calcul reproductibil](schiuri.py) cu NumPy, [geometrie de contact](transport.py), [alimentarea R17](../../modules/Alimentare/R17_Alimentare.scad) și [șabloane](../../modules/LF39/LF_Sabloane.scad). La fiecare mm, pentru lungimea de suprapunere ℓ în metri, Q = 21,56 ℓ. La Q maxim de 40,92 N nu se presupune contact pe întreaga lungime a fiecărui prosop. ρ este fracția de lățime a celor două șabloane deasupra benzilor centrale, calculată prin intersecția geometrică la fiecare format. η este fracția care produce apăsare utilă în acea zonă. Taxăm frecarea pe întreaga suprafață încărcată, inclusiv deasupra golurilor.

**Marja în N** se calculează M = μb (N₀ + ηρQ + P) − 1,30 (D₀ + μp Q + 0,03 P). N₀ este reacțiunea utilă a benzilor prin greutatea articolului. În această primă serie D₀ include gravitația pe pantă, accelerația 0,20 m/s², 0,30 N rezidual, urcarea pe buze și frecarea laterală 0,20. P are 6 N numai dacă rola respectivă este activă și acoperită la minimum 12 mm de ambele tivuri. Marja pozitivă permite încă M/1,30 N rezistență fizică. Dacă η reprezintă exclusiv reducerea presiunii de contact în ambele sensuri, rezultatul alternativ reduce și frecarea μp Q cu η. Modelul principal penalizează mai sever pierderile de transmitere.

Sunt incluse 500 și 600 g/m², h de 3, 5 și 8 mm, lungimi nominale și ±5 mm, oprirea la Y770 ±10 mm și coada amonte susținută ideal. În prima serie se pornește cu frontul la Y−613, deja trecut cu 12 mm de P0. La intrare P0 se află la −625. P4 este la 1900 pe pachetul de 3h. După pliere, pe porțiunea de pe șabloane se atribuie greutatea marginilor suportului de sus cu frecare laterală, fără credit de tracțiune pentru acea greutate. Se oprește calculul când coada ajunge la Y1798. Nu se creditează tracțiunea F1.

## Unde rămâne un deficit

Pentru μb = 0,40, μp = 0,10 și η = 75% se arată minimele pe fiecare fază fără apăsare exterioară. Coloana P0 adaugă doar rola de intrare și coloana ambele include P4. Ferestrele P0 și P4 sunt chiar intervalele în care rolele ar putea ajuta.

| W | ρ minim | Fereastră P0 | Apoi până la pliu | Reluare până la P4 | Fereastră P4 | Doar P0 | Ambele |
|---|---:|---:|---:|---:|---:|---:|---:|''']
    ref=(.4,.1,.75)
    for w,s in data.items():
        a,b,c,d,e=[s[ref+(k,)] for k in ['a','b','c','d','B']]
        r=min(ratio(w,h)[-1] for h in t.HEIGHT)
        assert abs(min(a,b,c,d)-s[ref+('A',)])<1.e-7
        doc.append(f'|{w}|{100*r:.2f}%|{a:+.3f}|{b:+.3f}|{c:+.3f}|{d:+.3f}|{min(a+6*(.4-F*t.CR),b,c,d):+.3f}|{e:+.3f}|')
    doc.append('''
La W500, L895 și h8, imediat după pierderea P0 coada ajunge la Y−636, frontul la +259. Contactul util estimat are lungimea de 359 mm și Q de 7,74 N. Rezerva de +0,141 N se consumă cu numai 0,108 N de rezistență suplimentară. La ieșirea fără P4 rămân doar +0,076 N în cazul cel mai slab. Aderența fără role este insuficientă la preluare. Când frontul ajunge abia la Y−100, ℓ = 0 și mărirea presiunii pe șabloane nu ajută.

## Sensibilitate și praguri

Minimele globale acoperă toate formatele, intrarea și evacuarea. Coloanele pe format includ ambele role. μb cerut este maximul raportului 1,30 × rezistență / reacțiune utilă pe traseu în ipotezele rândului. Ultimele două rânduri schimbă și frecarea laterală la 0,30 și rezistența reziduală la 0,60 N.

| μb | μp | η | Fără role | Doar P0 | Ambele | W500 | W700 | W900 | W1000 | Ambele dacă și frecarea scade cu η | μb cerut cu ambele | μb cerut fără role |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|''')
    for batch,keys in [(data,product((.40,.55),(.10,.20),(.5,.75,1.))),(difficult,[(.30,.20,.75),(.30,.20,1.)])]:
        for key in keys:
            mu,sk,eta=key
            vals=lambda k:[s[key+(k,)] for s in batch.values()]
            p0=min(min(vals('a'))+6*(mu-F*t.CR),min(vals('b')),min(vals('c')),min(vals('d')))
            result=[min(vals('A')),p0,min(vals('B')),*vals('B'),min(vals('alt'))]
            doc.append(f'|{mu:.2f}|{sk:.2f}|{eta:.0%}|'+''.join(f'{v:+.3f}|' for v in result)+f"{-min(vals('mu')):.3f}|{-min(vals('bare')):.3f}|")
    doc.append('''
**Prag de funcționare.** Local, un metru suplimentar ajută numai când μb ηρ > 1,30 μp. Cu μb = 0,40, μp = 0,10 și ρ = 85%, condiția locală este η > 38,24%. Pentru acoperirea tuturor rezistențelor la toate formatele cu P0 și P4, fracția minimă calculată devine '''+f"{max(s[ref+('eta',)] for s in data.values()):.2%}."+''' Cu η = 75% pragul pentru μb este aproximativ 0,375. Coeficienții nu sunt date de furnizor. Fără apăsare la intrare coeficientul cerut ajunge mult mai mare, independent de optimizarea patinei în zona încă neatinsă.

**Alegere de studiu.** Măsurați pe frotir, inclusiv cu tiv, dacă perechea μb ≥ 0,55 și μp ≤ 0,10 poate fi obținută cu η ≥ 75%. P0 este o opțiune pentru o revizie ulterioară dacă nu se poate controla încărcarea inițială. Construiți suportul amonte astfel încât coada să nu atârne. P4 ar putea furniza o rezervă de tracțiune dacă transportorul următor nu preia suficient de devreme. Pentru o pierdere moderată după P0 încercați extinderea în amonte a zonei active prin preformare. La ρ = 85%, μb = 0,40, μp = 0,10 și η = 75%, fiecare 100 mm suplimentari de contact înaintea poziției critice adaugă 0,27 N marjă dacă intrarea rămâne liberă. Când coeficientul local este negativ, creșterea apăsării agravează blocarea.

Bilanțul este scalar, fără predicția girației, deformării sau trecerii tivului. Sunt necesare distribuția reală de reacțiuni pe ambele șabloane, forța de extragere, rezistența reală a cozii și vitezele relative între alimentare, LF și F1. Frecarea pe benzile neacoperite de prosop poate mări cuplul motor și uzura fără a trage prosopul. Nu sunt demonstrate inițierea de pe masă, ridicarea rolelor, eliberarea F1 sau plierea reală. [Analiza anterioară a cozii](Preluare.md) rămâne relevantă numai la intrare.

Rulare în directorul curent prin `python -B schiuri.py`.
''')
    gentle(doc)
    Path(__file__).with_name('Schiuri.md').write_text('\n'.join(doc),encoding='utf-8')


def feed_minimum(w,mu,gsm,dL,slow=True):
    L=t.LENS[w]+dL
    m=w*L*gsm*1.e-9
    fr,acc=(.10,.08) if slow else (.30,.20)
    gain=(mu*coverage(w)*math.cos(A)-F*math.sin(A))*m*G/L
    return F*(m*acc+fr)/gain,gain

def smooth(w,mu,sk=.10,eta=.75):
    r=[]
    for h,m,dL,stage in product(t.HEIGHT,(500,600),(-5,0,5),('in','out')):
        x,y,n,d,q,rho,_=rows(w,h,m,dL,stage,False,True)
        M=mu*(n+q*rho*eta)-F*(d+q*sk)
        if stage=='in':
            r.append((M.min(),M[y<=FIRST].min(),y[M.argmin()],m,h,dL,stage))
        else:
            r.append((M.min(),math.inf,y[M.argmin()],m,h,dL,stage))
    return min((row for row in r if row[-1]=='in')),min(row[1] for row in r),min(row[0] for row in r if row[-1]=='out')

def gentle(doc):
    doc.append('''
## Alimentarea fără role, pornire lină

Ipoteze modificate pentru întreg traseul, a = 0,08 m/s², rezistență reziduală 0,10 N, μp = 0,10 și η = 75%. Nicio apăsare exterioară. Masa și panta rămân aceleași. Înainte de axa Y−625 a tamburului de ieșire al R17, dacă s mm sunt așezați pe porțiunea dreaptă, marja în N este

M = (μb f cos α − 1,30 sin α) mg₀ s / L − 1,30 (ma + Drez).

f este acoperirea minimă a pistelor de alimentare la ±20 mm, α = 6,19°. Numai greutatea porțiunii s apasă pe bandă, dar accelerăm tot articolul și taxăm integral rezistența reziduală. Tocmai de aceea modelul prezice deficit la s mic. Acesta nu descrie o măsurătoare și nu dovedește că prosopul real se oprește. Suportul pentru restul lungimii este ideal, fără masă proprie sau frecare adăugată. Se cere alimentare fără coadă suspendată.

| W | μb | Așezare minimă teoretică veche / lină, mm | Marjă la 100 mm | La 250 mm | La 350 mm | Până la Y−100 după tambur | Între Y−625 și oprire | Extragere | Y front la minimul de intrare după tambur |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|''')
    for w,mu in product(t.LENS,(.40,.55,.70,.90)):
        samples=[feed_minimum(w,mu,m,dl) for m,dl in product((500,600),(-5,0,5))]
        new=max(v[0] for v in samples)
        old=max(feed_minimum(w,mu,m,dl,False)[0] for m,dl in product((500,600),(-5,0,5)))
        mar=[min((s-u)*gain for u,gain in samples) for s in (100,250,350)]
        low,prior,ex=smooth(w,mu)
        doc.append(f'|{w}|{mu:.2f}|{old:.1f} / {new:.1f}|'+''.join(f'{v:+.3f}|' for v in mar)+f'{prior:+.3f}|{low[0]:+.3f}|{ex:+.3f}|{low[2]:.0f}|')
    thresholds(doc)


def thresholds(doc):
    doc.append('''
La masa existentă se pot așeza până la 357,08 mm în poziția nominală. O lungime inițială mai mare crește marja la plecare, dar nu modifică minimul ulterior când prosopul părăsește treptat masa. La 500 mm și μb = 0,70 minimul de după tambur este la Y−100. Șabloanele încă nu apasă, benzile LF poartă numai zona centrală, iar marginile urcă pe lame. Poziția de încărcare propusă este minimum 250 mm pe R17, cu un reper de poziție și restul articolului susținut. Minimul teoretic la μb = 0,70 este 140,9 mm pentru cel mai mic format. Cu 250 mm și μb = 0,70 marja minimă pe traseu este +0,086 N. Doar 0,066 N frecare suplimentară pot epuiza această rezervă. O coadă de frotir de 500 mm lățime, 500 g/m² și 30 mm suspendați ar cântări deja 0,074 N.

| W | μb minim comun la 250 mm | Marjă minimă dacă R17 rămâne la 0,40 și LF ajunge la 0,70, N | Marjă minimă la 0,70 comun cu η = 50% și μp = 0,20, N |
|---|---:|---:|---:|''')
    for w in t.LENS:
        need,split,loss=0.,1.e9,1.e9
        for h,m,dL,stage in product(t.HEIGHT,(500,600),(-5,0,5),('in','out')):
            x,y,n,d,q,rho,_=rows(w,h,m,dL,stage,False,True)
            L=t.LENS[w]+dL
            mg=w*L*m*1.e-9*G
            p=250*mg/L
            nstart=p*coverage(w)*math.cos(A)
            dstart=F*(p*math.sin(A)+.10+.08*mg/G)
            feeder=mg/L*math.cos(A)*coverage(w)*ov(x,y,P0-BED,P0)
            need=max(need,dstart/nstart,(F*(d+.1*q)/(n+.75*q*rho)).max())
            split=min(split,.4*nstart-dstart,(.70*(n+.75*q*rho)-.30*feeder-F*(d+.1*q)).min())
            loss=min(loss,.7*nstart-dstart,(.70*(n+.50*q*rho)-F*(d+.2*q)).min())
        doc.append(f'|{w}|{need:.4f}|{split:+.3f}|{loss:+.3f}|')
    doc.append('''
**Condiție de păstrare a configurației fără role.** Măsurați separat frecarea pe benzile R17 și pe LF, inclusiv la pornire. Aderența ridicată pe o singură masă nu se extinde automat la cealaltă. Verificați bugetul total de rezistențe, mai ales sprijinirea cozii. Dacă lipsește aderența înaintea șabloanelor, încercați un suport amonte antrenat sincron sau reveniți la apăsare locală pe R17. Valoarea 0,70 este o ipoteză de studiu, fără calificare pe material. Nu se eliberează configurația pentru producție pe baza acestor calcule.
''')
if __name__=='__main__':
    report({w:screen(w) for w in t.LENS},{w:screen(w,True) for w in t.LENS})
