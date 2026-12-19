"""C380-M, I1: audit în poziția W700/B0/47. Intrări Git, fără regenerator și fără conversie în STEP."""

from inventar import D, L, REF, read, tree, xz, glb, dumpjs, dumpcsv
import csv, json, hashlib, importlib.metadata as md
from collections import Counter, defaultdict
import numpy as np
import trimesh as tm
import fcl
import manifold3d as mf

# Indici originali glTF, nu ordinea variabilă a unui importator. Intervale inclusive.
GROUPS = {
    "R17": [(1, 32), (661, 688), (789, 818)],
    "Cadru": [(33, 36), (707, 754)],
    "LF_reglaj": [(229, 241)],
    "LF_DUO": [(154, 228)],
    "A_comun": [
        (146, 153),
        (242, 302),
        (347, 385),
        (427, 430),
        (769, 769),
        (819, 1146),
    ],
    "Q": [(303, 346), (755, 768), (770, 771)],
    "F1": [(38, 87), (145, 145), (386, 408), (660, 660), (1147, 1160)],
    "T34_35": [
        (37, 37),
        (88, 117),
        (121, 144),
        (409, 426),
        (701, 701),
        (772, 788),
        (1161, 1165),
    ],
    "P31_P32_J40": [(119, 120), (431, 659)],
    "Evacuare": [(118, 118), (689, 700), (702, 706)],
}


def group(i, n):
    if n.startswith("LFM_I1_"):
        return "LF_reglaj"
    if n.startswith("E50_I1_"):
        return "Evacuare"
    (key,) = [k for k, r in GROUPS.items() if any(a <= i <= b for a, b in r)]
    return key


def access(g, b, j):
    a = g["accessors"][j]
    v = g["bufferViews"][a["bufferView"]]
    assert "sparse" not in a and "byteStride" not in v and v["buffer"] == 0
    dtype = np.dtype(
        {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
    )
    k = {"SCALAR": 1, "VEC3": 3}[a["type"]]
    start = a.get("byteOffset", 0)
    assert start + dtype.itemsize * a["count"] * k <= v["byteLength"]
    return np.frombuffer(
        b, dtype, offset=v.get("byteOffset", 0) + start, count=a["count"] * k
    ).reshape(-1, 3)


def meshes(data):
    g, b = glb(data)
    nodes = g["nodes"]
    # Refuză orice ierarhie diferită. Toate transformările de nod sunt EXACT identitatea la această revizie.
    assert g["scenes"][g["scene"]] == {"nodes": [0]} and nodes[0] == {
        "name": "world",
        "children": list(range(1, len(nodes))),
    }
    assert len(g["meshes"]) == len(nodes) - 1 and len(
        {n["name"] for n in nodes}
    ) == len(nodes)
    rot = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], dtype="f8")
    assert np.linalg.det(rot) == 1
    for i, node in enumerate(nodes[1:], 1):
        m = g["meshes"][i - 1]
        assert node == {"mesh": i - 1, "name": m["name"]}
        (p,) = m["primitives"]
        assert p.get("mode", 4) == 4
        pos = access(g, b, p["attributes"]["POSITION"])
        idx = access(g, b, p["indices"])
        assert np.all(np.isfinite(pos)) and idx.max() < len(pos) and idx.min() >= 0
        sig = hashlib.sha256(pos.tobytes() + idx.astype("<u4").tobytes()).hexdigest()
        yield (
            i,
            m["name"],
            np.ascontiguousarray(pos @ rot.T * 1000.0),
            idx.astype("i4"),
            sig,
        )


def pairs(boxes, pad=0.25):
    b = np.array(boxes)
    for i in range(len(b) - 1):
        a = b[i + 1 :]
        ov = np.minimum(a[:, 3:], b[i, 3:]) - np.maximum(a[:, :3], b[i, :3])
        js = np.flatnonzero((ov >= -pad).all(axis=1))
        yield i, [(j + i + 1, ov[j]) for j in js.tolist()]


def bboxrow(box):
    return {
        k: round(float(x), 4)
        for k, x in zip("Xmin Ymin Zmin Xmax Ymax Zmax".split(), box)
    }


def area(boxes):
    b = np.array(boxes)
    return np.r_[b[:, :3].min(axis=0), b[:, 3:].max(axis=0)]


def extent(box):
    return dict(
        **bboxrow(box),
        **{"L" + k: round(float(x), 4) for k, x in zip("XYZ", box[3:] - box[:3])},
    )


def count(n):
    return n * (n - 1) // 2


def fclobj(v, f):
    model = fcl.BVHModel()
    model.beginModel(len(f), len(v))
    model.addSubModel(v, f)
    model.endModel()
    return fcl.CollisionObject(model)


def runrev(rev, data, common):
    print(rev, "antet, date brute, transformare și descompunere", flush=True)
    nodes = []
    nb = []
    obj = []
    info = []
    coords = []
    sigs = {}
    owners = []
    isold = []
    flat = []
    for i, n, v, f, sha in meshes(data):
        box = np.r_[v.min(axis=0), v.max(axis=0)]
        nb.append(box)
        g = group(i, n)
        raw = tm.Trimesh(v, f, process=False)
        ok = bool(raw.is_volume)
        degen = int((raw.area_faces == 0).sum())
        a = mf.Mesh(v.astype("f4"), f.astype("u4"))
        h = mf.Manifold(a.merge())
        assert h.status() == mf.Error.NoError and not h.is_empty(), n
        parts = sorted(h.decompose(), key=lambda s: s.bounding_box())
        assert len(parts)
        old = (
            not n.startswith(("LFM_I1_", "E50_I1_"))
            and i not in [118, 702]
            and not 229 <= i <= 241
        )
        if old and common is not None:
            assert common[i] == (n, sha)
        if old:
            sigs[i] = (n, sha)
        isold.append(old)
        positive = 0
        for j, s in enumerate(parts):
            vol = s.volume()
            assert s.status() == mf.Error.NoError and vol >= 0, (n, j, vol)
            if vol == 0:
                flat.append(
                    dict(
                        nod=i, nume=n, j=j, tri=s.num_tri(), **bboxrow(s.bounding_box())
                    )
                )
                continue
            positive += 1
            coords.append(np.array(s.bounding_box()))
            owners.append(i)
            obj.append(s)
            info.append(
                dict(
                    id=f"{i}:{j}",
                    nume=n,
                    grupa=g,
                    **bboxrow(s.bounding_box()),
                    V_mm3=round(vol, 4),
                )
            )
        nodes.append(
            dict(
                nod=i,
                nume=n,
                grupa=g,
                comun=int(old),
                **bboxrow(box),
                tri=len(f),
                area0=degen,
                volum_brut=int(ok),
                componente=positive,
                sha256_vf=sha,
            )
        )
    assert len(sigs) == 1150 and len(nodes) == {"M": 1165, "I1": 1377}[rev]
    if common is not None:
        assert common == sigs
    cc = Counter()
    rows = []
    signal = []
    connect = [set() for _ in obj]
    print(rev, len(nodes), len(obj), "componente; verific perechi", flush=True)
    # Volum pe toate AABB cu trei proiecții strict pozitive, inclusiv în același nod.
    for i, js in pairs(coords):
        for j, ov in js:
            cc["candidate"] += 1
            intra = owners[i] == owners[j]
            cc["intra"] += int(intra)
            old = isold[owners[i] - 1] and isold[owners[j] - 1]
            cc["comune_candidate"] += int(old)
            gap = obj[i].min_gap(obj[j], 0.26)
            if gap < 0.25:
                connect[i].add(j)
                connect[j].add(i)
                cc["vecine_sub025"] += 1
            if min(ov) <= 0:
                continue
            cc["booleene"] += 1
            inter = obj[i] ^ obj[j]
            assert inter.status() == mf.Error.NoError
            vol = inter.volume()
            assert np.isfinite(vol)
            if vol > 0.5:
                cc["semnale"] += 1
                cc["comune_semnale"] += int(old)
                cc["intra_semnale"] += int(intra)
                signal.append(
                    dict(
                        id1=info[i]["id"],
                        id2=info[j]["id"],
                        n1=info[i]["nume"],
                        n2=info[j]["nume"],
                        comun=int(old),
                        V_mm3=round(vol, 6),
                        **bboxrow(inter.bounding_box()),
                        filtru_istoric=int(min(ov) > 0.03),
                    )
                )
    visited = set()
    sub = []
    for i in range(len(obj)):
        if i in visited:
            continue
        group0 = set()
        pending = {i}
        while pending:
            k = pending.pop()
            group0.add(k)
            pending.update(connect[k] - group0)
        visited.update(group0)
        sub.append(sorted(group0))
    sub.sort(key=len, reverse=True)
    isolated = [[info[k]["id"] for k in c] for c in sub[1:]]
    cc["componente"] = len(obj)
    cc["perechi"] = count(len(obj))
    cc["respinse"] = cc["perechi"] - cc["candidate"]
    cc["grup_max025"] = len(sub[0])
    cc["grupuri025"] = len(sub)
    print(rev, cc, flush=True)
    dumpcsv("Corpuri_" + rev, info)
    dumpcsv(
        "Semnale_" + rev,
        sorted(signal, key=lambda q: (-q["V_mm3"], q["id1"], q["id2"])),
    )
    del obj, coords, h, a, parts
    print(rev, "FCL pe triunghiurile brute", flush=True)
    # Verificare separată pe suprafețe brute, fără sudarea vârfurilor sau scoaterea fețelor.
    c = Counter()
    active = {}
    allmesh = [(v, f) for i, n, v, f, sha in meshes(data)]

    def get(k):
        if k not in active:
            active[k] = fclobj(*allmesh[k])
        return active[k]

    for i, js in pairs(nb):
        for j, ov in js:
            req = fcl.CollisionRequest(num_max_contacts=1, enable_contact=False)
            res = fcl.CollisionResult()
            hit = fcl.collide(get(i), get(j), req, res) > 0
            old = isold[i] and isold[j]
            c["BVH"] += 1
            c["contact_suprafete"] += int(hit)
            if old:
                c["comune_BVH"] += 1
                c["comune_contact"] += int(hit)
            rows.append(
                dict(
                    nod1=i + 1,
                    nod2=j + 1,
                    comun=int(old),
                    **{k: round(float(x), 5) for k, x in zip(("dX", "dY", "dZ"), ov)},
                    FCL=int(hit),
                )
            )
        active.pop(i, None)
    assert len(rows) == c["BVH"]
    c["noduri"] = len(nodes)
    c["perechi"] = count(len(nodes))
    c["respinse"] = c["perechi"] - c["BVH"]
    c["triunghiuri"] = sum(n["tri"] for n in nodes)
    c["tri_area0"] = sum(n["area0"] for n in nodes)
    c["fara_volum_brut"] = sum(not n["volum_brut"] for n in nodes)
    c["agregate"] = sum(n["componente"] > 1 for n in nodes)
    dims = []
    for key in [*GROUPS, "TOTAL"]:
        sel = [n for n in nodes if n["grupa"] == key or key == "TOTAL"]
        b = area([nb[q["nod"] - 1] for q in sel])
        dims.append(
            dict(
                rev=rev,
                grupa=key,
                noduri=len(sel),
                componente=sum(q["componente"] for q in sel),
                **extent(b),
            )
        )
    print(rev, c, dims[-1], flush=True)
    assert np.allclose(b, [-125, -1050, 0, 1525, 3751.524, 1268], atol=0.001, rtol=0)
    dumpcsv("Noduri_" + rev, nodes)
    dumpcsv("Perechi_" + rev, rows)
    return (
        dict(
            sha256=hashlib.sha256(data).hexdigest(),
            noduri=dict(c),
            dupa_unire=dict(cc),
            grupuri_separate=isolated,
            fragmente_plane=flat,
        ),
        sigs,
        dims,
    )


def run():
    t = tree()
    s = {
        "git": REF,
        "versiuni": {
            p: md.version(p) for p in ["numpy", "trimesh", "manifold3d", "python-fcl"]
        },
    }
    m = read(t, L + "mese/Mese_C380.glb")
    assert (
        hashlib.sha256(m).hexdigest()
        == "50d70f36d88744fb8c5febb2cd76cfd58bfb76b87026e9af7415f8ee75247b99"
    )
    s["M"], common, dims = runrev("M", m, None)
    del m
    a = "Integrare/C380-I1.glb"
    data = xz(t, a, json.loads(read(t, L + "I1/Modele/manifest.json"))[a])
    s["I1"], _, d2 = runrev("I1", data, common)
    s["noduri_comune_XYZ_indici"] = len(common)
    s["perechi_noduri_comune"] = count(len(common))
    assert all(
        s["M"]["noduri"][k] == s["I1"]["noduri"][k]
        for k in ["comune_BVH", "comune_contact"]
    )
    assert all(
        s["M"]["dupa_unire"][k] == s["I1"]["dupa_unire"][k]
        for k in ["comune_candidate", "comune_semnale"]
    )
    dumpcsv("Module", dims + d2)
    dumpjs("Control3D", s)


if __name__ == "__main__":
    run()
