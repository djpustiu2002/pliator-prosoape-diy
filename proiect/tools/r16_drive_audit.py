"""Compile OpenSCAD parts and verify closed DXF profiles."""
import json
from pathlib import Path
import shutil
import subprocess

import numpy as np

from r14_mesh import DEFAULT_COLOR, individual_parts, read_tree


ROOT = Path(__file__).resolve().parents[1]
OPENSCAD = shutil.which("openscad") or "C:/Program Files/OpenSCAD/openscad.com"


def run(source, target, settings):
    command = [OPENSCAD, "-o", str(target)]
    for key, value in settings.items():
        command.extend(["-D", f"{key}={json.dumps(value)}"])
    process = subprocess.run([*command, str(source)], capture_output=True, text=True, check=True)
    messages = process.stdout + process.stderr
    if "ERROR" in messages or "WARNING" in messages:
        raise RuntimeError(messages)
    if not target.is_file() or target.stat().st_size < 100:
        raise RuntimeError(f"Export incomplet: {source.name} {settings} → {target.name}")


def solids(path):
    return [
        (solid, col, np.array(solid.bounding_box()))
        for solid, col in individual_parts(read_tree(path), np.eye(4), DEFAULT_COLOR)
    ]


def dxf_segments(path):
    """Validate the closed loops produced by OpenSCAD's LINE entity exporter."""
    data = zip(*([iter(path.read_text(encoding="ascii").splitlines())]*2))
    edges = []
    current = None
    for key, val in data:
        code = key.strip()
        if code == "0":
            if current is not None:
                edges.append(((current["10"], current["20"]), (current["11"], current["21"])))
            current = {} if val.strip() == "LINE" else None
        elif current is not None and code in {"10","11","20","21"}:
            current[code] = round(float(val), 6)
    if not edges:
        raise ValueError(f"Nicio linie în {path.name}")
    graph = {}
    seen = set()
    for a, b in edges:
        if a == b:
            raise ValueError(f"Linie degenerată în {path.name}")
        graph.setdefault(a, []).append(b)
        graph.setdefault(b, []).append(a)
    if any(len(x) != 2 for x in graph.values()):
        raise ValueError(f"Contur deschis sau suprapus în {path.name}")
    loops = []
    for start in graph:
        if start in seen:
            continue
        loop = []
        stack = [start]
        while stack:
            p = stack.pop()
            if p not in seen:
                seen.add(p)
                loop.append(p)
                stack.extend(graph[p])
        bounds = np.array(loop)
        loops.append([*bounds.min(axis=0).tolist(), *bounds.max(axis=0).tolist()])
    return {"linii":len(edges),"contururi":len(loops),"limite":loops}


tests = {
    "lant": "r16d_lant(ym);",
    "pinioane": "r16d_roata(0,77,54,20); r16d_roata(ym,58.3,43,18);",
    "prinderi": "r16d_suport_culisare();",
    "lagar": "r16d_lagar();",
    "capace": "r16d_carcasa();",
    "baza": "r16d_extrude(0,8) r16d_baza_2d();",
}
