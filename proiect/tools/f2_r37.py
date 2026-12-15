"""Studiu geometric F2. Rulare din rădăcină cu python -B proiect/tools/f2_r37.py."""
import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / 'modules/Presoare'
T = ROOT / 'modules/Transport34'
D = ROOT / 'docs'
sys.path[:0] = [str(P), str(T)]
from verifica_j40_r36 import assignment, curves, top, assess
from prelungeste_traseu34 import contours, compensate, neutral_length, receiving_tangent
from shapely import LineString, Point, Polygon
from shapely.affinity import translate
from shapely.ops import substring


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


records = {r[0]:r for r in assignment(T/'R31_Date_traseu34.scad', 'trasee')}
formats = read(P.parent/'F1/Audit_ciclu_R29.json')['formate']
p31, p32 = curves(P/'R35_Traseu.scad', 0)
target = neutral_length(records[47][1])
j_y, j_z = assignment(P/'F2_Jeturi.scad', 'f2_jet_axes')[1]
angle = assignment(P/'F2_Jeturi.scad', 'f2_jet_down_degrees')[1]
radius = assignment(P/'F2_Jeturi.scad', 'f2_jet_od')[1]/2
lo, hi = assignment(T/'R27_SC50_35.scad', 'station_angle')


def piston(theta):
    # Levierul și prinderea din R27_SC50_35. Nu se folosește cilindrul istoric R25.
    return math.sqrt(325**2 + 50**2 + 2*325*50*math.sin(math.radians(theta-(hi+lo)/2)))


def motion():
    with (T/'R25_Cursa_34.csv').open(encoding='utf-8-sig') as file:
        for r in reversed(list(csv.DictReader(file))):
            a = float(r['theta35'])
            if not lo-1e-6 <= a <= hi+1e-6:
                continue
            axes = [q[:] for q in records[47][1]]
            axes[4][:2] = [float(r['Y35']),float(r['Z35'])]
            axes[2][1] = float(r['Z37'])
            compensate(axes,target)
            assert abs(neutral_length(axes)-target)<1e-5
            out, _, engaged = contours(axes)
            yield a, axes, Polygon(out), engaged


def line(floor, y, end, t):
    skin = floor.buffer(t/2,quad_segs=40)
    arc = LineString(skin.exterior.coords)
    a,b = (arc.project(Point(u,top(skin,u))) for u in (y,end))
    s = substring(arc,a,b)
    if s.length > 1.5*abs(end-y):
        start,finish = (0,arc.length) if a<b else (arc.length,0)
        s = LineString(list(substring(arc,a,start).coords)+list(substring(arc,finish,b).coords))
    assert s.length < 1.5*abs(end-y)
    return s


def profile(f, down=0):
    return [(h,translate(o,xoff=f['B_initial_mm'],yoff=-down)) for h,o in p32]


def geometry(floor, axes, f):
    y,z = f['canal'][-1]
    t = 2*f['grosime_semipliu_ipoteza_mm']
    b = f['B_initial_mm']
    j = Point(j_y+b,j_z)
    right = receiving_tangent(axes)[1][0]
    route = line(floor,y,right,t)
    a = substring(route,0,f['L_mm']/4)
    exit_path = line(floor,y,2052.08,2*t)
    ray = j_z-(j.x-y)*math.tan(math.radians(angle))
    return a,exit_path,t,j,ray,route.length-a.length


def scan():
    rows=[]
    profiles=[profile(f) for f in formats[1:]]
    for a, axes, floor, engaged in motion():
        row=dict(theta=a,procent=100*(hi-a)/(hi-lo),interax=piston(a),z37=axes[2][1],contact_35=engaged)
        for f,pr in zip(formats[1:],profiles):
            inc,out,t,j,ray,left = geometry(floor,axes,f)
            row[f['id']] = dict(z34=top(floor,f['canal'][-1][0]),
                g31=out.distance(p31[-1][1])-t,g32=inc.distance(pr[0][1])-t/2,
                J40=inc.distance(j)-radius-t/2,abatere=ray-inc.coords[0][1])
        rows.append(row)
    assert abs(rows[0]['theta']-hi)<1e-5 and abs(rows[-1]['theta']-lo)<1e-5
    return rows


def contact(path,shape,t):
    inside=path.intersection(shape.buffer(t/2,quad_segs=40))
    assert not inside.is_empty
    from shapely import get_coordinates
    return min(path.project(Point(v)) for v in get_coordinates(inside))


def study():
    rows=scan()
    baseline=read(D/'R36_J40.json')['candidats']
    for case in baseline:
        if case['pozitie'] in (49,47) and case['p32']:
            r=rows[0 if case['pozitie']==47 else -1][case['format']]
            assert abs(r['g31']-case['p31']['limita_mm'])<.01
            assert abs(r['g32']-case['p32']['repaus_mm'])<.01

    axes=records[49][1]
    floor=Polygon(records[49][2])
    paths=[geometry(floor,axes,f) for f in formats[1:]]
    options=[]
    for down in range(61):
        gaps=[]
        for f,(inc,out,t,j,ray,left) in zip(formats[1:],paths):
            pr=profile(f,down)
            gaps.extend([floor.distance(pr[0][1]),t/2-inc.distance(pr[0][1]),
                         inc.distance(pr[-1][1])-t/2])
        options.append(dict(coborare=down,minim=min(gaps)))
    good=[q['coborare'] for q in options if q['minim']>=3]
    best=max(options,key=lambda q:q['minim'])['coborare']
    results=[]
    for f,(inc,out,t,j,ray,left) in zip(formats[1:],paths):
        pr=profile(f,best)
        s32=contact(inc,pr[0][1],t)
        s31=contact(out,p31[0][1],2*t)
        l=inc.length
        w=f['W_mm']
        hits=[x for x in range(502,899,22) if abs(x-700)<=w/6]
        ray_line=LineString((j,(inc.coords[0][0],ray)))
        results.append(dict(id=f['id'],B=f['B_initial_mm'],t=t,t_final=2*t,
             g_34_32=floor.distance(pr[0][1]),p32=assess(inc,t,pr),p31=assess(out,2*t,p31),
             cursa=l,rezerva_pista=left,contact32=s32,contact31=s31,suprapunere=l-s32-s31,
             cadere=f['canal'][-1][1]-inc.coords[0][1],jet_Z=ray,
             jet_eroare=ray-inc.coords[0][1],jet_activ_mm=t/2-abs(ray-inc.coords[0][1]),
             jet_32=min(ray_line.distance(p) for _,p in pr),
             jet_34=ray_line.distance(floor),jet_avans=inc.distance(j)-t/2-radius,
             orificii_sub_material=hits,
             sectiuni=[dict(procent=100*i/4,front_receptionat_YZ=list(inc.interpolate(l*i/4).coords[0]),
                 pliu_spre_31_YZ=list(out.interpolate(l*i/4).coords[0]),
                 capat_ramura_32_YZ=list(inc.interpolate(l*(1-i/4)).coords[0]))
                 for i in range(5)]))

    return rows, options,good,best,results



def save(rows,options,good,best,results):
    keys=[f['id'] for f in formats[1:]]
    valid=[r['theta'] for r in rows if all(r[k]['g31']>=.15 and r[k]['g32']<0 for k in keys)]
    z=[r['z37'] for r in rows]
    piston48=piston(records[48][4])
    def reserve(a):
        return min(q['t']/2-abs(q['jet_eroare']-(j_y+q['B']-f['canal'][-1][0])*
                         (math.tan(math.radians(a))-math.tan(math.radians(angle))))
                   for q,f in zip(results,formats[1:]))
    opt=max(range(4000,4701),key=lambda a:reserve(a/100))/100
    doc=dict(unitati='mm, grade, procente',interax_48=piston48,lungime_neutra=target,
             unghiuri_comune_fara_modificari=valid,cursa_47_49=rows,
             coborari_32=options,coborare_aleasa=best,pozitia_49=results,
             J40=dict(unghi_studiat=opt,rezerva=reserve(opt),arie_19=19*math.pi*.6**2,
                      arie_tub=math.pi*5**2))
    def clean(v):
        if isinstance(v,float): return round(v,5)
        if isinstance(v,list): return [clean(i) for i in v]
        if isinstance(v,dict): return {k:clean(i) for k,i in v.items()}
        return v
    (D/'R37_F2.json').write_text(json.dumps(clean(doc),ensure_ascii=False,indent=2)+'\n','utf8')
    md=f"""# F2 și J40 · studiu R37 în secțiunea Y/Z

**Candidat pentru banc**. Menține 34 în 49 la toate formatele. Coboară virtual întreaga casetă 32 cu {best} mm, solidară cu B. Păstrează 31, 35 și 37. Blochează mecanic 35 în 49 înaintea studiului cu 32 coborât. Anvelopa de repaus coborâtă intră în banda din 47. Trebuie reproiectate fixările, ghidajul, ferestrele, transmisia și verificate toate cursele în 3D. CAD R36 rămâne neschimbat. Fabricația și probele motorizate rămân blocate.

## Verificarea auditului

[Calculul](../tools/f2_r37.py) se repetă cu `python -B proiect/tools/f2_r37.py` și Shapely 2. Folosește canalul din Audit_ciclu_R29, contururile coaxiale R35_Traseu, F2_Jeturi, traseul extins R31 și R27_SC50_35. [Datele](R37_F2.json) cuprind {len(rows)} poziții în domeniul direct, reconstruite din coordonatele R25 cu compensarea lungimii neutre {target:.3f}. Sunt eșantioane, fără garanție între ele.

* În 47, marja la deschiderea maximă 31 este +2,22 / −5,78 / −29,78. În 49, 32 lasă liber 35,57 / 31,95 / 20,33 la repaus. Câmpul R36 „trece” indică spațiu, fără a proba tracțiunea. Numărul de unghiuri comune cu g31 ≥ 0,15 și g32 < 0 pe toate dublele este {len(valid)}.
* 48 cere {records[48][4]:.3f}° și interax {piston48:.2f} față de 290…365 teoretic. Opritoarele 49 și 47 corespund la {piston(lo):.2f} și {piston(hi):.2f}. În 49 rola 35 pierde contactul cu banda. Z37 variază între {min(z):.3f} și {max(z):.3f} din 325…371. Forța arcurilor și săgeata pe deschiderea liberă de 994 rămân de măsurat.

| Parcurs unghiular 47→49 | Z34 la W700 / 900 / 1000 | Joc 32 la repaus | Z37 |
|---|---|---|---|
"""
    for i in range(5):
        r=min(rows,key=lambda x:abs(x['procent']-25*i))
        def triple(field): return ' / '.join(f'{r[k][field]:.2f}' for k in keys)
        md+=f"| {r['procent']:.2f}% | {triple('z34')} | {triple('g32')} | {r['z37']:.2f} |\n"
    md+=f"""
## 49 fix · căutare verticală de 0…60 mm, pas 1

La {min(good)}…{max(good)} mm rămân cel puțin 3 mm în model pentru jocul gol 34–32, contactul la repaus și trecerea la ridicare maximă. Prag exploratoriu. Alegerea maximizează minimul celor trei valori. Contactul geometric se calculează prin suprapunere cu anvelopa la repaus, limitată numeric la jumătatea grosimii. Deschiderile se caută din 2 în 2 mm. Grosimile sunt ipoteze.

| Format | Intrare→ieșire | Ridicare 32 / 31 | Marjă maxim deschis 32 / 31 | Cădere F1 | Suprapunere ideală | Orificii în lățime |
|---|---|---|---|---|---|---|
"""
    for q in results:
        a,b=q['p32'],q['p31']
        md+=f"| {q['id']} | {q['t']:g}→{q['t_final']:g} | {a['cursa_min_mm']} / {b['cursa_min_mm']} | {a['limita_mm']} / {b['limita_mm']} | {q['cadere']:.2f} | {q['suprapunere']:.2f} | {len(q['orificii_sub_material'])}/19 |\n"
    md+=f"""
Suprapunerea este L/4 minus distanțele de la predare la primul contact cu 32 la avans și 31 la întoarcere. Presupune avans egal, fără alunecare, două ramuri ideale și capete rotunde. Secțiunile din JSON descriu separat avansul și inversarea. Căderea liberă, rezerva textilă în F1, tivul și curbura pliului pot consuma această marjă. Verifică pe banc frontul, coada, pliul F1 și mijlocul marcat, apoi fără marcaj. Măsoară vitezele la contact, forța, alunecarea și cedarea sincronă F1. W500 rămâne direct −Y prin 31 spre 50 fără jet. Cele trei duble avansează +Y apoi inversează o dată spre −Y.

## J40 și alternative

La 43° raza trece la numai {reserve(angle):.2f} mm vertical de marginea cea mai apropiată a anvelopei în cazul critic. Căutarea 40…47° la 0,01° dă {opt:.2f}° cu minimum {reserve(opt):.2f} mm. Testează suport blocabil reglabil și zone de 11/13/15 găuri pentru pachet centrat W/3. Aria geometrică 21,49 mm² la 19 găuri față de 78,54 în tub nu determină debitul. Măsoară presiunea dinamică la capete și centru, debitul normalizat, consumul per impuls și uniformitatea. Comandă numai după confirmarea sensului −Y, poziției și disponibilității 31.

Alternativa 47→49 cere un ghidaj sincronizat pe coborârea de 57,81…59,36 și timp de indexare. O lamă suplimentară cere acționare, protecție, rost și întreținere, cu traseu frontal încă nedemonstrat. Se preferă pentru studiu 49 fix, fără indexare sub prosop. Decizia depinde de proba căderii și capturii, în special W700. Costurile și timpul real rămân necunoscute.
"""
    (D/'R37_F2.md').write_text(md,'utf8')
    print(len(valid),best,opt)


if __name__=='__main__':
    save(*study())
