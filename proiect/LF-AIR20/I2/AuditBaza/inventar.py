"""Index static strict al reviziei de referință; fără checkout sau execuție a surselor analizate."""

import os

for k in [
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
]:
    os.environ[k] = "1"
if hasattr(os, "sched_getaffinity"):
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
import ast, csv, hashlib, io, json, lzma, re, struct, subprocess, tempfile, zipfile, sys
from pathlib import Path
from collections import Counter
from xml.etree import ElementTree

D = Path(__file__).resolve().parent
R = D.parents[3]
REF = "1d426d99bc7d5c7c9dfd243643b0bb60fe6959ef"
L = "proiect/LF-AIR20/"


def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", *args], cwd=R)


def tree():
    index = {}
    for line in git("ls-tree", "-rlz", REF).split(b"\x00"):
        if not line:
            continue
        meta, p = line.decode().split("\t", 1)
        mode, typ, sha, size = meta.split()
        assert typ == "blob" and p not in index
        index[p] = (sha, int(size))
    return index


def blob(data):
    h = hashlib.sha1(("blob %d\0" % len(data)).encode())
    h.update(data)
    return h.hexdigest()


def read(index, p):
    s, n = index[p]
    path = R / p
    if path.is_file() and path.stat().st_size == n:
        data = path.read_bytes()
        if blob(data) == s:
            return data
    data = git("cat-file", "blob", s)
    assert blob(data) == s and len(data) == n
    return data


def xz(index, name, m):
    blocks = []
    for sub, sha in m["parti_sha256"].items():
        data = read(index, L + "I1/Modele/" + sub)
        assert hashlib.sha256(data).hexdigest() == sha
        blocks.append(data)
    data = lzma.decompress(b"".join(blocks))
    assert (
        hashlib.sha256(data).hexdigest() == m["sha256"]
        and blob(data) == m["git_blob"]
        and len(data) == m["octeti"]
    ), name
    return data


def glb(data):
    magic, ver, total, n, tag = struct.unpack_from("<4sIII4s", data)
    assert (magic, ver, total, tag) == (b"glTF", 2, len(data), b"JSON")
    g = json.loads(data[20 : 20 + n])
    nb, t = struct.unpack_from("<I4s", data, 20 + n)
    assert t == b"BIN\x00" and nb + 28 + n == len(data)
    assert len(g["buffers"]) == 1 and g["buffers"][0]["byteLength"] <= nb
    for v in g["bufferViews"]:
        assert v.get("byteOffset", 0) + v["byteLength"] <= nb
    return g, memoryview(data)[28 + n :]


def dumpcsv(name, rows):
    with (D / (name + ".csv")).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f, fieldnames=rows[0].keys(), delimiter=";", lineterminator="\n"
        )
        w.writeheader()
        w.writerows(rows)


def dumpjs(name, o):
    (D / (name + ".json")).write_text(
        json.dumps(o, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def step(f):
    # Statistici lexicale, nu obiecte OCC. Frontierele blocurilor nu pierd tokenuri.
    tokens = [
        b"MANIFOLD_SOLID_BREP(",
        b"BREP_WITH_VOIDS(",
        b"PRODUCT(",
        b"NEXT_ASSEMBLY_USAGE_OCCURRENCE(",
        b"ADVANCED_FACE(",
        b"SI_UNIT(.MILLI.,.METRE.)",
        b"FACETED_BREP(",
        b"FACE_SURFACE(",
    ]
    head = f.read(4096)
    assert b"ISO-10303-21;" in head
    tail = b""
    c = [0] * len(tokens)
    b = head
    while b:
        s = tail + b
        for i, t in enumerate(tokens):
            c[i] += s.count(t) - tail.count(t)
        tail = s[-128:]
        b = f.read(4 * 1024**2)
    assert b"END-ISO-10303-21;" in tail
    return (
        "STEP",
        "MSB=%d BREP_V=%d PROD=%d NAUO=%d F=%d mm=%d FACETED=%d FS=%d" % tuple(c),
    )


TOP = {
    "LF": r"\bLF\b|sabloan|șabloan|șablon|sablon|longitudinal|\bDUO\b|LFM",
    "F1": r"\bF1|presoar|lam[aă]\b",
    "F2": r"\bF2|\bJ40|\bE50|evacu|transversal",
    "transport": r"benzi|band[aă]|belt|transmis|ax[eă]|rola|rol[eă]|lag[aă]r|rulmen|motor|cilindr",
    "audit": r"audit|coliziun|interferen|risc|pericol|incident|toleran|neconfirm|blocat",
    "OEM": r"Jensen|Foltex|Kannegiesser|Chicago|Electrolux|Texfinity|Girbau|Vega|Yamamoto|B&C",
    "cercetare": r"patent|brevet|doi\.org|arxiv|studiu|cercetare|research|analiz",
}
TR = {k: re.compile(v, re.I) for k, v in TOP.items()}
URL = re.compile(r"https?://[^\s)\]<>\"\'`|;]+")


def run():
    import py7zr

    a = tree()
    files = []
    links = []
    members = []
    topics = []

    def meta(p, b):
        e = Path(p).suffix.lower()[1:] or Path(p).name.lstrip(".")
        if e == "glb":
            g, _ = glb(b)
            prim = [q for m in g.get("meshes", []) for q in m["primitives"]]
            tri = sum(
                g["accessors"][q.get("indices", q["attributes"]["POSITION"])]["count"]
                // 3
                for q in prim
                if q.get("mode", 4) == 4
            )
            return "GLB", "noduri=%d inst=%d mesh=%d primitive=%d tri_def=%d" % (
                len(g["nodes"]),
                sum("mesh" in n for n in g["nodes"]),
                len(g["meshes"]),
                len(prim),
                tri,
            )
        if e == "step":
            return step(io.BytesIO(b))
        if e == "dxf":
            assert b"ENTITIES" in b and b"EOF" in b[-90:]
            tags = re.findall(
                rb"(?m)^ *0\s*\n([A-Z0-9_]+)\s*$",
                b.split(b"ENTITIES", 1)[1].split(b"ENDSEC", 1)[0],
            )
            c = Counter(tags)
            return "DXF", "entitati / etichete: " + " ".join(
                f"{k.decode()}={n}" for k, n in sorted(c.items())
            )
        if e == "png":
            assert b.startswith(b"\x89PNG")
            return "PNG", "%d x %d (antet)" % struct.unpack_from(">II", b, 16)
        if e in ["001", "002", "xz", "zip"]:
            return "arhiva", "vezi Continut.csv; " + (
                "segment " + e if e[0] == "0" else e
            )
        s = b.decode("utf-8-sig")
        lines = s.splitlines()
        assert (
            e
            in "csv py json md svg scad html js tpl gitignore gitattributes txt".split()
        ), p
        hits = {k: sum(1 for _ in t.finditer(s)) for k, t in TR.items()}
        n = 0
        for i, line in enumerate(lines, 1):
            for url in URL.findall(line):
                links.append(dict(cale=p, linia=i, url=url.rstrip(".,:")))
                n += 1
        topics.append(dict(cale=p, linii=len(lines), **hits, URL=n))
        if e == "py":
            el = Counter(type(q).__name__ for q in ast.walk(ast.parse(s)))
            result = "AST funcții=%d clase=%d assert=%d" % (
                el["FunctionDef"],
                el["ClassDef"],
                el["Assert"],
            )
        elif e == "json":
            o = json.loads(s)
            result = (
                type(o).__name__
                + " "
                + str(len(o))
                + " "
                + (" ".join(list(o)[:6])[:120] if isinstance(o, dict) else "")
            )
        elif e == "csv":
            sep = ";" if lines[0].count(";") > lines[0].count(",") else ","
            rows = Counter(
                len(row) for row in csv.reader(io.StringIO(s), delimiter=sep)
            )
            result = "lățimi×rânduri " + str(dict(rows))[:100]
        elif e == "md":
            result = "titluri=%d " % sum(q.startswith("#") for q in lines) + next(
                (q.strip("# ")[:115] for q in lines if q.startswith("#")), ""
            )
        elif e == "svg":
            try:
                result = "elemente XML=" + str(
                    sum(1 for q in ElementTree.fromstring(b).iter())
                )
            except ElementTree.ParseError as ex:
                result = "XML neconform: " + str(ex)
        elif e in ["scad", "js"]:
            result = "declarații lexicale=" + str(
                len(re.findall(r"\b(?:module|function)\s+\w+", s))
            )
        else:
            result = "text"
        return e.upper(), f"{len(lines)} linii; " + result

    def add(p, k, n, m):
        members.append(dict(container=p, membru=k, octeti=n, tip=m[0], rezultat=m[1]))

    for p, (sha, n) in a.items():
        data = read(a, p)
        t, d = meta(p, data)
        files.append(dict(cale=p, blob=sha, octeti=n, tip=t, rezultat=d))
        if p.endswith(".zip"):
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                for k in z.infolist():
                    b = z.read(k)
                    add(p, k.filename, len(b), meta(p + "::" + k.filename, b))
        elif p.endswith(".7z.001"):
            container = p + " + .002"
            print(container, flush=True)
            with (
                py7zr.SevenZipFile(io.BytesIO(data + read(a, p[:-1] + "2"))) as z,
                tempfile.TemporaryDirectory(prefix=".7z-", dir=D) as td,
            ):
                items = z.list()
                assert all(
                    Path(it.filename).parts[0] == "outputs"
                    and len(Path(it.filename).parts) == 2
                    and it.filename.endswith((".json", ".step"))
                    and not it.is_symlink
                    for it in items
                )
                z.extractall(td)
                for it in items:
                    f = Path(td) / it.filename
                    assert f.stat().st_size == it.uncompressed
                    with f.open("rb") as fp:
                        info = (
                            step(fp)
                            if f.suffix == ".step"
                            else meta(p + "::" + it.filename, fp.read())
                        )
                    add(container, it.filename, it.uncompressed, info)
                    f.unlink()
    for k, m in json.loads(read(a, L + "I1/Modele/manifest.json")).items():
        data = xz(a, k, m)
        add(
            L + "I1/Modele/" + " + ".join(m["parti_sha256"]),
            k,
            len(data),
            meta(k, data),
        )
    stats = {
        "git": REF,
        "fisiere": len(a),
        "octeti": sum(q[1] for q in a.values()),
        "tipuri": dict(Counter(q["tip"] for q in files)),
        "membri": dict(Counter(q["tip"] for q in members)),
        "index_text": len(topics),
        "linii_text": sum(q["linii"] for q in topics),
        "URL": len(links),
        "URL_distincte": len(set(q["url"] for q in links)),
        "fisiere_pe_tema": {k: sum(q[k] > 0 for q in topics) for k in TOP},
        "py7zr": py7zr.__version__,
    }
    assert len(a) == len(files) == 1304 and len(members) == 22
    for name, rows in [
        ("Inventar", files),
        ("Continut", members),
        ("Teme", topics),
        ("Legaturi", links),
    ]:
        dumpcsv(name, rows)
    dumpjs("Acoperire", stats)
    print(stats)


if __name__ == "__main__":
    run()
