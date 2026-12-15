"""R37. Șabloane LF sub greutatea proprie, cu reazem plan unilateral."""

import json
import math
from pathlib import Path


DOCS = Path(__file__).resolve().parents[1] / "docs"
G = 9.81
CARBON = "Carbon UD"
MATERIALS = {
    CARBON: (120000.0, 1600.0),  # E longitudinal la încovoiere este o ipoteză.
    "Aluminiu": (69000.0, 2700.0),
    "Inox 304": (200000.0, 7900.0),
}
LAYERS = (0, 3, 6, 8)
ZOLTEK = "https://zoltek.com/wp-content/uploads/TDS_PX35_Pultruded_Profiles.pdf#page=1"
OUTOKUMPU = ("https://otke-cdn.outokumpu.com/-/media/files/products/core/outokumpu-core-range-datasheet.pdf"
             "?modified=20221122121748&revision=f7b9e135-3cda-4a66-a99c-cf9de462e819#page=10")
B = 40.0
Y_START, Y_FIX, Y_END = -467.0, -358.0, 1798.0
Z_FIX, Z_BELT = 45.0, 30.4
GAP = Z_FIX - Z_BELT
MU = (0.10, 0.30, 0.50)

# Aceeași transformare ca local_y din LF_29.scad.
Y_A, Z_A = -545.0, 898.71221
Y_B, Z_B = 2460.64, 922.80182
ANGLE = math.atan2(Z_B - Z_A, Y_B - Y_A)
COS = math.cos(ANGLE)
L = (Y_END - Y_FIX) / COS


def local_y(station):
    return (station - Y_A) / COS


def transition(t, h, material=CARBON):
    if t <= 0 or not 0 <= h < GAP:
        raise ValueError("Grosime de șablon sau strat în afara domeniului")
    modulus, rho = MATERIALS[material]
    inertia = B * t**3 / 12
    q = rho * G * B * t * 1e-9  # N/mm
    a = (72 * modulus * inertia * (GAP - h) / q) ** 0.25
    if a >= L:
        raise ValueError("Contactul plat pe o lungime pozitivă nu este posibil")
    return inertia, q, a


def bottom(station, a, h):
    """Intrados în cadrul mesei. Argumentul este stația nominală Y din LF."""
    u = min(1.0, max(0.0, (station - Y_FIX) / (COS * a)))
    return Z_BELT + h + (GAP - h) * (1 - u)**3 * (1 + 3*u)


def entry(a_bare, h):
    """Stația unde jocul inițial pe banda goală este h."""
    left, right = Y_FIX, Y_FIX + COS * a_bare
    if h == 0:
        return right
    for _ in range(50):
        middle = (left + right) / 2
        if bottom(middle, a_bare, 0) > Z_BELT + h:
            left = middle
        else:
            right = middle
    return right


def solve(t, h, material=CARBON):
    modulus, rho = MATERIALS[material]
    inertia, q, a = transition(t, h, material)
    a_bare = transition(t, 0, material)[2]
    delta = GAP - h
    point = q * a / 3
    distributed = q * (L - a)
    normal = point + distributed
    shear = 2 * q * a / 3
    moment = q * a**2 / 6
    controls = [
        [local_y(Y_FIX) + k*a/4, Z_FIX if k < 2 else Z_BELT + h]
        for k in range(5)
    ]
    first = entry(a_bare, h)

    # Verificare prin suprapunerea greutății distribuite și a reacțiunii la x = a.
    ei = modulus * inertia
    unsupported_sag = q*L**4 / (8*ei)
    assert unsupported_sag > GAP
    assert math.isclose(normal + shear, q * L)
    assert math.isclose(moment + point*a + distributed*(L+a)/2, q*L**2/2)
    assert math.isclose(q*a**4/(8*ei) - point*a**3/(3*ei), delta)
    assert math.isclose(q*a**3/(6*ei), point*a**2/(2*ei))
    assert math.isclose(bottom(first, a_bare, 0), Z_BELT + h, abs_tol=1e-10)
    assert point > 0 and distributed > 0
    for i in range(101):
        u = i / 100
        x = a * u
        z = bottom(Y_FIX + x*COS, a, h)
        sag = q*x*x*(6*a*a - 4*a*x + x*x)/(24*ei) - point*x*x*(3*a-x)/(6*ei)
        bezier = sum(math.comb(4, k)*u**k*(1-u)**(4-k)*p[1] for k, p in enumerate(controls))
        assert z >= Z_BELT + h and math.isclose(z, Z_FIX - sag, abs_tol=1e-10)
        assert math.isclose(z, bezier, abs_tol=1e-10)
    assert bottom(Y_START, a, h) == Z_FIX
    assert bottom(Y_END, a, h) == Z_BELT + h

    return {
        "material": material, "E_flex_N_mm2": modulus, "rho_kg_m3": rho,
        "grosime_mm": t, "strat_uniform_mm": h, "I_mm4": inertia, "EI_N_mm2": ei,
        "sageata_libera_liniarizata_mm": unsupported_sag,
        "joc_initial_Y770_mm": bottom(770, a_bare, 0) - Z_BELT,
        "q_N_mm": q, "greutate_portiune_libera_N": q*L,
        "sageata_mm": delta, "tranzitie_a_mm": a, "contact_plat_mm": L-a,
        "Y_intrare_in_joc_initial_mm": first, "Y_prim_contact_mm": Y_FIX + COS*a,
        "Z_intrados_pe_reazem_mm": Z_BELT + h,
        "control_bezier_grad_4_yz_local_mm": controls,
        "unghi_max_relativ_grade": math.degrees(math.atan(16*delta/(9*a))),
        "reactiune_incastrare_N": shear, "moment_incastrare_Nm": moment/1000,
        "tensiune_nominala_max_MPa": moment*t/(2*inertia),
        "reactiune_concentrata_N": point, "reactiune_distribuita_totala_N": distributed,
        "normala_un_sablon_N": normal, "normala_pereche_N": 2*normal,
        "frecare_pereche_N_la_mu": {f"{mu:.2f}": 2*mu*normal for mu in MU},
    }


def fmt(value, digits=2):
    return f"{value:.{digits}f}".replace(".", ",").replace("-", "−")


def report(cases):
    table = {(r["material"], r["grosime_mm"], r["strat_uniform_mm"]): r for r in cases}
    ref, alt = table[CARBON, 4, 0], table[CARBON, 3, 0]
    profile, forces, comparison = [], [], []
    for material in MATERIALS:
        for t in (4, 3):
            bare = table[material, t, 0]
            row_values = [fmt(bare["EI_N_mm2"]/1e6), fmt(bare["Y_prim_contact_mm"], 1)]
            row_values.extend(fmt(table[material, t, h]["normala_pereche_N"]) for h in LAYERS)
            row_values.extend(fmt(table[material, t, h]["frecare_pereche_N_la_mu"]["0.30"]) for h in (0, 8))
            comparison.append(f"| {material} | {t} | " + " | ".join(row_values) + " |")
    for row in cases:
        if row["material"] != CARBON:
            continue
        t, h = row["grosime_mm"], row["strat_uniform_mm"]
        geom = ("Y_intrare_in_joc_initial_mm", "tranzitie_a_mm", "Y_prim_contact_mm",
                "contact_plat_mm", "Z_intrados_pe_reazem_mm")
        loads = ("reactiune_concentrata_N", "reactiune_distribuita_totala_N",
                 "normala_un_sablon_N", "normala_pereche_N")
        prefix = f"| {t} | {h} | "
        profile.append(prefix + " | ".join(fmt(row[k], 1) for k in geom) + " |")
        values = [row[k] for k in loads] + list(row["frecare_pereche_N_la_mu"].values())
        forces.append(prefix + " | ".join(fmt(v) for v in values) + " |")
    return f"""# R37 · Șabloanele de pliere pe banda LF 29

**Șablonul din compozit cu fibră de carbon UD de 40 × 4 mm se sprijină pe bandă începând de la Y{fmt(ref['Y_prim_contact_mm'], 1)}.**
Fiecare șablon apasă cu {fmt(ref['normala_un_sablon_N'])} N pe ultimii {fmt(ref['contact_plat_mm'], 1)} mm ai săi. La Y770, jocul inițial este de {fmt(ref['joc_initial_Y770_mm'])} mm. Prosopul ridică șablonul în timpul intrării. Capătul dinspre F1 rămâne deschis, fără prindere.

Rigiditatea unei console de carbon de 4 mm este insuficientă pentru a păstra jocul de 14,6 mm sub greutatea proprie. Fără bandă, formula liniară qL⁴/(8EI) dă circa {fmt(ref['sageata_libera_liniarizata_mm'], 0)} mm la vârf. Aceasta este o estimare de ordin de mărime la deformare mare. Prima atingere a benzii apare deja la aproximativ {fmt(100*GAP/ref['sageata_libera_liniarizata_mm'], 1)}% din încărcarea proprie, când deplasarea este încă mică.

## Materiale și ipoteze

- Varianta activă folosește un profil pultrudat cu fibre unidirecționale în lungul șablonului. **Modulul longitudinal la încovoiere de 120 GPa este o ipoteză de verificat pe epruvetă.** [Fișa Zoltek PX35, pagina 1]({ZOLTEK}) indică 140 GPa la tracțiune și 1,6 g/cm³ pentru o placă de 3,2 mm. Am folosit densitatea de 1 600 kg/m³ ca reper. Nu este confirmat un cod comercial de 40 × 4 mm.
- Pentru aluminiu am presupus 69 GPa și 2 700 kg/m³. Pentru inox 304, valorile de 200 GPa și 7 900 kg/m³ provin din [fișa Outokumpu Core 304/4301, pagina 10]({OUTOKUMPU}).

## Profil pentru CAD

Cele două șabloane au lățimea de 40 mm și grosimea t de 4 mm în varianta de bază. Am calculat și varianta de 3 mm din același compozit.
Stațiile Y sunt argumentele funcției `local_y` din [LF 29](../modules/LF37/LF_29.scad).
Coordonata locală de-a lungul mesei este y = (Y + 545) / cos θ, cu θ = {fmt(math.degrees(ANGLE), 5)}°.
Z se măsoară perpendicular pe masă. Stațiile sunt repere nominale pe axa mesei.

1. De la Y−467 până la încastrarea de la Y−358, intradosul rămâne la Z45. Lungimea după încastrare este L = {fmt(L, 3)} mm până la Y1798.
2. Pentru stratul uniform h, planul de sprijin este la Z = 30,4 + h. Cu x = y − local_y(−358), u = x/a și δ = 14,6 − h, intradosul pe intervalul 0 ≤ x ≤ a este **Z = 45 − δ u²(6 − 8u + 3u²)**.
3. Pe restul lungimii intradosul urmează planul de sprijin. Extradosul se aproximează prin Z + t. [Datele numerice](R37_Sablon.json) includ cele cinci puncte de control Bézier de gradul patru în coordonate locale y, Z pentru fiecare tranziție.

Toate cotele din tabel sunt în mm. **Y intrare** este stația la care marginea ideală de grosime h întâlnește profilul inițial al șablonului pe banda goală. **Y contact** este începutul sprijinului după stabilizarea pe un strat uniform. La h = 0 stațiile coincid.

| t | h | Y intrare | Tranziție a | Y contact | Lungime pe plan | Z pe plan |
|---|---|---|---|---|---|---|
{chr(10).join(profile)}

## Apăsarea și rezistența la alunecare

Forțele sunt în N. P este reacțiunea concentrată la începutul contactului, D este rezultanta distribuită pe zona plană, iar N₁ = P + D pentru un șablon. N₂ este apăsarea perechii. Ultimele trei coloane dau frecarea totală F = μ N₂ în alunecare, pentru coeficienți ipotetici. Interfața este compozit–bandă la h = 0 și compozit–textil la h > 0.

| t mm | h mm | P | D | N₁ | N₂ | F la μ 0,10 | F la μ 0,30 | F la μ 0,50 |
|---|---|---|---|---|---|---|---|---|
{chr(10).join(forces)}

Profilul de carbon de 3 mm păstrează {fmt(100 * alt['EI_N_mm2'] / ref['EI_N_mm2'], 1)}% din rigiditatea la încovoiere a celui de 4 mm. Pe banda goală atinge planul cu {fmt(ref['tranzitie_a_mm'] - alt['tranzitie_a_mm'], 1)} mm mai devreme și reduce apăsarea perechii cu {fmt(ref['normala_pereche_N'] - alt['normala_pereche_N'])} N. La ambele grosimi de carbon, tensiunea longitudinală nominală maximă din greutatea proprie pe banda goală este {fmt(ref['tensiune_nominala_max_MPa'])} MPa. Calculul exclude concentrările locale din prindere și solicitările între straturi.

## Comparația materialelor

EI este rigiditatea la încovoiere în N·m². Y indică primul contact pe banda goală, în mm. N(h) și F(h) sunt apăsarea și frecarea perechii în N, la grosimea h în mm. Am utilizat același μ ipotetic de 0,30 pentru a izola efectul apăsării. La probă se măsoară separat frecarea fiecărui finisaj.

| Material | t mm | EI | Y | N(0) | N(3) | N(6) | N(8) | F(0) | F(8) |
|---|---|---|---|---|---|---|---|---|---|
{chr(10).join(comparison)}

## Calcul static și verificări

Calculul Euler–Bernoulli folosește E în N/mm², ρ în kg/m³, g = 9,81 m/s², I = bt³/12 și q = ρgbt × 10⁻⁹ N/mm, cu b și t în mm. Greutatea este aproximată ca normală la masă. Corecția prin cos θ este sub 0,004%. Se neglijează componenta axială, efectul frecării asupra formei și masa accesoriilor.

Pe deschiderea fără contact se integrează EI w⁽⁴⁾ = q cu deplasarea w pozitivă în jos. Încastrarea impune w(0) = w′(0) = 0. Racordul la plan impune w(a) = δ, w′(a) = w″(a) = 0. Rezultă **a = (72 EI δ / q)^(1/4)**. Panta w′ = 12 δ u(1 − u)² / a rămâne pozitivă în interior. Unghiul relativ maxim în cele {len(cases)} de cazuri cu sprijin este {fmt(max(r['unghi_max_relativ_grade'] for r in cases))}°.

Saltul forței tăietoare la x = a dă P = qa/3. Pe zona plană reazemul compensează q, deci D = q(L − a). Încastrarea preia 2qa/3 și un moment de modul qa²/6. Echilibrul include numai porțiunea de după încastrare. Toate cazurile au 0 < a < L și reacțiuni pozitive. Programul verifică bilanțurile de forțe și momente, jocul unilateral și acordul cu soluția prin suprapunere la 101 poziții pe tranziție.

## Limite și probe

- Straturile de 3, 6 și 8 mm reprezintă grosimi uniforme sub sarcină pe toată zona de sprijin. Un prosop centrat la Y770, lung de 900 mm, se termină la Y1220. Chiar și unul de 2 000 mm se termină la Y1770. Frontul, tivul, coada și revenirea pe banda goală schimbă reacțiunile în timpul trecerii.
- Planul rigid produce o reacțiune concentrată ideală. Presiunea de vârf depinde de compresibilitatea textilei, întinderea benzii și suportul ei. Încovoierea transversală, răsucirea și forțele lamelor rămân de măsurat.
- La probă se măsoară profilul pe banda goală și pe cale continue de grosime cunoscută. Se compară intrarea și ieșirea tivului cu și fără șabloane, forța de pornire și cea în mers. Se verifică separat alunecarea bandă–prosop, deplasarea laterală, urmele și uzura. Frecarea estimată aici acoperă numai contactul inferior al șabloanelor.

Din rădăcina depozitului, `python -B proiect/tools/foaie_r37.py` regenerează acest document și fișierul JSON cu biblioteca standard Python.
"""


def main():
    cases = [solve(t, h, m) for m in MATERIALS for t in (4, 3) for h in LAYERS]
    data = {
        "model": "Euler–Bernoulli cu greutate proprie și contact plan unilateral",
        "material_activ": CARBON, "grosime_activa_mm": 4,
        "E_flex_activ_ipotetic_N_mm2": MATERIALS[CARBON][0],
        "rho_activ_kg_m3": MATERIALS[CARBON][1],
        "repere": {"densitate_carbon_placa_3_2_mm": ZOLTEK, "inox_304": OUTOKUMPU},
        "g_m_s2": G, "latime_mm": B,
        "numar_sabloane": 2, "mu_ipotetic": MU,
        "statii_Y_intrare_incastrare_capat_mm": [Y_START, Y_FIX, Y_END],
        "origine_locala_YZ_mm": [Y_A, Z_A], "panta_masa_grade": math.degrees(ANGLE),
        "Z_fix_mm": Z_FIX, "Z_banda_mm": Z_BELT, "lungime_libera_mm": L,
        "cazuri": cases,
    }
    md = report(cases)
    (DOCS / "R37_Sablon.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (DOCS / "R37_Sablon.md").write_text(md, encoding="utf-8")
    print(f"R37 LF, {len(cases)} cazuri verificate")


if __name__ == "__main__":
    main()
