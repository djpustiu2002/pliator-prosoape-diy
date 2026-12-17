"""LF-AIR20. Comparație numerică, fără parametri eliberați pentru utilaj."""
import argparse
import csv
import io
from math import pi, sqrt
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"control"))
from secventa import Timpi

ROOT = Path(__file__).resolve().parent
R, T, GAMMA = 287.05, 293.15, 1.4
ATM, BAR, P0 = 101325., 100000., 400000.  # Pa abs. Referința ipotetică R39 §C
RHO = ATM / (R * T)
SOUND = sqrt(GAMMA * R * T)
CRIT = (2 / (GAMMA + 1)) ** (GAMMA / (GAMMA - 1))
CD, F, WALL = 0.70, 0.025, 1.5
# Format, lungime fizică, abscisa extremă în raport cu mijlocul, număr virtual
GEOMETRY = ((500, 1080, 490, 22), (700, 1580, 740, 32))
PIPE_ID, PIPE_L, K_LOCAL = 13, 0.20, 2.0
SUPPLY = P0 + 0.50 * BAR  # scenariu numeric, fără setare de lucru
CV = 4.0  # fiecare sens, numai pentru analiza tranzitorie
RATE, DUTY, BUFFER_DP = 10, 0.75, 0.25 * BAR


def area(d_mm):
    return pi * (d_mm / 2000) ** 2


def free(mass):
    """kg -> litri de aer liber. Pentru kg/s rezultatul este L/s."""
    return 1000 * mass / RHO


def gas(p, back, effective):
    """kg/s printr-o restricție ideală având aria efectivă Cd*A în m²."""
    if p <= back:
        return 0.
    r = max(CRIT, back / p)
    expansion = r ** (2 / GAMMA) - r ** ((GAMMA + 1) / GAMMA)
    return effective * p * sqrt(2 * GAMMA / ((GAMMA - 1) * R * T) * expansion)


def valve(p, back, cv):
    """Model Swagelok MS-06-84, pp. 3, 5. Ipoteză std L ≈ L20."""
    x = min(0.5, max(0., 1 - back / p))
    q = 6950 * cv * (p / BAR) * (1 - 2 * x / 3) * sqrt(x / T)
    return q * RHO / 60000


def branch(coords, bore, d, factors):
    """Poziții [mm] de la intrare. Darcy izoterm, fără recuperare de presiune."""
    a = area(bore)
    outlets = [area(d) * CD * c for c in factors]
    flows = [gas(P0, ATM, aj) for aj in outlets]
    for _ in range(60):
        axial = sum(flows)
        p2 = P0 ** 2
        previous = 0
        nodes = []
        for x, q, aj in zip(coords, flows, outlets):
            p2 -= F * (x - previous) / bore * R * T * (axial / a) ** 2
            p = sqrt(p2)
            nodes.append((p, gas(p, ATM, aj)))
            axial -= q
            previous = x
        updated = [q for p, q in nodes]
        if max(abs(x - y) for x, y in zip(flows, updated)) < 1e-13:
            return nodes
        flows = updated
    raise ArithmeticError("Lipsă de convergență pe ramură")


def manifold(width, length, end, n, od, d, center, obstruct=False):
    pitch = 2 * end / (n - 1)
    symmetric = [(i + 0.5) * pitch for i in range(n // 2)]
    spans = [symmetric, symmetric] if center else [
        [length / 2 - end + i * pitch for i in range(n)]]
    bore = od - 2 * WALL
    branches = []
    for i, span in enumerate(spans):
        factors = [1.] * len(span)
        if obstruct and i == 0:
            factors[-1] = 0.5
        branches.append(branch(span, bore, d, factors))
    flows = [q for nodes in branches for p, q in nodes]
    rho = P0 / (R * T)
    speeds = [sum(q for p, q in nodes) / rho / area(bore) for nodes in branches]
    return dict(W_mm=width, L_mm=length, De_mm=od, n=n, d_virtual_mm=d,
                intrare="centru" if center else "capat", obstructie=obstruct,
                A_iesiri_mm2=n * area(d) * 1e6, V_bara_L=area(bore) * length,
                Q_L20_min=free(sum(flows)) * 60, M_max=max(speeds) / SOUND,
                q_din_max_mbar=0.5 * rho * max(speeds)**2 / 100,
                dp_A_mbar=(P0 - branches[0][-1][0]) / 100,
                dp_B_mbar=(P0 - branches[1][-1][0]) / 100 if center else "",
                abatere_max_pct=100 * max(abs(q * n / sum(flows) - 1) for q in flows))


def inverse(fn, lo, hi):
    """Rădăcină a unei funcții crescătoare."""
    if not fn(lo) <= 0 <= fn(hi):
        raise ArithmeticError("Rădăcină în afara domeniului")
    for _ in range(40):
        middle = (lo + hi) / 2
        if fn(middle) > 0:
            hi = middle
        else:
            lo = middle
    return (lo + hi) / 2


def restriction(port):
    # Arie echivalentă furtun scurt + racord, prin însumarea rezistențelor.
    k = F * PIPE_L * 1000 / PIPE_ID + K_LOCAL
    return (k / area(PIPE_ID)**2 + (CD * area(port))**-2) ** -0.5


def line(width, n, port, upstream_id):
    m = gas(P0, ATM, n * area(1.5) * CD)
    ae = restriction(port)
    p2 = inverse(lambda p: gas(p, P0, ae) - m, P0, 3 * P0)
    k = F * 1000 / upstream_id + K_LOCAL  # 1 m în amonte de valvă
    p1 = sqrt(SUPPLY**2 + k * R * T * (m / area(upstream_id))**2)
    feasible = SUPPLY > p2
    cv = m / valve(SUPPLY, p2, 1) if feasible else ""
    return dict(W_mm=width, ID_racord_mm=port, ID_amonte_mm=upstream_id,
                Q_L20_min=free(m) * 60, A_racord_mm2=area(port) * 1e6,
                CdA_aval_mm2=ae * 1e6, dp_aval_mbar=(p2-P0)/100,
                dp_amonte_mbar=(p1-SUPPLY)/100,
                M_amonte=m * R * T / (SUPPLY * area(upstream_id) * SOUND),
                Cv_mentinere=cv, stare="ideal" if feasible else "buget depasit")


def paths(port):
    """Tabele intrare / evacuare. Valvă și restricție în serie, volum intermediar nul."""
    ae = restriction(port)
    table = []
    for i in range(501):
        p = ATM + i * (SUPPLY - ATM) / 500
        pv = inverse(lambda z: gas(z, p, ae) - valve(SUPPLY, z, CV), p, SUPPLY)
        pr = inverse(lambda z: valve(z, ATM, CV) - gas(p, z, ae), ATM, p)
        table.append((gas(pv, p, ae), valve(pr, ATM, CV)))

    def rates(p):
        u = 500 * (p - ATM) / (SUPPLY - ATM)
        j = min(499, int(u))
        return tuple(v + (w - v) * (u - j) for v, w in zip(table[j], table[j+1]))
    return rates


def pulse(width, length, n, od, port, rates, on, off, steps_ms, window=300, pause=100):
    """O singură aripă. Integrare Euler explicită izotermă, supapă instantanee."""
    volume = length / 1000 * area(od - 2 * WALL) + PIPE_L * area(PIPE_ID)
    effective = n * area(1.5) * CD
    dt = 0.001 / steps_ms
    p = peak = ATM
    used = jet = vent = qpk = 0.
    total_on = 0
    samples = {}
    for i in range((window + pause) * steps_ms):
        ms = i // steps_ms
        active = ms < window and ms % (on + off) < on
        total_on += active
        inflow, outflow = rates(p)
        mi = inflow if active else 0.
        me = 0. if active else outflow
        mj = gas(p, ATM, effective)
        # Limitează debitul integrat în ultimul pas de golire la masa disponibilă.
        if mj + me > 0:
            ratio = min(1., ((p - ATM) * volume / (R*T*dt) + mi) / (mj + me))
            mj *= ratio
            me *= ratio
        p = max(ATM, p + R*T / volume * dt * (mi - mj - me))
        assert p <= SUPPLY
        used += mi * dt
        jet += mj * dt
        vent += me * dt
        peak = max(peak, p)
        qpk = max(qpk, mi)
        if (i + 1) % steps_ms == 0 and ms + 1 in (30, 60, window, window + pause):
            samples[f"p_{ms+1}ms_bar_abs"] = p / BAR
    assert abs(used - jet - vent - (p - ATM) * volume / (R*T)) < 1e-10
    cycle = 2 * free(used)
    return dict(W_mm=width, De_mm=od, ID_racord_mm=port, ON_ms=on, OFF_ms=off,
                activ_ms=total_on / steps_ms, **samples, p_max_bara=peak/BAR,
                Q_intrare_varf_L20_min=free(qpk)*60, jet_aripa_L20=free(jet),
                evacuare_aripa_L20=free(vent), consum_articol_L20=cycle,
                medie_L20_min=cycle*RATE, FAD_echiv_L20_min=cycle*RATE/DUTY,
                rezervor_izoterm_L=cycle*ATM/BUFFER_DP)


def tables():
    assert 32 < free(gas(P0, ATM, CD * 1e-6)) * 60 < 34
    assert gas(ATM, ATM, 1.) == 0 and gas(P0, ATM, 1.) == gas(P0, ATM/2, 1.)
    assert 0 < gas(1.1 * ATM, ATM, 1.) < gas(1.1 * ATM, 0, 1.)
    steady, supply, pulses, control = [], [], [], []
    curves = {port: paths(port) for port in (10, 13, 16)}
    for w, length, end, n in GEOMETRY:
        for od in (20, 22, 25):
            for lab, count, d in [(False, n, 1.5)] + [(True, 36, x) for x in (1., 1.5, 2.)]:
                size = {500: 900, 700: 1400}[w] if lab else length
                last = size * 35 / 72 if lab else end
                pair = [manifold(w, size, last, count, od, d, c) for c in (True, False)]
                assert pair[0]["dp_A_mbar"] == pair[0]["dp_B_mbar"] < pair[1]["dp_A_mbar"]
                steady.extend(pair)
            fault = manifold(w, length, end, n, od, 1.5, True, True)
            assert fault["abatere_max_pct"] > 40
            steady.append(fault)
            for port, rates in curves.items():
                for on, off in ((300, 0), (30, 30), (30, 15)):
                    args = w, length, n, od, port, rates, on, off
                    result = pulse(*args, 10)
                    finer = pulse(*args, 20)
                    assert abs(result["consum_articol_L20"]/finer["consum_articol_L20"] - 1) < 0.005
                    assert result["activ_ms"] == {(300, 0): 300, (30, 30): 150, (30, 15): 210}[on, off]
                    pulses.append(finer)
                # Datele de regresie Timpi() din ../control/secventa.py.
                t = Timpi()
                left = pulse(w, length, n, od, port, rates, t.on, t.off, 20, t.total_s, t.pauza)
                right = pulse(w, length, n, od, port, rates, t.on, t.off, 20, t.total_d, t.asezare)
                assert (left["activ_ms"], right["activ_ms"]) == (120, 160)
                total = (left["consum_articol_L20"] + right["consum_articol_L20"]) / 2
                control.append(dict(W_mm=w, De_mm=od, ID_racord_mm=port,
                                    S_ON_ms=120, D_ON_ms=160, consum_articol_L20=total,
                                    S_jet_L20=left["jet_aripa_L20"], D_jet_L20=right["jet_aripa_L20"],
                                    S_dupa_pauza_bar_abs=left[f"p_{t.total_s+t.pauza}ms_bar_abs"],
                                    D_dupa_asezare_bar_abs=right[f"p_{t.total_d+t.asezare}ms_bar_abs"]))
        supply.extend(line(w, n, port, upstream) for port in curves for upstream in (10, 13, 16))
    return {"distributie": steady, "alimentare": supply, "impulsuri": pulses,
            "ciclu_control": control}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compară CSV fără a scrie")
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Rulați fără -O pentru verificări.")
    for name, rows in tables().items():
        stream = io.StringIO()
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(rows[0])
        for row in rows:
            writer.writerow(f"{v:.6f}" if isinstance(v, float) else v for v in row.values())
        path = ROOT / (name + ".csv")
        if args.check:
            if path.read_text(encoding="utf-8") != stream.getvalue():
                raise SystemExit(f"Rezultate diferite în {path}")
        else:
            path.write_bytes(stream.getvalue().encode("utf-8"))
        print(f"OK {path.name} ({len(rows)})")


if __name__ == "__main__":
    main()
