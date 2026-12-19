"""Calcule 1D/2D de risc pentru banc. Nu sunt măsurători sau criterii de siguranță."""

from collections import defaultdict
from itertools import product
from math import hypot, sqrt, pi
from k36 import LOT, LEN, LAND, PE, LF, Speeds, Lot, rollers, plan, stop, take_up


def lots():
    # Seturile de măsuri sunt independente de GSM. Nu extrapolați din masa specifică.
    body = [
        (5, 9, 22, 19),
        (6, 12, 26, 24),
        (8, 16, 30, 32),
        (10, 20, 32, 40),
        (10, 22, 29, 49),
        (12, 24, 34, 48),
        (14, 28, 38, 55),
        (15, 32, 38, 60),
    ]
    for w, gsm, h1, data, seam in product(LEN, (500, 600), (2, 2.5, 3, 4), body, (0, 1, 2, 4)):
        lot = Lot(w, *data, seam, gsm, h1)
        yield dict(**vars(lot), **lot.screen())


def asymmetric():
    for w, tiv_a, tiv_b, slip in product(LEN, (0, 1, 3), (0, 1, 3), (-0.02, 0, 0.02)):
        lot = LOT[w]
        ta = lot.t3 + tiv_a
        tb = lot.t3 + tiv_b
        b = 34 - (lot.t6 + tiv_a + tiv_b)
        # Axă textilă estimată prin muchia comună între ramuri, nu media rigidă a benzii.
        y = 2793 + ta
        draw_a, draw_b = take_up(ta), take_up(tb)
        dy = slip * (lot.length / 2)
        yield dict(
            W=w,
            tiv_A=tiv_a,
            tiv_B=tiv_b,
            deriva_B_frac=slip,
            b_pre=15 - tb,
            b_post=b,
            mediana=2810 - b / 2,
            linie_interface_Y=y,
            abatere_de_la_C=y - LAND,
            aport_A=draw_a,
            aport_B=draw_b,
            diferenta_arc=draw_b - draw_a,
            alunecare_mm=dy,
            decalaj_laturi_daca_B_antreneaza_integral=b + dy + draw_b - draw_a,
        )


def bridge():
    # Contraexemplu extrem: tiv fără rigiditate, lansat orizontal; nu predicție textilă.
    for b, v in product((0, 14, 20, 24), (300, 500, 600, 900, 1200)):
        gap = 34 - b
        span = 97 - b
        yield dict(
            b=b,
            v=v,
            rost=gap,
            deschidere_la_Z950=span,
            axa=2810 - b / 2,
            garda_lama_fara_textil=15 - b,
            t_rost=gap / v,
            cadere_rost=4905 * (gap / v) ** 2,
            t_span=span / v,
            cadere_span=4905 * (span / v) ** 2,
            extra_B_pana_la_Y3510=3595 - b - 3510,
        )


def braking():
    for w, v, a in product(LEN, (300, 500, 600, 750, 900, 1200), (800, 1500, 2500)):
        d = stop(v, a)
        L = LEN[w]
        yield dict(
            W=w,
            v=v,
            a=a,
            d_40ms=d,
            plus_scan=0.01 * v,
            rezerva_LF_dupa_coada=LF - L / 2 - PE - d,
            rezerva_F1_dupa_Y2900=L / 2 - 90 - d,
            prag_C=350 - d if w == 700 else None,
            rpm_tambur=v * 60 / (61.5 * pi),
        )


def errors():
    # Sensibilitate fizică F2 la latență necunoscută, întindere și alunecare NEVĂZUTĂ pe encoder.
    v, a = 300, 1500
    for lag, extra, slip, drop in product((0, 10, 30), (0, 10, 40), (-0.03, 0, 0.03), (0, 15, 31.5, 70)):
        d = v * (lag + extra) / 1000
        i = (350 + d) * (1 + slip)
        rest = 700 - i
        _, y32 = rollers(40, 20)
        y31, _ = rollers(40, 20)
        yield dict(
            latenta_contact_ms=lag,
            extra_frana_ms=extra,
            transport_stofa_vs_C=slip,
            exces_drum_cadere=drop,
            i_real=i,
            eroare_index=i - 350,
            diferenta_jumatati=2 * (i - 350),
            suprapunere_32=i - (y32 - LAND),
            rezerva_Z735_la_31=rest - 185 - drop - (LAND - y31),
            coada_Z_echiv=550 + rest - drop,
            marja_final_Y3400=3400 - (LAND + i),
        )


def handoff():
    for w in LEN:
        L = LEN[w]
        lot = LOT[w]
        e = lot.screen()
        d31 = LAND - rollers(e["final"], lot.t6)[0]
        d32 = rollers(e["final"], lot.t6)[1] - LAND
        for extra in (0, 15, 31.5, 60, 80):
            # În plus față de cei 185 verticali: curbură, deviere laterală sau consum în buclă.
            remain = L / 2 - (350 if w == 700 else 0) - 185 - extra
            yield dict(
                W=w,
                exces_drum=extra,
                r31=d31,
                i32=d32 if w == 700 else None,
                r_eliberare32=350 - d32 if w == 700 else None,
                r_eliberare_nip=remain,
                rezerva_la_31=remain - d31,
                suprapunere_31_32=350 - d32 - d31 if w == 700 else None,
                Z_coada_stop_W700=900 - extra if w == 700 else None,
                timp_rezerva_la_300=(remain - d31) / 300,
            )


def jet():
    # Distanța carteziană de la centrul rolei 31 la segmentul axei jetului.
    y, z = 2851, 658
    dy, dz = 2745 - y, 555 - z
    for h, drift, lag in product((0, 20, 40, 56), (-15, 0, 3, 15), (0, 0.02, 0.05, 0.10)):
        u = rollers(h, 20)[0]
        q = 581 + h
        t = max(0, min(1, ((u - y) * dy + (q - z) * dz) / (dy * dy + dz * dz)))
        y0 = LAND + drift
        hit = z + dz * (y0 - y) / dy

        # Debut și stingere întârziate la fel, primele 200 ms în rampă.
        def run(t):
            return 0.5 * 1500 * t * t if t <= 0.2 else 30 + 300 * (t - 0.2)

        yield dict(
            h31=h,
            Y_vertical=y0,
            retard_s=lag,
            Z_impact=hit,
            impact_peste_C=hit - 550,
            garda_axa_la_31=hypot(y + t * dy - u, z + t * dz - q) - 31,
            distanta_tinta_la_31=2745 - u,
            r_debut=run(0.05 + lag),
            r_final=run(0.15 + lag),
            impact_material_de_la_mijloc_min=hit - 550 + run(0.05 + lag),
            impact_material_de_la_mijloc_max=hit - 550 + run(0.15 + lag),
            marja_fereastra_25=25 - run(0.15 + lag),
        )


def capacity():
    scenarios = {
        "nominal": (Speeds(), 0),
        "pod_b20": (Speeds(), 20),
        "lent": (Speeds(300, 400, 200, 400, 1000), 0),
        "rapid_analitic": (Speeds(750, 900, 400, 900, 2500), 0),
    }
    for w, (tag, (s, b)) in product(LEN, scenarios.items()):
        m = plan(LOT[w], b, s)
        d = defaultdict(float)
        f = {}
        for phase in m["phases"]:
            d[phase["group"]] += phase["t1"] - phase["t0"]
            f[phase["phase"]] = phase
        T = m["duration"]
        A = f["ELIBEREAZA"]["t0"] + s.nip / s.acc
        B = f["DESCHIDE"]["t1"] - f["TRANSFER" if not b else "POD"]["t0"]
        C = T - f["COBORARE"]["t0"]
        theory = max(A, B, C)
        # Ipoteză mai prudentă: ambele casete complet oprite și B revenită înaintea noului START.
        T2 = max(f["DESCHIDE"]["t1"], C)
        yield dict(
            W=w,
            caz=tag,
            **vars(s),
            **{
                k: d[k]
                for k in ["intrare", "LF", "transfer", "F1", "predare", "direct", "F2", "evacuare"]
            },
            T=T,
            h=3600 / T,
            h_plus_1_5s=3600 / (T + 1.5),
            rezervare_A=A,
            rezervare_B=B,
            rezervare_C=C,
            pas_resurse=theory,
            h_resurse=3600 / theory,
            pas_prudent_neactiv=T2,
            h_prudent_neactiv=3600 / T2,
            deficit_A_la_600=A - 6,
            deficit_A_la_800=A - 4.5
        )


def overlap():
    # Două articole identice; aceeași resursă nu poate fi cerută simultan.
    for row in capacity():
        if row["caz"] != "nominal":
            continue
        for p in (4.5, 6, row["pas_resurse"], row["pas_prudent_neactiv"], row["T"]):
            over = {k: max(0, row["rezervare_" + k] - p) for k in "ABC"}
            yield dict(
                W=row["W"],
                pas_s=p,
                h=3600 / p,
                suprapunere_A=over["A"],
                suprapunere_B=over["B"],
                suprapunere_C=over["C"],
                pe_utilaj_simultan=max(0, row["T"] - p),
                admis_de_rezervare=p >= row["T"],
            )


def tail():
    """Coada W700 în fereastra de indexare și până la predare. Modelul vertical nu validează racordul."""
    m = plan(LOT[700])
    phases = {f["phase"]: f for f in m["phases"]}
    t0 = phases["INDEX"]["t0"]
    tr = phases["INVERSARE"]["t0"]
    for d in (
        300,
        305,
        308,
        310,
        315,
        320,
        325,
        330,
        331.5,
        335,
        340,
        345,
        350,
        351.875,
        366.875,
        380,
        447.420708,
        483.5,
        515,
    ):
        i = min(350, d)
        r = max(0, d - 350)
        if d <= 320:
            t = t0 + d / 300
        elif d <= 350:
            t = phases["FRANA_INDEX"]["t1"] - sqrt(2 * (350 - d) / 1500)
        else:
            t = tr + (sqrt(2 * r / 1500) if r <= 30 else 0.2 + (r - 30) / 300)
        z = 550 + 700 - d
        yield dict(
            t_s=t,
            i=i,
            r=r,
            p=400 + d,
            rest=700 - d,
            Y_axa=2800,
            Y_nominal_strans=2803,
            Z_proiectie_dreapta=z,
            Z_invelis_nip=min(918.5, z),
            exces_de_inchis=max(0, z - 918.5),
            Z_cu_31_5_rezerva=z - 31.5,
            intrare_noua_de_sus=False,
        )
