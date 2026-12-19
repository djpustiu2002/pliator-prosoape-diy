"""Secțiuni măsurate în C380-M. Fără importul generatorului de ansamblu."""
from pathlib import Path
import hashlib
from math import radians, atan, degrees
import numpy as np
import shapely as sh
from shapely.affinity import rotate, translate
import trimesh as tr

HERE = Path(__file__).resolve().parent
LF = HERE.parents[1]
MODEL = LF / 'mese' / 'Mese_C380.glb'
MODULES = LF.parent / 'modules'
X, PIVOT, STEP = 677., (3232.8-380, 972.), .02  # mm, mm, grade
REG = {500: (900, -12, -5, 0, 7.5), 700: (1400, 0, -3, 2, 10.)}
U = .50  # ipoteză: buget total pe jocul relativ considerat, nu toleranță aprobată
PARTS = {'a':'Comuna_19_0', 'b':'F1 · benzi 02', 'u':'F1 · benzi 03',
         'v':'F1 · benzi 04', 'la':'F1 · transfer 01', 'lb':'F1 · transfer 05',
         'blade':'F1 · lama 10', 'beam':'F1 · lama 08', 'floor':'34 · banda 01',
         'jet':'Presoare · jeturi 02', 'p32':'Banda_P32_2', 'p31':'Banda_P31A_2'}


def section(mesh, x):
    lines = tr.intersections.mesh_plane(mesh, (1, 0, 0), (x, 0, 0))[:, :, 1:]
    polygons = sh.polygonize(sh.linestrings(lines.round(6)))
    # O bandă dă un inel + golul interior. Nu umple golul prin unire.
    sec = max(polygons.geoms, key=lambda p: p.exterior.length)
    sec = sec.simplify(.0001)
    if not sec.is_valid or sec.area <= 0:
        raise ValueError('Secțiune deschisă sau degenerată')
    return sec


def spans(mesh):
    items = sorted(set(map(float, mesh.vertices[:, 0].round(3))))
    return list(zip(items[::2], items[1::2]))


def read_machine(include_meshes=False):
    scene = tr.load(str(MODEL), force='scene', process=False)
    xyz = {}
    for name in scene.graph.nodes_geometry:
        pose, key = scene.graph.get(name)
        mesh = scene.geometry[key].copy()
        mesh.vertices = tr.transform_points(mesh.vertices, pose)[:, [0,2,1]] * [1000,-1000,1000]
        xyz[name] = mesh
    limits = np.stack([m.bounds for m in xyz.values()])
    envelope = [limits[:, 0].min(axis=0), limits[:, 1].max(axis=0)]
    p = {name:section(xyz[key], X) for name, key in PARTS.items()}
    for code in ('a', 'b', 'u', 'v', 'floor', 'p31', 'p32'):
        if len(p[code].interiors) != 1:
            raise ValueError('Nu s-a extras banda ' + code)
    # X700 trece prin golul de 6 mm între benzile lui 19. Control pe banda simetrică.
    check = section(xyz['Comuna_19_6'], 1400-X)
    assert p['a'].hausdorff_distance(check) < .002
    sets = {'19': 'Comuna_19_', '20':PARTS['b'], '21':PARTS['u'], '22':PARTS['v'],
            '31A':'Banda_P31A_', '31B':'Banda_P31B_', '32':'Banda_P32_', '34':PARTS['floor']}
    belts = {k:sorted(ab for name, mesh in xyz.items() if name.startswith(prefix)
                      for ab in spans(mesh)) for k,prefix in sets.items()}
    assert [len(belts[k]) for k in sets] == [8]+[5]*7
    assert abs(p['la'].bounds[2]-2440)<.01 and abs(p['lb'].bounds[0]-2476)<.01
    assert abs(blade(p,0,0).bounds[1]-952)<.01
    digest = hashlib.sha256(MODEL.read_bytes()).hexdigest()
    meta = dict(fisier='mese/Mese_C380.glb', sha256=digest, noduri=len(xyz),
                minim_XYZ_mm=envelope[0].round(3).tolist(), maxim_XYZ_mm=envelope[1].round(3).tolist(),
                lungime_mm=round(float(envelope[1][1]-envelope[0][1]), 3),
                plan_X_mm=X, sectiuni=PARTS, benzi_X_mm=belts,
                tevi_XYZ_mm={n:xyz[n].bounds.round(2).tolist() for n in ('LF_S700','LF_D700')})
    return (p,meta,xyz) if include_meshes else (p,meta)


def blade(p, b, angle):
    # GLB la +10°. Levier 18 la jumătatea translației B (F1.scad, p17).
    return translate(rotate(p['blade'], 10-angle, origin=PIVOT), xoff=b/2)


def poses(p):
    ang = np.linspace(-10., 10., round(20/STEP)+1)
    dr = np.radians(10-ang)
    c,s = np.cos(dr), np.sin(dr)
    mat = np.array([[c,-s],[s,c]]).transpose(2,1,0)
    pts = np.asarray(p['blade'].exterior.coords) - PIVOT
    # distanța la un obstacol fix variază cel mult cu arcul punctului extrem
    err = np.linalg.norm(pts, axis=1).max() * radians(STEP/2)
    return ang, (pts @ mat) + PIVOT, float(err)


def gaps(p, sweep, b):
    angles, points, err = sweep
    # Obstacole în zona activă. Orice punct exclus este la >60 mm de vârf.
    a = sh.intersection(p['a'], sh.box(2350,800,2550,960))
    c = sh.intersection(p['b'], sh.box(2350,800,2590,960))
    tools = sh.polygons(points + [b/2,0])
    v = {}
    for key, body in [('buza_A',p['la']),('banda_19',a),
                      ('buza_B',translate(p['lb'],b)),('banda_20',translate(c,b))]:
        d = sh.distance(tools, body)
        i = int(d.argmin())
        v['j_'+key], v['unghi_'+key] = float(d[i]), float(angles[i])
    ga = min(v['j_buza_A'], v['j_banda_19'])
    gb = min(v['j_buza_B'], v['j_banda_20'])
    return dict(B=b, Y0=PIVOT[0]-400+b/2, rost_buze=p['lb'].bounds[0]+b-p['la'].bounds[2],
                **v, eroare_pas=err, t3_A_max=ga-err-U, t3_B_max=gb-err-U,
                g_min=p['a'].distance(translate(p['b'],b)))


def channel(p):
    # Secțiunea de predare (Z570) este o convenție, nu un nip.
    z = np.arange(885.,569.9,-.5)
    rays = sh.linestrings(np.stack((np.column_stack((0*z+2370,z)),
                                    np.column_stack((0*z+2600,z))),axis=1))
    left = sh.bounds(sh.intersection(rays,p['a']))[:,2]
    right = sh.bounds(sh.intersection(rays,p['b']))[:,0]
    assert np.all(left < right)
    y = (left+right)/2
    normal = sh.distance(sh.points(np.column_stack((left,z))), p['b'])
    return z,left,right,y,normal


def angle_grid(p):
    sweep = poses(p)
    z,_,_,_,_ = channel(p)
    rows = []
    for b in np.arange(-12,16.01,.5).tolist():
        g = gaps(p,sweep,b)
        # Distanța de la puncte de pe 19 la 20, pe porțiunea rectilinie comună.
        _,_,_,_,normal = channel({**p,'b':translate(p['b'],b)})
        vals = normal[(z>=605)&(z<=875)]
        rows.append(dict(**g, normal_min=vals.min(), normal_max=vals.max(),
                         t6_prag_local=g['g_min']+U, t6_prag_segment=vals.max()+U))
    return rows


def tangent(poly, interval):
    pts = list(poly.exterior.coords)
    links = [sorted((a,b)) for a,b in zip(pts,pts[1:]) if min(a[1],b[1])>900
             and interval[0]<abs(a[0]-b[0])<interval[1]]
    if len(links) != 1:
        raise ValueError('Tangentă ambiguă')
    return links[0]


def profile_margin(pair, poly):
    (a,b),(c,d) = pair
    return min(b+(x-a)*(d-b)/(c-a)-z for x,z in poly.exterior.coords)


def lips(p):
    rows = []
    for code, lip, belt, interval in [('A',p['la'],p['a'],(200,300)), ('B',p['lb'],p['b'],(900,1020))]:
        pair = tangent(belt,interval)
        x = 2427 if code=='A' else 2488-.001
        ray = sh.LineString([(x,800),(x,1000)])
        z = ray.intersection(lip).bounds[3]
        rise = z-ray.intersection(belt).bounds[3]
        rigid = min(translate(lip,xoff=i,yoff=j).distance(belt)
                    for i in (-.15,.15) for j in (-.15,.15))
        margin = profile_margin(pair,lip)
        assert np.isfinite(rise)
        rows.append(dict(parte=code, muchie_Y=x, muchie_Z=z, joc_rigid=lip.distance(belt),
                         minim_4_colturi=rigid, minim_tangenta=margin,
                         tiv_1=margin-1, tiv_2=margin-2, treapta_urmare_rola=rise))
    return rows


def bridge(p, grid):
    # Extrapolăm ultima față superioară dreaptă a lui A spre buza B, la avans.
    line = tangent(p['la'], (8., 9.))
    (y0,z0),(y1,z1) = line
    slope = (z1-z0)/(y1-y0)
    assert slope<0
    for row in grid:
        lip = translate(p['lb'], row['B'])
        vertices = list(lip.exterior.coords)
        # O linie coborâtă prin rotire în jurul muchiei de plecare devine
        # tangentă la primul vârf pentru panta maximă a coardelor posibile.
        m = max((z-z1)/(y-y1) for y,z in vertices)
        assert m < slope
        yield dict(B=row['B'],Y_A=y1,Z_A=z1,Y_varf_B=max(vertices,key=lambda q:q[1])[0],
                   pas_fete=row['rost_buze'], coborare_aditionala=profile_margin(line,lip),
                   unghi_A_deg=degrees(atan(slope)),
                   rotire_suplimentara_deg=degrees(atan(slope)-atan(m)),
                   timp_rost_ms=1000*row['rost_buze']/160)


def common(width, centre, pairs):
    return sum(max(0.,min(b,d,centre+width/2)-max(a,c,centre-width/2))
               for a,b in pairs[0] for c,d in pairs[1])


def fit(grid, t3a, t3b, t6_load, t6):
    if any(not np.isfinite(t) or not 0<t<100 for t in (t3a,t3b,t6_load,t6)):
        raise ValueError('Grosimi în mm, finite și strict pozitive, sub 100 mm')
    candidates = [r['B'] for r in grid if t3a<=r['t3_A_max'] and t3b<=r['t3_B_max']]
    local = [r['B'] for r in grid if r['B'] in candidates and t6_load<=r['g_min']-U and t6>r['t6_prag_local']]
    segment = [r['B'] for r in grid if r['B'] in local and t6>r['t6_prag_segment']]
    return candidates,local,segment
