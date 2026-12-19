"""Emite sau recalculează octet cu octet probele K36; Python 3.10+ standard."""

import argparse
import csv
import io
import json
from pathlib import Path
from collections import Counter
import analize
from banc import PLC, run, run_x, idle, faults, CASES, EXTRA
from k36 import LEN, OUT, Y31, Y32, interp

ROOT = Path(__file__).resolve().parent


def check_interfaces():
    def load(folder):
        return json.loads((ROOT.parent / folder / "interfata.json").read_text(encoding="utf8"))

    a = load("F1")
    b = load("F2")
    x = load("LFM")
    expected = [
        (a["lama"]["Y"], [2808, 2812]),
        (a["lama"]["Z_varf"], [1010, 870]),
        (a["21"]["h_mm"], [0, 15]),
        (a["22"]["h_mm"], [0, 15]),
        (b["31"]["centru_YZ"], [Y31, 581]),
        (b["32"]["centru_YZ"], [Y32, 581]),
        (b["31"]["pivot_YZ"], [2578, 550]),
        (b["32"]["pivot_YZ"], [3060, 550]),
        (b["31"]["h_mm"], [0, 56]),
        (b["32"]["h_mm"], [0, 56]),
        (b["C"]["Z"], 550),
        (b["C"]["axe_YZ"], [[95, 518.5], [3400, 518.5]]),
        (b["J40"]["axa_YZ"], [2851, 658]),
        (b["J40"]["tinta_YZ"], [2745, 555]),
        (b["optic_YZ"]["coada"], [OUT[0], 557]),
        (b["optic_YZ"]["degajare"], [OUT[1], 557]),
        (x["origine_X"], [625, 775]),
        (x["pas_liniar_pe_parte"], 0.05),
        (x["limite_X_S"], [606.8, 643.2]),
        (x["limite_X_D"], [756.8, 793.2]),
        (x["viteza_pe_parte"], 5),
        (x["calificat"], False),
    ]
    for actual, target in expected:
        if actual != target:
            raise ValueError(("Interfață de revizuit", actual, target))
    io_count = Counter()
    with (ROOT / "io.csv").open(encoding="utf8") as stream:
        for row in csv.DictReader(stream, delimiter=";"):
            if None in row or not row["rol_si_limita"]:
                raise ValueError("rând I/O invalid")
            io_count[row["tip"]] += int(row["nr"])
    if +io_count != Counter(DI=26, DO=8, AI=4, AO=1, HSC=3, BUS=6):
        raise ValueError(io_count)
    return len(expected)


def clean(x):
    if isinstance(x, float):
        return round(x, 9) or 0
    if isinstance(x, dict):
        return {k: clean(y) for k, y in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(y) for y in x]
    return x


def csvtext(rows):
    rows = list(rows)
    s = io.StringIO()
    out = csv.DictWriter(s, fieldnames=rows[0], delimiter=";", lineterminator="\n")
    out.writeheader()
    for row in rows:
        out.writerow({k: (round(x, 6) or 0) if isinstance(x, float) else x for k, x in row.items()})
    return s.getvalue()


def record(p):
    for phase, history in zip(p.model["phases"], p.history, strict=True):
        name, t1, n, i, r, force, jet = history
        t0 = phase["t0"]
        q0 = phase["q0"]
        q1 = phase["q1"]
        out = dict(
            W=p.width,
            faza=name,
            grup=phase["group"],
            t0=t0,
            t1=t1,
            dt=t1 - t0,
            scanari_cum=n,
            cerere_jet=phase["jet"],
            confirmare_jet_la_final=jet,
            F_rel_la_final=force,
        )
        for k in "ABCbz":
            speed = [interp(key, t)[1][k] for key in phase["keys"] for t in (key["t0"], key["t1"])]
            out[k + "_mm"] = q1[k] - q0[k]
            out[k + "_v_varf_semnat"] = max(speed, key=abs)
        yield out | dict(
            rost_final=34 - q1["b"], z_final=q1["z"], pliu_p=q1["p"], i_contact=i, r_iesire=r
        )


def setup():
    p = PLC()
    env = idle()
    p.press("RESET", env)
    for cmd, arg in [("ZERO", None), ("WIDTH", 500), ("WIDTH", 700), ("WIDTH", 700)]:
        log = []
        start = p.setup
        if not run_x(p, env, cmd, arg, log=log):
            raise AssertionError(p.reason)
        for i, (cmd, arg, t, name, xs, xd, u, b, c) in enumerate(log):
            if i == len(log) - 1 or log[i + 1][3] != name or i % 50 == 0:
                yield dict(
                    comanda=cmd,
                    param=arg,
                    t_total=start + t,
                    t_comanda=t,
                    faza=name,
                    Xs=xs,
                    Xd=xd,
                    g=xd - xs + 40,
                    u=u,
                    frana=b,
                    cuplu=c,
                )


def evidence():
    n = check_interfaces()
    print(f"{n} valori verificate în interfețele F1, F2 și LFM, bugetul I/O verificat.")
    cycles = {}
    events = []
    for w in LEN:
        p = run(w)
        if p.mode != "GOL" or p.count != 1:
            raise AssertionError(p.hmi())
        cycles["W" + str(w)] = p.model
        print(f"W{w}: {p.scans} scanări, {len(p.history)} faze, {p.t:.5f} s, plafon {3600/p.t:.2f}/h")
        yield f"Trasa_W{w}.csv", csvtext(record(p))
        for t, key, edge, x in p.events:
            events.append(dict(W=w, t_s=t, semnal=key, muchie=edge, drum_local_mm=x))
    yield "cicluri.json", json.dumps(
        clean(cycles), ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ) + "\n"
    yield "Muchii.csv", csvtext(events)
    for name, fn in [
        ("Reglaj", setup),
        ("Grosimi", analize.lots),
        ("Asimetrie", analize.asymmetric),
        ("Coada_W700", analize.tail),
        ("Punte", analize.bridge),
        ("Franare", analize.braking),
        ("Index", analize.errors),
        ("Preluare", analize.handoff),
        ("Jet", analize.jet),
        ("Timpi", analize.capacity),
        ("Suprapunere", analize.overlap),
        ("Avarii", faults),
    ]:
        yield name + ".csv", csvtext(fn())


def main():
    parser = argparse.ArgumentParser(
        description="Banc K36 strict virtual. Fără selectarea unui mod nu scrie nimic."
    )
    g = parser.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true", help="recalculează fără scriere")
    g.add_argument("--regen", action="store_true", help="regenerează doar tabelele locale și JSON")
    g.add_argument("--run", type=int, choices=LEN, help="HMI de banc: simulează formatul ales")
    parser.add_argument(
        "--pod", action="store_true", help="traversare cu B aproape închisă, înainte de inserție"
    )
    parser.add_argument(
        "--avarie",
        type=int,
        help="numărul testului local în ordinea din Avarii.csv, de la 1 pentru fiecare format",
    )
    a = parser.parse_args()
    if a.run:
        inject = None
        if a.avarie is not None:
            demo = CASES + EXTRA[a.run]
            if not 1 <= a.avarie <= len(demo):
                parser.error(f"alegeți 1…{len(demo)}")
            phase, key, bad, expected = demo[a.avarie - 1]

            def inject(name, s):
                if name == phase:
                    s[key] = bad

        p = run(a.run, inject=inject, near=20 if a.pod else 0)
        for name, t, n, i, r, force, jet in p.history:
            print(f'{t:8.4f} s  {name:14s}   i={i:7.2f}  r={r:7.2f}   F/Fmax={force:.2f}   {jet or "-"}')
        print(json.dumps(p.hmi(), ensure_ascii=False))
        if p.reason != (expected if a.avarie else ""):
            raise SystemExit("Abatere de la scenariul solicitat")
        return
    if a.pod or a.avarie is not None:
        parser.error("opțiunile --pod și --avarie cer --run")
    results = dict(evidence())
    for name, text in results.items():
        path = ROOT / name
        if a.regen:
            path.write_bytes(text.encode("utf8"))
        elif not path.exists() or path.read_bytes() != text.encode("utf8"):
            raise SystemExit("Fișier diferit: " + name)
    print(len(results), "fișiere", ("regenerate" if a.regen else "identice"))


if __name__ == "__main__":
    main()
