"""Studiu geometric offline. Proiecția tivurilor și secțiunea neîntinsă pe ambele flancuri."""
from math import hypot, radians, cos, sin, sqrt, isfinite, dist, tan
from pathlib import Path
import json
import csv

ROOT = Path(__file__).resolve().parents[1]
LF = ROOT / "modules/Longitudinal"
SIZES = {500: 900, 700: 1400, 900: 1800, 1000: 2000}


def section(w, right, ready=False, rise=97.5, lift=0):
    """Coordonata transversală pozitivă de la linia de îndoire către exterior.
    Lungime minimă peste obstacole în secțiunea dreaptă, fir fără rază sau săgeată.
    lift este urcarea materialului la șablon față de centrul ținut jos.
    """
    fold = 700 - w / 6
    x = fold - 32 if ready else min(535, fold - 32)
    edge = fold - x
    z = 88 if right else 84.5
    b = fold - 512
    # Upper hull of points obstructing straight crosswise segments
    points = [(0, 30.4 + lift), (b, 30.4 + rise - 1.6), (b + 10, 30.4 + rise)]
    if 0 < edge < b:
        points.insert(1, (edge, z))
    v = []
    for c in points:
        while len(v) > 1:
            a, d = v[-2:]
            if (d[1]-a[1])*(c[0]-d[0]) > (c[1]-d[1])*(d[0]-a[0]):
                break
            v.pop()
        v.append(c)
    return sum(map(dist, v, v[1:])), v


def margins(w, offset, yaw, *, ready=False, width=None, lift=0):
    # offset is measured at textile centre, positive to the right
    a = radians(yaw)
    span = (w if width is None else width)*cos(a)/2 - w/6 - SIZES[w]*abs(sin(a))/2
    return tuple(span + sign*offset - section(w, sign == 1, ready, lift=lift)[0]
                 for sign in (-1, 1))


def screen(w, offset, yaw, hem, width):
    """Preselecție de banc. True = trece doar pragurile de studiu."""
    if w not in SIZES or any(type(x) not in (int,float) or not isfinite(x)
                             for x in (offset,yaw,hem,width)):
        return False
    if hem <= 0 or hem > 8 or abs(yaw) > 1 or abs(offset) > 20 or abs(width-w) > 5:
        return False
    return (min(margins(w,offset,yaw,width=width)) >= 8 and
            min(margins(w,offset,yaw,ready=True,width=width)) >= 3)


def limit(offset, yaw, reserve):
    a = radians(yaw)
    free = 250*cos(a) - 500/6 - abs(offset) - 450*abs(sin(a)) - hypot(10,1.6) - reserve
    # Only for a redesigned return and fully clear knives
    return 1.6 + sqrt(free**2 - (188-500/6)**2)


def main():
    data = json.loads((LF/"Audit_rampe_R36.json").read_text("utf8"))
    loop = data["buclă_continuă"][1]
    slope = radians(loop["panta_fata_de_centru_grade"])
    d = loop["axe_YZ_local_mm"][1][0]
    deck = radians(loop["panta_absoluta_grade"]) - slope
    assert data["X_benzi_mm"] == [[402,502],[898,998]]
    assert data["Z_local_mm"]["tur"] == 127.9
    assert abs(d*tan(slope) + 30.4/cos(slope) - 127.9) < 3  # tangent projected through roller top axis
    rows = []
    for test in data["cazuri"]:
        w, shift, yaw = (test[k] for k in ("W","abatere_mm","oblic_grade"))
        x = margins(w,shift,yaw)
        y = margins(w,shift,yaw,ready=True)
        for i,side in enumerate(test["stânga_dreapta_minime_la_tivuri"]):
            assert abs(x[i]-side["rezervă_peste_aripă_semnată_mm"]) < 1e-6
        rows.append([w,shift,yaw,*map(lambda v:round(v,3),(*x,*y)),screen(w,shift,yaw,6,w)])
    assert len(rows)==36 and 14.57 < min(margins(500,0,0)) < 14.59
    assert 8.50 < min(margins(500,0,0,ready=True)) < 8.51
    assert min(margins(500,20,1)) < -13 and min(margins(700,20,1)) > 70
    assert screen(500,0,0,6,500)
    for args in [(20,0,6,500),(0,1,6,500),(0,0,9,500),(0,0,None,500),(0,float('nan'),6,500)]:
        assert not screen(500,*args)
    assert all(screen(500,a,b,8,500) for a in (-3,3) for b in (-.25,.25))
    with (ROOT/"docs/R36_Margini.csv").open("w",encoding="utf-8-sig",newline="") as out:
        wr = csv.writer(out,delimiter=";")
        wr.writerow(["W_mm","decentrare_mm","rotatie_grade","intrare_S_mm","intrare_D_mm",
                     "pregatire_S_mm","pregatire_D_mm","filtru_teoretic_tiv6"])
        wr.writerows(rows)
    info = dict(intrare500=section(500,True),pregatire500D=section(500,True,True),
                ridicare_absoluta_mm=97.5*cos(deck)+d*sin(deck),
                diferenta_orizontala_mm=d*cos(deck)-97.5*sin(deck),
                inclinare_grade=loop["panta_absoluta_grade"],
                diferenta_avans_mm=loop["diferenta_avans_arce_incluse_mm"],
                limite_H_pentru_20mm_si_1grad={str(n):limit(20,1,n) for n in (0,5,8,10)},
                ipoteza_ridicare4_mm=margins(500,20,1,lift=4),
                coborare_max_contact_LF25_mm=91.2-88,
                validare="Secțiuni geometrice. Rezerva semnată se plafonează la 100 mm pe bandă. Nicio validare dinamică.")
    (ROOT/"docs/R36_Margini.json").write_text(json.dumps(info,ensure_ascii=False,indent=2)+"\n","utf8")
    print(info)


if __name__ == "__main__":
    main()
