"""Reproduce the LF datum, profile and recipe checks using Python's standard library."""

import json
from math import asin, atan2, cos, degrees, hypot, pi, sin, sqrt
from pathlib import Path


FEED_A = (-625.0,902.157)
LF_A = (-545.0,898.71221)
LF_B = (2460.64,922.80182)
F1_A = (2541.292,922.898)
LF_OUT_BANDS = ((514.0,694.0),(706.0,886.0))
F1_IN_BANDS = ((472.0,552.0),(566.0,646.0),(660.0,740.0),(754.0,834.0),(848.0,928.0))
FORMATS = ((500,900),(700,1400),(900,1800),(1000,2000))
WING_EDGE = 512
BELT_Z = 30.4
FORMER_Z = 45
FORMER_HEIGHT = 25
KNIFE_Z = 82
FORMER_E = 69000
FORMER_I = (40*25**3-36*21**3)/12
FORMER_Q = .00645
CAP_WEIGHT = .22


def arc_top(axis,y,radius):
    dy=y-axis[0]
    return axis[1]+sqrt(radius**2-dy**2) if abs(dy)<=radius else -1e6


def support_width(bounds, bands):
    return sum(max(0,min(high,bounds[1])-max(low,bounds[0])) for low,high in bands)


def clearance():
    gap={
        "intrare_bandă_centru":927.45-arc_top(LF_A,-559,30.4),
        "intrare_deget_pe_role":927.45-arc_top(LF_A,-559,29.0),
        "predare_F1_bandă":951.4-arc_top(F1_A,2528,30.4),
        "predare_F1_deget_pe_rolă":951.4-arc_top(F1_A,2530.5,29.0),
    }
    theta=atan2(LF_B[1]-LF_A[1],LF_B[0]-LF_A[0])
    for take in (-6.,0.,1.):
        y_axis=LF_B[0]+take*cos(theta)
        z_axis=LF_B[1]+take*sin(theta)
        gap[f"ieșire_LF_bandă({take:g})"]=951.4-arc_top((y_axis,z_axis),2475,30.4)
        gap[f"ieșire_LF_deget_pe_rolă({take:g})"]=951.4-arc_top((y_axis,z_axis),2472.4,29)
    if any(v<1.10 for v in gap.values()):
        raise ValueError(f"Un joc geometric a coborât sub 1,10 mm: {gap}")
    return gap


def former_check(angle):
    span = 2156/cos(angle)
    rigidity = FORMER_E*FORMER_I
    own_sag = (FORMER_Q*span**4/8+CAP_WEIGHT*span**3/3)/rigidity
    initial_angle = atan2(own_sag,span)
    gauge_spacing = 52
    max_operating_tip_force = 2
    reference_tip_deflection = max_operating_tip_force*span**3/(3*rigidity)

    def working_profile(samples_force):
        bounds = []
        for n in range(201):
            x = span*n/200
            sag = (
                FORMER_Q*x*x*(6*span*span-4*span*x+x*x)/24+
                (CAP_WEIGHT+samples_force)*x*x*(3*span-x)/6
            )/rigidity
            bounds.append(FORMER_Z+own_sag*x/span-sag)
        return min(bounds), max(bounds)

    low, _ = working_profile(max_operating_tip_force)
    _, high = working_profile(-max_operating_tip_force)
    moment = FORMER_Q*span**2/2+(CAP_WEIGHT+max_operating_tip_force)*span
    assert low-BELT_Z>=10
    assert KNIFE_Z-(high+FORMER_HEIGHT)>=5
    return {
        "secțiune_mm": [40,25,2], "moment_inerție_mm4": FORMER_I, "E_N_mm2": FORMER_E,
        "deplasare_laterală_vârf_la_2N_mm": reference_tip_deflection*FORMER_I/((25*40**3-21*36**3)/12),
        "deschidere_mm": span, "săgeată_sarcină_proprie_mm": own_sag,
        "unghi_corecție_grade": degrees(initial_angle),
        "diferență_cală_la_52mm": gauge_spacing*own_sag/span,
        "forță_concentrată_ipoteză_N": max_operating_tip_force,
        "deplasare_vârf_la_sarcină_mm": reference_tip_deflection,
        "moment_la_încastrare_Nm": moment/1000, "tensiune_fibră_extremă_MPa": moment*12.5/FORMER_I,
        "joc_minim_banda_sub_șablon_mm": low-BELT_Z,
        "joc_minim_deasupra_șablonului_sub_lamă_mm": KNIFE_Z-(high+FORMER_HEIGHT),
    }


def main():
    distance=hypot(LF_B[0]-LF_A[0],LF_B[1]-LF_A[1])
    slope=atan2(LF_B[1]-LF_A[1],LF_B[0]-LF_A[0])
    angle=degrees(slope)
    drive_center=hypot(135,166)
    r_small,r_big=26.3,29.3  # Neutral fibre for 2.6 mm belt.
    gamma=asin((r_big-r_small)/drive_center)
    drive_length=2*sqrt(drive_center**2-(r_big-r_small)**2)
    drive_length+=pi*(r_big+r_small)+2*gamma*(r_big-r_small)
    trials=[]
    for w,l in FORMATS:
        fold=(700-w/6,700+w/6)
        ready=fold[0]-32
        stroke=fold[1]-4-ready
        layers=1 if l==900 else 2
        full_bounds=(700-w/2,700+w/2)
        wing_overlap=WING_EDGE-full_bounds[0]
        effective_ready=max(WING_EDGE,ready)
        support_z=126.3 if effective_ready==WING_EDGE else KNIFE_Z+2.5
        angle_attack=degrees(atan2(support_z-FORMER_Z,fold[0]-effective_ready))
        assert 30<=angle_attack<90 and wing_overlap>=62
        trials.append({"prosop_mm":[w,l],"linii_pliere_X_mm":fold,
                       "parcare_Y_mm":[770-l/2,770+l/2],"cursă_lamă_mm":stroke,
                       "vârf_lamă_pregătită_X_mm":[ready,1400-ready],
                       "unghi_intrare_secțiune_transversală_grade":angle_attack,
                       "reazem_lateral_nominal_mm":wing_overlap,
                       "rezerve_lamă_utilă_Y_min_față_spate_mm":[770-l/2+257+82*sin(slope),1798-88*sin(slope)-(770+l/2)],
                       "gol_lip_până_la_pliu_mm":fold[0]-WING_EDGE,
                       "acoperire_LF_x_mm":support_width(fold,LF_OUT_BANDS),
                       "acoperire_F1_x_mm":support_width(fold,F1_IN_BANDS),
                       "pachet_final_mm":[w/3,l/(2**layers)]})
    result={
        "revizie":"R36",
        "scop":"Verificare rigidă a coroanelor, dinților și aperturilor; comportarea frotirului se testează.",
        "ax_alimentare_B_YZ_mm":FEED_A,"ax_LF_intrare_YZ_mm":LF_A,
        "ax_LF_ieșire_YZ_mm":LF_B,"ax_F1_intrare_YZ_mm":F1_A,
        "pantă_grade":angle,"interax_geometric_mm":distance,
        "benzi_LF":2,"lățime_benzi_mm":180,
        "buclă_LF_fibră_neutră_mm":2*distance+pi*59.4,
        "buclă_LF_la_cursa_de_reglaj_mm":[2*(distance+t)+pi*59.4 for t in (-6,1)],
        "acționare_buclă_neutră_mm":drive_length,
        "jocuri_contururi_mm":clearance(),"rețete":trials,
        "calcul_șabloane_consolă": former_check(slope),
    }
    target=Path(__file__).with_name("LF_Interfete_si_retete.json")
    target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("LF datums and arcs verified")


if __name__=="__main__":
    main()
