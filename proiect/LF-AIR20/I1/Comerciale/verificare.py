"""Verificări locale C380-M și gabarite ipotetice de acces, în mm. Fără scrieri implicite."""
from __future__ import annotations
import argparse, csv, hashlib, io, json, re
from pathlib import Path
import numpy as np
import trimesh as tm
import manifold3d as mf

AICI = Path(__file__).resolve().parent
BAZA = AICI.parents[1] / 'mese/Mese_C380.glb'
SHA = '50d70f36d88744fb8c5febb2cd76cfd58bfb76b87026e9af7415f8ee75247b99'
CADRU = 'Cadru și racorduri '
OBRAJI = 'F1 · carcase 01'

def citire(cale):
    scena = tm.load(cale, force='scene', process=False)
    noduri = {}
    for nume in sorted(scena.graph.nodes_geometry):
        t, cheie = scena.graph[nume]
        m = scena.geometry[cheie].copy()
        m.apply_transform(t)
        m.vertices = m.vertices[:, [0, 2, 1]] * [1000, -1000, 1000]
        noduri[nume] = m
    return noduri


def separat(m):
    p = m.copy()
    p.merge_vertices()
    return p.split(only_watertight=False)


def corp(p):
    a = mf.Mesh(np.asarray(p.vertices, dtype='float32', order='C'),
                np.asarray(p.faces, dtype='uint32', order='C'))
    a.merge()
    b = mf.Manifold(a)
    assert b.status() == mf.Error.NoError and b.volume() > 0
    return b


def verificare():
    assert hashlib.sha256(BAZA.read_bytes()).hexdigest() == SHA, 'Altă bază C380-M'
    g = citire(BAZA)
    assert len(g) == 1165
    domeniu = 'C380-M'
    rezultate = {}
    randuri = []
    limite = {n: m.bounds for n, m in g.items()}
    cache = {}
    variante = {}

    def proba(nume, loc, d, lung, centru, rot=(0, 0, 0), exclude=(), delta=0):
        # Centrul este punctul de plecare, sensul axei locale +Z după rotație.
        u = mf.Manifold.cylinder(lung, d/2, d/2, 64).rotate(rot).translate(centru)
        box = np.asarray(u.bounding_box()).reshape(2, 3)
        obst = {}
        for n, bb in limite.items():
            if n in exclude:
                continue
            # La sondele pentru B se translatează numai cei doi obraji ai casetei.
            if n == OBRAJI and delta:
                if delta not in variante:
                    variante[delta] = obraji_ficsi + obraji_mobili.translate([0, delta, 0])
                m = variante[delta]
                bb = np.asarray(m.bounding_box()).reshape(2, 3)
            else:
                m = None
            if (np.minimum(box[1], bb[1]) - np.maximum(box[0], bb[0]) < 0.0001).any():
                continue
            if m is None:
                if n not in cache:
                    cache[n] = corp(g[n])
                m = cache[n]
            volum = (u ^ m).volume()
            if volum > 0.01:
                obst[n] = round(volum, 2)
        randuri.append([domeniu, nume, loc, delta, *(round(float(x), 3) for x in centru), d, lung,
                        ' / '.join(obst) or '—', ' / '.join(map(str, obst.values())) or '—'])
        return bool(obst)

    # Verificări de secțiune. Diametre aproximative, extrase din poligoanele GLB.
    sectiuni = [('A', (CADRU+'05', 624), ('F1 · carcase 02', 629),
                  [374.5, 1025.5], [2130, 2210, 2350, 2420]),
                 ('B', (CADRU+'05', 650), ('F1 · ghidaje 02', 655),
                  [370, 420, 980, 1030], [2650, 3055, 3460])]
    for k, placa, talpa, xs, ys in sectiuni:
        for n, z in (placa, talpa):
            curbe = g[n].section((0, 0, 1), (0, 0, z)).discrete
            gauri = [((q.min(axis=0) + q.max(axis=0)) / 2)[:2] for q in curbe
                     if np.max(np.abs(np.ptp(q, axis=0)[:2] - 9)) < 0.03]
            assert len(gauri) == len(xs) * len(ys)
            for x in xs:
                for y in ys:
                    assert min(np.linalg.norm(p - [x, y]) for p in gauri) < 0.02
    piese = separat(g[OBRAJI])
    assert len(piese) == 4
    obraji_ficsi = corp(tm.util.concatenate([m for m in piese if m.bounds[1, 1] < 2460]))
    obraji_mobili = corp(tm.util.concatenate([m for m in piese if m.bounds[0, 1] > 2476]))
    for k, _, _, xs, ys in sectiuni:
        jos, sus = (620, 654) if k == 'A' else (646, 676)
        for x in xs:
            for y in ys:
                assert not proba(k, 'tijă +Z', 8, sus-jos, (x,y,jos))
                for dy in ([0] if k == 'A' else [0, -12, -7, 16]):
                    for d, lung in ((16, 10), (20, 25)):
                        proba(k, 'sub placă +Z', d, lung, (x, y, jos-lung), delta=dy)
                        proba(k, 'peste talpă +Z', d, lung, (x, y, sus), delta=dy)
    for n, p in g.items():
        if n.startswith('Stud_') and n.endswith('_piulita'):
            # Sens +Z local din axa principală a tijei; piulița are fața normală la ea.
            cod = n.removesuffix('_piulita')
            ax = np.linalg.eigh(np.cov(g[cod].vertices.T))[1][:, -1]
            ax *= np.sign(ax[2])
            c = p.bounds.mean(axis=0)
            fata = c + ax * ((p.vertices-c) @ ax).min()
            unghi = np.degrees(np.arctan2(-ax[1], ax[2]))
            assert abs(unghi - 0.512) < 0.003
            proba(cod, 'spre piuliță +Z local', 12, 30, fata-ax*30, (unghi, 0, 0),
                  (n, cod, cod+'_bucsa'))
        if n.startswith('R17_') and n.endswith('_piulita'):
            cod = n.removesuffix('_piulita')
            centru = p.bounds.mean(axis=0)
            centru[0] = p.bounds[1, 0]
            proba(cod, 'dinspre piuliță +X', 20, 25, centru, (0,90,0), (n, cod+'_M8'))
    assert sum(r[1].startswith('Stud_') and r[-1]!='—' for r in randuri) == 91

    # Coordonatele nominale ale secțiunilor, nu grosimi sau toleranțe garantate.
    for n in (CADRU+'01', CADRU+'02', CADRU+'03', CADRU+'05', 'LF_Punte', 'LF_Stalp_-1',
              'LF_Stalp_1', 'Masa operatorului 12', 'B_IEC63_B14','Lonjeroane fixe și suporturi 34 01',
              'Lonjeroane fixe și suporturi 34 02', OBRAJI, '34 · pereti 01'):
        rezultate[n] = sorted([p.bounds.ravel().round(2).tolist() for p in separat(g[n])
                               if max(p.extents)>10])
    rezultate['anvelopă_xyz'] = [list(np.min([p.bounds[0] for p in g.values()], 0).round(3)),
                                 list(np.max([p.bounds[1] for p in g.values()], 0).round(3))]

    # Intersecția proiecțiilor pe X ale benzilor. Fără ipoteză de forță sau de contact pe YZ.
    def benzi(prefix):
        return sorted([p.bounds[:, 0].round(2).tolist() for n, m in g.items()
                       if n.startswith(prefix) for p in separat(m)])
    x = {k: benzi(pref) for k, pref in [('19', 'Comuna_19_'), ('20','F1 · benzi 02'),
         ('21','F1 · benzi 03'), ('22','F1 · benzi 04'), ('34','34 · banda 01'),
         ('31A','Banda_P31A_'), ('31B','Banda_P31B_'), ('32','Banda_P32_')]}
    assert len(x['19']) == 8 and all(len(v)==5 for k,v in x.items() if k!='19')
    rezultate['benzi_X'] = x
    zone = []
    for a,b in [('19','21'), ('20','22'), ('19','20'), ('34','32'), ('34','31A'), ('34','31B')]:
        for w in [500,700]:
            if w == 500 and b == '32':
                continue  # traseu exclus W500
            for delta in [0, -10, 10]:
                semilatime = (w/3-10)/2
                xx = 700+delta
                comune = [(max(l,i,xx-semilatime),min(r,j,xx+semilatime))
                          for l,r in x[a] for i,j in x[b]]
                seg = [(u,v) for u,v in comune if u<v]
                total = sum(v-u for u,v in seg)
                zone.append([a+'/'+b, w, round(semilatime*2,2), delta, round(total,2),
                             round(100*total/(semilatime*2),1), ' / '.join(f'{u:.2f}…{v:.2f}' for u,v in seg)])
    # Cinematica LFM-C. Uniunea proiecțiilor pe X, nu o probă de trecere peste fante.
    contract = json.loads((AICI.parent/'LFM/interfata.json').read_text(encoding='utf8'))
    assert (contract['W_min'], contract['W_max']) == (500,700)
    assert contract['dinti'] * contract['pas_curea'] == 100 == contract['avans_pe_rotatie_iesire_pe_parte']
    assert contract['pasi_intregi_motor_rot'] == 200 and contract['raport'] == 10
    assert contract['pas_liniar_pe_parte'] == 0.05 and contract['viteza_pe_parte'] == 5
    nominal = {e['W']:e for e in contract['repere']}
    assert set(nominal) == {500,600,700} and nominal[600]['L'] is None
    calc_lfm = []
    # Suprapunerea e liniară pe porțiunile dintre trecerile unei muchii peste un capăt.
    # Xst = 725 - W/6; laturile sunt oglinzi față de 700 în această proiecție.
    valori = {500,600,700}
    for banda in x['19']:
        for margine in banda:
            for offset in [-20,20]:
                w = 6*(725+offset-margine)
                if 500<w<700:
                    valori.add(int(w) if w.is_integer() else w)
    assert sorted(valori) == [500,540,576,588,600,624,700]
    for w in sorted(valori):
        g_ext = w/3-10
        du = (w-500)/6
        xs, xd = 700 - (g_ext/2-20), 700 + (g_ext/2-20)
        def suprapunere(centru):
            return sum(max(0, min(centru+20,r)-max(centru-20,l)) for l,r in x['19'])
        amprenta = suprapunere(xs)
        assert abs(suprapunere(xd)-amprenta)<1e-5 and 34-1e-6<=amprenta<=40+1e-6
        assert abs(xs+xd-1400)<1e-6 and abs(xd-xs+40-g_ext)<1e-6
        if w in nominal:
            assert max(abs(nominal[w][k]-v) for k,v in [('g',g_ext),('Xs',xs),('Xd',xd)]) < 1e-6
        calc_lfm.append([w, *[round(m,5) for m in (g_ext,xs,xd,xs-20,xd+20,amprenta,
                     du,du/100,du/10,round(du/0.05),round(du/0.05)*0.05-du,du/4,du/5)]])
    # Doar E50: LFM și F12 nu fac parte din aceste sonde. LF manual nu se inserează.
    domeniu = 'C380-M + E50'
    cale = AICI.parent / 'E50' / 'overlay.glb'
    manifest = json.loads(cale.with_suffix('.json').read_text(encoding='utf8'))
    noi = citire(cale)
    assert set(noi) == set(manifest['add_nodes']) and not (g.keys() & noi.keys())
    piese_scoase = {n:g.pop(n) for n in manifest['remove_nodes']}
    g.update(noi)
    rezultate['sha256_E50'] = hashlib.sha256(cale.read_bytes()).hexdigest()
    limite = {n: m.bounds for n,m in g.items()}
    for x in (395,1005):
        for y in (1524,1595):
            cod = f'Evac_{x}_{y}'
            excl = tuple(n for n in g if n.startswith(cod+'_'))
            assert len(excl) == 4
            proba(cod, 'spre piuliță +Z', 20, 25, (x,y,56.9-25), exclude=excl)
            proba(cod, 'peste cap +Z', 20, 25, (x,y,121), exclude=excl)
    for n in noi:
        del g[n]
    limite = {n:b for n,b in limite.items() if n not in noi}
    g.update(piese_scoase)
    limite.update({n:m.bounds for n,m in piese_scoase.items()})
    # Gabarit de studiu L01, pe planul Z654. Variația compară numai amplasarea piciorului,
    # nu o permutare efectivă a axei sau a consolei și nici alte componente din F12.
    # 2352 este poziția de referință F12-P1 înaintea propunerii locale de repoziționare.
    for inceput in [2352,2364]:
        domeniu = f'Ipoteză L01 Y{inceput}'
        for x,stanga in [(374.5,357),(1025.5,1011)]:
            picior = mf.Manifold.cube([32,32,676])-mf.Manifold.cube([26,26,678]).translate([3,3,-1])
            cod = f'L01_X{stanga}_Y{inceput}'
            cache[cod] = picior.translate([stanga,inceput,654])
            limite[cod] = np.asarray(cache[cod].bounding_box()).reshape(2,3)
            for d, lung in [(8,10),(16,10),(20,25)]:
                proba('A', 'peste talpă +Z', d, lung, (x,2350,654))
            del limite[cod]
    return {'Acces.csv': tabel(['configurație','reper','sondă','ΔY_obraz_B','X_start','Y_start','Z_start',
                                'Ø_mm','L_mm','obstacol','V_mm3'], randuri),
            'Prindere.csv': tabel(['pereche','W','g_mm','decentrare_mm','suprapunere_mm','procent',
                                   'intervale_X_mm'],zone),
            'LFM.csv': tabel(['W','g_ext','Xs','Xd','X_ext_s','X_ext_d','pe_benzi_X_per_patină',
                              'cursă_X_de_la_W500','rot_fulie','rot_motor_i10','pași_întregi',
                              'eroare_cuantizare_per_parte','comparator_doar_rot_șurub_avans4','t_min_la_5_mm_s'],calc_lfm),
            'Sectiuni.json': json.dumps(dict(sha256_baza=SHA, **rezultate),ensure_ascii=False,indent=2)+'\n'}


def tabel(campuri, randuri):
    f = io.StringIO()
    w = csv.writer(f, delimiter=';', lineterminator='\n')
    w.writerow(campuri)
    w.writerows(randuri)
    return f.getvalue()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Porniți fără optimizare: aserțiunile sunt necesare.')
    with (AICI/'Matrice.csv').open(encoding='utf8') as m:
        rows = list(csv.reader(m, delimiter=';'))[1:]
    assert len(rows) == 54 == len(set(i[0] for i in rows))
    for row in rows:
        assert len(row) == 10 and all(row) and row[8].startswith('https://')
        if row[1] in ('SEC','CAD'):
            assert '/blob/'+row[9]+'/proiect/' in row[8] and len(row[9]) == 40
            assert (AICI.parents[2]/row[8].split('/proiect/')[1].split('#')[0]).is_file()
        else:
            assert re.fullmatch('[0-9a-f]{64}',row[9])
            assert row[8].endswith('#page='+re.match(r'\d+',row[3]).group())
    print('Matrice.csv: structură și trimiteri verificate local, nu conținutul PDF de pe server')
    with (AICI/'Achizitii.csv').open(encoding='utf8') as f:
        achizitii = list(csv.reader(f,delimiter=';'))[1:]
    assert len(achizitii) == 16
    for row in achizitii:
        assert len(row) == 10 and all(row) and row[-1] == 'BLOCAT'
        ref = row[-2]
        assert ref in {r[8] for r in rows} or (AICI/ref).is_file()
    for ref in re.findall(r'\]\(([^)]+)\)', (AICI/'README.md').read_text(encoding='utf8')):
        if ref.startswith('https://'):
            assert ref.split('#')[0] in {r[8].split('#')[0] for r in rows}
            if '#page=' in ref:
                assert ref.split('#page=')[1].isdigit()
        else:
            assert (AICI/ref).is_file(), ref
    print('Achizitii.csv și legături README verificate local')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scrie', action='store_true', help='reface local rezultatele')
    for_scriere = parser.parse_args().scrie
    for nume, continut in verificare().items():
        cale = AICI / nume
        if for_scriere:
            cale.write_text(continut, encoding='utf8')
        elif cale.read_text(encoding='utf8') != continut:
            raise ValueError('Rezultate diferite: '+nume)
        print(nume, 'generat' if for_scriere else 'verificat')
