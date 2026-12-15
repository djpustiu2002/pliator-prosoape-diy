"""R37 · Bucla laterală și rezervele la tivuri. Python standard, fără fișiere de intrare."""
import csv
import json
import math as m
from pathlib import Path
from xml.etree import ElementTree as ET

OUT = Path(__file__).resolve().parents[1] / "docs"
ANGLE = m.radians(0.4592045056033588)
Y = (-545.0, -340.0, 1878.0, 2460.64)
CENTRES = [((u - Y[0]) / m.cos(ANGLE), z) for u, z in zip(Y, (0, 54, 54, 0))]
R = (29.7, 20.7, 20.7, 29.7)
SIZES = {500: 900, 700: 1400, 900: 1800, 1000: 2000}
BELT, WING = (478, 503), (108, 507)
WIDTH = BELT[1] - BELT[0]
Z0, ZS, ZB = 30.4, 74, 75.4
PHASES = ("intrare", "pregatire")
SIDES = ("S", "D")
TARGET = {"intrare": 8, "pregatire": 3}  # numai filtrul de studiu folosit în R36


def tangent_point(i, angle):
    y, z = CENTRES[i]
    return (y - R[i] * m.sin(angle), z + R[i] * m.cos(angle))


def loop():
    """Sens orar în planul y,Z. Arcele la tamburi sunt mai mici de 180°."""
    theta, straight, points = [], [], []
    for i, a in enumerate(CENTRES):
        j = (i + 1) % 4
        b = CENTRES[j]
        d = m.dist(a, b)
        t = m.atan2(b[1] - a[1], b[0] - a[0]) + m.asin((R[j] - R[i]) / d)
        p, q = tangent_point(i, t), tangent_point(j, t)
        theta.append(t)
        straight.append(m.sqrt(d*d - (R[i] - R[j])**2))
        points.append((p, q))
        assert abs(straight[-1] - m.dist(p, q)) < 1e-8
        assert abs((q[0] - p[0])*m.sin(t) - (q[1] - p[1])*m.cos(t)) < 1e-8
    wraps = [(theta[i - 1] - t) % m.tau for i, t in enumerate(theta)]
    arcs = [a*r for a, r in zip(wraps, R)]
    assert abs(sum(wraps) - m.tau) < 1e-10
    side = sum(straight) + sum(arcs)
    centre = 2*CENTRES[3][0] + m.tau*R[0]
    # Comparăm între aceleași repere unghiulare ale tamburilor comuni.
    # La fiecare capăt se scade porțiunea de înfășurare pierdută pe Ø58.
    extra = [straight[i] + (R[1] - R[0])*abs(theta[i])
             - (CENTRES[i+1][0] - CENTRES[i][0]) for i in (0, 2)]
    assert abs(side - centre - sum(extra)) < 1e-8 and min(extra) > 0
    return dict(statii_Y_mm=Y, axe_yZ_locale_mm=CENTRES, raze_neutre_mm=R,
                tangente_yZ_mm=points, segmente_drepte_mm=straight,
                infasurari_grade=list(map(m.degrees, wraps)), arce_mm=arcs,
                panta_mesei_grade=m.degrees(ANGLE),
                pante_locale_grade=[m.degrees(t) for t in theta[:3]],
                pante_absolute_grade=[m.degrees(t + ANGLE) for t in theta[:3]],
                bucla_laterala_mm=side, bucla_centrala_mm=centre,
                supliment_urcare_mm=extra[0], supliment_coborare_mm=extra[1],
                supliment_total_mm=side-centre,
                metoda="Tangente exterioare și arce pe fibra neutră la jumătatea benzii T1,4. "
                       "Retur comun direct. Lungimile geometrice nu includ pretensionarea.")


def section(w, phase, side):
    """u local crește spre exterior, cu originea la linia de pliu a flancului."""
    fold = 700 - w/6
    tip = fold - 32 if phase == "pregatire" else min(520, fold - 32)
    edge = fold - WING[1]
    z = 61.5 if side == "S" else 65
    candidates = [(0, Z0)]
    if 0 < fold - tip < edge:
        candidates.append((fold - tip, z))
    candidates.extend([(edge, ZS), (fold - BELT[1], ZB)])
    hull = []
    for c in candidates:
        while len(hull) >= 2:
            a, b = hull[-2:]
            if (b[0]-a[0])*(c[1]-b[1]) < (b[1]-a[1])*(c[0]-b[0]):
                break
            hull.pop()
        hull.append(c)
    return dict(X_pliu_mm=fold if side == "S" else 1400-fold,
                X_varf_mm=tip if side == "S" else 1400-tip,
                Z_varf_mm=z, unghi_fir_grade=m.degrees(m.atan2(hull[1][1]-Z0,hull[1][0])), traseu_uZ_mm=hull, drum_mm=sum(map(m.dist, hull, hull[1:])))


def available(w, yaw):
    a = m.radians(yaw)
    return w/2*m.cos(a) - w/6 - SIZES[w]/2*abs(m.sin(a))


def contact(reserve):
    return max(0, min(WIDTH, reserve))


def evaluate(w, offset, yaw):
    row = dict(W_mm=w, L_mm=SIZES[w], decentrare_mm=offset, rotatie_grade=yaw)
    flags = []
    for side, sign in zip(SIDES, (-1, 1)):
        slack = available(w, yaw) + sign*offset
        reach = slack + w/6
        row[f"aripa_{side}_proiectie_mm"] = min(WING[1]-WING[0], max(0, reach-(700-WING[1])))
        row[f"banda_{side}_proiectie_mm"] = contact(reach-(700-BELT[1]))
        for phase in PHASES:
            margin = slack - section(w, phase, side)["drum_mm"]
            row[f"{phase}_{side}_mm"] = margin
            row[f"contact_{phase}_{side}_mm"] = contact(margin)
            if margin < TARGET[phase]:
                flags.append(f"{phase} {side} " + ("deficit" if margin < 0 else "sub prag"))
    row["avertizare"] = ", ".join(flags) or "trece filtrul geometric"
    return row


def sensitivity(w, shift, yaw):
    """Minim pe ambele sensuri de decalare și rotație în dreptunghiul de studiu."""
    row = dict(W_mm=w, abatere_max_mm=shift, unghi_max_grade=yaw)
    for phase in PHASES:
        centred = available(w, yaw) - max(section(w, phase, s)["drum_mm"] for s in SIDES)
        margin = centred - shift
        row[phase+"_min_mm"] = margin
        row[phase+"_contact_min_mm"] = contact(margin)
        row[phase+"_decentrare_max_contact_integral_mm"] = centred - WIDTH
        row[phase+"_decentrare_max_filtru_mm"] = centred - TARGET[phase]
    return row


def fmt(v, n=2):
    return f"{v:.{n}f}".replace(".", ",").replace("-", "−")


def illustration(path, study):
    """Planșă vectorială. Fiecare detaliu este construit din datele calculate."""
    ink, sub, teal, amber, blue = "#152e42", "#4b6477", "#007667", "#ad4b13", "#2465aa"
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1480" height="1100" viewBox="0 0 1480 1100">',
           '<title>R37 · Traseul lateral și rezerva pe bandă</title>',
           '<rect width="1480" height="1100" fill="#f3f6f7"/>',
           '<g font-family="Arial, sans-serif">']
    add = svg.append

    def label(x, y, s, size=20, color=ink, bold=False, anchor="start"):
        add(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{700 if bold else 400}" fill="{color}">{s}</text>')

    def poly(pts, stroke, weight=2, dash="none"):
        xy = " ".join(f"{x:.3f},{y:.3f}" for x, y in pts)
        add(f'<polyline points="{xy}" stroke="{stroke}" stroke-width="{weight}" '
            f'stroke-dasharray="{dash}" stroke-linejoin="round" fill="none"/>')

    def box(x, y, w, h, color="#ffffff"):
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{color}"/>')

    label(44, 53, "R37    /    Rampele joase și sprijinul tivurilor", 36, ink, True)
    label(44, 87, "LF 29     •     Cote în mm     •     Calcul geometric pe material inextensibil     •     De verificat pe banc", 21, sub)
    box(36, 112, 1408, 310)
    label(62, 151, "01    Traseul lateral pe fibra neutră", 25, ink, True)
    label(1408, 151, "Plan local y–Z    ·    Z mărit de 4 ori", 18, sub, anchor="end")
    sy = 1270 / CENTRES[-1][0]

    def yz(point):
        return (103 + sy*point[0], 313 - sy*4*point[1])

    poly([yz((u, R[0])) for u in (0, CENTRES[-1][0])], blue, 2, "9 6")
    for i, c in enumerate(CENTRES):
        p = path["tangente_yZ_mm"][i-1][1]
        alpha = m.atan2(p[1]-c[1], p[0]-c[0])
        sweep = m.radians(path["infasurari_grade"][i])
        arc = [(c[0]+R[i]*m.cos(alpha-sweep*k/50), c[1]+R[i]*m.sin(alpha-sweep*k/50)) for k in range(51)]
        poly([yz(a) for a in arc], teal, 4)
        poly([yz(a) for a in path["tangente_yZ_mm"][i]], teal, 4)
        x, y = yz(c)
        if i in (0, 3):
            add(f'<ellipse cx="{x}" cy="{y}" rx="{29*sy}" ry="{116*sy}" stroke="{sub}" fill="none"/>')
            label(x+(52 if i == 0 else -52), 330, "Ø58", 16, sub, anchor="middle")
        else:
            label(x+(93 if i == 1 else -93), 207, f"R20    Y{fmt(Y[i], 0)}", 17, sub, anchor="middle")
    label(730, 223, "Bandă laterală    •    Z75,4 pe fața activă", 18, teal, True, "middle")
    label(730, 287, "Bandă centrală    •    Z30,4 pe fața activă", 18, blue, True, "middle")
    label(730, 347, "Retur comun", 18, sub, anchor="middle")
    for index, name, key, x in [(0, "Urcare", "urcare", 255), (2, "Coborâre", "coborare", 1100)]:
        label(x, 248, f'{name}   {fmt(path["pante_locale_grade"][index])}°', 19, ink, True)
        label(x, 322, f'+{fmt(path["supliment_"+key+"_mm"])} mm', 18, amber, True)
    label(62, 402, f'Buclă laterală   {fmt(path["bucla_laterala_mm"])}', 21, teal, True)
    label(560, 402, f'Buclă centrală   {fmt(path["bucla_centrala_mm"])}', 21, blue, True)
    label(1408, 402, f'Drum suplimentar   +{fmt(path["supliment_total_mm"])}', 21, amber, True, "end")

    box(36, 444, 815, 440)
    label(62, 486, "02    Secțiune dreaptă la pregătire", 25, ink, True)
    label(62, 522, "500 × 900    ·    20 spre stânga    ·    1° oblic    ·    Scări egale", 19, sub)
    v = section(500, "pregatire", "D")["traseu_uZ_mm"]
    edge = v[-1][0]
    support = study[0]["pregatire_contact_min_mm"]

    def uz(point):
        return (235 + point[0]*4, 808 - (point[1]-Z0)*4)

    def span(a, b, z, stroke, weight):
        poly([uz((a, z)), uz((b, z))], stroke, weight)

    span(-40, 0, Z0+2, sub, 16)
    span(-44, 2, Z0, blue, 5)
    span(32, 90, 65, sub, 6)
    span(edge-4, edge+34, ZS, sub, 5)
    span(edge, edge+25, ZB, teal, 7)
    poly([uz(q) for q in v + [(edge+support, ZB)]], amber, 4)
    poly([(uz((u, ZB))[0], y) for u, y in [(edge, 603), (edge, 573), (edge+25, 573), (edge+25, 603)]], teal)
    label(uz((edge+12.5, ZB))[0], 566, "Bandă 25", 17, teal, True, "middle")
    label(63, 581, "Tiv pe bandă", 20, amber, True)
    label(63, 619, f"{fmt(support)} mm", 34, amber, True)
    poly([(260, 608), (338, 580), (588, 580), uz((edge+support/2, ZB))], amber, 1.7)
    label(405, 702, "Lamă D    Z65", 19, sub)
    label(632, 650, "Aripă    Z74", 18, sub)
    label(74, 775, "CFRP 40 × 4", 18, sub)
    label(235, 844, "Pliu    Z30,4", 18, blue, True, "middle")
    label(480, 814, f'Drum până la bandă    {fmt(section(500,"pregatire","D")["drum_mm"])}', 19, ink, True)
    label(480, 847, f'Material disponibil    {fmt(available(500, 1)-20)}', 19, sub)

    box(871, 444, 573, 440)
    label(897, 486, "03    Contact geometric minim", 25, ink, True)
    label(897, 522, "500 × 900    ·    Ambele laturi și sensuri", 19, sub)
    headings = [(900, "Abatere"), (1086, "Unghi"), (1230, "Intrare"), (1414, "Pregătire")]
    for x, s in headings:
        label(x, 569, s, 18, sub, True, "start" if x == 900 else "end")
    for i, r in enumerate(study):
        y = 610 + i*41
        box(890, y-29, 537, 39, "#faf0e9" if not i else "#eff5f5" if i%2 else "#ffffff")
        label(900, y, "±"+fmt(r["abatere_max_mm"], 0) if r["abatere_max_mm"] else "0", 20)
        label(1086, y, fmt(r["unghi_max_grade"])+"°", 20, anchor="end")
        for x, name in [(1230, "intrare"), (1414, "pregatire")]:
            c = r[name+"_contact_min_mm"]
            label(x, y, fmt(c), 21, teal if c == WIDTH else amber, True, "end")
    label(897, 863, "Contact limitat la lățimea benzii de 25 mm.", 18, sub)
    box(36, 907, 1408, 160, "#16364a")
    label(63, 950, "La 500 × 900, tivul acoperă doar o parte din bandă la abaterile maxime.", 25, "#ffffff", True)
    lim = study[0]["pregatire_decentrare_max_contact_integral_mm"]
    label(63, 993, f"La 1° oblic, limita teoretică a decentrării pentru acoperire integrală în ambele faze este de circa {fmt(lim)} mm.", 21, "#e0f6f0")
    label(63, 1031, "Grosimea tivului, frecarea, săgeata și alunecarea pot modifica sprijinul real. Tracțiunea rămâne de măsurat.", 20, "#dce6ea")
    add("</g></svg>")
    source = "\n".join(svg)+"\n"
    ET.fromstring(source)
    return source


def main():
    path = loop()
    rows = [evaluate(w, d, k) for w in SIZES for d in (-20, 0, 20) for k in (-1, 0, 1)]
    results = [sensitivity(w, 20, 1) for w in SIZES]
    study = [sensitivity(500, d, k) for d, k in [(20, 1), (15, 1), (10, 1), (10, .5), (5, .25), (0, 0)]]
    assert len(rows) == 36
    for result in results:
        for phase in PHASES:
            values = [r[f"{phase}_{s}_mm"] for r in rows if r["W_mm"] == result["W_mm"] for s in SIDES]
            assert abs(result[phase+"_min_mm"] - min(values)) < 1e-8
    assert 16.52 < study[0]["intrare_min_mm"] < 16.53
    assert 9.31 < study[0]["pregatire_min_mm"] < 9.32
    assert "deficit" in evaluate(500, 40, 1)["avertizare"]
    assert "sub prag" in evaluate(500, -30, 1)["avertizare"]
    data = dict(revizie="R37", traseu=path, X_benzi_mm=[BELT, (1400-BELT[1],1400-BELT[0])],
                X_aripi_mm=[WING, (1400-WING[1],1400-WING[0])],
                Z_local_mm=dict(centru=Z0, aripa=ZS, banda_laterala=ZB),
                sablon_mm=dict(material="CFRP", latime=40, grosime=4, plecare_conservatoare_Z=Z0),
                sectiuni={w: {p: {s: section(w,p,s) for s in SIDES} for p in PHASES} for w in SIZES},
                conventie="Decentrare pozitivă spre dreapta. Rezerva este minimul la cele două tivuri. "
                          "Se scade traseul peste conturul superior al obstacolelor, în coordonata u spre exterior. "
                          "Rezerva negativă indică deficit. Contactul geometric se limitează între 0 și 25 mm.",
                praguri_studiu_R36_mm=TARGET, cazuri=len(rows), minime_extreme=results,
                sub_prag=[r for r in rows if r["avertizare"] != "trece filtrul geometric"],
                contact_partial=[r for r in rows if any(r[f"contact_{p}_{s}_mm"] < WIDTH for p in PHASES for s in SIDES)],
                reducere_abateri_W500=study,
                limite="Filtru geometric comparativ. Grosimea tivului, presiunea, frecarea, săgeata, migrarea și "
                       "alunecarea necesită probe. Contactul parțial poate reduce tracțiunea.")
    drawing = illustration(path, study)
    with (OUT/"R37_Margini.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], delimiter=";")
        writer.writeheader()
        writer.writerows({k: round(v, 4) if isinstance(v, float) else v for k,v in row.items()} for row in rows)
    (OUT/"R37_Margini.json").write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    (OUT/"R37_Margini.svg").write_text(drawing, encoding="utf-8")
    print({k:v for k,v in path.items() if k != "metoda"}, study[0],
          "sub prag", len(data["sub_prag"]), "contact partial", len(data["contact_partial"]))


if __name__ == "__main__":
    main()
