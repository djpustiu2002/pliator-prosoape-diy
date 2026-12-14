"""Măsoară pe X tamburii, lagărele, prinderile și benzile din exporturile CAD R36."""

import argparse
import csv
from dataclasses import dataclass
import json
from math import hypot
from pathlib import Path
import struct
import sys

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "modules"
MIN_GAP = 10
EPS = .04  # doar pentru identificarea centrelor din mesh, în mm


@dataclass(frozen=True)
class Part:
    node: str
    color: str
    x0: float
    y0: float
    z0: float
    x1: float
    y1: float
    z1: float

    @property
    def center(self):
        return ((self.y0 + self.y1) / 2, (self.z0 + self.z1) / 2)

    def offset(self, other):
        y, z = self.center
        u, v = other.center
        return hypot(y-u, z-v)

    def covers(self, drum):
        y, z = drum.center
        return self.y0 <= y <= self.y1 and self.z0 <= z <= self.z1


def glb_parts(path, prefixes=()):
    """r14_mesh concatenează solidele pe culori, cu indicii fiecărui solid consecutivi."""
    with path.open("rb") as file:
        magic, version, size, length, kind = struct.unpack("<4sIII4s", file.read(20))
        if (magic, version, kind, size) != (b"glTF", 2, b"JSON", path.stat().st_size):
            raise ValueError(f"{path.name} incomplet")
        gltf = json.loads(file.read(length))
        file.read(8)
        binary = file.read()
    if any(set(node) & {"translation", "scale", "rotation", "matrix"} for node in gltf["nodes"]):
        raise ValueError("Se acceptă numai coordonate globale din exportul r14_mesh")

    def data(i):
        item = gltf["accessors"][i]
        view = gltf["bufferViews"][item["bufferView"]]
        n = {"SCALAR": 1, "VEC3": 3}[item["type"]]
        dtype = {5123: "<u2", 5125: "<u4", 5126: "<f4"}[item["componentType"]]
        if "byteStride" in view:
            raise ValueError("Indexare GLB diferită de r14_mesh")
        offset = view.get("byteOffset", 0) + item.get("byteOffset", 0)
        return np.frombuffer(binary, dtype=dtype, count=n*item["count"], offset=offset)

    for mesh in gltf["meshes"]:
        name = mesh["name"].rsplit(" ", 1)[0]
        if prefixes and not name.startswith(prefixes):
            continue
        primitive, = mesh["primitives"]
        material = gltf["materials"][primitive["material"]]["pbrMetallicRoughness"]
        color = "".join(f"{round(c*255):02x}" for c in material["baseColorFactor"][:3])
        xyz = data(primitive["attributes"]["POSITION"]).reshape(-1, 3)[:, [0,2,1]] * [1000,-1000,1000]
        faces = data(primitive["indices"]).reshape(-1, 3)
        # La granița între solide nicio muchie nu mai traversează indicele curent.
        edges = (np.bincount(faces.min(axis=1), minlength=len(xyz))
                 - np.bincount(faces.max(axis=1), minlength=len(xyz)))
        start = 0
        for end in np.flatnonzero(edges.cumsum() == 0) + 1:
            points = xyz[start:end]
            yield Part(name, color, *points.min(axis=0), *points.max(axis=0))
            start = end


def select(parts, colors, node=None):
    return [p for p in parts if p.color in colors.split() and (node is None or p.node == node)]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def series(parts, colors, count, node=None):
    drums = [p for p in select(parts, colors, node) if p.x1-p.x0 > 100]
    require(len(drums) == count, f"{node or colors}, {len(drums)} tamburi în loc de {count}")
    return drums


def measure(parts, name, drum, belts, plates, bolts, kind, *, free="", double=False):
    """Fiecare capăt se măsoară independent. Sensul interior este +X la stânga."""
    body, collar, pitch = {
        "FYTB20 TF": ("31596a", "a4b9be", 90),
        "KFL004": ("52786b", "a4b9bf", 71),
        "KFL005": ("52786b", "a4b9bf", 75),
    }[kind]
    require(belts, f"{name} fără benzi")
    for side, sign, face, edge in (("S", 1, drum.x0, min(p.x0 for p in belts)),
                                   ("D", -1, drum.x1, max(p.x1 for p in belts))):
        row = dict(tambur=name, capat=side, X_tambur=face, L_tambur=drum.x1-drum.x0,
                   benzi=len(belts), X_margine_banda=edge, sprijin_banda=(edge-face)*sign)
        # La console, separarea stânga/dreapta este față de mijlocul tubului propriu.
        def at_end(p):
            return sign * (p.x0+p.x1-drum.x0-drum.x1) < 0

        # În LF tuburile și inserțiile KFL au aceeași culoare în export.
        inserts = [p for p in select(parts, collar) if p.x1-p.x0 < 50
                   and at_end(p) and p.offset(drum) < EPS]
        bodies = [p for p in select(parts, body) if at_end(p) and p.offset(drum) < EPS]
        if free == side:
            require(not inserts and not bodies, f"{name} {side} cu lagăr la capătul liber")
            yield dict(row, lagar="liber", nr_lagare=0)
            continue
        n = 2 if double else 1
        require(len(inserts) == n and len(bodies) == n * (2 if kind == "FYTB20 TF" else 1),
                f"{name} {side} are {len(bodies)} corpuri și {len(inserts)} inserții")
        screws = [p for p in bolts if at_end(p) and abs(p.offset(drum)-pitch/2) < EPS]
        supports = [p for p in plates if at_end(p) and p.covers(drum)]
        require(supports and any(abs(a.offset(b)-pitch) < EPS for a in screws for b in screws),
                f"{name} {side} prindere incompletă")
        row.update(lagar=kind, nr_lagare=n)
        for label, group in (("corp", bodies), ("insert", inserts), ("placa", supports),
                             ("surub", screws)):
            end = max(p.x1 for p in group) if sign == 1 else min(p.x0 for p in group)
            row["X_"+label] = end
            row["joc_"+label] = sign*(face-end)
        row["joc_lagar"] = min(row["joc_corp"], row["joc_insert"])
        row["joc_lagar_secundar"] = ""
        if double:
            # Pe console și pivoți ambele KFL sunt opuse, pe fețele celor două suporturi.
            far_body = max(sign*(face-(p.x1 if sign == 1 else p.x0)) for p in bodies)
            far_insert = max(sign*(face-(p.x1 if sign == 1 else p.x0)) for p in inserts)
            row["joc_lagar_secundar"] = min(far_body, far_insert)
        row["joc_min"] = min(row["joc_lagar"], row["joc_placa"], row["joc_surub"])
        row["rezerva_peste_10"] = row["joc_min"] - MIN_GAP
        yield row


def feed(parts):
    mo = [p for p in parts if p.node == "Masa operatorului"]
    for letter, drum in zip("ABDC", series(mo, "7896a2 b9d1d8", 4), strict=True):
        yield from measure(mo, "MO-"+letter, drum, select(mo, "375663"), select(mo, "506d7b"),
                           select(mo, "9cabb0 879ba2"), "FYTB20 TF")


def longitudinal(parts):
    lf = [p for p in parts if p.node in ("shell", "LF · shell")]
    frame = [p for p in parts if p.node in ("structure", "LF · structure")]
    drums = series(lf, "a4b9bf", 8)
    main = sorted((p for p in drums if p.x0 < 700 < p.x1), key=lambda p:p.y0)
    ramps = sorted((p for p in drums if p not in main), key=lambda p:p.x0)
    require(len(main) == 2 and len(ramps) == 6, "LF fără perechea de rampe în consolă")
    belts = select(lf, "355464")
    incline = select(lf, "238e8e")
    require(len(belts) == len(incline) == 2, "Lipsesc benzi pe longitudinal")
    for i, drum in enumerate(main):
        yield from measure(lf, ["LF-intrare", "LF-ieșire"][i], drum,
                           belts if i else belts+incline, select(frame, "496773"),
                           select(lf, "9cabb0 879ba2"), "KFL004")
    for side in "SD":
        ordered=sorted((d for d in ramps if (d.x1<700)==(side=="S")),key=lambda d:d.center[0])
        require(len(ordered)==3,"Trei role pe latură")
        for number,drum in enumerate(ordered,1):
            belt=next(q for q in incline if drum.x0<q.x0<q.x1<drum.x1)
            seat=[q for q in select(frame, "65818b") if q.covers(drum) and (q.x1<700)==(side=="S")]
            require(len(seat)==1,"Suport unic pentru fus")
            for end,sign,face,edge in (("S",1,drum.x0,belt.x0),("D",-1,drum.x1,belt.x1)):
                br=[q for q in select(lf,"879eac") if q.offset(drum)<EPS and abs(q.x0+q.x1-2*face)<10]
                require(len(br)==1 and abs(br[0].x1-br[0].x0-5)<EPS,"Rulment intern la capăt")
                gap=(face-seat[0].x1 if side=="S" else seat[0].x0-face) if side==end else ""
                require(gap=="" or gap>=MIN_GAP,"Rola atinge placa")
                yield dict(tambur=f"LF-rampă-{side}{number}",capat=end,X_tambur=face,L_tambur=drum.x1-drum.x0,
                      benzi=1,X_margine_banda=edge,sprijin_banda=(edge-face)*sign,lagar="61802 intern",nr_lagare=1,
                      joc_placa=gap)

def first_fold(parts):
    f1 = [p for p in parts if p.node.startswith("F1 · ")]
    drums = iter(series(f1, "b9c9cb", 15, "F1 · role"))
    # Ordinea modulelor journals() în rollers(), F1.scad.
    for loop, n, color in [(19,5,"31576b"), (21,2,"8f7057"), (20,5,"386570"), (22,3,"a18463")]:
        for i in range(1, n+1):
            plates = select(f1, "6f959a", "F1 · carcase")
            if loop >= 21:
                plates += select(f1, "557c85", "F1 · presoare")
            yield from measure(f1, f"F1-{loop}.{i}", next(drums), select(f1, color, "F1 · benzi"),
                               plates, select(f1, "758d95", "F1 · lagare"), "KFL004")


def conveyor(parts):
    t34 = [p for p in parts if p.node.startswith("34 · ")]
    for i, drum in enumerate(series(t34, "94adb7", 7, "34 · role"), 1):
        plates = select(t34, "6f9396", "34 · pereti")
        node = {3: "34 · tensionare", 5: "34 · pivot"}.get(i, "34 · fixe")
        # Păstrăm conservator și planul obrazului în dreptul ferestrelor 35 și 37.
        plates += select(t34, "cf9865 cb905b", node)
        yield from measure(t34, f"T34-{i}", drum, select(t34, "263d51", "34 · banda"),
                           plates, select(t34, "5f646d", node), "KFL005")


def second_fold(parts, loop):
    rear, nose = series(parts, "8d9ba4", 2)
    remaining = series(parts, "929fa3", 3 if loop == 31 else 2)
    drums = [*remaining, rear, nose] if loop == 31 else [nose, *remaining, rear]
    for i, drum in enumerate(drums, 1):
        require(abs(drum.x0-507) < EPS and abs(drum.x1-893) < EPS, f"{loop}.{i} export F2 vechi")
        plates = select(parts, "6f8792")
        if drum in (rear, nose):
            plates += select(parts, "51636b")
        yield from measure(parts, f"F2-{loop}.{i}", drum, select(parts, "25465d"), plates,
                           select(parts, "82939a ebd195"), "KFL004", double=drum == rear)


def local_lf():
    """Alternativă înainte de regenerarea LF_500_feed.glb. Numai cele două grupe LF."""
    from tempfile import TemporaryDirectory
    from r16_drive_audit import run, solids

    with TemporaryDirectory(prefix="lf-axial-") as work:
        for node in ("shell", "structure"):
            target = Path(work) / f"{node}.csg"
            run(MOD/"Longitudinal/LF_29.scad", target, {"part": node, "W": 500})
            for _, color, bounds in solids(target):
                rgb = "".join(f"{round(c*255):02x}" for c in color[:3])
                yield Part(node, rgb, *bounds)


def rounded(records):
    # În GLB coordonatele sunt float32 în metri. Rezoluția de raportare este 0,001 mm.
    return [{k:round(float(v), 3) if isinstance(v, (np.floating, float)) else v
             for k,v in row.items()} for row in records]


def audit(folder, lf_scad):
    # În patru poziții se mișcă axele în Y/Z. Dimensiunile axiale trebuie să coincidă.
    info = json.loads((folder/"Audit_interfete.json").read_text(encoding="utf-8"))
    reference = None
    for mode in ("Pliere", "Evacuare", "Maini", "Piscina"):
        require(info[mode].get("revizie") == "R36", f"{folder} nu este R36")
        parts = list(glb_parts(folder/f"Utilaj_{mode}.glb", ("Masa operatorului", "F1 · ", "34 · ")))
        measured = rounded([*feed(parts), *first_fold(parts), *conveyor(parts)])
        if reference is None:
            reference = measured
        require(measured == reference, f"Jocuri axiale diferite în {mode}")

    lf = list(local_lf() if lf_scad else glb_parts(MOD/"Longitudinal/LF_500_feed.glb"))
    rows = reference + rounded(longitudinal(lf))
    for loop, travel in [(31, 66), (32, 70)]:
        extremes = []
        for h in (0, travel):
            path = MOD / "Presoare" / f"R35_Coaxial_{loop}_{h:02d}.glb"
            extremes.append(rounded(second_fold(list(glb_parts(path)), loop)))
        require(extremes[0] == extremes[1], f"Axa X variază pe cursa presorului {loop}")
        rows.extend(extremes[0])
    require(len(rows) == len({(r["tambur"], r["capat"]) for r in rows}) == 86,
            "Lipsesc capete de tambur")
    require(sum(r["nr_lagare"] for r in rows) == 90, "Număr incorect de lagăre")
    return rows


def fmt(value):
    return f"{value:g}".replace(".", ",") if isinstance(value, (int, float)) else value


def summary(rows, folder, lf_scad):
    supported = [r for r in rows if "joc_min" in r]
    minimum = min(r["joc_min"] for r in supported)
    bearing = min(r["joc_lagar"] for r in supported)
    margin = min(r["sprijin_banda"] for r in rows)
    message = "respectă" if minimum >= MIN_GAP else "încalcă"
    lf_file = ("`modules/Longitudinal/LF_29.scad`, grupele `shell` și `structure`"
               if lf_scad else "`modules/Longitudinal/LF_500_feed.glb`")
    location = folder.relative_to(ROOT).as_posix() if folder.is_relative_to(ROOT) else folder.as_posix()
    command = "python proiect/tools/audit_axial_r35.py"
    if folder != ROOT/"Ansamblu":
        command += f' --ansamblu "{(Path("proiect") / location).as_posix()}"'
    if lf_scad:
        command += " --lf-scad"
    lines = [
        "# R36 · Jocuri axiale la tamburi",
        "",
        f"**43 de tamburi. 78 lagăre cu flanșă la {len(supported)} capete și 12 rulmenți interni.** "
        "Cele două lagăre ale pivotului 36 sunt suplimentare. "
        f"Jocul minim până la corpul lagărului sau guler este **{fmt(bearing)} mm**. "
        f"Cu plăcile și șuruburile incluse, minimul de **{fmt(minimum)} mm** {message} "
        f"pragul nominal de {MIN_GAP} mm.",
        "",
        "[Măsurătorile pe fiecare capăt, în mm](Jocuri_R36.csv) includ pozițiile X, "
        "lungimile tuburilor și rezerva de sprijin a benzilor. S este capătul cu X mai mic, "
        "D cel cu X mai mare. Tabelul reține minimul pe fiecare grup de tamburi.",
        "",
        "| Tamburi | Număr | Lungime tub | Lagăr cu guler | Placă | Fixări | Joc minim | Margine bandă |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for title, names in [
        ("MO A, B, D", ["MO-A","MO-B","MO-D"]), ("MO C", ["MO-C"]),
        ("LF intrare", ["LF-intrare"]), ("LF ieșire", ["LF-ieșire"]),
        
        ("F1 19 și 20", [f"F1-{k}.{i}" for k in (19,20) for i in range(1,6)]),
        ("F1 21 și 22", ["F1-21.1","F1-21.2","F1-22.1","F1-22.2","F1-22.3"]),
        ("F2 31.1, 31.2, 32.2", ["F2-31.1","F2-31.2","F2-32.2"]),
        ("F2 31.3, 32.3", ["F2-31.3","F2-32.3"]),
        ("F2 31.4, 31.5, 32.1, 32.4", ["F2-31.4","F2-31.5","F2-32.1","F2-32.4"]),
        ("T34 fixe", [f"T34-{i}" for i in (1,2,4,6,7)]),
        ("T34 3 (rola 37)", ["T34-3"]), ("T34 5 (rola 35)", ["T34-5"]),
    ]:
        group = [r for r in rows if r["tambur"] in names]
        require(len(group) == 2*len(names), f"Grup incomplet {title}")
        cells = [title, str(len(names))]
        for field in ("L_tambur","joc_lagar","joc_placa","joc_surub","joc_min","sprijin_banda"):
            cells.append(fmt(min(r[field] for r in group if field in r)))
        lines.append("| " + " | ".join(cells) + " |")
    lines.extend([
        "",
        "## Ce trebuie măsurat la recepție",
        "",
        f"- **Joc axial.** La cele cinci role fixe T34, verifică mai întâi vârful M8. "
        f"Abaterile însumate care reduc jocul pot consuma cel mult {fmt(minimum-MIN_GAP)} mm "
        "la capătul cel mai strâns. Adună deplasarea axială, jumătate din supralungimea tubului "
        "centrat, abaterea feței de reazem și ieșirea suplimentară a șurubului sau a gulerului. "
        "Verifică ambele capete după strângere.",
        f"- **Sprijinul benzii.** F1 19/20 și T34 au numai {fmt(margin)} mm între muchia benzii "
        "exterioare și capătul tubului. Măsoară abaterea laterală la mers și la inversare. "
        "La consumarea acestei margini, banda ajunge la muchia tamburului.",
        "- **Rampe LF.** Fiecare din cele șase role are două locașuri interne pentru 61802. "
        "Jocul de 10 mm se măsoară între tub și placa de susținere. În CAD sunt 12 mm. "
        "Câmpurile de flanșă nu se aplică reazemelor interne. Verifică separat garda discului axial de 0,2 mm.",
        "",
        "Aceste rezerve sunt limite geometrice nominale. Toleranțele reale cumulate și mersul "
        "lateral al benzilor se confirmă pe prototip.",
        "",
        "## Metodă și reproducere",
        "",
        "La stânga, jocul este X al feței tubului minus X maxim al piesei. La dreapta, "
        "este X minim al piesei minus X al feței tubului. Se includ șuruburile, "
        "șaibele și piulițele chiar dacă se află radial în afara tubului. La 35 și 37 se "
        "păstrează conservator planul peretelui inclusiv în dreptul ferestrei. La 31.4 și "
        "32.4 se măsoară ambele lagăre de la fiecare capăt. În CSV, "
        "`joc_lagar_secundar` indică distanța până la lagărul mai îndepărtat. "
        "Verificarea se limitează la "
        "montajul axial al tamburilor. Interferențele între module se verifică separat.",
        "",
        f"- Pentru MO, F1 și T34 se citesc cele patru poziții din `{location}`.",
        f"- Pentru LF se folosește {lf_file}.",
        "- Pentru F2 se compară modelele locale `modules/Presoare/R35_Coaxial_*.glb` "
        "la 0 și 66 mm pentru 31, respectiv 0 și 70 mm pentru 32.",
        "",
        "Comanda se rulează după exportul modelelor, din directorul care conține `proiect`.",
        "",
        "```powershell", command, "```", "",
    ])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ansamblu", type=Path,
                        help="Directorul celor patru exporturi R36 și Audit_interfete.json")
    parser.add_argument("--lf-scad", action="store_true", help="Măsoară direct structura și rolele LF din SCAD")
    args = parser.parse_args()
    folder = args.ansamblu or ROOT/"Ansamblu"
    if not args.ansamblu:
        audit_path = folder/"Audit_interfete.json"
        if not audit_path.exists() or json.loads(audit_path.read_text(encoding="utf-8"))["Pliere"].get("revizie") != "R36":
            folder = ROOT/"build/R36_receptie"
    folder = folder.resolve()
    if not args.lf_scad:
        model = MOD/"Longitudinal/LF_500_feed.glb"
        if not model.is_file() or not any(p.color == "238e8e" for p in glb_parts(model, ("shell",))):
            print("Modelul LF cu rampe lipsește. Se citesc grupele shell și structure din SCAD.")
            args.lf_scad = True
    rows = audit(folder, args.lf_scad)
    report = summary(rows, folder, args.lf_scad)
    destination = ROOT / "docs" / "Jocuri_R36"
    with destination.with_suffix(".csv").open("w", encoding="utf-8-sig", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(dict.fromkeys(k for row in rows for k in row)), delimiter=";")
        writer.writeheader()
        for row in rows:
            writer.writerow({key:fmt(value) for key,value in row.items()})
    destination.with_suffix(".md").write_text(report, encoding="utf-8")
    print(report.splitlines()[2])
    for row in rows:
        if row.get("joc_min", MIN_GAP) < MIN_GAP or row["sprijin_banda"] < 0:
            raise SystemExit(f"Joc sau sprijin insuficient la {row['tambur']} {row['capat']}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
