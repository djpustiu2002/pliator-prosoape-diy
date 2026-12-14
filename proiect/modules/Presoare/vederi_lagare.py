"""Export an inspection-only GLB of the 18 presser bearings in their seats."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
from r16_drive_audit import run, solids
from genereaza_trasee_elastice import FLOAT_INDEX, TAKEUP_INDEX, position


SKF_COLOR = np.array([201, 208, 213]) / 255
HOUSING_COLOR = np.array([120, 147, 152]) / 255
HIGHLIGHTS = {
    "fix pe obraz": (1.0, .55, .08, 1),
    "pe braț pivotant": (.23, .79, .29, 1),
    "pe întinzătorul mobil": (.12, .57, 1.0, 1),
}


def geometry(parts, rgba):
    meshes = []
    for solid in parts:
        raw = solid.to_mesh()
        x, y, z = raw.vert_properties[:, :3].T
        vertices = np.column_stack((x, z, -y)) / 1000
        meshes.append(trimesh.Trimesh(vertices=vertices, faces=raw.tri_verts, process=False))
    mesh = trimesh.util.concatenate(meshes)
    mesh.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
        baseColorFactor=rgba, roughnessFactor=.65, metallicFactor=.1,
        alphaMode="BLEND" if rgba[3] < 1 else "OPAQUE",
    ))
    return mesh


def add_cassette(scene, folder, k):
    number = 31 + k
    settings = dict(b=-12, c31=6, c32=0)
    path = folder / f"{number}.csg"
    run(HERE/"Presoare.scad", path, {**settings, "part": f"{number}R"})
    context, marked, housings = [], set(), set()
    axes = position(k, settings[f"c{number}"])
    for solid, color, bounds in solids(path):
        sizes = bounds[3:]-bounds[:3]
        bearing = np.allclose(color[:3], SKF_COLOR, atol=.001) and np.allclose(sizes, [14,47,47], atol=.05)
        housing = np.allclose(color[:3], HOUSING_COLOR, atol=.001) and max(sizes[1:])>87 and 16<sizes[0]<25
        if not (bearing or housing):
            context.append(solid)
            continue
        x,y,z = (bounds[:3]+bounds[3:])/2
        index = min(range(len(axes)), key=lambda j: np.hypot(y-axes[j][0]-k*settings["b"], z-axes[j][1]))
        assert np.hypot(y-axes[index][0]-k*settings["b"],z-axes[index][1]) < (3 if housing else .02)
        side = "stânga" if x < 700 else "dreapta"
        kind = ("pe întinzătorul mobil" if index == TAKEUP_INDEX[k] else
                "pe braț pivotant" if index == FLOAT_INDEX[k] else "fix pe obraz")
        key = index, side
        if housing:
            assert key not in housings
            housings.add(key)
            name = f"{number}.{index+1} {side} · flanșă romboidală M6"
            color = (.43,.65,.68,1)
        else:
            assert key not in marked
            marked.add(key)
            name = f"{number}.{index+1} {side} · SKF 6204-2RSH · {kind}"
            color = HIGHLIGHTS[kind]
        scene.add_geometry(geometry([solid],color), node_name=name, geom_name=name)
    assert len(marked) == 2*len(axes), (number,marked)
    assert housings == marked, (number,housings,marked)
    name = f"Caseta {number} · context semitransparent"
    scene.add_geometry(geometry(context,(.42,.51,.58,.21)),node_name=name,geom_name=name)


def main():
    scene = trimesh.Scene()
    with TemporaryDirectory(prefix="R34-lagare-") as directory:
        for k in (0,1):
            add_cassette(scene, Path(directory), k)
    output = HERE/"Presoare_lagare_R34.glb"
    output.write_bytes(scene.export(file_type="glb"))
    restored = trimesh.load(output, force="scene")
    assert len(restored.geometry) == 38
    assert sum("SKF 6204-2RSH" in name for name in restored.graph.nodes_geometry) == 18
    print(output.name, "18 rulmenți, 18 flanșe demontabile, două casete de referință, GLB reimportat")


if __name__ == "__main__":
    main()
