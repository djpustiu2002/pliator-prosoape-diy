"""GLB de inspecție, în metri, X/Z/-Y. Sursa geometrică unică este STEP complet recitit."""
from ansamblu import *
import trimesh as tr, numpy as np
w=500 if "500" in sys.argv else 700
suffix="_W500" if w==500 else ""
s=restore(file(w));meta=json.loads((D/f'Export{w}.json').read_text());assert sha(s)==meta['sha256']
raw=D/'.control'/f'native{suffix}.glb';raw.parent.mkdir(exist_ok=True)
if '--repack' not in sys.argv:
    scene=b.import_step(s)
    assert b.export_gltf(scene,raw,binary=True,linear_deflection=.04,angular_deflection=.16)
    del scene
m=tr.load_scene(raw,process=False,merge_primitives=True);print(m.bounds,len(m.geometry),len(m.graph.nodes_geometry),list(m.graph.nodes_geometry)[:8],flush=True)
rows=readrows(D/f'BOM{w}.csv');keys={r['id']:r for r in rows};assert set(m.graph.nodes_geometry)==set(keys)
scene=tr.Scene();issues=[];tris=0;worst=(0,'');areas=[]
for name in keys:
    mat,k=m.graph[name];p=m.geometry[k];paint=p.visual.material; color=(paint.materials[0] if hasattr(paint,'materials') else paint).baseColorFactor.tolist()
    mesh=tr.Trimesh(vertices=tr.transform_points(p.vertices,mat),faces=p.faces,process=False)
    mesh.merge_vertices(digits_vertex=8);mesh.update_faces(mesh.nondegenerate_faces(height=1e-10));mesh.remove_unreferenced_vertices()
    if not mesh.is_volume:issues.append(name)
    areas.append(mesh.area_faces.min());tris+=len(mesh.faces)
    worst=max(worst,(abs(mesh.volume*1e9/float(keys[name]['V_mm3'])-1),name))
    mesh.visual=tr.visual.TextureVisuals(material=tr.visual.material.PBRMaterial(baseColorFactor=color,roughnessFactor=.64,metallicFactor=.12,doubleSided=True))
    group=keys[name]['modul']
    if group not in scene.graph.nodes:scene.graph.update(frame_to=group,frame_from='world',matrix=np.eye(4))
    scene.add_geometry(mesh,geom_name=name,node_name=name,parent_node_name=group)
print('mesh',tris,'non volume',len(issues),issues[:12],worst,min(areas));assert min(areas)>0 and not issues and worst[0]<.005
out=D/f'C380-I2R{suffix}.glb';out.write_bytes(tr.exchange.gltf.export_glb(scene,include_normals=False))
re=tr.load_scene(out,process=False);assert len(re.geometry)==len(keys) and set(re.graph.nodes_geometry)==set(keys)
bb=meta["limite"]
assert np.max(abs(re.bounds-np.array([[bb[0],bb[2],-bb[4]],[bb[3],bb[5],-bb[1]]])/1000))<.00001
report={'sha_step':sha(s),'sha_glb':sha(out),'format_baza':w,'triunghiuri':tris,'piese':len(keys),'fara_volum_mesh':issues,'eroare_max_rel_volum':worst,'limite_m':re.bounds.tolist()}
(D/f'GLB{suffix}.json').write_text(json.dumps(report,indent=2)+'\n');print(out.stat().st_size,flush=True)

