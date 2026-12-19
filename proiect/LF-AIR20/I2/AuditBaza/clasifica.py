"""Separă suprapunerile vizibile pe GLB după funcție; nu presupune conversia în solide CAD."""

from interfete import *
from inventar import REF
import hashlib


def classify():
    a = local("Semnale_M")
    assert a == local("Semnale_I1")
    idx = tree()
    ids = {key(k[t]) for k in a for t in ["id1", "id2"]}
    shape = {}
    meta = {k["id"]: k for k in local("Corpuri_M")}
    for i, n, v, f, sha in meshes(read(idx, L + "mese/Mese_C380.glb")):
        if i not in ids:
            continue
        o = mf.Manifold(mf.Mesh(v.astype("f4"), f.astype("u4")).merge())
        for j, k in enumerate(sorted(o.decompose(), key=lambda q: q.bounding_box())):
            if k.volume() > 0:
                shape[f"{i}:{j}"] = k
    axes = local("Axe")
    center = {
        k: (float(q["Y"]), float(q["Z"]))
        for q in axes
        for k in q["lagare"].split() + q["fusuri"].split()
    }
    categories = {}
    rows = []
    for r in a:
        p, q = r["id1"], r["id2"]
        i, j = key(p), key(q)
        x = shape[p] ^ shape[q]
        vol = x.volume()
        assert abs(vol - float(r["V_mm3"])) < 0.0001
        w = np.array(x.to_mesh().vert_properties)[:, :3].astype("f8")
        c = None
        u = 0
        radius = None
        if (i, j) == (14, 30):
            cat = "M8_pilot"
            u = 1
            c = tuple(mid(shape[p])[[0, 2]])
            radius = 4
        elif j == 35:
            cat = "Cadru_cala" if i == 34 else "Cadru_stalp"
        elif i == 4 and j == 5:
            cat = "R17_gresor_carcasa"
        elif i == j == 5:
            cat = "R17_gresor_intern"
        elif i == 4 and j == 6:
            cat = "R17_corp_insert"
            c = center[q]
            radius = 23.5
        elif (i, j) == (662, 675):
            cat = "R17_pilot_motor"
            c = (-675, 710)
            radius = 40
        elif (i, j) == (19, 20):
            cat = "R17_fulie_curea"
            c = (-808, 789)
            radius = 75
        elif "insert" in (r["n1"] + r["n2"]).lower() or i == 49:
            cat = "KFL004_fus"
            c = center[p]
            radius = 10
        elif j in (356, 395, 418):
            cat = "PAM_IEC63"
            u = 1
            c = {
                356: (137.5, 938.71221),
                395: (350.5, 974.18558),
                418: (281.5, 601.3535),
            }[j]
            radius = 5.5
        elif i in (355, 394, 417):
            cat = "NMRV_axe"
            c = {
                355: (-310, 898.71221),
                394: (3493.52396, 934.18558),
                417: (1663.9751, 561.3535),
            }[i]
            radius = 9
        elif i in (181, 205):
            cat = "DUO_reazem"
        elif j in (422, 423, 425, 384, 385):
            cat = "Fus_butuc"
            c = {
                422: (1663.9751, 561.3535),
                423: (1663.9751, 561.3535),
                425: (1663.9751, 561.3535),
                384: (-545, 898.71221),
                385: (-310, 898.71221),
            }[j]
            radius = 12.5 if j in (423, 425) else 9
        else:
            raise ValueError(r)
        # Extrema radială a VÂRFURILOR din solidul comun (nu eroarea de formă a feței sau o toleranță de montaj).
        d0 = d1 = err = cen = axis = ""
        if c is not None:
            axis = "XYZ"[u]
            cen = " / ".join(map(str, c))
            rr = np.linalg.norm(np.delete(w, u, axis=1) - c, axis=1)
            d0, d1 = map(lambda x: round(float(x), 6), (rr.min(), rr.max()))
            err = round(max(abs(d0 - radius), abs(d1 - radius)), 6)
        rows.append(
            dict(
                id1=p,
                id2=q,
                grupa=meta[p]["grupa"],
                V_mm3=r["V_mm3"],
                clasa=cat,
                axa=axis,
                centru_mm=cen,
                R_nom=radius,
                R_min_varf=d0,
                R_max_varf=d1,
                abatere_max_radiala_varf=err,
                Z_comun_mm=round(float(np.ptp(w[:, 2])), 6),
            )
        )
    for t in sorted(set(x["clasa"] for x in rows)):
        parts = [r for r in rows if r["clasa"] == t]
        v = [float(r["V_mm3"]) for r in parts]
        print(
            t,
            len(parts),
            min(v),
            max(v),
            max(p["abatere_max_radiala_varf"] for p in parts),
        )
    dumpcsv("Clasificare", rows)


if __name__ == "__main__":
    classify()
