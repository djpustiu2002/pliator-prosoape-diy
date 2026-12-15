"""Lanț pe exterior cu pinionul presorului acționat pe dosul buclei."""
import json, math, sys
from pathlib import Path
from shapely import Polygon

ROOT = Path(__file__).resolve().parents[1]
M = ROOT/'modules'
D = ROOT/'docs'
sys.path[:0] = [str(M/'Presoare'),str(M/'F1')]
from geometrie import loop, tangent, THICKNESS
from simuleaza_pliul_F2 import assignment

def f1(i):
    return assignment(M/'F1/trasee.scad',f'AX{i}')

t34=next(r[1] for r in assignment(M/'Transport34/R31_Date_traseu34.scad','trasee') if r[0]==49)
p31,p32=assignment(M/'Presoare/R35_Traseu.scad','presser_axes')
down=json.loads((D/'R37_F2.json').read_text(encoding='utf8'))['coborare_aleasa']
pitch=9.525

def radius(z):
    return pitch/(2*math.sin(math.pi/z))

def study(name,drive,upper,z,moves):
    d=2*drive[2]+THICKNESS
    p=2*upper[2]+THICKNESS
    dx,dy=upper[0]-drive[0],upper[1]-drive[1]
    dist=math.hypot(dx,dy)
    u,v=dx/dist,dy/dist
    def guide(sign,shift=0):
        return (upper[0]+u*(70+shift)-v*sign*85,
                upper[1]+v*(70+shift)+u*sign*85,radius(16))
    def path(a,b,s):
        pts=[(*drive[:2],radius(20)),guide(1),(upper[0]+a,upper[1]+b,-radius(z)),guide(-1,s)]
        contour,l,wrap=loop(pts)
        # Arce primitive convertite în număr de pași pentru lungimea discretă.
        links=l/pitch+sum(abs(w)/360*(n-2*math.pi*radius(n)/pitch)
                          for w,n in zip(wrap,[20,16,z,16]))
        return links,pts,wrap,contour
    n=2*round(path(0,0,0)[0]/2)
    positions=[]
    for a,b in moves:
        bot,top=-40,40
        assert path(a,b,bot)[0]<n<path(a,b,top)[0],name
        for _ in range(24):
            mid=(bot+top)/2
            if path(a,b,mid)[0]<n:
                bot=mid
            else:
                top=mid
        count,pts,w,outline=path(a,b,mid)
        assert Polygon(outline).is_valid and 0<w[2]<210 and max(w[0],w[1],w[3])<0
        positions.append(dict(decalaj=[a,b],interax=math.dist(drive[:2],pts[2][:2]),
                 lungime_fara_compensare=path(a,b,0)[0]*pitch,reglaj=mid,
                 axe_YZ=[q[:2] for q in pts],infasurari_grade=w,
                 dinti_in_priza=[abs(t)*k/360 for t,k in zip(w,[20,16,z,16])]))
    ratio=20/z
    return dict(pereche=name,diametre_neutre=[d,p],dinti=[20,16,z,16],
                diametre_primitive=[2*radius(k) for k in (20,16,z,16)],
                eroare_procente=100*(ratio*p/d-1),zale=n,
                viteze=[dict(mm_s=s,rot_min_conducator=60*s/(math.pi*d),
                           rot_min_presor=-ratio*60*s/(math.pi*d),viteza_presor=s*ratio*p/d)
                          for s in (180,250,300)],pozitii=positions)


def main():
    data=[study('19.1 → 21.2',f1(19)[0],f1(21)[1],20,[(0,h) for h in range(-6,11)]),
          study('20.2 → 22.2',f1(20)[1],f1(22)[1],19,[(0,h) for h in range(17)]),
          study('34.1 → 31.1',t34[0],p31[0][0],20,[(0,0)]),
          study('34.6 → 32.4',t34[5],(p32[0][3][0],p32[0][3][1]-down,p32[0][3][2]),20,
                [(b,0) for b in range(-12,17)])]
    analyse(data)
    return data



def save(data):
    doc="""# R37 · lanțuri exterioare pentru presoare

**Un motor pe grupa 19+21, unul pe 20+22 și M34 comun pentru 34+31+32.** Studiu geometric cu 35 în 49 și caseta 32 coborâtă cu 46 mm conform [studiului F2](R37_F2.md). Indexarea tamburilor începe la 1. Se păstrează independența A/B și ridicarea pasivă.

Fiecare buclă are pinion conducător de 20 de dinți, ghidaj de 16, pinionul presorului pe exteriorul buclei și al doilea ghidaj de 16 pe culisă. Lanț simplu cu role, pas ipotetic 9,525 mm. Atacul exterior inversează rotația. Cele două suprafețe care ating prosopul merg astfel în același sens. Două pinioane cu lanț deschis simplu ar antrena suprafețele în sensuri opuse.

## Calcul nominal

| Axe | Ø neutre mm | Dinți motor/presor | Eroare v | rpm la 180 mm/s | Zale | Interax mm | Δ drum mm | Cursă ghidaj mm | Dinți min. presor |
|---|---|---|---|---|---|---|---|---|---|
"""
    for q in data:
        ps=q['pozitii']
        def span(k):
            a=[r[k] for r in ps]
            return min(a),max(a)
        def delta(k):
            a,b=span(k)
            return b-a
        d,p=q['diametre_neutre']
        a,b=span('interax')
        n=q['viteze'][0]
        teeth=min(r['dinti_in_priza'][2] for r in ps)
        doc+=f"| {q['pereche']} | {d:.3f}/{p:.3f} | 20/{q['dinti'][2]} | {q['eroare_procente']:+.3f}% | {n['rot_min_conducator']:.2f}/{n['rot_min_presor']:.2f} | {q['zale']} | {a:.1f}…{b:.1f} | {delta('lungime_fara_compensare'):.2f} | {delta('reglaj'):.2f} | {teeth:.2f} |\n"
    doc+="""
[Rezultatele](R37_Transmisii.json) includ coordonate Y/Z pentru toate cele patru axe, diametre primitive, viteze la 180/250/300 și unghiuri. Rulare cu Shapely 2 și `python -B proiect/tools/transmisii_r37.py`. Surse CAD în modules, F1/trasee.scad, F1_Presoare.scad, R31_Date_traseu34.scad și R35_Traseu.scad. Ø neutru = Ø tambur + 1,4. Raport de viteze liniare = 20/Z × Ø presor / Ø conducător. Verifică diametrul de rulare sub sarcină.

Pe axa unitară u de la conducător la presor în poziția zero, ghidajele sunt la +70 mm de presor și ±85 perpendicular. Al doilea se deplasează pe u. Calcul pe cercuri primitive, cu arcele convertite în pași, lungime pară aproximată, rezolvare prin bisecție și test de contur simplu. Se verifică ulterior închiderea discretă, pulsația reală, faza, jocurile dintre ramuri și toate obstacolele în 3D.

* 21 și 22 folosesc al doilea ax pentru a evita reglajul de ±12 al primului. Pas vertical de calcul 1 mm între −6…10 și 0…16. La 22 întreaga transmisie urmează B. Culisă cu compensare elastică amortizată, verificată în ambele sensuri. Măsoară reacția verticală și variația vitezei la ridicare. Lanțul poate modifica apăsarea sau înclina caseta.
* 31 și 32 folosesc axe care rămân fixe în casetă la ridicarea de 66/70. La 32, B −12…16 impune compensare. Blocarea ghidajului este posibilă doar dacă B rămâne fix. Dacă B se mișcă în ciclu, ghidajul trebuie să urmărească B inclusiv la 34 oprit, cu verificarea rotirii induse a lui 32. 34.6 preia cuplu prin banda 34. Verifică aderența în ambele sensuri. Dacă patinează, studiază arbore intermediar cu transmisie pozitivă separată de la 34.1, tot cu M34.
* La +Y, 32 primește. La oprire toate se opresc împreună. La −Y, 32 returnează activ ramura către pliu, iar 31 preia pachetul. Cedarea este prin ieșirea cozii și ridicare pasivă. O roată liberă unidirecțională ar pierde antrenarea într-un sens. Confirmă că ramurile nu se tensionează, măsoară jocul la inversare și decalajul sub sarcină. Dacă 32 trebuie oprit separat, intercalează ambreiaj comandat și verifică rularea liberă. Jet numai după sens confirmat. W500 trece direct fără jet.

## Eforturi și montaj

La 1 Nm pe pinionul conducător de Ø60,89, diferența de tensiuni este circa 32,85 N. În ipoteza simplificată a redistribuirii egale, 20 N inițial ar da 36,4/3,6 N. Acesta este un exemplu, fără prescripție de pretensionare. Dimensionează din cuplul maxim măsurat inclusiv pornirea și inversarea, săgeată, uzură, sarcina radială și limitele producătorului. Adaugă rezervă de montaj și uzură peste cursele calculate.

Studiază exteriorul opus motoarelor, cu prelungirea fusurilor Ø20 F1, Ø25 la 34 și Ø20 la presoarele F2. Confirmă transmiterea cuplului prin capace și fusuri, butuci, pene, încovoierea în consolă, lagărele, accesul, carcasa și separarea lubrifiantului de textile. Dacă spațiul nu permite atac pe exterior, compară o pereche de roți dințate egale pe axe fixe pentru inversare, urmată de lanț deschis. CAD, puterea și protecțiile rămân de validat. Fabricația și probele motorizate rămân blocate.
"""
    (D/'R37_Transmisii.md').write_text(doc+comparison(data),'utf8')
    (D/'R37_Transmisii.json').write_text(json.dumps(dict(pas_mm=pitch,coborare_32=down,grupe=data),indent=2,ensure_ascii=False)+'\n','utf8')



def analyse(data):
    from verifica_tractiune import tube_inertia
    from geometrie import blade_position
    # 35 este desprinsă în 49. Bucla activă rămâne pe șase role.
    def neutral(axes):
        return loop([(y,z,r+math.copysign(.7,r)) for y,z,r in axes])
    wrap34=abs(neutral(t34[:4]+t34[5:])[2][4])
    for i,(q,all_axes,k) in enumerate(zip(data,[[f1(21)],[f1(22)],p31,p32],[1,1,0,3])):
        ax=all_axes[0]
        _,length,_=neutral(ax)
        beta=min(abs(neutral(row)[2][k]) for row in all_axes)
        d,p=q['diametre_neutre']
        mass=5*.06*1.8*length/1000
        face,wall=(444,3) if i<2 else (386,2)
        for j,(_,_,r) in enumerate(ax):
            r=abs(r)
            shaft=582 if i<2 else (172 if j==3 else 124)
            inertia=tube_inertia(r,r-wall,face)+2*tube_inertia(r-wall,10,8)+tube_inertia(10,0,shaft)
            mass+=inertia/((r+.7)/1000)**2
        q['masa_echivalenta_kg']=mass
        q['infasurare_minima_banda']=beta
        z=q['dinti'][2]
        gain=p/d*radius(20)/radius(z)
        q['poligonal_procente']=[100*(gain*math.cos(math.pi/20)-1),100*(gain/math.cos(math.pi/z)-1)]
        for r in q['viteze']:
            r['frecventa_angrenare_Hz']=20*r['rot_min_conducator']/60
        q['eforturi']=[]
        for m,a in ((.02,.3),(.04,.7),(.08,1.2)):
            f=3+mass*a+sum(m*1000/(abs(r)+.7) for _,_,r in ax)
            torque=f*p/2000
            load=torque*20/z/.9
            case=dict(acceleratie=a,frecare_tambur_Nm=m,rezistenta_N=f,cuplu_presor_Nm=torque,
                    cuplu_conducator_Nm=load,delta_lant_N=1000*load/radius(20),
                    normal_pasiv_N=[1.5*f/mu for mu in (.2,.3,.4)],
                    tensiune_slaba_banda_N=f/(5*math.expm1(.2*math.radians(beta))))
            if i==3:
                delta=2000*load/d
                case.update(infasurare_34_6=wrap34,delta_F_34=delta,
                      tensiune_slaba_34_pe_banda=[delta/(5*math.expm1(mu*math.radians(wrap34))) for mu in (.1,.2,.3)])
            q['eforturi'].append(case)
        # Proiecția reacției verticale aplicate direct pe axul presorului.
        reactions=[]
        delta=q['eforturi'][1]['cuplu_presor_Nm']*1000/radius(z)
        for pos in q['pozitii']:
            centers=[(y,h,r*(-1 if j==2 else 1)/2) for j,((y,h),r) in
                     enumerate(zip(pos['axe_YZ'],q['diametre_primitive']))]
            a,b=tangent(centers[1],centers[2])
            c,e=tangent(centers[2],centers[3])
            vz1=(a[1]-b[1])/math.dist(a,b)
            vz2=(e[1]-c[1])/math.dist(c,e)
            for sign in (-1,1):
                reactions.append((20+sign*delta/2)*vz1+(20-sign*delta/2)*vz2)
        q['componenta_Z_lant_N']=[min(reactions),max(reactions)]
    # Punct critic în proiecția pe Y/Z a bolțului lamei, fără ipoteză de coliziune 3D.
    g=nominal(data[0])['axe_YZ'][3]
    b,s=-12,-8.1
    pt=blade_position(b,s)
    data[0]['control_lama']=dict(B=b,swing=s,bolt=pt,distanta=math.dist(g,pt),ghidaj=g)


def nominal(q):
    return next(r for r in q['pozitii'] if r['decalaj']==[0,0])


def comparison(data):
    text="""
## Antrenare comună sau rulare pasivă

[Schema cinematică și punctele de control](R37_Transmisii.svg) arată **propunerea** la B=0 și H=0. Ridicarea rămâne pasivă în ambele variante. La rulare liberă, prosopul pornește și inversează întreaga casetă prin frecare. Cu lanț, motorul preia acest efort chiar înainte de captură. Presiunea necesară pentru tractarea textilei și pentru trecerea tivului rămâne de măsurat. În lipsa contactului, nici motorul comun nu poate trage prosopul.

| Presor | Masă echiv. kg | Rezistență N | Normală pasivă N | Cuplu adăugat Nm | ΔT lanț N | T minimă pe banda slabă N | Viteză instantanee față de jos |
|---|---|---|---|---|---|---|---|
"""
    for q in data:
        c=q['eforturi'][1]
        l,r=q['poligonal_procente']
        text+=f"| {q['pereche'].split()[-1]} | {q['masa_echivalenta_kg']:.2f} | {c['rezistenta_N']:.1f} | {c['normal_pasiv_N'][1]:.1f} | {c['cuplu_conducator_Nm']:.3f} | {c['delta_lant_N']:.1f} | {c['tensiune_slaba_banda_N']:.1f} | {l:+.2f}…{r:+.2f}% |\n"
    x=data[-1]['eforturi'][1]
    y=data[0]['control_lama']
    mid,high=[sum(q['eforturi'][j]['cuplu_conducator_Nm'] for q in data[2:]) for j in (1,2)]
    return text+f"""
**Ipoteze de comparație.** Metoda din [verifica_tractiune.py](../modules/Presoare/verifica_tractiune.py), cu pereți F1 de 3 mm și F2 de 2 mm. Masa echivalentă la suprafață este suma I/r² a tamburilor plus cinci benzi de 60 mm la 1,8 kg/m². Rezistența este masa echivalentă × 0,7 m/s² + Σ(0,04 Nm / rază neutră) + 3 N pentru flexare. Pasiv, N ≥ 1,5 × rezistență / 0,30 pentru cea mai slabă interfață, înainte de sarcina textilă. Lanțul are randament ipotetic 90%. JSON include scenarii redus și ridicat. Nu sunt incluse masele transmisiei, tensiunile de șoc sau pierderile lui 34.

La M34 cele două bucle cer în plus circa {mid:.2f} Nm în scenariul mediu și {high:.2f} Nm în cel ridicat. Verifică separat regimul de inversări. Pentru banda superioară tabelul folosește tensiunea minimă pe ramura slabă F/[5 × (exp(μβ) − 1)], β în radiani, μ=0,20 și sarcină distribuită egal. Pe 34.6, β={x['infasurare_34_6']:.2f}°, diferența totală de tensiuni pentru 32 este {x['delta_F_34']:.2f} N. Rezultă {' / '.join(f'{v:.2f}' for v in x['tensiune_slaba_34_pe_banda'])} N minim pe banda slabă la μ=0,10 / 0,20 / 0,30. Măsoară tensiunea pe fiecare ramură după inversare. Dacă 34.6 alunecă, se pierde sincronizarea chiar dacă lanțul rămâne în priză.

**Reacția lanțului pe glisiere.** La tensiune medie ipotetică 20 N și sarcina intermediară, proiecția pe Z a celor două forțe tangente pe axul superior este {data[0]['componenta_Z_lant_N'][0]:+.1f}…{data[0]['componenta_Z_lant_N'][1]:+.1f} N la 21 și {data[1]['componenta_Z_lant_N'][0]:+.1f}…{data[1]['componenta_Z_lant_N'][1]:+.1f} N la 22, peste toate pozițiile eșantionate și ambele sensuri. Semnul pozitiv descarcă apăsarea. Acesta este un efect unilateral la capătul axului, înainte de frecarea glisierelor, presupunând că ghidajele lanțului se sprijină pe peretele inferior. Verifică forțele pe ambele margini și la tiv unilateral.

**Efect poligonal.** Viteza pe un tronson drept este ωR cos φ, |φ| ≤ π/Z. Pe un pinion de 20, 19 și 16 dinți scăderea față de maxim este 1,23 / 1,36 / 1,92%. Ultima coloană combină extremele la conducător și presor, cu ramură ideală și ghidaje fără pulsație suplimentară. Nu este o limită garantată a buclei reale. Frecvența de angrenare este circa 19,3…32,2 Hz pentru 180…300 mm/s. Măsoară simultan suprafețele, nu doar turațiile medii. Verifică jocul la inversare, fazele, efectul deplasării ghidajului și patinarea sub tiv. Dacă lanțul perturbă apăsarea sau introduce decalaje inacceptabile, compară o curea sincronă cu dinți pe ambele fețe, tot de la motorul comun.

**Restricție nouă la 21.** La H21=0, B=−12 și lamă −8,1°, bolțul Ø12 din F1.scad trece la {y['distanta']:.2f} mm în proiecție de axa ghidajului Ø{2*radius(16):.2f} primitiv. Bolțul oglindit ocupă X1007…1031. Trebuie separat axial întregul ghidaj cu lanț, suport și apărătoare, inclusiv de levier și portlamă. Dacă mutarea spre exterior suprasolicită fusurile, schimbă traseul. Proiecția arată risc de interferență, fără verificare volumică. Soluția cu role pasive elimină aceste piese și lubrifierea suplimentară, dar cere proba forței din tabel. Prioritatea rămâne antrenarea comună.
"""

def diagram(data):
    from xml.etree import ElementTree
    navy,blue,green,grey,red='#183346','#235e92','#00796a','#526877','#ba4128'
    s=['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1200" viewBox="0 0 1600 1200">',
       '<title>R37 · transmisii cu lanț, vedere Y/Z</title><rect width="1600" height="1200" fill="#f3f6f7"/>']
    def label(x,y,msg,size=20,color=navy,bold=400,anchor='start'):
        s.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Arial" font-size="{size}" font-weight="{bold}" fill="{color}">{msg}</text>')
    def path(pts,color,width=3,fill='none'):
        coords=' '.join(f'{x:.2f},{y:.2f}' for x,y in pts)
        s.append(f'<polyline points="{coords}" stroke="{color}" stroke-width="{width}" fill="{fill}" stroke-linejoin="round"/>')
    def arrow(a,b,c=navy,m=10):
        x,y=b
        l=math.dist(a,b)
        u,v=(x-a[0])/l,(y-a[1])/l
        path([a,b],c,2)
        path([b,(x-m*u-m*v*.54,y-m*v+m*u*.54),(x-m*u+m*v*.54,y-m*v-m*u*.54),b],c,1,c)
    label(45,53,'R37   /   Lanțuri exterioare pentru presoare',36,navy,700)
    label(45,89,'Vedere Y/Z   ·   B = H = 0 mm   ·   34 în 49   ·   32 coborât cu 46 mm   ·   scări locale   ·   cercuri primitive',21,grey)
    arrow((1445,81),(1520,81))
    arrow((1445,81),(1445,25))
    label(1530,87,'+Y')
    label(1399,35,'+Z')
    for i,q in enumerate(data):
        x=40+770*(i%2)
        y=114+442*(i//2)
        sign=1 if i in (0,3) else -1
        src,_,dst=q['pereche'].split()
        title=['F1 A   ·   avans spre rost','F1 B   ·   după inversare','F2   ·   ieșire către 50','F2   ·   recepție dublă'][i]
        s.append(f'<rect x="{x}" y="{y}" width="750" height="424" rx="8" fill="#fff" stroke="#cfdae0"/>')
        label(x+20,y+34,title,24,navy,700)
        label(x+730,y+34,f"{src} → {dst}    /    20 : {q['dinti'][2]}",21,blue,700,'end')
        r=nominal(q)
        pts=[(a,b,rad/2*(-1 if j==2 else 1)) for j,((a,b),rad) in enumerate(zip(r['axe_YZ'],q['diametre_primitive']))]
        lo,bt,hi,tp=[fun(q[k]+direction*abs(q[2]) for q in pts) for k,direction,fun in [(0,-1,min),(1,-1,min),(0,1,max),(1,1,max)]]
        scale=min(640/(hi-lo),277/(tp-bt))
        def xy(p):
            return x+375+scale*(p[0]-(lo+hi)/2),y+202-scale*(p[1]-(bt+tp)/2)
        for j,c in enumerate(pts):
            a,b=xy(c)
            rad=abs(c[2])*scale
            col=[blue,grey,green,red if i==0 else grey][j]
            s.append(f'<circle cx="{a}" cy="{b}" r="{rad}" fill="#f7fafb" stroke="{col}" stroke-width="2"/>')
            label(a,b+6,[src,'G',dst,'C'][j],min(18,rad*.5),col,700,'middle')
            arc=[(a+.77*rad*math.cos(t),b+.77*rad*math.sin(t))
                 for t in ((1 if j!=2 else -1)*sign*(1.13+u*.06) for u in range(16))]
            path(arc,col,2)
            arrow(arc[-3],arc[-1],col,6)
            first,last=map(xy,tangent(c,pts[(j+1)%4]))
            if sign<0:
                first,last=last,first
            arrow(first,tuple((a+b)/2 for a,b in zip(first,last)),navy,12)
        outline=loop(pts)[0]
        path([xy(p) for p in outline+[outline[0]]],navy,3.8)
        label(x+20,y+378,['C   ·   verifică distanța la bolțul lamei','C   ·   cursă la ridicarea 22','M34   ·   cuplu și joc la inversare','34.6   ·   aderență la ambele sensuri'][i],19,red if i==0 else grey,700)
        label(x+20,y+405,f"{q['zale']} zale    /    pas 9,525 mm",18,grey)
        label(x+515,y+386,'Contact',19,green,700)
        arrow((x+660-sign*55,y+380),(x+660+sign*55,y+380),green,15)
    label(45,1035,'Măsurări la banc',24,navy,700)
    label(45,1070,'Albastru   ·   ax conducător',21,blue,700)
    label(404,1070,'Verde   ·   ax presor',21,green,700)
    label(730,1070,'G   ·   ghidaj fix      /      C   ·   ghidaj reglabil',21,grey,700)
    label(45,1106,'Verifică turațiile celor două axe, viteza ambelor benzi pe prosop și tensiunea ramurilor la pornire, ridicare și inversare.',21)
    label(45,1141,'Jos sunt reprezentate faze succesive. La inversarea lui 34, ambele transmisii F2 își schimbă sensul simultan.',21)
    label(45,1176,'Studiu geometric. Suporturile, apărătorile, jocurile axiale și închiderea discretă rămân de verificat.',19,grey)
    s.append('</svg>')
    svg='\n'.join(s)
    ElementTree.fromstring(svg)
    (D/'R37_Transmisii.svg').write_text(svg,'utf8')


if __name__=='__main__':
    data=main()
    save(data)
    diagram(data)


