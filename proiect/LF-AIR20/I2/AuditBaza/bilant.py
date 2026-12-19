"""Tabel de comparație și verificări de consistență între cele două scene și documentație."""

from interfete import local, rows, key
from inventar import tree, read, D, L, dumpcsv, dumpjs, REF
from collections import Counter
from hashlib import sha256
import json, math, re


def run():
    idx = tree()

    def csv(f):
        return rows(read(idx, L + f + ".csv").decode("utf-8-sig"))

    def js(f):
        return json.loads(read(idx, L + f + ".json"))

    revs = ["M", "I1"]
    tab = []
    r = {}
    common = {}
    comp = []
    allpairs = []
    axes = local("Axe")
    cont = local("Contact_benzi")
    signals = local("Clasificare")
    cc = json.loads((D / "Control3D.json").read_text())
    assert cc["git"] == REF
    labels = {
        "R17": "R17",
        "A_LF": "A_comun",
        "19": "F1",
        "20": "F1",
        "21": "F1",
        "22": "F1",
        "34": "T34_35",
        "31A": "P31_P32_J40",
        "31B": "P31_P32_J40",
        "32": "P31_P32_J40",
        "E50": "Evacuare",
    }
    for rev in revs:
        nod = local("Noduri_" + rev)
        N = {int(x["nod"]): x for x in nod}
        b = local("Corpuri_" + rev)
        A = {x["id"]: x for x in b}
        pairs = local("Perechi_" + rev)
        whole = [x for x in nod if x["comun"] == "1"]
        common[rev] = [q for q in pairs if q["comun"] == "1"]
        assert all(
            q["comun"]
            == str(int(N[int(q["nod1"])]["comun"] == N[int(q["nod2"])]["comun"] == "1"))
            for q in pairs
        )
        assert (
            len(nod) * (len(nod) - 1) // 2 == cc[rev]["noduri"]["perechi"]
            and len(pairs) == cc[rev]["noduri"]["BVH"]
        )
        for x in local("Semnale_" + rev):
            assert A[x["id1"]]["grupa"] == A[x["id2"]]["grupa"]
        assert len(whole) == 1150 and sum(int(x["tri"]) for x in whole) == 1937366
        assert sum(int(x["volum_brut"]) == 0 for x in whole) == 462
        if rev == "I1":
            assert sum(int(x["Cantitate CAD"]) for x in csv("I1/LFM/BOM")) == 141
            e = csv("I1/E50/BOM")
            assert sum(int(x["Buc"]) for x in e if x["Cod"] != "R") == 86
            assert (
                sum(int(x["Buc"]) for x in e if x["Cod"] == "R") == 4
                and len([x for x in whole if x["grupa"] == "Evacuare"]) == 16
            )
            for k, prefix in [("E50", "E50_I1_"), ("LFM", "LFM_I1_"), ("M", "")]:
                doc = js("I1/Integrare/Verificari")["grupe"][k]
                sub = (
                    [q for q in nod if q["nume"].startswith(prefix)]
                    if prefix
                    else whole
                )
                assert (
                    len(sub) == doc["noduri"]
                    and sum(int(q["tri"]) for q in sub) == doc["triunghiuri"]
                    and sum(int(q["area0"]) for q in sub) == doc["degenerate"]
                )
        assert all(
            N[key(x["manta"])]["grupa"]
            == ("Q" if x["manta"] == "323:0" else labels[x["traseu"]])
            for x in axes
            if rev == "I1" or x["traseu"] != "E50"
        )
        motors = ["667:0", "356:0", "395:0", "418:0"] + (
            ["1167:0", "1311:0"] if rev == "I1" else []
        )
        cyl = ["65:0", "65:1", "76:0", "127:0"]
        piv = ["101:0", "101:3"]
        pal = ["230:0", "233:0", "1171:0", "1172:0"] if rev == "I1" else []
        assert all("Rulment_" in A[k]["nume"] for k in pal)
        assert [N[key(q)]["nume"] for q in motors][:4] == [
            "Masa operatorului 23",
            "A_IEC63_B14",
            "B_IEC63_B14",
            "T34_IEC63_B14",
        ]
        belts = sorted(
            set(x["banda"] for x in cont if x["grupa"] != "E50" or rev == "I1")
        )
        shafts = [x for x in axes if x["traseu"] != "E50" or rev == "I1"]
        bearings = [k for x in shafts for k in x["lagare"].split()] + piv + pal
        ids = {
            k: [x["id"] for x in b if x["grupa"] == k]
            for k in set(x["grupa"] for x in b)
        }
        for m in [q for q in local("Module") if q["rev"] == rev]:
            g = m["grupa"]
            total = g == "TOTAL"
            uu = set(A if total else ids[g])
            v = [x for x in nod if total or x["grupa"] == g]
            vs = [x for x in v if x["comun"] == "1"]
            vv = {int(x["nod"]) for x in v}

            def num(items):
                return len(set(items) & uu)

            def sel(items):
                return " ".join(k for k in items if k in uu)

            ax = [x for x in shafts if x["manta"] in uu]
            p = [x for x in pairs if int(x["nod1"]) in vv and int(x["nod2"]) in vv]
            z = dict(
                rev=rev,
                grupa=g,
                noduri=len(v),
                comune=len(vs),
                componente=len(uu),
                Ymin=m["Ymin"],
                Ymax=m["Ymax"],
                LY=m["LY"],
                motoare=num(motors),
                ID_motoare=sel(motors),
                cilindri=num(cyl),
                ID_cilindri=sel(cyl),
                role=len(ax),
                corpuri_ax_fus=sum(len(x["fusuri"].split()) for x in ax),
                bucle_transport=num(belts),
                lagare_role=sum(len(x["lagare"].split()) for x in ax),
                lagare_pivot=num(piv),
                rulmenti_reglaj=num(pal),
                reazeme_rotative=num(bearings),
                FCL_candidati_intern=len(p),
                FCL_contact_intern=sum(int(x["FCL"]) for x in p),
                semnale=sum(total or k["grupa"] == g for k in signals),
            )
            assert len(v) == int(m["noduri"]) and len(uu) == int(m["componente"])
            tab.append(z)
            if total:
                r[rev] = z
        ext = []
        for removed in [(), ("R17",), ("Grup_B",), ("R17", "Grup_B")]:
            subset = [
                x
                for x in nod
                if not (
                    x["grupa"] == "R17"
                    and "R17" in removed
                    or "Grup_B" in removed
                    and int(x["nod"]) in (394, 395)
                )
            ]
            lo = min(subset, key=lambda x: float(x["Ymin"]))
            hi = max(subset, key=lambda x: float(x["Ymax"]))
            ext.append(
                dict(
                    rev=rev,
                    excludere=" + ".join(removed) or "nimic",
                    Y_min=lo["Ymin"],
                    nod_min=lo["nod"],
                    Y_max=hi["Ymax"],
                    nod_max=hi["nod"],
                    LY=round(float(hi["Ymax"]) - float(lo["Ymin"]), 4),
                )
            )
        comp += ext
        for p in pairs:
            s = tuple(sorted(N[int(p[k])]["grupa"] for k in ["nod1", "nod2"]))
            allpairs.append(((rev, *s), int(p["FCL"])))
    assert common["M"] == common["I1"] and local("Semnale_M") == local("Semnale_I1")
    for k, e in [
        ("motoare", [4, 6]),
        ("cilindri", [4, 4]),
        ("role", [35, 37]),
        ("corpuri_ax_fus", [42, 44]),
        ("bucle_transport", [59, 60]),
        ("reazeme_rotative", [78, 86]),
        ("semnale", [103, 103]),
    ]:
        assert [r[v][k] for v in revs] == e
    freq = Counter(k for k, y in allpairs)
    hits = Counter(k for k, y in allpairs if y)
    dumpcsv(
        "Perechi_grupe",
        [
            dict(rev=k[0], A=k[1], B=k[2], candidate=freq[k], contacte=hits[k])
            for k in sorted(freq)
        ],
    )
    dumpcsv("Bilant", tab)
    dumpcsv("Lungimi", comp)
    print("Bilanț:", [(k, v["noduri"], v["componente"]) for k, v in r.items()])
    # Timpi armonizați: aceleași rampe la capete; distanțele rămân convenții ale scenariului istoric, NU rezultate de pe utilaj.
    rates = []
    for rev in revs:
        for W in [500, 700]:
            (u,) = [
                x
                for x in csv("ciclu/Ocupare")
                if int(x["W"]) == W
                and int(x["v_m_min"]) == 10
                and int(x["latenta_ms"]) == 40
                and int(x["t6"]) == (15 if W == 500 else 20)
            ]
            (y,) = [
                x
                for x in csv("I1/Proces/ritm")
                if int(x["W"]) == W and float(x["v"]) == 160
            ]
            # Inversarea T(D) pe segmente cu rampă completă; control suplimentar cu 30 m/min din tabelul M.
            a = 800
            v0 = 10000 / 60
            dist = lambda t: max(0, (float(t) - v0 / a) * v0)
            Dm = [
                float(u["avans_LF"]),
                float(u["avans_F1"]),
                dist(u["timp_spre_spate_s"]),
                dist(u["timp_evacuare_s"]),
            ]
            Di = [float(y[k]) for k in ["d_R17", "d_LF_F1", "d_47", "d_49_aval"]]
            arr = Dm if rev == "M" else Di
            pause = float(y["pauze"])
            assert all(d == 0 or d >= 500**2 / a for d in arr)

            def T(v):
                return sum(d / v + v / a for d in arr if d) + pause

            (z,) = [
                x
                for x in csv("ciclu/Ocupare")
                if x["W"] == u["W"]
                and x["t6"] == u["t6"]
                and x["latenta_ms"] == "40"
                and x["v_m_min"] == "30"
            ]
            if rev == "M":
                assert (
                    abs(T(v0) - float(u["ocupare_stopuri_s"])) < 0.0003
                    and abs(T(500) - float(z["ocupare_stopuri_s"])) < 0.0003
                )
            else:
                assert abs(T(160) - float(y["ciclu_s"])) < 0.0003
            for v in (160, 200, 500):
                rates.append(
                    dict(
                        rev=rev,
                        W=W,
                        v_mm_s=v,
                        a_mm_s2=a,
                        tau_ms=40,
                        D_R17=arr[0],
                        D_LF_F1=arr[1],
                        D47=round(arr[2], 3),
                        D_aval=round(arr[3], 3),
                        pauze=pause,
                        T_s=round(T(v), 4),
                        buc_h=round(3600 / T(v), 3),
                        sold_260_mm=round(
                            309.512 - 260 - v * 0.04 - v * v / (2 * a), 3
                        ),
                    )
                )
    dumpcsv("Ritm_comparabil", rates)
    summary = dict(
        git=REF,
        dovezi="egalitate rând cu rând: toate perechile de noduri comune candidate, suprapuneri AABB și FCL; toate perechile de volume semnalate cu limitele lor",
        linii_comune=len(common["I1"]),
        sha256_comune=sha256(
            json.dumps(common["I1"], sort_keys=True).encode()
        ).hexdigest(),
        sha256_semnale=sha256((D / "Semnale_M.csv").read_bytes()).hexdigest(),
        semnale=len(signals),
        totale=r,
    )
    dumpjs("Concordanta", summary)


if __name__ == "__main__":
    run()
