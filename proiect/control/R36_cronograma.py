"""Scenarii de lot omogen, timpi în secunde. Parametrii sunt ipoteze de calcul."""

from dataclasses import dataclass
from math import isfinite, sqrt

from R36_secventa import FORMATS, Recipe, braking


@dataclass(frozen=True)
class Scenario:
    gap_mm: float = 100
    # Stânga dus/întors, dreapta dus/întors.
    blades_s: tuple = (.6, .6, .6, .6)
    f1_down_s: float = .32
    f1_up_s: float = .32
    release_s: float = .2
    index_s: float = .45
    acceleration: float = 700
    latency_s: float = .04
    descent_mm: float = 400
    exit_mm: float = 800

    def __post_init__(self):
        values = (*self.blades_s, self.f1_down_s, self.f1_up_s, self.release_s, self.index_s,
                  self.acceleration, self.descent_mm, self.exit_mm, self.gap_mm)
        if (len(self.blades_s) != 4 or not all(map(isfinite, values)) or min(values) <= 0
                or not isfinite(self.latency_s) or self.latency_s < 0):
            raise ValueError("Parametri de lot invalizi")


def feed_allowed(*, left_home, right_home, zone_clear, position_ok, reserved_f1, reserved_34, free50):
    return all((left_home, right_home, zone_clear, position_ok, reserved_f1, reserved_34, free50))


def lot(r, s, count=6, blocks=(), *, permits=None):
    """Un rând pe prosop de la plecarea din parcarea LF. Blocajele sunt ferestre
    [început, sfârșit) cunoscute de indisponibilitate a rezervării următoare."""
    v, a = r.speed, s.acceleration
    if count < 2 or any(not 0 <= t0 < t1 or not isfinite(t1) for t0, t1 in blocks):
        raise ValueError("Lot sau intervale invalide")

    def move(d):
        return d/v + v/a if d >= v*v/a else 2*sqrt(d/a)

    # Proiecții Y. F1 aproximat la Y2838. Intrare de calcul la Y−980.
    center = 2838 - 770
    pitch = max(r.length + s.gap_mm, 770 + r.length/2 + 980,
                2460.64 - 770 + r.length/2 + s.gap_mm)
    # LF continuă după centrarea în F1, cât să iasă și coada precedentă.
    to_fold = move(center)
    lf = to_fold + s.f1_down_s + move(pitch - center) + sum(s.blades_s)
    # Întoarcerea lamei F1 se suprapune cu coborârea materialului.
    nose = to_fold + s.f1_down_s + max(s.f1_up_s, s.descent_mm/v + v/(2*a))
    reversal = (r.length/(4*v) + v/a + s.release_s + 2*s.index_s) if r.direction > 0 else 0
    # La final se așteaptă și oprirea 34 după frontul descendent 50.
    downstream = nose + reversal + (s.exit_mm + r.final_mm)/v + braking(v, a, s.latency_s)[0]
    rows = []
    start = 0
    for number in range(1, count+1):
        candidate = start
        for t0, t1 in sorted(blocks):
            if t0 <= start < t1:
                start = t1
        # În lipsa unei intrări negative se simulează confirmări ideale
        # imediat după retragere și încheierea rezervării precedente.
        if permits is not None and not feed_allowed(**permits(number, start)):
            break
        rows.append(dict(piece=number, release=start, f1=start+to_fold, nose=start+nose,
                         free34=start+downstream, next_lf=start+lf, wait=start-candidate,
                         limit="LF" if lf > downstream else "F1+34"))
        start += max(lf, downstream)
    return rows


def report():
    s = Scenario()
    print("SIMULARE | mm/s W | LF gata, rezervare F1+34, pas, limitare, pas mediu cu blocaj (s)")
    for v in (180, 250, 300):
        for w, length in FORMATS.items():
            r = Recipe(w, length, v)
            rows = lot(r, s)
            b = rows[2]["release"]
            delayed = lot(r, s, blocks=((b, b+5),))
            print(v, w, f"{rows[0]['next_lf']:.2f} {rows[0]['free34']:.2f}",
                  f"{rows[1]['release']:.2f}", rows[0]["limit"], f"{delayed[-1]['release']/5:.2f}")
            if w == 1000 and v == 180:
                for row in delayed:
                    print("  ", " ".join(f"{key}={value:.2f}" for key, value in row.items() if key != "limit"))


if __name__ == "__main__":
    report()
