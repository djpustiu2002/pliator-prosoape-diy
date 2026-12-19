"""C380. Timpi convenționali și interdicții de proces. Fără comenzi către utilaj."""
import csv
import io
import json
import math as m
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / 'aval'))
from simplificare import D_ROLA, FLOOR, ORDER, solve
from traseu import roof, length, points


def rows(path):
    with (ROOT / path).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter=';'))


def save(name, table):
    out = io.StringIO(newline='')
    writer = csv.DictWriter(out, fieldnames=list(table[0]), delimiter=";", lineterminator="\n")
    writer.writeheader()
    for r in table:
        writer.writerow({k: round(v, 4) if type(v) is float else v for k, v in r.items()})
    p = HERE / (name + ".csv")
    if "--check" in sys.argv:
        assert out.getvalue() == p.read_text(encoding="utf-8-sig"), name
    else:
        p.write_bytes(out.getvalue().encode('utf-8-sig'))
    print(name, len(table))


A = 800.0
DWELL_LF = (160+150+220+80)/1000  # Timpi din control/secventa.py
CAPTURE = .25   # ipoteză, lama și confirmarea prinderii F1
INDEX = .65     # ipoteză, schimbarea poziției 35 și confirmarea J40
CLEAR = .2      # ipoteză, confirmarea eliberării


def travel(distance, v):
    # Pornire și oprire, profil trapezoidal sau triunghiular.
    assert distance > 0 and v > 0
    return distance/v+v/A if distance >= v*v/A else 2*m.sqrt(distance/A)


def gate(w, logs):
    required = ['liber', 'rezervare_A', 'front_28', 'coada_28', 'LF_terminat',
                'capete_libere', 'B_avans', 'mijloc_F1', 'B_invers', 'captura', 'lama_sus']
    if w == 500:
        required += ['49_blocat', '34_minus', 'predare', '31A', '31B']
    elif w == 700:
        required += ['47_blocat', '34_plus', 'predare', '32', 'oprire_AB34',
                     '37_in_cursa', 'compensare', '49_blocat', 'centru2',
                     '34_minus', 'J40', 'captura2', '31A', '31B']
    else:
        return False
    required += ['coada_F1', 'front_50', 'coada_50', 'confirmare_liber']
    # Contract de completitudine, nu impune ordinea totală a fronturilor.
    if logs is None:
        return required
    if sorted(logs) != sorted(required):
        return False
    constraints = [('liber', 'rezervare_A'), ('rezervare_A','front_28'), ('front_28','coada_28'),
                   ('coada_28','LF_terminat'), ('LF_terminat','B_avans'), ('B_avans','mijloc_F1'),
                   ('mijloc_F1','B_invers'), ('B_invers','captura'), ('captura','lama_sus'),
                   ('captura','predare'), ('capete_libere','predare'), ('49_blocat','34_minus'),
                   ('34_minus','31A'), ('31A','31B'), ('31B','front_50'), ('front_50','coada_50'),
                   ('coada_F1','confirmare_liber'), ('coada_50','confirmare_liber')]
    if w == 500:
        constraints += [('34_minus','predare'), ('predare','31A')]
    else:
        seq = ['47_blocat','34_plus','predare','32','oprire_AB34','37_in_cursa','compensare',
               '49_blocat','centru2','34_minus','J40','captura2','31A']
        constraints.extend(zip(seq,seq[1:]))
    return all(logs.index(x)<logs.index(y) for x,y in constraints)


def run():
    assert D_ROLA == 63 and len(FLOOR)==9
    outlines=rows('aval/Traseu.csv')
    lip=next(r for r in rows('aval/Iesire_50.csv') if r['solutie']=='C380_50' and r['pozitie']=='49')
    rule=rows('Reglaje_compact.csv')
    limit=float(next(r['segment_coborare'] for r in rows('Bucla19.csv')
                     if r['scurtare']=='380' and r['reglaj']=='0'))
    plate=m.hypot(float(lip['salt_Y']),float(lip['delta_Z'])) + m.hypot(190,52)
    span=1000*json.loads((ROOT/'ansamblu/C380_700.json').read_text(encoding='utf-8'))['gabarit_m'][2]
    geom=[]; cycles=[]; faults=[]; envelope=[]; lateral=[]
    for w,l,t in [(500,900,15),(700,1400,20)]:
        key=f'{w}x{l}'
        d=next(r for r in outlines if r['format']==key)
        settings=next(r for r in rule if int(r['W'])==w and int(r['L'])==l and
                      float(r['corectie_F1'])==float(r['slip'])==0)
        channel=float(d['canal_F1'])
        b=int(d['B'])
        ref=float(d['Y_predare'])+380
        axis=float(d['Y_lama'])
        drop_ref=float(d['Z_predare'])
        final=float(d['lungime_finala'])
        double=(w==700)
        dlf=float(settings['prag_LF_de_la_intrare'])+float(settings['anticipare'])
        df1=float(settings['prag_F1_de_la_restart'])+float(settings['anticipare'])
        drift=max(float(r['drum_martor']) for r in rule if int(r['W'])==w and int(r['L'])==l)
        assert abs(df1-axis+650)<.001
        # Amprente utile din COTE_COMERCIALE. Intervalul textil păstrează lățimea g de la LF.
        belts19=[(c-r/2,c+r/2) for c,r in [(i,42) for i in (-120,-72,-24,24,72,120)]+[(-160,26),(160,26)]]
        belts21=[(i*94-30,i*94+30) for i in range(-2,3)]
        belts34=[(i*94-40,i*94+40) for i in range(-2,3)]
        belts31=[(i*80-30,i*80+30) for i in range(-2,3)]
        for offset in range(-20,21):
            g=w/3-10
            def common(first,second):
                return sum(max(0,min(c,d,offset+g/2)-max(a,b,offset-g/2))
                    for a,c in first for b,d in second)
            lateral.append(dict(W=w,X=offset,g=g,sprijin_19_21=common(belts19,belts21),
                sprijin_19_20=common(belts19,belts34),sprijin_34_31=common(belts34,belts31),
                rezerva_sort_50=(450-w/3)/2-abs(offset)))
        for goal in (4000,3700,3500):
            envelope.append(dict(W=w,L=l,obiectiv=goal,lungime_model=span,exces=span-goal,
                Y_front_D=axis+l/2,minim_intre_fata_si_front=1050+axis+l/2,
                rezerva_fara_role=goal-(1050+axis+l/2)))
        for thick in (t,24):
            cover=thick*(2 if double else 1)
            for p in FLOOR:
                # F1→34 preia la 49 (mic) sau 47 (mare). Alte poziții sunt controale.
                surface=roof(list(FLOOR[p].exterior.coords),thick/2)
                gap=drop_ref-surface(ref)
                name='32' if double else '31A'
                arm=solve(name,b,p,thick)
                lead=length(points(surface,ref,arm['Y_contact']+380))
                allowed=('preluare' if p==(47 if double else 49) else
                         'indexare' if double and p in ORDER[1:-1] else
                         'inversare' if double and p==49 else 'interzis')
                geom.append(dict(W=w,t6=thick,pozitie=p,etapa=allowed,loc_predare_Y=ref-380,
                    gol_la_fibra=gap,rezerva_coada_la_contact=l/2-channel-gap,
                    presor=name,distanta_pe_34=lead,rezerva_lungime=final-lead if double else final-gap-lead,
                    ridicare=arm['Z_mobil']-solve(name,b,p,0)['Z_mobil'],
                    joc_F1=arm['joc_F1'],joc_J40=arm['joc_J40']))
            out=roof(list(FLOOR[49].exterior.coords),cover/2)
            contacts=[solve(i,b,49,cover)['Y_contact']+380 for i in ('31A','31B')]
            a,b1=contacts
            length_a=length(points(out,ref,a))
            line=length(points(out,ref,2052.08))
            assert a>b1>2052.08
            if thick==t:
                assert abs(line-float(d['linie_34_iesire']))<.03
            gap49=drop_ref-roof(list(FLOOR[49].exterior.coords),thick/2)(ref)
            gap47=drop_ref-roof(list(FLOOR[47].exterior.coords),thick/2)(ref)
            confirm=min(final-gap49-length_a,final-length(points(out,a,b1)),
                        final-length(points(out,b1,2052.08)))
            for rate in (10,20,30,40):
                v=rate*1000/60
                first=channel+gap47+final if double else 0
                advance=line+plate+final+(0 if double else channel+gap49)
                extra=gap49-gap47 if double else 0
                assert not double or travel(extra,v)<=INDEX
                # LF, avans la F1, coborâre + avans spate, inversare + confirmare finală.
                elapsed=travel(dlf,v)+DWELL_LF+travel(df1,v)+CAPTURE
                if double:
                    elapsed+=travel(first,v)+INDEX
                end=elapsed+travel(advance,v)+CLEAR
                upper=3600*v/(dlf+df1+l/2)
                for ms in (20,40,80):
                    stop=v*ms/1000+v*v/(2*A)
                    cycles.append(dict(W=w,L=l,t6=thick,t_final=cover,v_m_min=rate,latenta_ms=ms,
                        avans_LF=dlf,avans_F1=df1,oprire=stop,prag_LF=dlf-stop,prag_F1=df1-stop,
                        prag_34_de_la_predare=350-stop if double else None,
                        martor_max=drift,marja_260=limit-260-stop,marja_80=limit-80-stop,
                        rezervare_min_s=(dlf+df1+l/2)/v,plafon_ideal_h=upper,
                        de_la_fotocelula_la_LF_s=travel(dlf,v),LF_la_F1_s=travel(df1,v),
                        timp_spre_spate_s=travel(first,v) if double else 0,
                        timp_evacuare_s=travel(advance,v),ocupare_stopuri_s=end,ritm_teoretic_h=3600/end,
                        rezerva_lant_contact_mm=confirm,compensare_pista_const=extra,
                        coada_pe_34_la_front_50=final-plate,
                        depasire_600=end>6,depasire_800=end>4.5))
        logs=gate(w,None)
        assert gate(w,logs)
        for event in logs:
            faults.append(dict(W=w,test='absent_'+event,blocat=not gate(w,[i for i in logs if i!=event])))
        for event in ('front_28','J40','34_plus','34_minus'):
            faults.append(dict(W=w,test='suplimentar_'+event,blocat=not gate(w,logs+[event])))
        j=logs.copy()
        j.remove('49_blocat')
        j.append('49_blocat')
        faults.append(dict(W=w,test='49_tardiv',blocat=not gate(w,j)))
    assert len(geom)==36 and len(cycles)==48 and all(r['blocat'] for r in faults)
    assert all(r['rezerva_lungime']>0 and r['joc_F1']>0 and r['joc_J40']>0 for r in geom)
    assert all(r['rezerva_lant_contact_mm']>0 and r['martor_max']<80 for r in cycles)
    for r in cycles:
        if r['latenta_ms']==40:
            assert (r['marja_260']>0)==(r['v_m_min']==10)
            assert (r['marja_80']>0)==(r['v_m_min']<=30)
    assert len(lateral)==82 and abs(min(k['sprijin_19_21'] for k in lateral)-82.667)<.001
    for tag,table in [('Pozitii34',geom), ('Ocupare',cycles), ('Evenimente',faults),
                      ('Lungime',envelope), ('Amprente',lateral)]:
        save(tag,table)


if __name__=='__main__':
    run()
