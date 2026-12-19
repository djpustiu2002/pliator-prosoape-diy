"""Controale independente de interfață pe plasa de integrare; fără execuția modelelor vechi."""

from geometrie import (
    tree,
    read,
    xz,
    meshes,
    L,
    mf,
    fcl,
    fclobj,
    dumpcsv,
    dumpjs,
    D,
    np,
    tm,
)
import csv, json, io, math
from collections import Counter, defaultdict


def rows(file):
    return list(csv.DictReader(io.StringIO(file), delimiter=";"))


def src(file):
    return rows(read(index, L + file).decode("utf-8-sig"))


def local(file):
    return rows((D / (file + ".csv")).read_text(encoding="utf-8"))


def key(x):
    return int(x.split(":")[0])


def box(obj):
    return np.array(obj.bounding_box())


def mid(obj):
    return box(obj).reshape(2, 3).mean(axis=0)


def controls():
    assert local("Semnale_M") == local("Semnale_I1")
    # Localizarea exactă pe ambele axe de montaj este legată de id-ul componentelor.
    for rev in ("M", "I1"):
        nod = local("Noduri_" + rev)
        corp = local("Corpuri_" + rev)
        assert len(nod) == len(set(i["nod"] for i in nod))
        assert (
            len(corp)
            == len(set(i["id"] for i in corp))
            == sum(int(r["componente"]) for r in nod)
        )
        assert {key(q["id"]) for q in corp} == set(range(1, len(nod) + 1))
    c = local("Corpuri_I1")
    n = local("Noduri_I1")
    part = {r["id"]: r for r in c}
    byid = {int(q["nod"]): q for q in n}
    for k, v in solids.items():
        assert (
            part[k]["nume"] == byid[key(k)]["nume"]
            and abs(float(part[k]["V_mm3"]) - v.volume()) < 0.001
        )

    # Stabilește legătura între mantale, fusuri și lagăre în postura de studiu.
    # Pe 34 se numără liniile de ax, deși există două fusuri separate pe tambur.
    def ids(*nodes):
        return [k for k in solids if key(k) in nodes]

    def byname(test):
        return [k for k in solids if test(byid[key(k)]["nume"])]

    def rang(a, b):
        return ids(*range(a, b + 1))

    insert = byname(lambda n: n.lower().endswith("_insert"))
    tubes = {
        "R17": ids(2, 11),
        "A_LF": ids(427, 150, 323),
        "19": [f"46:{j}" for j in range(5)],
        "20": [f"46:{j}" for j in range(5, 10)],
        "21": ["46:10", "46:11"],
        "22": ["46:12", "46:13", "46:14"],
        "34": ids(92),
        "31A": ids(431, 435),
        "31B": ids(503, 507),
        "32": ids(575, 579),
        "E50": ids(702, 1301),
    }
    r19 = ids(242, 243, 244, 248, 249, 250, 254, 255)
    rlat = ids(245, 246, 247, 251, 252, 253)
    belts = {
        "R17": ids(1),
        "A_LF": r19 + rlat,
        "19": r19,
        "20": ids(43),
        "21": ids(44),
        "22": ids(45),
        "34": ids(88),
        "31A": rang(645, 649),
        "31B": rang(650, 654),
        "32": rang(655, 659),
        "E50": ids(118),
    }
    axes = ids(
        3, 377, 151, 324, 145, 408, 143, 423, 434, 438, 506, 510, 578, 582, 1296, 1304
    )
    bear = ids(6, 49, 95, 101, 110, 1297, 1299, 1305, 1307) + insert
    assert len(insert) == 24 and len(bear) == 82 and len(axes) == 44
    # 82 = 8+54+16+4; 16 include două unități la pivotul 36.
    arcrows = [
        r
        for r in src("actionari/Role.csv")
        if r["traseu"] in ["28", "A", "A_lateral", "B0", "34_47"]
        and not (r["traseu"] == "A_lateral" and int(r["pozitie"]) == 1)
    ]
    assert len(arcrows) == 24

    def delta(k, q):
        return np.linalg.norm(mid(solids[k])[1:] - mid(solids[q])[1:])

    def fitted(a, cand):
        return [x for x in cand if delta(a, x) < 0.2]

    def align(a, cand):
        return round(max(delta(a, x) for x in cand), 5)

    results = []
    tested = []
    ba = []
    ax = []
    seen = set()
    mapped = set()
    for gr, points in tubes.items():
        for k in points:
            sh = fitted(k, axes)
            br = fitted(k, bear)
            ax += sh
            ba += br
            assert len(sh) == (2 if gr == "34" else 1) and len(br) in (2, 4), (
                gr,
                k,
                sh,
                br,
            )
            b = belts[gr]
            if k == "150:0":
                b = rlat
            if k == "323:0":
                b = r19
            seen.update(b)
            yc, zc = mid(solids[k])[1:]
            a = []
            for r in arcrows:
                if math.hypot(float(r["Y"]) - yc, float(r["Z"]) - zc) < 0.05:
                    a.append(r)
            assert len(a) <= 1
            if a:
                mapped.add((a[0]["traseu"], a[0]["pozitie"]))
            gaps = []
            for u in b:
                gap = solids[k].min_gap(solids[u], 30)
                gaps.append(gap)
                tested.append(
                    dict(
                        manta=k,
                        banda=u,
                        grupa=gr,
                        joc_3D_mm_max30=round(gap, 6),
                        g_banda=solids[u].genus(),
                    )
                )
            results.append(
                dict(
                    traseu=gr,
                    manta=k,
                    Y=round(yc, 4),
                    Z=round(zc, 4),
                    fusuri=" ".join(sh),
                    lagare=" ".join(br),
                    ab_max_fus_YZ=align(k, sh),
                    ab_max_lagar_YZ=align(k, br),
                    benzi=len(b),
                    joc_max_min_mm=round(max(gaps), 5),
                    arc_calc_grade=a[0]["arc_grade"] if a else "",
                    motor=a[0]["selectie"] if a else ("True" if k == "1301:0" else ""),
                )
            )
    assert (
        len(results) == 37
        and len(mapped) == len(arcrows)
        and len(ax) == len(set(ax)) == len(axes)
    )
    assert len(ba) == len(set(ba)) and set(bear) - set(ba) == {"101:0", "101:3"}
    assert len(seen) == 60 and all(q["g_banda"] == 1 for q in tested)
    dumpcsv("Axe", results)
    dumpcsv("Contact_benzi", tested)
    print(
        len(results),
        len(seen),
        len(tested),
        max(r["ab_max_lagar_YZ"] for r in results),
        max(r["ab_max_fus_YZ"] for r in results),
        max(r["joc_max_min_mm"] for r in results),
        flush=True,
    )
    # Măsor separat elementele izolate. Prag 5 mm pentru căutarea locală; dacă există vecini sub 5, minimul este global.
    dists = []
    for z in ["60:1", "60:3"]:
        b = box(solids[z])
        localdist = []
        for k, s in solids.items():
            if z == k:
                continue
            t = box(s)
            if min(np.minimum(b[3:], t[3:]) - np.maximum(b[:3], t[:3])) < -5:
                continue
            g = s.min_gap(solids[z], 5)
            if g < 5:
                localdist.append((g, k))
        assert localdist
        dists.append(
            dict(
                id=z,
                vecini_sub5=[
                    dict(id=k, nume=part[k]["nume"], d_mm=round(g, 6))
                    for g, k in sorted(localdist)
                ],
            )
        )
    dumpjs("Bolturi", dists)
    print(dists, flush=True)
    checks = []

    def measure(label, first, second):
        g, x, y = min(
            (solids[x].min_gap(solids[y], 50), x, y) for x in first for y in second
        )
        assert g < 50
        checks.append(
            dict(
                contact=label,
                id1=x,
                id2=y,
                distanta_mm=round(g, 6),
                perechi=len(first) * len(second),
            )
        )

    measure("34 spre puntea E50", ids(88), ids(1314))
    measure("Punte spre E50", ids(1314), ids(118))
    measure("34 spre E50", ids(88), ids(118))
    measure("34 spre obraji E50", ids(88), byname(lambda s: s.startswith("E50_I1_07_")))
    measure("F1 spre benzile 31A", r19 + ids(43), rang(645, 649))
    measure("R17 spre A", ids(1), r19 + rlat)
    measure("Schi stg spre benzi A", ids(1220), r19 + rlat)
    measure("Schi dr spre benzi A", ids(1257), r19 + rlat)
    print(checks)
    dumpcsv("Jocuri_statice", checks)


def accessChecks():
    # Preiau numai pozițiile axelor și gabaritele publicate. Probe pe toate componentele I1, nu doar pe nodul din tabelul de origine.
    records = [
        x
        for x in src("I1/Comerciale/Acces.csv")
        if x["configurație"] == "C380-M"
        and x["reper"] in ["A", "B"]
        and x["ΔY_obraz_B"] == "0"
    ]
    assert len(records) == 100
    keys = list(solids)
    bb = np.array([box(solids[k]) for k in keys])
    z = []
    for q in records:
        x, y, h, d, t = map(
            float, (q[k] for k in ["X_start", "Y_start", "Z_start", "Ø_mm", "L_mm"])
        )
        tube = mf.Manifold.cylinder(t, d / 2, d / 2, 128).translate([x, y, h])
        b = box(tube)
        close = np.flatnonzero(
            (np.minimum(bb[:, 3:], b[3:]) - np.maximum(bb[:, :3], b[:3]) > 0).all(
                axis=1
            )
        )
        hits = {}
        for j in close:
            k = keys[j]
            u = tube ^ solids[k]
            assert u.status() == mf.Error.NoError
            if u.volume() > 0.01:
                hits[k] = round(u.volume(), 4)
        z.append(
            dict(
                modul=q["reper"],
                X=x,
                Y=y,
                Z=h,
                tip=q["sondă"],
                D=d,
                L=t,
                AABB=len(close),
                obstacole=" ".join(hits),
                V_mm3=" ".join(map(str, hits.values())),
                liber=int(not hits),
                istoric_liber=int(q["obstacol"] == "—"),
            )
        )
    dumpcsv("Acces_F1", z)
    print("Acces", Counter((q["modul"], q["tip"], q["D"], q["liber"]) for q in z))
    print("Delta acces:", [q for q in z if q["liber"] != q["istoric_liber"]][:3])
    assert all(q["liber"] == q["istoric_liber"] for q in z)
    # Nu deduc tracțiunea tridimensională din proiecția unidimensională.
    bands = {
        "19": [242, 243, 244, 248, 249, 250, 254, 255],
        "20": [43],
        "21": [44],
        "22": [45],
        "31A": list(range(645, 650)),
        "31B": list(range(650, 655)),
        "32": list(range(655, 660)),
        "34": [88],
        "E50": [118],
    }
    intervals = {
        k: [(b[0], b[3]) for sub, b in zip(keys, bb) if key(sub) in v]
        for k, v in bands.items()
    }
    hist = {
        (q["pereche"], int(q["W"]), int(q["decentrare_mm"])): float(q["suprapunere_mm"])
        for q in src("I1/Comerciale/Prindere.csv")
    }
    check = 0
    out = []
    for p in "19/21 20/22 19/20 34/32 34/31A 34/31B 34/E50".split():
        a, b = p.split("/")
        for w in [500, 700]:
            g = w / 3 - 10
            for dx in [-20, -10, 0, 10, 20]:
                lo = 700 + dx - g / 2
                hi = lo + g
                regions = sorted(
                    (max(x, l, lo), min(y, h, hi))
                    for x, y in intervals[a]
                    for l, h in intervals[b]
                    if min(y, h, hi) > max(x, l, lo)
                )
                total = sum(y - x for x, y in regions)
                blind = max(
                    x - y
                    for x, y in zip(
                        [x for x, _ in regions] + [hi], [lo] + [y for _, y in regions]
                    )
                )
                r = hist.get((p, w, dx))
                check += int(r is not None)
                assert r is None or abs(r - total) < 0.006, (p, w, dx, r, total)
                out.append(
                    dict(
                        pereche=p,
                        W=w,
                        dx=dx,
                        g=round(g, 5),
                        proiectie_bilaterala_X_mm=round(total, 4),
                        procent=round(total / g * 100, 2),
                        max_lipsa_X_mm=round(blind, 4),
                        zone=len(regions),
                        istoric_mm=r,
                    )
                )
    assert check == len(hist)
    dumpcsv("Proiectii_X", out)


def blade():
    # Date geometrice comune M și I1. Nu se folosește secțiunea sau algoritmul 2D al lui P01.
    def bvh(nodes, dy=0, dz=0):
        vs = []
        fs = []
        n = 0
        for k in nodes:
            v, f = raw[k]
            vs.append(v + [0, dy, dz])
            fs.append(n + f)
            n += len(v)
        return fclobj(np.vstack(vs), np.vstack(fs))

    f1 = [242, 243, 244, 248, 249, 250, 254, 255]
    nom = {float(r["B"]): r for r in src("I1/Proces/B.csv")}
    pivot = np.array([0.0, 2852.8, 972])
    v, f = raw[63]
    lama = fclobj(v - pivot, f)
    radius = np.max(np.linalg.norm((v - pivot)[:, 1:], axis=1))
    step = 0.02
    err = math.radians(step / 2) * radius
    data = []
    summary = []

    def dist(a, b):
        res = fcl.DistanceResult()
        d = fcl.distance(a, b, fcl.DistanceRequest(enable_nearest_points=True), res)
        return max(d, 0)

    for w, b, dh, t in [(500, -12, -2, 7.5), (700, 0, 0, 10)]:
        p = {
            "19": bvh(f1),
            "20": bvh([43], b),
            "buzaA": bvh([78]),
            "buzaB": bvh([82], b),
            "21": bvh([44], 0, dh),
            "22": bvh([45], b, dh),
        }
        gap = dist(p["19"], p["20"])
        mini = {k: (float("inf"), None) for k in p}
        for theta in np.linspace(10, -10, 1001):
            angle = math.radians(10 - theta)
            c = math.cos(angle)
            s = math.sin(angle)
            rot = np.array([[1.0, 0, 0], [0, c, -s], [0, s, c]])
            lama.setTransform(fcl.Transform(rot, pivot + [0, b / 2, 0]))
            m = {}
            for k, x in p.items():
                d = dist(lama, x)
                mini[k] = min(mini[k], (d, theta))
                m[k] = round(d, 5)
            data.append(dict(W=w, B=b, theta=round(theta, 2), **m))
        mm = min(v[0] for v in mini.values())
        q = nom[b]
        print(w, mini, "gap", gap, "err", err, "P01", q["j_banda_20"], flush=True)
        assert (
            abs(gap - float(q["g_min"])) < 0.0001
            and abs(mini["20"][0] - float(q["j_banda_20"])) < 0.0001
        )
        first = next(
            (r["theta"] for r in data if r["W"] == w and min(r[k] for k in p) < t), None
        )
        summary.append(
            dict(
                W=w,
                B=b,
                primul_unghi_sub_t3=first,
                joc_19_21=round(dist(p["19"], p["21"]), 5),
                joc_20_22=round(dist(p["20"], p["22"]), 5),
                h3_ipoteza=t,
                raza_mm=round(radius, 5),
                pas_grade=step,
                incert_pas_mm=round(err, 6),
                minime_3D_mm_grade={
                    k: [round(a, 5), round(y, 2)] for k, (a, y) in mini.items()
                },
                rezerva_insertie_masurata=round(mm - t, 5),
                rezerva_insertie_minus_pas=round(mm - t - err, 5),
                rost_minim_fara_lama=round(gap, 5),
                lipsa_prindere_la_h6=round(gap - 2 * t, 5),
                sectiune_P01_X677_mm={
                    "lama20": float(q["j_banda_20"]),
                    "rost19_20": float(q["g_min"]),
                },
            )
        )
    dumpcsv("Cursa_F1", data)
    dumpjs("Joc_F1", summary)


if __name__ == "__main__":
    index = tree()
    m = "Integrare/C380-I1.glb"
    b = xz(index, m, json.loads(read(index, L + "I1/Modele/manifest.json"))[m])
    solids = {}
    raw = {}
    for i, n, v, f, sha in meshes(b):
        if i in [43, 44, 45, 63, 78, 82, 242, 243, 244, 248, 249, 250, 254, 255]:
            raw[i] = (v, f)
        o = mf.Manifold(mf.Mesh(v.astype("f4"), f.astype("u4")).merge())
        for j, k in enumerate(sorted(o.decompose(), key=lambda q: q.bounding_box())):
            if k.volume() > 0:
                solids[f"{i}:{j}"] = k
    controls()
    accessChecks()
    blade()
