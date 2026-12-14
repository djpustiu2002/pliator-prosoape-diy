"""Extract close-up views from the verified R35 GLBs. Lengths in metres in GLB."""
from pathlib import Path
import trimesh
import json
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Ansamblu"
states = json.loads((OUT/"Audit_interfete.json").read_text(encoding="utf-8"))
for stage, suffix in (("Maini",1),("Evacuare",4),("Piscina",5)):
    assert states[stage]["revizie"]=="R35" and not states[stage]["interferente"]
    model=trimesh.load(OUT/f"Utilaj_{stage}.glb", force="scene",process=False)
    subset=trimesh.Scene()
    for name,g in model.geometry.items():
        if name.startswith("Presoare · "):
            subset.add_geometry(g,geom_name=name,node_name=name)
    f=ROOT/f"modules/Presoare/Presoare_{suffix}.glb"
    f.write_bytes(subset.export(file_type="glb"))
    assert len(trimesh.load(f,force="scene",process=False).geometry)==len(subset.geometry)>0
    print(stage,len(subset.geometry))
    if suffix!=1:continue
    view=trimesh.Scene()
    for name,g in model.geometry.items():
        if not name.startswith(("LF · ","Masa operatorului ")):continue
        # Section view only, cut downstream of the ramp. No geometry rescaling.
        inside=g.vertices[:,2]>=.19
        n=inside[g.faces].sum(axis=1)
        if not n.any():continue
        vertices=list(g.vertices)
        faces=list(g.faces[n==3])
        for tri in g.faces[(n>0)&(n<3)]:
            poly=[]
            for i,j in zip(tri,np.roll(tri,-1)):
                a,b=g.vertices[[i,j]]
                if inside[i]:poly.append(i)
                if inside[i]!=inside[j]:
                    poly.append(len(vertices))
                    vertices.append(a+(.19-a[2])/(b[2]-a[2])*(b-a))
            for i in range(1,len(poly)-1):faces.append([poly[0],poly[i],poly[i+1]])
        section=trimesh.Trimesh(vertices=vertices,faces=faces,process=False)
        section.remove_unreferenced_vertices()
        section.visual=trimesh.visual.TextureVisuals(material=g.visual.material)
        view.add_geometry(section,geom_name=name,node_name=name)
    f=OUT/"R35_Intrare_rampe.glb"
    f.write_bytes(view.export(file_type="glb"))
    imported=trimesh.load(f,force='scene',process=False)
    assert len(imported.geometry)==len(view.geometry)>0
    print(f,len(imported.geometry),imported.bounds)
