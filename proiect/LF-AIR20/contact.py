"""Trasee transversale ipotetice LF-AIR20. Calcule geometrice, fără comandă utilaj."""
import argparse
import csv
import io
from itertools import product
from math import acos, asin, atan2, cos, hypot, radians, sin, sqrt
from pathlib import Path

from geometrie import ANGLE, BELTS, HEIGHT, L, OD, X, ov, recipe

OUT = Path(__file__).with_name("Contact.csv")
A, B = X[500], X[700]
CENTRAL = max(x + w / 2 for x, w in BELTS if 0 < x < A)
LATERAL = min(x - w / 2 for x, w in BELTS if x > B)
# Nume, plecare timpurie de la linia de pliu, săgeată între bare, sprijin lateral
SCENARIOS = (
    ("punte", False, 0, True),
    ("liber", False, 0, False),
    ("plecare_devreme", True, 0, True),
    ("sageata6", False, 6, True),
    ("sageata12", False, 12, True),
)


def extra(d, drop, radius):
    """Exces față de d pe tangenta la cerc și arcul până la vârf."""
    u = radius - drop
    assert d > radius and drop >= 0
    theta = asin(radius / hypot(d, u)) - atan2(u, d)
    tangent = sqrt(d**2 + u**2 - radius**2)
    assert abs(d - tangent * cos(theta) - radius * sin(theta)) < 1e-8
    assert abs(drop - tangent * sin(theta) - radius * (1 - cos(theta))) < 1e-8
    return max(0., tangent + radius * theta - d)


def minimum_descent(radius):
    """Cel mai scurt traseu monoton în X de la coroană la nivelul benzilor."""
    return radius * acos(max(0., 1 - HEIGHT / radius)) + max(0., HEIGHT - radius)


def critical_sag(span, radius, available):
    """Rădăcină în [0, H]. Valorile din afara intervalului sunt etichetate."""
    if available < 0:
        return "deja negativ"
    lo, hi = 0., HEIGHT
    if 2 * extra(span / 2, hi, radius) < available:
        return "peste H"
    for _ in range(35):
        middle = (lo + hi) / 2
        if 2 * extra(span / 2, middle, radius) > available:
            hi = middle
        else:
            lo = middle
    return (lo + hi) / 2


def belts(lo, hi):
    return sum(ov(lo, hi, x - w / 2, x + w / 2) for x, w in BELTS if x > 0)


def traction(width, fraction, density):
    """Aceleași ipoteze de efort ca geometrie.screen() pentru μb=0,55 și μf=0,30."""
    weight = density * 1e-3 * width * L[width] * 1e-6 * 9.81
    drag = weight * (0.008015 + 0.08 / 9.81) + 0.1
    return 0.55 * fraction * weight - 1.3 * (0.30 * (1 - fraction) * weight + drag)


def section(width, h, dx, yaw, station, b_nom, angle, err, scenario):
    name, early, sag, settle = scenario
    a, b = A - err, b_nom + err
    r = OD / 2 + 0.1 * err
    radius = r + h / 2
    # Sensibilitate la marginile benzilor apropiate de profil.
    departure = recipe(width, h) / 2 if early else CENTRAL + 2 * err
    arrival = LATERAL + 2 * err
    up = extra(a - departure, HEIGHT, radius)
    between = 2 * extra((b - a) / 2, sag, radius)
    down = extra(arrival - b, HEIGHT, radius)
    used = up + between
    offset = dx - station * L[width] / 2 * sin(radians(yaw))
    half = width / 2 * cos(radians(yaw))
    short, long = half - abs(offset), half + abs(offset)
    assert short - used >= b, "Ipoteza de contact cu ambele coroane nu mai este validă"
    # Credităm banda centrală numai până la poziția nominală a marginii.
    central = 2 * belts(0, min(departure, CENTRAL))
    lateral = []
    for flat in (short, long):
        reached = flat - used - down
        lateral.append(belts(arrival, reached) if settle and reached >= arrival else 0.)
    full = central + sum(lateral)
    assert 0 < full <= width
    active = a if width == 500 else b
    best_drop = minimum_descent(radius)
    assert best_drop <= arrival - b + down
    return dict(W=width, h=h, dx=dx, rot_deg=yaw, statie=station, a_nom=A,
                b_nom=b_nom, unghi_deg=angle, tolerante=err, caz=name, x_plecare=departure,
                x_banda_laterala=arrival, semilatime_scurta=short,
                plus_urcare=up, plus_intre=between, plus_coborare_cerut=down,
                plus_pana_la_banda=used + down, rezerva_plan_b=short - b - r,
                rezerva_libera_b=short - used - b - r,
                rezerva_coroana_activa=short - (up if width == 500 else used) - active,
                rezerva_atingere_banda=short - used - down - arrival,
                rezerva_coborare_min=short - used - b - best_drop,
                prag_sageata=critical_sag(b - a, radius, short - up - b - r),
                contact_centru=central, contact_scurt=lateral[0], contact_lung=lateral[1],
                fractie_ipoteza=full / width, rezerva_500g_N=traction(width, full/width, 500),
                rezerva_600g_N=traction(width, full/width, 600),
                rezerva_central_500g_N=traction(width, central/width, 500),
                raza_jet_vs_inactiva=(b_nom - A - 2) * sin(radians(angle - 2)) - OD/2 - 1.1)


def cases():
    positions = ((0, 0), (20, 1), (-20, 1), (20, -1), (-20, -1))
    for w, h, (dx, yaw), station, (b, angle), tol, scenario in product(
            L, (3, 5, 8), positions, (-1, 0, 1), ((B, ANGLE), (208., 21.), (200., 23.)),
            (0, 1), SCENARIOS):
        yield section(w, h, dx, yaw, station, b, angle, tol, scenario)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="recalculează fără scriere")
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Rulați fără -O pentru verificări.")
    rows = list(cases())
    assert len(rows) == 2700
    assert abs(extra(19, 0, 14)) < 1e-9
    assert all(r["rezerva_coroana_activa"] > 0 for r in rows)
    assert all(r["contact_scurt"] == 0 for r in rows if r["caz"] == "liber")
    assert all(r["rezerva_coborare_min"] >= r["rezerva_atingere_banda"] for r in rows)
    stream = io.StringIO()
    writer = csv.writer(stream, delimiter=";", lineterminator="\n")
    writer.writerow(rows[0])
    for row in rows:
        writer.writerow(round(v, 5) if isinstance(v, float) else v for v in row.values())
    if args.check:
        if OUT.read_text(encoding="utf-8-sig") != stream.getvalue():
            raise SystemExit("Contact.csv diferă de calcul.")
    else:
        OUT.write_bytes(stream.getvalue().encode("utf-8-sig"))
    print(f"OK {OUT.name} ({len(rows)} cazuri)")
    for b in sorted({r["b_nom"] for r in rows}, reverse=True):
        selected = [r for r in rows if r["W"] == 500 and r["b_nom"] == b and r["tolerante"]]
        print("b =", b, "mm", {s[0]: round(min(r["rezerva_libera_b"] for r in selected
              if r["caz"] == s[0]), 3) for s in SCENARIOS})


if __name__ == "__main__":
    main()
