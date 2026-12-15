"""Export an assembly as STEP faceted solids in mm and verify the round trip."""

import argparse
from datetime import datetime
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unicodedata

import numpy as np
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer

from asambleaza import MOD, sources
from r16_drive_audit import run, solids


def triangles_of(manifold):
    mesh = manifold.simplify(.001).to_mesh64()
    points = mesh.vert_properties[:, :3]
    triangles = mesh.tri_verts
    representatives = np.arange(len(points))
    representatives[np.asarray(mesh.merge_from_vert,dtype=int)] = mesh.merge_to_vert
    tail = triangles.ravel()
    head = np.roll(triangles,1,axis=1).ravel()
    small = np.linalg.norm(points[tail]-points[head],axis=1)<.000001
    for a,b in zip(tail[small],head[small]):
        while a!=representatives[a]:
            a=representatives[a]
        while b!=representatives[b]:
            b=representatives[b]
        representatives[max(a,b)]=min(a,b)
    while np.any(representatives!=representatives[representatives]):
        representatives=representatives[representatives]
    valid = representatives[triangles]
    return points,valid[(valid[:,0]!=valid[:,1])&(valid[:,1]!=valid[:,2])&(valid[:,0]!=valid[:,2])]


def refs(items):
    return ",".join(f"#{n}" for n in items)


class Step:
    def __init__(self, stream, name, rev):
        self.rev=rev
        self.stream = stream
        self.index = 19
        self.name = name
        stream.write(f"""ISO-10303-21;
HEADER;
FILE_DESCRIPTION(('STEP faceted assembly'),'2;1');
FILE_NAME('{name}','{datetime.now().astimezone().isoformat(timespec="seconds")}',(''),(''),'','Pliator {self.rev}','');
FILE_SCHEMA(('AUTOMOTIVE_DESIGN'));
ENDSEC;
DATA;
#1=APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,#2);
#2=APPLICATION_CONTEXT('core data for automotive mechanical design processes');
#3=SHAPE_DEFINITION_REPRESENTATION(#4,#10);
#4=PRODUCT_DEFINITION_SHAPE('','',#5);
#5=PRODUCT_DEFINITION('design','',#6,#9);
#6=PRODUCT_DEFINITION_FORMATION('','',#7);
#7=PRODUCT('Pliator {self.rev}','Pliator {self.rev}','',(#8));
#8=PRODUCT_CONTEXT('',#2,'mechanical');
#9=PRODUCT_DEFINITION_CONTEXT('part definition',#2,'design');
#11=AXIS2_PLACEMENT_3D('',#13,#14,#15);
#12=(GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT((#16)) GLOBAL_UNIT_ASSIGNED_CONTEXT((#17,#18,#19)) REPRESENTATION_CONTEXT('millimetres','3D'));
#13=CARTESIAN_POINT('',(0.,0.,0.));
#14=DIRECTION('',(0.,0.,1.));
#15=DIRECTION('',(1.,0.,0.));
#16=UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-07),#17,'distance_accuracy_value','');
#17=(LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT(.MILLI.,.METRE.));
#18=(NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.));
#19=(NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT());
""")

    def entity(self, value):
        self.index += 1
        self.stream.write(f"#{self.index}={value};\n")
        return self.index

    def solid(self, manifold, name):
        positions, triangles = triangles_of(manifold)
        if not len(triangles):
            if abs(manifold.volume()) > 1e-5:
                raise ValueError(f"Simplificarea a eliminat volum în {name}")
            return None
        vertices = {i:self.entity("CARTESIAN_POINT('',("+",".join(f"{p:.7f}" for p in positions[i])+"))")
                    for i in np.unique(triangles.ravel())}
        faces = []
        pa,pb,pc = positions[triangles].transpose(1,0,2)
        tangents=pb-pa
        tangents /= np.linalg.norm(tangents,axis=1)[:,None]
        normals=np.cross(tangents,pc-pa)
        normals /= np.linalg.norm(normals,axis=1)[:,None]
        if not (np.isfinite(tangents).all() and np.isfinite(normals).all()):
            raise ValueError(f"Triunghi degenerat în {name}")
        for triangle, tangent, normal in zip(triangles,tangents,normals):
            ids = [vertices[i] for i in triangle]
            loop = self.entity(f"POLY_LOOP('',({refs(ids)}))")
            bounds = self.entity(f"FACE_OUTER_BOUND('',#{loop},.T.)")
            z_axis = self.direction(normal)
            x_axis = self.direction(tangent)
            placement = self.entity(f"AXIS2_PLACEMENT_3D('',#{ids[0]},#{z_axis},#{x_axis})")
            plane = self.entity(f"PLANE('',#{placement})")
            faces.append(self.entity(f"FACE_SURFACE('',(#{bounds}),#{plane},.T.)"))
        shell = self.entity(f"CLOSED_SHELL('',({refs(faces)}))")
        ascii_name = unicodedata.normalize("NFKD",name).encode("ascii","ignore").decode("ascii").replace("'","''")
        return self.entity(f"FACETED_BREP('{ascii_name}',#{shell})")

    def direction(self, direction):
        coords = ",".join(f"{p:.10f}" for p in direction)
        return self.entity(f"DIRECTION('',({coords}))")

    def close(self, solids_ids):
        self.stream.write(f"#10=FACETED_BREP_SHAPE_REPRESENTATION('Pliator {self.rev}',(#11,{refs(solids_ids)}),#12);\n")
        self.stream.write("ENDSEC;\nEND-ISO-10303-21;\n")


def inspect(output):
    reader = STEPControl_Reader()
    if reader.ReadFile(str(output)) != IFSelect_RetDone or not reader.TransferRoots():
        raise RuntimeError("Reimport STEP eșuat")
    restored = reader.OneShape()
    solids_iter = TopExp_Explorer(restored,TopAbs_SOLID)
    total, volume = 0, 0
    while solids_iter.More():
        props = GProp_GProps()
        BRepGProp.VolumeProperties_s(solids_iter.Current(),props)
        if props.Mass() <= 0:
            raise ValueError(f"Solid STEP cu volum nevalid, poziția {total+1}")
        volume += props.Mass()
        total += 1
        solids_iter.Next()
    return total,volume


def export(output, state, reimport=True, *, groups=None, revision=None):
    partial = output.with_suffix(".partial.step")
    count_and_group, reference_volume, ids = {}, 0, []
    with partial.open("w",encoding="ascii",newline="\n",buffering=1024*1024) as stream:
        writer = Step(stream,output.name,revision or ("R37" if state.get("lf37") else "R36"))
        with TemporaryDirectory(prefix="pliator-step-") as directory:
            for index,(name,(_,source,spec)) in enumerate((groups if groups is not None else sources(state,single_cylinder=True,coaxial=True)).items()):
                csg = Path(directory)/f"{index}.csg"
                run(MOD/source,csg,spec)
                parts = [piece for solid,_,_ in solids(csg) for piece in solid.decompose()]
                before=len(ids)
                for i,part in enumerate(parts,1):
                    ident=writer.solid(part,f"{name} {i}")
                    if ident is None:
                        continue
                    ids.append(ident)
                    reference_volume += part.volume()
                count_and_group[name] = len(ids)-before
                print(name,len(parts),flush=True)
        writer.close(ids)
    if reimport:
        total,volume = inspect(partial)
        if total!=len(ids) or not math.isclose(volume,reference_volume,rel_tol=2e-5):
            raise RuntimeError(f"Reimport: {total}/{len(ids)} solide, {volume}/{reference_volume} mm³")
    else:
        total=0
        volume=None
        with partial.open("rb") as f:
            for line in f:
                if b"=FACETED_BREP(" in line: total+=1
        if total!=len(ids) or not line.startswith(b"END-ISO-10303-21"):
            raise ValueError("Fișier STEP incomplet")
    partial.replace(output)
    audit = {"stare":state,"tip":"STEP cu solide fațetate","unitate":"mm","solide":total,
             "solide_pe_subansamblu":count_and_group,"volum_sursa_mm3":reference_volume,"volum_reimport_mm3":volume}
    output.with_suffix(".json").write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(total,"solide reimportate și verificate" if reimport else "solide în fișier, fără reimport integral",flush=True)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audit",type=Path)
    parser.add_argument("destinatie",type=Path)
    parser.add_argument("--pozitie",default="Maini")
    parser.add_argument("--fara-reimport",action="store_true",help="Numără corpurile fără a încărca ansamblul mare în memorie.")
    args = parser.parse_args()
    data = json.loads(args.audit.read_text(encoding="utf-8"))[args.pozitie]
    if data.get("revizie") not in ("R36","R37"): raise ValueError("Este necesar un audit R36 sau R37")
    if data["interferente"]:
        raise SystemExit("Poziția de export are interferențe")
    export(args.destinatie.resolve(),data["setari"],not args.fara_reimport)
