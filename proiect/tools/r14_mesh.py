"""Export the OpenSCAD assembly as a named, colored GLB with millimetre source geometry."""

from dataclasses import dataclass, field
import json
import math
from pathlib import Path
import re

import manifold3d as m
import numpy as np
import trimesh


DEFAULT_COLOR = (0.44, 0.54, 0.58, 1.0)
LINE = re.compile(r"^\s*(\w+)\((.*)\)\s*([;{])\s*$")


@dataclass
class Node:
    kind: str
    values: str = ""
    children: list = field(default_factory=list)
    directory: Path | None = None


def read_tree(path):
    root = Node("group")
    stack = [root]
    for line in path.read_text(encoding="utf8").splitlines():
        if not line.strip():
            continue
        if line.strip() == "}":
            stack.pop()
            continue
        match = LINE.fullmatch(line)
        if match is None:
            raise ValueError((path, line))
        kind, values, end = match.groups()
        node = Node(kind, values, directory=path.parent)
        stack[-1].children.append(node)
        if end == "{":
            stack.append(node)
    if len(stack) != 1:
        raise ValueError(f"Unbalanced CSG in {path}")
    return root


def options(raw):
    args = {}
    cursor = depth = 0
    for index, c in enumerate(raw + ","):
        if c in "[(":
            depth += 1
        elif c in "])":
            depth -= 1
        elif c == "," and depth == 0:
            fragment = raw[cursor:index].strip()
            if fragment:
                key, value = fragment.split("=",1)
                args[key.strip()] = json.loads(value.strip().replace("undef","null"))
            cursor = index + 1
    return args


def polygon(params):
    points = params["points"]
    paths = params.get("paths")
    faces = [points] if not paths else [[points[i] for i in path] for path in paths]
    return m.CrossSection(faces, m.FillRule.EvenOdd)


def mass_boolean(node, dimension):
    kind = node.kind
    cls = m.Manifold if dimension == 3 else m.CrossSection
    if kind == "multmatrix":
        matrix = np.array(json.loads(node.values))
        solid = combine(node.children, dimension)
        ix = [0,1,3] if dimension == 2 else [0,1,2,3]
        return solid.transform(matrix[:dimension, ix])
    if kind in ("group","union","color"):
        return combine(node.children, dimension)
    if kind == "hull":
        return cls.batch_hull([mass_boolean(c, dimension) for c in node.children])
    if kind in ("difference","intersection"):
        op = m.OpType.Subtract if kind == "difference" else m.OpType.Intersect
        return cls.batch_boolean([mass_boolean(c, dimension) for c in node.children], op)
    params = options(node.values)
    steps = int(params.get("$fn", 0))
    if kind == "cube":
        return m.Manifold.cube(params["size"], params["center"])
    if kind == "square":
        return m.CrossSection.square(params["size"], params["center"])
    if kind == "cylinder":
        return m.Manifold.cylinder(params["h"], params["r1"], params["r2"], steps, params["center"])
    if kind == "sphere":
        return m.Manifold.sphere(params["r"], steps)
    if kind == "circle":
        return m.CrossSection.circle(params["r"], steps)
    if kind == "polygon":
        return polygon(params)
    if kind == "import" and dimension == 3:
        name = Path(params["file"])
        if not name.is_absolute():
            resolved = node.directory/name
            if not resolved.is_file():
                catalog = Path(__file__).resolve().parents[1]/"modules"/"Catalog"
                resolved = catalog/name
            name = resolved.resolve()
        mesh = trimesh.load_mesh(name)
        if not mesh.is_watertight:
            raise ValueError(f"Imported CAD mesh has open edges: {name}")
        return m.Manifold(m.Mesh64(np.asarray(mesh.vertices,dtype=np.float64),
                                  np.asarray(mesh.faces,dtype=np.uint64)))
    if kind == "offset" and dimension == 2 and "r" in params:
        return combine(node.children, 2).offset(
            params["r"], m.JoinType.Round, circular_segments=steps)
    if kind == "linear_extrude":
        area = combine(node.children, 2)
        height = params["height"]
        solid = area.extrude(height, twist_degrees=params.get("twist", 0),
                             scale_top=params.get("scale", [1,1]))
        return solid.translate([0,0,-height/2]) if params.get("center") else solid
    raise ValueError(kind)


def combine(nodes, dimension):
    cls = m.Manifold if dimension == 3 else m.CrossSection
    if not nodes:
        return cls()
    solids = [mass_boolean(n, dimension) for n in nodes]
    return solids[0] if len(solids) == 1 else cls.batch_boolean(solids, m.OpType.Add)


def individual_parts(node, matrix, color):
    kind = node.kind
    if kind == "multmatrix":
        matrix = matrix @ np.array(json.loads(node.values))
    elif kind == "color":
        color = tuple(json.loads(node.values))
    elif kind not in ("group","union"):
        solid = mass_boolean(node, 3).transform(matrix[:3,:])
        if not solid.is_empty():
            yield solid, color
        return
    for child in node.children:
        yield from individual_parts(child,matrix,color)


def mesh_parts(name, paths):
    tree = read_tree(paths[name])
    solids = list(individual_parts(tree,np.eye(4),DEFAULT_COLOR))
    if not solids:
        raise RuntimeError(f"Empty component {name}")
    return solids


def export_assembly(path, modules, paths):
    scene = trimesh.Scene()
    detail = {}
    for name in modules:
        colored = {}
        solids = mesh_parts(name, paths)
        for solid, color in solids:
            if solid.status() != m.Error.NoError:
                raise ValueError((name, solid.status()))
            raw = solid.to_mesh()
            mesh = trimesh.Trimesh(vertices=raw.vert_properties[:,:3],
                                   faces=raw.tri_verts,process=False)
            colored.setdefault(color,[]).append(mesh)
        for index, (color, meshes) in enumerate(colored.items(),1):
            joined = trimesh.util.concatenate(meshes)
            joined.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
                baseColorFactor=color, roughnessFactor=.72, metallicFactor=.12,
                alphaMode="BLEND" if len(color)==4 and color[3] < .97 else "OPAQUE"
            ))
            # glTF assumes meters and Y up.
            vertices=joined.vertices.copy()
            joined.vertices=np.column_stack((vertices[:,0],vertices[:,2],-vertices[:,1]))/1000
            scene.add_geometry(joined, node_name=f"{name} {index:02d}",
                               geom_name=f"{name} {index:02d}")
        bounds=np.array([s.bounding_box() for s,_ in solids])
        detail[name]={"corpuri_mesh":len(solids),
                      "limite_XYZ_min_max_mm":[list(bounds[:,:3].min(axis=0)),list(bounds[:,3:].max(axis=0))]}
    path.write_bytes(scene.export(file_type="glb"))
    loaded=trimesh.load(path,force="scene")
    if len(loaded.geometry) != len(scene.geometry):
        raise ValueError("GLB reimport changed the number of geometries")
    return {"noduri_geometrie":len(loaded.geometry),"componente":detail}
