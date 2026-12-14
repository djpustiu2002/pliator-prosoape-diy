"""Registrele de achiziții și fixări R36. Extracție din referința R35, fără CAD extern."""
import argparse
import csv
import io
import json
import math
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Atelier"
ND = "ND"
BOM = "Atelier/BOM_R35.csv"
AX = "docs/Jocuri_R35.csv"
LAG = "modules/Catalog/Lagare_R35.csv"
CAT = "modules/Catalog/README.md"
MO = "modules/Alimentare/R17_Alimentare_atelier.md"
LAT = "modules/Latime/README.md"
LF = "modules/Longitudinal/README.md"
F1 = "modules/F1/README.md"
F2 = "modules/Presoare/README.md"
TR = "modules/Transport34/M34_Montaj.md"
CY = "modules/Transport34/R27_Montaj_SC50.md"
BELT = "docs/Benzi_si_aprovizionare.md"
AUDIT = "../AUDIT_R35_PENTRU_R36_2026-12-14.md"
R35 = "R35"
R36 = "R36 studiu"


def read(path):
    return (ROOT / path).read_text(encoding="utf-8-sig")


def table(path):
    return list(csv.DictReader(io.StringIO(read(path)), delimiter=";"))


def array(path, key):
    # Doar tablourile numerice generate în SCAD. Nu executăm cod.
    match = re.search(rf"^{key}\s*=\s*(\[.*?\]);", read(path), re.M)
    if not match:
        raise ValueError(f"{path} fără {key}")
    return json.loads(match[1])


def link(doc, label):
    for name, url in re.findall(r"\[([^\]]+)\]\((https?://[^)]+)\)", read(doc)):
        if label in name:
            return url
    raise ValueError(f"Lipsește sursa {label} în {doc}")


def fmt(value):
    if isinstance(value, float):
        return str(round(value, 3)).rstrip("0").rstrip(".").replace(".", ",")
    return str(value)


def checked(ok, msg):
    if not ok:
        raise ValueError(msg)


work = {r["cod"]: r for r in table(BOM)}
items, joints = [], []


def item(key, module, what, n, source, refs="", *, maker=ND, code=ND, fit=ND,
         note="Confirmă codul, desenul variantei și montajul.", material=ND,
         url=ND, drawing=ND, status="blocat", rev=R35, unit="buc"):
    for ref in refs.split():
        checked(ref in work, f"{key} fără reper de atelier {ref}")
    items.append(dict(ID=key, configuratie=rev, modul=module, articol_varianta=what,
                      ID_atelier_R35=refs or ND, producator=maker, cod_sau_standard=code,
                      material_clasa=material, cantitate=n, UM=unit, furnizor=ND,
                      fisa_sau_link=url, desen_STEP_oficial=drawing, revizie_data_fisa=ND,
                      interfata_tolerante_mm=fit, statut=status, observatii=note, sursa=source))


def candidate(key, module, what, n, source, refs, maker, code, fit, label=None, **kw):
    item(key, module, what, n, source, refs, maker=maker, code=code, fit=fit,
         url=link(source, label) if label else ND, status="candidat", **kw)


def joint(key, module, refs, n, source, diameter, length=ND, *, xyz=ND, axis=ND,
          head=ND, hole=ND, stack=(), nut=None, tap=None, washer=ND, spacer=ND,
          standard=ND, pitch=ND, lock=ND, torque=ND, code=ND, maker=ND, url=ND,
          bearing="", note="Confirmă clasa, filetul, blocarea și accesul.", rev=R35):
    """stack include șaibele metalice, fără piuliță sau piesa filetată."""
    for ref in refs.split():
        checked(ref in work, f"{key} fără reper de atelier {ref}")
    grip = sum(stack) if stack else ND
    receiving = nut if nut is not None else tap
    engaged = end = ND
    if grip != ND and length != ND and isinstance(receiving, (float, int)):
        engaged = max(0, min(length - grip, receiving))
        end = length - grip - receiving
    joints.append(dict(ID=key, configuratie=rev, modul=module, ID_lagar=bearing or "—",
                       repere_atelier_R35=refs, buc=n, XYZ_mm=xyz, sens=axis, standard=standard,
                       diametru=diameter, pas_mm=pitch, L_mm=length, cap_mm=head,
                       L_filet_mm=ND, L_neteda_mm=ND, clasa_material=ND,
                       piulita="—" if tap else (f"{diameter} T{fmt(nut)}" if nut else ND),
                       standard_piulita_cheie="—" if tap else ND, saibe_mm=washer,
                       distantier_mm=spacer, pachet_mm=grip, gaura_inec_mm=hole,
                       T_piesa_filetata_mm=tap or ("—" if nut else ND), filet_util_mm=ND,
                       angajare_geometrica_mm=engaged, iesire_semnata_mm=end, cuplu_Nm=torque,
                       blocare=lock, statut="blocat", observatii=note, sursa=source))
    size = diameter + (f"×{length}" if length != ND else "")
    item("FIX-"+key, module, "Fixare "+size, n, source, refs, maker=maker,
         code=code if code != ND else standard, fit=f"{head} | {hole}", url=url,
         note=f"Detalii în îmbinarea {key}. {note}", rev=rev, unit="poziții")
    return end


def bearings():
    rows = table(LAG)
    codes = ["MO", "LF", "RAM", "F1", "F2", "T34"]
    groups = {}
    for group, row in zip(codes, rows, strict=True):
        model = row["model"]
        maker, code = model.split(" ", 1)
        skf = maker == "SKF"
        count = int(row["cantitate"])
        groups[group] = count
        spec = f"Ø{row['diametru_fus_mm']} | pas flanșă {row['pas_fixare_mm']} | {row['surub_fixare']}"
        spec += " | Ø11,5" if skf else " | Ø10"
        fit = {"KFL004": "90×55 | axial 23", "KFL005": "95×60 | axial 24,5",
               "FYTB 20 TF": "112×60,5 | axial 37,3"}[code]
        item("LAG-"+group, row["modul"], row["rol"], count, LAG, maker=maker, code=code,
             fit=spec+" | "+fit, status="candidat",
             url=link(MO, "Fișa unității") if skf else link(CAT, "Desenul de catalog"),
             drawing=ND if skf else link(CAT, "Pagina ASAHI"),
             note="Verifică ajustajul și accesul la cele două șuruburi radiale incluse.")
        radial = {"KFL004": ND, "KFL005": "M5×0,5", "FYTB 20 TF": "M6×0,75"}[code]
        item("RAD-"+group, row["modul"], "Șurub radial inclus în LAG-"+group,
             2*count, MO if skf else (TR if code == "KFL005" else CAT), maker=maker,
             fit=f"{radial} | axe la 120°", unit="incluse", status="candidat",
             url=link(MO, "Fișa inserției") if skf else link(CAT, "Manual ASAHI"),
             note="Nu se comandă separat. Verifică imbusul și cuplul pe varianta livrată.")
    return groups


def bearing_joints(groups):
    mo = "modules/Alimentare/R17_Alimentare.scad"
    lf = "modules/Longitudinal/Audit_rampe_R35.json"
    f1 = "modules/F1/trasee.scad"
    f2 = "modules/Presoare/R35_Traseu.scad"
    tr = "modules/Transport34/R31_Date_traseu34.scad"
    f1_axes = {i: array(f1, "AX"+str(i)) for i in [19, 20, 21, 22]}
    f1_angles = {19: [120,75,90,90,0], 20: [60,0,90,90,90], 21: [60,30], 22: [120,60,60]}
    f2_axes = array(f2, "presser_axes")
    tr_axes = next(t[1] for t in array(tr, "trasee") if t[0] == 47)
    ramp = json.loads(read(lf))
    slope = math.atan2(922.80182-898.71221, 2460.64+545)
    u, v = ramp["axa_rampa_YZ_local"]
    axes = {"LF-intrare": (-545, 898.71221, 213), "LF-ieșire": (2460.64, 922.80182, 452),
            "RAM": (-545+u*math.cos(slope)-v*math.sin(slope),
                    898.71221+u*math.sin(slope)+v*math.cos(slope), 334)}
    mo_axes = {"A": (-980, 863.657, 22), "B": (-625, 902.157, 0),
               "C": (-900, 849, 45), "D": (-808, 789, 0)}
    hinge = (2880.964541679895, 392.831223562696)
    counts = Counter()
    t_asahi = "6,9…11 | de reconfirmat"
    rows = table(AX)
    checked(len({(r["tambur"], r["capat"]) for r in rows}) == len(rows) == 78, AX)
    for row in rows + [dict(tambur="T34-36", capat=s, nr_lagare=1) for s in "SD"]:
        name, side, count = row["tambur"], row["capat"], int(row["nr_lagare"])
        if not count:
            checked("rampă" in name, "Capăt liber neașteptat")
            continue
        group, label = name.split("-", 1)
        if "rampă" in name:
            group = "RAM"
        if group == "MO" and label in "CD":
            # Auditul R35 citește în ordinea exportului A B D C.
            label = {"1295": "C", "1370": "D"}[row["L_tambur"]]
            name = "MO-"+label
        counts[group] += count
        sign = 1 if side == "S" else -1
        pitch = {"MO": 90, "T34": 75}.get(group, 71)
        if group == "F1":
            loop, idx = map(int, label.split("."))
            y, z, _ = f1_axes[loop][idx-1]
            angle, base = f1_angles[loop][idx-1], 443 if loop > 20 else 435
            ref = {19:"F1-A-T8",20:"F1-B-T8",21:"F1-Presor21-Glisor-T8",
                   22:"F1-Presor22-Glisor-T8"}[loop]
            sliding = label in ("19.5", "20.4", "21.1", "22.1")
            hole = ("fantă Ø9, cursă 24" if sliding else "Ø9")+" | 90° Ø16,65"
            params = dict(stack=(8,8,1.6), washer="Ø16 T1,6", nut=6.5, standard="ISO 10642",
                          head="înecat Ø16,43×4,265 CAD", hole=hole, torque=t_asahi)
            source, d, length = F1, "M8", 25
        elif group == "MO":
            y, z, angle = mo_axes[label]
            base, ref = -15, "IN-CHEEK2D" if side=="S" else "IN-CHEEK-RETURN2D"
            params = dict(stack=(2,11,5,2), nut=8, washer="2× Ø20 T2", head="hex. circumscris Ø19,6×6,4",
                          hole="Ø11,5 lagăr | "+("fantă 31×11" if label=="A" else "obraz de confirmat"))
            source, d, length = mo, "M10", 30
        elif group in ("RAM", "LF"):
            pair = group == "RAM"
            y, z, base = axes["RAM" if pair else name]
            angle = math.degrees(slope)
            ref = "LF-19" if pair else ("LF-01" if label=="intrare" else "LF-02")
            params = dict(stack=(1.6,8,10,8,1.6) if pair else (2,5,8,1.6), nut=6.5,
                          washer="2× Ø16 T1,6" if pair else "Ø16 T2 + T1,6",
                          head="hex. circumscris Ø15×5,3", hole="fantă Ø9" if ref=="LF-02" else "Ø9",
                          note="Găuri comune pentru două lagăre." if pair else "Montaj LF R35 de reverificat.")
            source, d, length = lf if pair else LF, "M8", 40 if pair else 25
        elif group == "T34":
            idx = int(label)
            y, z = hinge if idx==36 else tr_axes[idx-1][:2]
            angle = 90 + math.degrees(math.atan2(z-hinge[1], y-hinge[0])) if idx==5 else 0
            ref, base = {3:("T34-OBRAZ-ROLA37",398), 5:("T34-BRAT-ROLA35",413),
                         36:("T34-MONTANT-PIVOT36",382)}.get(
                             idx, ("TR34-OBRAZ-M" if side=="S" else "TR34-OBRAZ-L",444))
            fixed = base == 444
            if fixed:
                angle = 90
            params = dict(head="cilindric Ø13×8", torque=t_asahi, hole="Ø9" if fixed else "Ø6,8 → M8",
                          washer="2× Ø16 T1,6" if fixed else "Ø16 T1,6",
                          stack=(1.6,8,5,1.6) if fixed else (1.6,8),
                          nut=6.5 if fixed else None, tap=None if fixed else int(work[ref]["T_mm"]))
            source, d, length = TR, "M8", 25 if fixed else 20
        else:
            loop, idx = map(int, label.split("."))
            y, z = f2_axes[loop-31][0][idx-1][:2]
            slide = idx==3
            arm = label in ("31.4","31.5","32.1","32.4")
            base = 471 if arm else (462.2 if slide else 461)
            angle = 90 if label in ("31.2","32.3") else 0
            ref = f"R35-P{loop}-"+("BRAT-T6" if arm else "OBRAZ-T5")
            params = dict(nut=6.5, washer="Ø16 T1,6", stack=(6 if arm else 5,8,1.6),
                          head="înecat Ø16,3×4 CAD", hole="Ø8,6 | înec de verificat")
            if slide:
                ref += " F2-INTINZATOR-BUCSA F2-INTINZATOR-MANSON F2-INTINZATOR-SAIBA"
                params.update(head="Ø13×5,3 CAD", stack=(1.6,7.4,8,1.6), hole="fantă Ø12,3",
                              washer="Ø18 + Ø16 T1,6 | 2× POM T1 în afara strângerii",
                              spacer="bucșă metal L7,4 | manșon POM L5")
            source, d, length = "modules/Presoare/R35_Pivot_coaxial.scad", "M8", 30 if slide else 25

        def place(suffix="", reverse=False):
            x = base if side=="S" else 1400-base
            a = math.radians(angle)
            ends = [f"({fmt(y+i*math.cos(a))} / {fmt(z+i*math.sin(a))})" for i in (-pitch/2,pitch/2)]
            xyz = f"X{fmt(x)} | Y/Z "+" ".join(ends)
            toward = sign*(-1 if reverse else 1)
            return joint(f"{name}-{side}{suffix}", group, ref, 2, source, d, length,
                         xyz=xyz, axis="spre +X" if toward==1 else "spre −X",
                         bearing="LAG-"+group, **params)

        end = place("-int" if count==2 and group=="F2" else "")
        if group == "T34" and idx != 36:
            tip = base + (5+1.6+6.5 if fixed else params["tap"]) + end
            checked(abs(float(row["X_surub"].replace(",", ".")) -
                        (tip if side=="S" else 1400-tip)) < .001, name+" capăt M8")
        if count==2 and group=="F2":
            base, ref, angle = 456, f"R35-P{loop}-OBRAZ-T5", 65 if loop==31 else 0
            params.update(stack=(5,8,1.6))
            place("-ext", True)
    checked(counts == groups, f"Lagăre {counts} față de {groups}")
    checked(sum(j["buc"] for j in joints if j["ID_lagar"]!="—") == 164, "Prinderi lagăre")


def other_joints():
    mo = "modules/Alimentare/R17_Alimentare.scad"
    f2 = "modules/Presoare/Presoare.scad"
    coax = "modules/Presoare/R35_Pivot_coaxial.scad"
    checks = [
        (-972,793.5), (-859,757), (-705,816), (-629,804),
    ]
    pairs = []
    for i, (y,z) in enumerate(checks):
        a = -math.atan2(67,176) if i==0 else 0
        pairs.append([(y+d*math.cos(a),z+d*math.sin(a)) for d in (-18,18)])
    pairs.extend([[(-952,819),(-885,808)], [(-829,894),(-789,894)],
                  [(-715,895),(-693,895)], [(-598,917),(-580,918)]])
    for i, pts in enumerate(pairs, 1):
        joint(f"MO-TR{i:02}", "MO", "IN-CHEEK2D IN-CHEEK-RETURN2D", 4, mo, "M6", 16,
              standard="ISO 10642", code="BN 2100 3808877", maker="Bossard", url=link(MO, "Fișă Bossard"),
              xyz="X−15/1415 | Y/Z "+" ".join(f"({fmt(y)}/{fmt(z)})" for y,z in pts),
              axis="spre centru", head="înecat Ø12,16×3,08 CAD", stack=(5,), tap=8, washer="fără",
              hole="Ø6,6 | 90° Ø12,26 H2,83 | pilot Ø5 → M6",
              note="Flanșa T8 nu are cod separat în BOM. Verifică ieșirea de 3 mm.")
    joint("MO-R", "MO", "IN-FLANGE2D IN-R01 IN-R02", 8, MO, "M8", 30,
          xyz="X−103/−67/1467/1503 Y−575 Z827/910", axis="spre +Y", stack=(3,10,5), tap=8,
          washer="Ø18 T3", hole="Ø9 | Ø6,8 → M8", head="hex. circumscris Ø14,8×9 CAD")
    joint("MO-T", "MO", "IN-R03 IN-R05", 8, MO, "M10", xyz="X−101/−69/1469/1501 Y−534/−492 Z750",
          axis="spre −Z", hole="Ø11 | Ø8,5 → M10", tap=12)
    joint("MO-MOT", "MO", "IN-MOTOR2D IN-CHEEK2D", 4, mo, "M8", 55,
          xyz="X−59 | Y/Z (−760/660) (−590/660) (−774/744) (−590/781)", axis="spre +X",
          stack=(10,34,5), nut=6, washer="fără în CAD", spacer="Ø20/8,5 L34", hole="Ø9 | fantă",
          note="Modelul lasă capătul la fața piuliței. Realege după șaibă și blocare.")
    joint("MO-B14", "MO", "IN-MOTOR2D", 4, MO, "M6", xyz="X−49 Y−675 Z710, PCD100 la 45°+90°n",
          hole="Ø6,6", axis="spre +X")
    joint("MO-CAS", "MO", "IN-CHEEK2D IN-CASETA_CAPETE", 4,
          "modules/Alimentare/R17_Caseta_atelier.md", "M6", 25, hole="Ø6,6",
          xyz="Y/Z (−835/881) (−601/870) (−842/747) (−601/628)", lock="piuliță asigurată, variantă ND")
    joint("MO-OPT", "MO", "IN-CHEEK2D IN-CHEEK-RETURN2D", 4, MO, "M3",
          xyz="rază X700 Y−700 | două capete, pas 25,4")
    joint("LAT-C", "LAT", "LAT-03", 4, LAT, "M8", xyz="Z2460 | grilă 165,1×368,3", hole="Ø9")
    for key, ref, pattern in [("LAT","LAT-01","90×270"), ("CB","CB-TALPA","ND")]:
        joint(key+"-ANC", key, ref, int(work[ref]["buc"])*4, BOM, "ancoră", hole="Ø13",
              axis="spre pardoseală", xyz="pas "+pattern, note="Alege după suport și eforturi.")
    joint("LF-CB","LF","LF-08 CB-LF-TALPA",16,BOM,ND,xyz="pas 86×36",hole="Ø9")
    joint("LF-H15","LF","LF-07",32,LF,"M4",xyz="4 șine L446, prima la 20, pas 60",
          hole="Ø3,3 → M4",tap=6,note="Ultimul centru la 6 mm de capăt. Confirmă găurirea livrată.")
    joint("LF-P15","LF","LF-23",8,LF,"M5",xyz="2 patine posterioare | 38×30",hole="Ø5,5")
    joint("LF-H20","LF","LF-12",14,LF,ND,xyz="2 șine X519…879 pas 60",
          note="Șine pe portal, LF-12 identifică placa mobilă vecină.")
    joint("LF-P20","LF","LF-12",16,LF,"M6",xyz="4 patine | 53×40",hole="Ø6,6 | 90°")
    joint("LF-PORT","LF","LF-11",8,LF,"M8",xyz="X73/99/1301/1327 Y local ±43",hole="Ø9",
          lock="piuliță captivă înaintea închiderii")
    joint("LF-06","LF","LF-06 LF-10",2,BOM,"M5",xyz="X489/911 Y2501 Z951,4",
          hole="Ø5,5 | Ø4,2 → M5",tap=4,note="Confirmă înecul în tabla T1,4.")
    joint("LF-MOT","LF","LF-04",4,LF,ND,xyz="PCD75",hole="Ø6,6")
    joint("LF-FORM","LF","LF-13",4,BOM,ND,xyz="pătrat 47,14",hole="Ø5,5")
    for side, yz in [("A","(2722/912) (2750/917)"), ("B","(2925/907) (2953/908)")]:
        ref = f"F1-{side}-T8 F1-Transfer-Suport{side}-T8 F1-DIST-TRANSFER-L26"
        joint("F1-BUZ-"+side,"F1",ref,4,"modules/F1/Audit_lama_transfer_R35.md","M6",40,
              xyz="X427/973 | Y/Z "+yz, axis="spre centru", head="imbus 5, Ø10×6 CAD", washer="fără",
              spacer="Ø12/6,6 L26", stack=(8,26),tap=8,hole="Ø6,6 | Ø5 → M6")
    joint("F1-LIM","F1","F1-Limba-inox-T3 F1-Platbanda-filetata-T6",5,F1,"M5",tap=6)
    joint("F1-B-TR","F1","F1-B-T8 F1-Traversa20-Flansa-T8",8,"modules/F1/F1.scad","M8",
          xyz="X427/973 Y3780±23 Z875±11", axis="spre centru", hole="Ø9 | Ø6,8 → M8",tap=8,
          note="Tijă CAD 16 și disc T2. Verifică tipul discului înainte de alegerea lungimii.")
    joint("F1-SIN","F1","F1-Talpa-B-T22",28,BOM,"M5",xyz="X395/1005 Y3040…3820 pas 60",
          hole="Ø4,2 → M5",tap=22)
    joint("F1-PAT","F1","F1-B-T8",16,F1,"M6",xyz="patine X395/1005 Y3110/3690 | 53×40")
    joint("F1-CB","F1","F1-Talpa-B-T22 CB-B",12,BOM,ND,xyz="Y3030/3430/3840",hole="Ø9")
    for key,y in [("10",3554),("16",3312.8)]:
        joint("F1-P"+key,"F1",f"F1-P{key}-Talpa F1-Talpa-B-T22",2,BOM,"M8",
              xyz=f"Y{fmt(y)}±13 Z665",hole="Ø9 | Ø6,8 → M8")
    for key, n in [(21,8),(22,10)]:
        joint(f"F1-GL{key}","F1",f"F1-Presor{key}-Glisor-T8 F1-BUCSA-PRESOR F1-MANSON-PRESOR",
              n,"modules/F1/F1_Presoare.scad","M8", axis="spre centru", washer="Ø17 T2",
              stack=(2,8.3),tap=8,spacer="Ø8,85/8,1 L8,3 | POM Ø10 L7,8",
              note="L modelată sub cap 18,3. Confirmă șurubul și culisarea.")
    for loop,j,y,z in [(31,1,2340,660),(31,2,2655,730),(32,1,3070,755),(32,2,3310,740)]:
        ref = f"F2-P{loop}-G{j} R35-P{loop}-OBRAZ-T5 F2-DIST-OBRAZ-M8"
        joint(f"F2-{loop}-G{j}","F2",ref,4,f2,"M8",20,xyz=f"X456/944 Y{y}±12 Z{z}",
              axis="din interior", stack=(1.6,5), tap=16, washer="Ø16 T1,6",spacer="Ø16 L16 sudat",
              hole="Ø9 | M8 în distanțier, pilot ND", head="hex. circumscris Ø15,01×5,3")
    for loop,y,z,inside in [(31,2655,680,True),(31,2655,715,False),(32,3070,720,True),
                            (32,3070,744,True),(32,3280,720,False),(32,3280,744,False)]:
        ref = f"F2-P{loop}-G{1 if y==3070 else 2} F1-{'A' if loop==31 else 'B'}-T8"
        params = dict(head="hex. circumscris Ø15,01×5,3", hole="Ø9", washer="2× Ø16 T1,6",
                      stack=(1.6,8,5,1.6))
        if z == 680:
            params.update(head="bombat Ø14×4,4 max.",standard="ISO 7380-1",url=link(F2,"Dimensiuni ISO"))
        if y == 3280 and z == 744:
            params.update(head="înecat Ø16,43×4,215 CAD", standard="ISO 10642", maker="Bossard",
                          code="BN 2100 3808893", url=link(F2,"Fișă Bossard"), stack=(8,5,1.6),
                          washer="Ø16 T1,6", hole="Ø9 | 90° Ø16,65±0,05 H3,83")
        joint(f"F2-{y}-{z}","F2",ref,2,f2,"M8",25,xyz=f"X435/965 Y{y} Z{z}",nut=6.5,
              axis="din interior" if inside else "din exterior",**params)
    for loop,centres in [(31,"(2330/701) (2597/745)"),(32,"(3100/699) (3247/718) (3508/670)")]:
        ref = f"R35-P{loop}-OBRAZ-T5"
        joint(f"F2-TR{loop}","F2",ref+" F2-TRAVERSA-FLANSA-T6",8 if loop==31 else 12,coax,"M6",
              xyz="X456/944 Y/Z "+centres+" | Y±22",axis="spre centru",stack=(5,),tap=6,
              head="Ø10×6 CAD",hole="Ø6,6 | Ø5 → M6",note="Tija CAD se oprește la 11. Alege lungimea.")
        joint(f"F2-OP{loop}","F2",ref+" F2-OPRITOR-BUCSA F2-OPRITOR-MANSON",2,coax,"M6",16,
              xyz=f"X461/939 R42 la {-55 if loop==31 else -90}° din pivot",
              axis="din interior",stack=(10.4,),tap=5,washer="fără în CAD",spacer="Ø7 L10,4",
              head="Ø10×6 CAD",hole="Ø5 → M6",note="Controlează ieșirea în exterior și cursa brațului.")
    joint("F2-GH32","F2","R35-P32-OBRAZ-T5 F2-P32-GHIDAJ-URECHE",4,f2,"M6",18,
          xyz="X456/944 Y3192 Z655/669",axis="spre centru",stack=(5,5,1.6),nut=5,
          head="Ø10×6 CAD",washer="Ø12 T1,6",hole="Ø6,6")
    joint("F2-J39","F2","F1-A-T8 F2-JET39-SUP F2-JET39-DIST",4,f2,"M8",16,
          xyz="X427/973 Y2799 Z546/568",axis="spre centru",stack=(2.5,6),tap=8,spacer="Ø16 T2,5",
          washer="fără în CAD",head="Ø13×8 CAD",hole="Ø9 | Ø6,8 → M8",note="Jet 39 exclusiv R35.")
    joint("F2-50","F2","F2-OUT-50 F2-OUT-HEAD",4,f2,ND,xyz="local X9/441 Y108/123",hole="Ø6,6 | pilot Ø5")
    joint("T34-TR","T34","TR34-OBRAZ-M TR34-OBRAZ-L T34-FLANSA-TRAVERSA",16,TR,"M8",25,
          xyz="X449/951 Y2090±30 și 3450±30 Z153±30",axis="spre centru",hole="Ø9",
          lock="piuliță autoblocantă, cod ND",note="Piese T5+T6. Șaibe și piuliță de ales.")
    joint("T34-PL","T34","M34-PLACA-TAMBUR TR34-OBRAZ-M",4,
          "modules/Transport34/M34_Actionare.scad","M8",20,
          xyz="X434 Y2043,975±45 Z561,353±33",hole="Ø9",axis="spre +X",
          stack=(5,10,5),nut=6,head="hex. circumscris Ø15×5",spacer="gol CAD 5",
          note="R35 cap până la X429, placă X434, tijă până la X449, piuliță X449…455. Reproiectează.")
    joint("T34-MOT","T34","M34-PLACA-RED",4,TR,ND,xyz="Y2043,975 Z561,353 PCD75 la 45°+90°n",hole="Ø6,6")
    joint("T34-CAP","T34","M34-CAPAC-LAT M34-NERVURA",8,TR,"M5",hole="Ø5,5 | Ø4,2 → M5",
          tap=6,spacer="T1",xyz="X350/412 Z561,353±20",axis="Y")
    for name,yz,x,side in [("","Y2690,465/2746,465 Z87/129",349,"+X"),("-STOP","Y2946/3002 Z84/128",1051,"−X")]:
        joint("T35-CB"+name,"T34",f"T35-BRIDA{name} T35-RECEPTOR{name}",4,
              "modules/Transport34/R27_SC50_35.scad","M8",16,xyz=f"X{x} {yz}",axis="spre "+side,
              stack=(8,),tap=8,head="hex. circumscris Ø15×5",washer="fără în CAD",
              hole="Ø9 | Ø6,8 → M8",note="Tija CAD se termină la fața receptorului. Confirmă adâncimea.")
    joint("T35-OP","T34","T35-BLOC-STOP T35-LIMBA",2,CY,"M12",pitch=1.75,hole="Ø10,2 → M12",
          axis="tangentă R65",lock="contrapiuliță",note="Pozițiile 47/49 R35, de reverificat.")


def supply():
    # Lungimi la fibra neutră în montaj. Furnizorul stabilește lungimea liberă.
    for key,n,w,length,ref in [
        ("28",10,95,"1241,75","MO-TUB-51-L1370"), ("29",2,180,"6198,08","LF-TUB-58-L396"),
        ("RAM",2,100,"544,06","LF-TUB-64-L116"), ("19",5,80,"1365,89","F1-A-T8"),
        ("20",5,80,"2977,56","F1-B-T8"), ("21",5,60,"530,12","F1-Presor21-Glisor-T8"),
        ("22",5,60,"1405,28","F1-Presor22-Glisor-T8"), ("31",5,60,"1348,152","R35-P31-OBRAZ-T5"),
        ("32",5,60,"1539,323","R35-P32-OBRAZ-T5"), ("34",5,80,"3627,37","TR34-OBRAZ-M")]:
        item("BZ-"+key,key,"Bandă de proces",n,MO if key=="28" else F2 if key in ("31","32") else BELT,ref,
             fit=f"lățime {w} | buclă neutră {length}",
             note="Determină lungimea relaxată, alungirea, diametrele admise și îmbinarea.")
    for key,n,source,ref,maker,code,fit,label in [
        ("MO-M",1,MO,"IN-MOTOR2D","BESEL/Cantoni","2SIEK 80-8B2",
         "IM B14/2 0,25 kW | Ø80 j6 | ax Ø19 j6×40 | pană 6","Catalogul Cantoni"),
        ("LF-M",1,LF,"LF-04","Motovario","NMRV040 i20 PAM63B14",
         "Ø18 H8 | IEC63 4 poli, motor ND | pilot Ø62","Dimensiuni Motovario"),
        ("F1-M",2,F1,"F1-AdaptorNMRV-T8","Motovario","NMRV040FA",
         "19/20 i20 | Ø60 g7 | Ø18 H8 | pană 6 | IEC63 B14, motor ND","Interfața FA"),
        ("T34-M",1,TR,"M34-PLACA-RED","Motovario","NMRV040 i25 TH71A4",
         "0,25 kW | ieșire Ø18 | pană 6 | PCD75","Motovario, tabel"),
        ("T34-K",1,TR,"R34-1-FUS-CUPLAJ","KTR","ROTEX 24",
         "Ø18/25 | Ø55×78 | 2 butuci 30 | distanță 18 | duritate ND","KTR ROTEX"),
        ("MO-PH",1,MO,"IN-CHEEK2D","Omron","E3Z-T81 2M","pereche emițător/receptor X700 Y−700","Omron, desenul"),
        ("MO-ENC",1,MO,"MO-AX-L1512","Omron","E6B2-CWZ5B 600P/R 2M","PNP | Ø20,2 | 3×Ø3,4 PCD30","Encoder Omron"),
        ("MO-K",1,MO,"MO-AX-L1512","Omron","E69-C06B","Ø15×22 | Ø6 de ambele părți","Cuplaj Omron"),
        ("LAT-P",1,LAT,"LAT-03","LMI","312490A-2-R-01-S","Gocator 2490A | clasa 2 | 49×85×272","Fișă tehnică LMI"),
        ("LAT-C",1,LAT,"LAT-03","APG Vision","LL-FH Rev B","2490, geam Clarex AR2 | 4×Ø9","Carcasă optică APG"),
        ("LF-S",4,LF,"LF-07","HIWIN","HGR15R","L446 | 8 găuri pas 60","Șină HIWIN"),
        ("LF-P",4,LF,"LF-03 LF-23","HIWIN","HGW15CC","47×61,4 | 4×M5 la 38×30","Patină HIWIN"),
        ("LF-SF",2,LF,"LF-12","HIWIN","HGR20","L420 | 7 găuri pas 60","HIWIN HGW20CC"),
        ("LF-PF",4,LF,"LF-12","HIWIN","HGW20CC","53×40 | pas șine 70","HIWIN HGW20CC"),
        ("LF-C",2,LF,"LF-23","SMC","MY1B25-400Z","cursă 400 | necesar până la 361,33","SMC MY1B"),
        ("F1-S",2,F1,"F1-Talpa-B-T22","HIWIN","HGR20R","L840 | 14 găuri pas 60","Șină HIWIN"),
        ("F1-P",4,F1,"F1-B-T8","HIWIN","HGW20CC","H30 | 4×M6 la 53×40","Catalog HIWIN"),
        ("F1-C",2,F1,"F1-P10-Talpa F1-P16-Talpa","AirTAC","SC32×50","P10/P16 | Ø10 la bolț | cursă 50","Catalog SC"),
        ("F1-U",2,F1,"F1-P16-BOLT-FRONTAL","AirTAC","F-M10X125U","M10×1,25 | Ø10","AirTAC Universal Joint"),
        ("F1-11",1,F1,"F1-B-T8","AirTAC","ACQ32×20","opritor 11 | cursă 20",None),
        ("T35-C",1,CY,"T35-URECHE-CB","AirTAC","SC50X75SCB","62×62×168 | 1/4 PT | CB Ø14 | cursă 75","Cote cilindru"),
        ("T35-U",1,CY,"T35-CAM50","AirTAC","F-M16X150U","Ø16 H9 | T21 | M16×1,5 | e18 de verificat","Cap sferic"),
    ]:
        candidate(key,key.split("-")[0],code,n,source,ref,maker,code,fit,label)
    for group,refs in [("MO","FUL-50-T28-19 FUL-150-T28-20"), ("LF","FUL-50-T28-18 FUL-56-T28-20")]:
        candidate(group+"-CT",group,"Curea plată",1,MO if group=="MO" else LF,refs,
                  "Habasit","TC-35ER","24×2,6 | L neutră "+("≈648" if group=="MO" else "≈602,64"),
                  ("Fișa Habasit" if group=="MO" else "Curea TC"))
    for ref, row in work.items():
        if ref.startswith("FUL-") or "-DIST-" in ref:
            item("AT-"+ref,ref.split("-")[0],"Fulie" if ref.startswith("FUL-") else "Distanțier",
                 int(row["buc"]),BOM,ref,fit=f"Ø{row['Dext_mm']}/{row['Dint_mm']} L{row['L_mm']}",
                 material=row["material"],unit="atelier",note="De prelucrat în R35. Evită dubla achiziție.")
    for key,what,n,ref,fit,src in [
        ("LF-MF","Motor șabloane",1,"LF-13","NEMA23 | pilot Ø38,5 | 47,14×47,14",LF),
        ("LF-K","Cuplaj flexibil",1,"LF-14","Ø12 pe axul de antrenare",LF),
        ("LF-BF","Curea format",1,"LF-15","1000-5M-15",LF),
        ("LF-DF","Fulie motoare",1,"LF-14","HTD 20T | ax Ø12",LF),
        ("LF-TF","Fulie de întindere",1,"LF-15","HTD 20T | ax Ø8",LF),
        ("LF-RF","Rulment șabloane",2,"LF-14 LF-16","6001-2RS | 12×28×8",LF),
        ("F1-R","Rulmenți urechi",4,"F1-P10-Ureche-T12 F1-P16-Ureche-T12","6001-2RSH | 12×28×8","docs/R34_Prinderi_si_reglaj_benzi.md"),
        ("F1-F","Furcă posterioară",2,"F1-P10-Talpa F1-P16-Talpa","F-SC32CA de reconfirmat","docs/R34_Prinderi_si_reglaj_benzi.md"),
        ("F2-J39","Racorduri jet 39",ND,"F2-JET39-TUB-L620 F2-JET39-INEL","Ø12/10 | etanșare ND",F2),
        ("F2-A","Arcuri compensatoare și reglaje",ND,"R35-P31-OBRAZ-T5 R35-P32-OBRAZ-T5","forță, pretensionare, curse ND",F2),
        ("T35-P","Pene",2,"T35-AX-R27","lățime 6 | lungime ND",CY),
        ("T35-D","Distanțiere cap sferic",2,"T35-CAM50","T5,5",CY),
        ("T35-B","Bolț cap sferic",1,"T35-CAM50","Ø16 | retenție ND",CY),
        ("T35-F","Bolț furcă CB",1,"T35-URECHE-CB","Ø14 | verifică livrarea în kit",CY),
        ("T37-A","Arcuri captive",2,"T34-OBRAZ-ROLA37","L disponibilă 67…113 | forță ND",TR),
        ("T37-G","Coloane",4,"T34-OBRAZ-ROLA37","Ø16",TR),
        ("T37-B","Bucșe coloane",4,"T34-OBRAZ-ROLA37","Ø30/16×40 CAD","modules/Transport34/R25_Modul_34.scad"),
        ("MO-BAL","Balamale",2,"IN-CASETA_USA","știft Ø5 CAD","modules/Alimentare/R17_Caseta_atelier.md"),
        ("LAT-PC","PC industrial",1,"LAT-03","Gigabit Ethernet | SDK LMI compatibil",LAT),
    ]:
        item(key,key.split("-")[0],what,n,src,ref,fit=fit)


def changes():
    ramp = "modules/Longitudinal/LF_Rampe.scad"
    item("R36-LF-B","LF","Bandă laterală continuă",2,ramp,rev=R36,maker="Forbo",code="900103",
         url="https://www.forbo.com/media/document/c9fcc482-cdbf-40d2-ad1e-9474598ee7a7#page=16",
         fit="100×1,4 | X402…502 și oglindă | Ø30 în contraînfășurare | 5043,37 montată",
         note="Confirmă lungimea liberă, îmbinarea Z, frecarea și ambele raze de îndoire.")
    item("R36-LF-R","LF","Rulment intern mini-tambur",12,ramp,rev=R36,maker="SKF",code="61802",
         url="https://cdn.skfmediahub.skf.com/api/public/0901d196807026e8/pdf_preview_medium/0901d196807026e8_pdf_preview_medium.pdf#page=51",
         fit="gabarit 15×24×5 | X382…387 și 501…506, în oglindă",
         note="Verifică ajustajul, etanșarea, jocul și retenția axială.")
    for key, y, z, hole in [("SUS",-340,111.5,"Ø15,1"), ("SPATE",1878,111.5,"fantă Ø15,1 cursă 6"),
                            ("RETUR",-320,78.3,"Ø15,1")]:
        xy=f"Y local_y({y}) Z local {fmt(z)}"
        joint("R36-LF-"+key,"LF","",2,ramp,"M8",20,rev=R36,xyz="X354 și oglindă | "+xy,
              axis="spre centru",hole=hole,stack=(4,.5),tap=21,standard="ISO 4762",head="Ø13×8",pitch=1.25,
              note="Ax cu umăr, bridă Ø25 T4, capăt retras 0,5 în placa de 10. Adâncime pilot, filet util de confirmat.")
        joint("R36-LF-RET-"+key,"LF","",2,ramp,"M6",16,rev=R36,xyz="X510 și oglindă | "+xy,
              axis="spre exterior",hole="Ø6,6 înecat Ø13,5",stack=(3.8,),tap=18,standard="ISO 10642",head="Ø13,1",pitch=1,
              note="Disc Ø17,5 T4. Adâncime pilot, filet util de confirmat. Verifică diametrul de sprijin al inelului.")
    joint("R36-M34","T34","M34-PLACA-TAMBUR TR34-OBRAZ-M",4,"modules/Transport34/M34_Actionare.scad","M8",25,
          xyz="X434 Y2043,975±45 Z561,353±33",hole="Ø9",axis="spre +X",stack=(10,5,1.6),nut=6.8,
          head="Ø13×8",pitch=1.25,washer="ISO 7089",standard="ISO 4762",rev=R36,note="ISO 4032, control acces. Gabarit cap la 0,5 de nervură.")
    joint("R36-J40","F2","F1-B-T8",4,"modules/Presoare/Presoare.scad","M8",16,rev=R36,
          xyz="X418,5 și oglindă | Y2885/2940+B Z555",hole="Ø9 apoi filet M8",stack=(2.5,6),tap=8,
          standard="ISO 4762",pitch=1.25,head="Ø13×8",note="Prin F2-JET40-DIST și F2-JET40-SUP. Verifică filetul util.")
    for key,module,what in [
        ("28-29","MO/LF","Acționare comună, fulii, butuci, curea, protecție"),
        ("J40","F2","Jet 40, suporturi, racorduri, electrovalvă"),
        ("AP","31/32","Arcuri simetrice de apăsare cu reglaje"),
        ("LF-C","LF","Acționare centrală, opritoare și senzori"),
        ("LF-T","LF","Reglaj și blocare pentru tensionarea celor două benzi laterale"),
        ("REG","21/22","Apăsare elastică și preluare cursă"),
        ("PRES","21/22/31/32","Transmitere sincronă la suprafețele presoare"),
        ("SIG","General","Siguranțe axiale, pene, butuci și blocări rămase"),
        ("PNEU","General","Fitinguri, furtunuri, distribuitoare și izolare pneumatică"),
        ("SENS","General","Senzori, encodere și cabluri în afara celor identificate"),
        ("EL","General","PLC, HMI, VFD, frânare, protecții, alimentări și conectori"),
        ("SEC","General","Apărători, interblocări, oprire de urgență și izolare"),
    ]:
        item("R36-"+key,module,what,ND,AUDIT,rev=R36,unit="de definit",
             note="Necesar de evaluat. Se descompune în articole după alegerea soluției.")


def render(rows):
    fp = io.StringIO(newline="")
    writer = csv.DictWriter(fp,fieldnames=rows[0].keys(),delimiter=";",lineterminator="\n")
    writer.writeheader()
    for r in rows:
        writer.writerow({k:fmt(v) if v!="" else ND for k,v in r.items()})
    return fp.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Validează fără rescriere.")
    args = parser.parse_args()
    bearing_joints(bearings())
    other_joints()
    supply()
    changes()
    for name,rows in [("Comercial",items), ("Imbinari",joints)]:
        checked(len({r["ID"] for r in rows})==len(rows),f"ID duplicat {name}")
        for r in rows:
            checked((ROOT/r["sursa"]).is_file(),r["sursa"])
    ids = {i["ID"]:i for i in items}
    for j in joints:
        checked(ids["FIX-"+j["ID"]]["cantitate"]==j["buc"],j["ID"])
    for ref in ["F1-DIST-TRANSFER-L26","F2-DIST-OBRAZ-M8","F2-INTINZATOR-BUCSA",
                "F2-OPRITOR-BUCSA","F2-JET39-DIST","F1-BUCSA-PRESOR"]:
        n = sum(j["buc"] for j in joints if ref in j["repere_atelier_R35"].split())
        checked(n==int(work[ref]["buc"]),f"Cantitate {ref}")
    checked(sum(i["cantitate"] for i in items if i["ID"].startswith("BZ-"))==49,"Benzi R35")
    # Historical records remain accessible at the audited Git commit. Never sum them again.
    inactive={"F2-J39","T34-PL","LF-rampă-S-S","LF-rampă-D-D"}
    joints[:]=[r for r in joints if r["ID"] not in inactive]
    items[:]=[r for r in items if r["ID"] not in ({"FIX-"+i for i in inactive}|{"LAG-RAM","RAD-RAM","BZ-RAM","F2-J39"})]
    for r in items+joints:
        r["configuratie"]="R36 / preluat din R35" if r["configuratie"]==R35 else "R36 / prototip"
    for name,rows in [("Comercial",items), ("Imbinari",joints)]:
        path = OUT/f"R36_{name}.csv"
        data = render(rows)
        if args.check:
            checked(read(path)==data,f"Regenerare necesară {path}")
        else:
            path.write_text(data,encoding="utf-8-sig",newline="")
        print(f"{name} {len(rows)} |",dict(Counter(r["configuratie"] for r in rows)))
    print("Poziții R36 cu calcul geometric",sum(j["buc"] for j in joints if j["iesire_semnata_mm"]!=ND))


if __name__=="__main__":
    main()
