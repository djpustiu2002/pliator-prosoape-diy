"""Audit C380. Fără comenzi hardware. Python 3.10+, numai biblioteca standard."""
from pathlib import Path
import math as m
import csv, io, json, sys

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
def read(path):
    return json.loads((PROJECT/path).read_text(encoding="utf-8"))
def scad(path, key):
    line = next(r for r in (PROJECT/path).read_text(encoding="utf-8").splitlines() if r.startswith(key+"="))
    return json.loads(line.split("=", 1)[1].strip().rstrip(";"))

def output(name, rows):
    stream = io.StringIO(newline="")
    fp = csv.DictWriter(stream, fieldnames=list(rows[0]), delimiter=";", lineterminator="\n")
    fp.writeheader()
    for r in rows:
        fp.writerow({k: round(v, 3) if isinstance(v, float) else v for k,v in r.items()})
    file = HERE/(name+".csv")
    if "--check" in sys.argv:
        assert stream.getvalue() == file.read_text(encoding="utf-8-sig"), name
    else:
        file.write_bytes(stream.getvalue().encode("utf-8-sig"))
    print(name, len(rows))

def roof(contour, radius):
    # Upper boundary of the union of disks swept along the belt edge.
    lines = []
    for (a,b),(c,d) in zip(contour, contour[1:]+contour[:1]):
        if c<a:
            a,b,c,d=c,d,a,b
        if d<350 and b<350:
            continue
        if c>a:
            slope = (d-b)/(c-a)
            norm = m.hypot(slope,1)
            offset = -radius*slope/norm
            lines.append((a+offset,c+offset,slope,b-slope*a+radius*norm))
    def top(y):
        z=max((k*y+h for a,c,k,h in lines if a<=y<=c),default=-1)
        for a,b in contour:
            if abs(a-y)<=radius and b+radius>z:
                z=max(z,b+m.sqrt(max(0.,radius**2-(a-y)**2)))
        assert z>0
        return z
    return top

def points(fn, start, end):
    n=m.ceil(abs(end-start)*2)
    return [(v,fn(v)) for v in (start+(end-start)*i/n for i in range(n+1))]

def length(track):
    return sum(map(m.dist,track,track[1:]))

def intercept(track, target):
    rem=target
    for a,b in zip(track,track[1:]):
        step=m.dist(a,b)
        if rem<=step:
            return a[0]+(b[0]-a[0])*rem/step
        rem-=step
    raise ValueError("Pistă scurtă")

def guards(recipe):
    base=['liber','pozitie_B_21_22','35_49' if recipe==1 else '35_47','37_in_cursa',
          '34_minus' if recipe==1 else '34_plus','rezervare','LF_terminat','AB_avans',
          'mijloc_F1','inversare_B','lama_jos','captura_F1','lama_sus','coada_LF_libera',
          'sincron_F1_34','front_F1']
    if recipe==2:
        base+=['preluare_32','oprire_F1_34','pozitie_35_in_cursa','compensare_traseu',
               '35_blocat_49','37_in_cursa','mijloc_F2','34_minus','F1_activ_sincron',
               'fereastra_J40','J40_unic','captura_F2']
    return base+['front_31','coada_F1_libera','coada_31','front_50','coada_50','oprire_confirmata','traseu_liber','reset']

def verify(recipe, events):
    # Ordered witnesses in one illustrative trace. Not a scan-based controller.
    wanted=guards(recipe)
    for i,channel in enumerate(events):
        if i>=len(wanted) or channel!=wanted[i]:
            return "BLOCAT"
    return "FINAL" if len(wanted)==len(events) else "BLOCAT"

def run():
    data=read("docs/R36_J40.json")
    f1=read("modules/F1/Audit_ciclu_R29.json")["formate"]
    floor={v[0]:v for v in scad("modules/Transport34/R31_Date_traseu34.scad","trasee")}
    nose=scad("modules/Presoare/F2_Iesire.scad","outlet_feed_yz")
    end=scad("modules/Presoare/F2_Iesire.scad","outlet_end_yz")
    tilt=m.atan2(nose[1]-end[1],nose[0]-end[0])
    lip=nose[0]-2*m.sin(tilt),nose[1]+2*m.cos(tilt)
    y0=2052.08
    top=roof(floor[49][2],0)
    z0=top(y0)
    continuation=z0+(top(y0+50)-z0)/50*(lip[0]-y0)
    gap=m.dist((y0,z0),lip)
    apron=m.dist(end,nose)
    runout=gap+apron
    assert continuation>lip[1]
    output("Iesire",[dict(Y34=y0-380,Z34=z0,Y50=lip[0]-380,Z50=lip[1],salt_Y=y0-lip[0],
                        urcare_Z=lip[1]-z0,marja_tangenta=continuation-lip[1],distanta_libera=gap,
                        lungime_tabla=apron,mu_static_limita=m.tan(tilt))])
    summaries,poses,tests,faults=[],[],[],[]
    for w,l,recipe in [(500,900,1),(700,1400,2),(700,1800,2),(900,1800,2)]:
        # The 70x180 case assumes the thickness and settings of 70x140.
        item=next(f for f in f1 if f["W_mm"]==w)
        acceptance={r["pozitie"]:r for r in data["candidats"] if r["format"]==item["id"]}
        seq=next(r for r in data["cycle"] if r["format"]==item["id"])
        first,last=acceptance[49 if recipe==1 else 47],acceptance[49]
        y,z=last["predare_YZ"]
        t=first["t6"]
        lf=l/(2**recipe)
        key=f"{w}x{l}"
        assert first["B_mm"]==item["B_initial_mm"] and last["p31"]["trece"]
        line=length(points(roof(floor[49][2],last["t_final"]/2),y,y0))
        assert abs(line-last["distanta_iesire"])<.5  # different sampling step vs R36
        extension=0.
        track_reserve=None
        if recipe==2:
            track_reserve=min(first["rezerva_pista"],last["rezerva_pista"])+first["avans"]-lf
            assert track_reserve>0 and first["p32"]["trece"] and seq["jet_a_hauteur"]
            a=roof(floor[47][2],t/2)
            stop=intercept(points(a,y,y+lf+20),lf)
            for phase in seq['poses']:
                p=phase['p']
                fn=roof(floor[p][2],t/2)
                drop=z-fn(y)
                if p in (47,49):
                    assert abs(drop-acceptance[p]["cadere_pana_la_fibra_mm"])<.05
                advance=length(points(fn,y,stop))
                if p==47:
                    zero=drop+advance
                    initial_drop=drop
                extension=drop+advance-zero
                poses.append(dict(format=key,pozitie=p,unghi_35=floor[p][4],Z_contact=fn(y),
                    segment_vertical=drop,Y_front_fix=stop-380,drum_34=advance,
                    delta_lungime_fix=extension,delta_lungime_pista_const=drop-initial_drop,
                    joc_P32_repaus=phase['P32_repos'] if l==item['L_mm'] else None))
        reserve_tail=l/2-lf-last['cadere_pana_la_fibra_mm'] if recipe==2 else None
        assert reserve_tail is None or reserve_tail>0
        summaries.append(dict(format=key,pliuri=recipe,B=first['B_mm'],H21=item['H21_mm'],H22=item['H22_mm'],
            Y_lama=item['Y_linie_pliu_mm']-380,Y_predare=y-380,Z_predare=z,Y_final_50=end[0]-380,
            canal_F1=length(item['canal']),grosime_intrare=t,grosime_finala=last['t_final'],
            sens_34='-Y' if recipe==1 else '+Y apoi -Y',
            P32_min=first['p32']['cursa_min_mm'] if recipe==2 else None,
            P31_min=last['p31']['cursa_min_mm'],P31_marja_la_max=last['p31']['limita_mm'],
            intrare_34=first['cadere_pana_la_fibra_mm'],inversare_34=lf if recipe==2 else None,
            index_mm_front_fix=extension,rezerva_34=track_reserve,rest_F1_la_pliu2=reserve_tail,
            J40_unghi_mediana=last.get('unghi_la_mediana'),linie_34_iesire=line,
            distanta_estim_front_pana_la_capat_50=line+runout,lungime_finala=lf,
            portiune_ramasa_pe_34_la_front_50=lf-runout))
        for speed in [120,160,200]:
            brake=speed*.04+speed**2/(2*800)
            for offset in (-20,0,20):
                for slip in (0,.1,.4):
                    # Additional lateral offset is a width envelope, not a fold success check.
                    tail=item["Y_linie_pliu_mm"]-380-l/2-(27.5+w/2*m.sin(m.radians(1)))
                    clear=max(0,1713-tail)/(1-slip)
                    tests.append(dict(format=key,v=speed,decentrare_X=offset,slip_LF=slip,
                        d_franare=brake,d_martor_LF=clear,martor_sub_260=clear<=260,
                        declansare_frana_34_de_la_contact=lf-brake if recipe==2 else None,
                        marja_laterala_50_proj=(450-w/3)/2-abs(offset),
                        depasire_reper_motor=speed>174))
        nominal=guards(recipe)
        assert verify(recipe,nominal)=='FINAL'
        for i,k in enumerate(nominal):
            trace=nominal[:i]+nominal[i+1:]
            assert verify(recipe,trace)=='BLOCAT'
            faults.append(dict(format=key,eveniment_absent=k,rang=i+1,rezultat='BLOCAT'))
        assert verify(recipe,guards(3-recipe))=='BLOCAT'
        assert verify(recipe,nominal[:-1]+['J40_unic','reset'])=='BLOCAT'
    for title,rows in [('Traseu',summaries),('Indexare',poses),('Scenarii',tests),('Martori',faults)]:
        output(title,rows)
if __name__=="__main__":
    run()
