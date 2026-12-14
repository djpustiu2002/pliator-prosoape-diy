"""Rebuild workshop profiles in DXF mm and verify their STEP solids."""

import argparse
import json
import math
from pathlib import Path

import ezdxf
import numpy as np
from shapely.geometry import Polygon

from OCP.BRep import BRep_Builder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.BRepBuilderAPI import (BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeFace,
                               BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeWire)
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.BRepPrimAPI import (BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakeCone,
                            BRepPrimAPI_MakePrism)
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_AsIs, STEPControl_Reader, STEPControl_Writer
from OCP.TopoDS import TopoDS, TopoDS_Compound
from OCP.gp import gp_Ax2, gp_Circ, gp_Dir, gp_Pnt, gp_Vec


ROOT = Path(__file__).resolve().parents[1]
WORKSHOP = ROOT / "Atelier"
DEST = WORKSHOP


def scad_array(path, name):
    """Read an array exported as a single JSON-compatible SCAD assignment."""
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        variable, _, value = line.partition("=")
        if variable.strip() == name:
            return json.loads(value.split(";", 1)[0])
    raise ValueError(f"{path.name}: lipsește {name}")


def points_on_circle(center, radius, count=360):
    a = np.linspace(0, 2*np.pi, count, endpoint=False)
    return [tuple(p) for p in (radius*np.column_stack((np.cos(a), np.sin(a)))+center)]


def as_circle(points):
    if len(points)<20:
        return None
    data=np.asarray(points)
    mean=data.mean(axis=0)
    xy=data-mean
    i,j,r2=np.linalg.lstsq(np.column_stack((2*xy,np.ones(len(xy)))),
                           np.sum(xy**2,axis=1),rcond=None)[0]
    center=mean+[i,j]
    radius=float(np.sqrt(r2+i*i+j*j))
    max_error=max(abs(np.linalg.norm(data-center,axis=1)-radius))
    angles=np.sort(np.arctan2(*(data-center).T))
    max_gap=max(np.diff([*angles,angles[0]+2*np.pi]))
    if max_error>.012 or max_gap>2.5/len(points)*np.pi:
        return None
    return tuple(center),radius


def source_loops(path):
    entities=ezdxf.readfile(path).modelspace()
    graph={}
    remaining=set()
    loops=[]
    for entity in entities:
        kind=entity.dxftype()
        if kind=="LINE":
            a,b=((round(point.x,6),round(point.y,6)) for point in (entity.dxf.start,entity.dxf.end))
            edge=tuple(sorted((a,b)))
            if a==b or edge in remaining:
                raise ValueError(f"{path.name}: segment degenerat ori suprapus {edge}")
            remaining.add(edge)
            graph.setdefault(a,[]).append(b)
            graph.setdefault(b,[]).append(a)
        elif kind=="CIRCLE":
            p=entity.dxf.center
            circle=((p.x,p.y),entity.dxf.radius)
            loops.append((points_on_circle(*circle),circle))
        elif kind in ("LWPOLYLINE","POLYLINE"):
            if kind=="LWPOLYLINE":
                assert entity.closed and all(b==0 for x,y,b in entity.get_points("xyb")), path
                p=[tuple(x) for x in entity.get_points("xy")]
            else:
                assert entity.is_closed, path
                p=[(x.x,x.y) for x in entity.points()]
            loops.append((p,as_circle(p)))
        else:
            raise ValueError(f"{path.name}: tip nesuportat {kind}")
    if any(len(adj)!=2 for adj in graph.values()):
        raise ValueError(f"{path.name}: contururi deschise")
    while remaining:
        start,current=min(remaining)
        last=start
        outline=[start]
        remaining.remove(tuple(sorted((start,current))))
        while current!=start:
            outline.append(current)
            new=next(p for p in graph[current] if p!=last)
            remaining.remove(tuple(sorted((new,current))))
            last,current=current,new
        loops.append((outline,as_circle(outline)))
    if not loops:
        raise ValueError(f"{path.name}: fără contururi")
    return loops


def wire(points,circle,clockwise=False):
    if circle:
        (x,y),radius=circle
        cur=gp_Circ(gp_Ax2(gp_Pnt(x,y,0),gp_Dir(0,0,1)),radius)
        outline=BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(cur).Edge()).Wire()
        return TopoDS.Wire_s(outline.Reversed()) if clockwise else outline
    poly=BRepBuilderAPI_MakePolygon()
    ordered=points if Polygon(points).exterior.is_ccw!=clockwise else points[::-1]
    for x,y in ordered:
        poly.Add(gp_Pnt(x,y,0))
    poly.Close()
    return poly.Wire()


def volume(shape):
    props=GProp_GProps()
    BRepGProp.VolumeProperties_s(shape,props)
    return props.Mass()


def verify_step(shape,path):
    assert BRepCheck_Analyzer(shape).IsValid(), path
    writer=STEPControl_Writer()
    assert writer.Transfer(shape,STEPControl_AsIs)==IFSelect_RetDone, path
    assert writer.Write(str(path))==IFSelect_RetDone, path
    reader=STEPControl_Reader()
    assert reader.ReadFile(str(path))==IFSelect_RetDone and reader.TransferRoots(), path
    copy=reader.OneShape()
    a=volume(shape)
    assert a>0 and BRepCheck_Analyzer(copy).IsValid() and abs(volume(copy)-a)<max(.01,a*1e-6), path
    return round(a,4)


def sheet(spec):
    code=spec["id"]
    loops=source_loops(ROOT/spec["source"])
    outlines=[Polygon(points) for points,_ in loops]
    assert all(p.is_valid and p.area>0 for p in outlines), code
    extent=np.asarray([polygon.bounds for polygon in outlines])
    origin=extent[:,:2].min(axis=0)
    span=extent[:,2:].max(axis=0)-origin
    loops=[
        ([tuple(point) for point in (np.asarray(points)-origin)],
         (tuple(np.asarray(circle[0])-origin),circle[1]) if circle else None)
        for points,circle in loops
    ]
    for i,p in enumerate(outlines):
        assert all(not p.boundary.intersects(q.boundary) for q in outlines[i+1:]), code
    parents=[]
    for i,polygon in enumerate(outlines):
        choices=[j for j,q in enumerate(outlines) if j!=i and q.contains(polygon)]
        parents.append(min(choices,key=lambda j:outlines[j].area) if choices else None)
    d=ezdxf.new("R2013",units=ezdxf.units.MM)
    d.header["$MEASUREMENT"]=1
    model=d.modelspace()
    compound=TopoDS_Compound()
    builder=BRep_Builder()
    builder.MakeCompound(compound)
    for i,(points,circle) in enumerate(loops):
        if circle:
            model.add_circle(*circle)
        else:
            model.add_lwpolyline(points,close=True)
        if parents[i] is not None:
            continue
        face=BRepBuilderAPI_MakeFace(wire(points,circle))
        for j,parent in enumerate(parents):
            if parent==i:
                face.Add(wire(*loops[j],clockwise=True))
        assert face.IsDone(), code
        solid=BRepPrimAPI_MakePrism(face.Face(),gp_Vec(0,0,spec["t"])).Shape()
        builder.Add(compound,solid)
    dxf=DEST/"DXF"/f"{code}.dxf"
    d.saveas(dxf)
    reread=ezdxf.readfile(dxf)
    assert reread.units==ezdxf.units.MM and len(reread.modelspace())==len(loops) and not reread.audit().errors
    step=DEST/"STEP"/f"{code}.step"
    mass=verify_step(compound,step)
    return {**spec,"contururi":len(loops),"cercuri":sum(bool(c) for _,c in loops),
            "origine_originala_xy_mm":[round(float(v),4) for v in origin],
            "gabarit_xy_mm":[round(float(v),4) for v in span],
            "volum_mm3":mass,"dxf":dxf.name,"step":step.name}


def cut_cylinder(od,id,length):
    blank=BRepPrimAPI_MakeCylinder(od/2,length).Shape()
    if id<=0:
        return blank
    core=BRepPrimAPI_MakeCylinder(id/2,length).Shape()
    return BRepAlgoAPI_Cut(blank,core).Shape()


def turned_pivot35():
    def cylinder(diameter, z, length):
        axis = gp_Ax2(gp_Pnt(0, 0, z), gp_Dir(0, 0, 1))
        return BRepPrimAPI_MakeCylinder(axis, diameter / 2, length).Shape()

    shaft = BRepAlgoAPI_Fuse(cylinder(20, 0, 101), cylinder(25, 101, 710)).Shape()
    shaft = BRepAlgoAPI_Fuse(shaft, cylinder(20, 811, 52)).Shape()
    key = BRepPrimAPI_MakeBox(gp_Pnt(6.5, -3.02, 7), 6.6, 6.04, 82).Shape()
    shaft = BRepAlgoAPI_Cut(shaft, key).Shape()
    shaft = BRepAlgoAPI_Cut(shaft, cylinder(6.8, 0, 18)).Shape()
    parts = [{
        "id": "T35-AX-R27", "material": "C45", "L": 863, "cantitate": 1,
        "diametre_lungimi_axiale_mm": [[20, 101], [25, 710], [20, 52]],
        "canal_pana_mm": [6.04, 3.5, 82],
        "gaura_axiala": "Ø6,8 × 18 pilot M8 la capătul de antrenare",
        "volum_mm3": verify_step(shaft, DEST / "STEP/T35-AX-R27.step"),
        "statut": "R27 prototip; verifică ajustajele, reținerea și sarcina"
    }]
    for length in (3, 11, 15):
        code = f"T35-DIST-{length}"
        shape = cut_cylinder(29, 20.1, length)
        parts.append({"id": code, "D_ext": 29, "D_int": 20.1, "L": length, "cantitate": 1,
                      "material": "C45", "statut": "R27 prototip",
                      "volum_mm3": verify_step(shape, DEST / "STEP" / f"{code}.step")})
    return parts


def turned_presser_spacers(coaxial=False):
    specs = (
        ("F1-DIST-NMRV-L32", 15, 8.5, 32, 4, "C45", "F1"),
        ("F1-BUCSA-PRESOR", 8.85, 8.1, 8.3, 18, "oțel de precizie", "F1"),
    )
    if coaxial:
        specs += (
            ("F1-MANSON-PRESOR", 10, 8.9, 7.8, 18, "POM-C", "F1"),
            ("F1-DIST-TRANSFER-L26", 12, 6.6, 26, 8, "C45", "F1"),
            ("F1-P16-DIST-L3", 14, 10.1, 3, 1, "C45", "F1"),
            ("F1-P16-DIST-L6", 14, 10.1, 6, 1, "C45", "F1"),
            # Two idlers, each sliding on two sleeves per cheek.
            ("F2-INTINZATOR-BUCSA", 10, 8.18, 7.4, 8, "oțel de precizie", "F2"),
            ("F2-INTINZATOR-MANSON", 12, 10.1, 5, 8, "POM-C", "F2"),
            ("F2-INTINZATOR-SAIBA", 19, 10.1, 1, 16, "POM-C", "F2"),
            ("F2-OPRITOR-BUCSA", 7, 6.06, 10.4, 4, "oțel de precizie", "F2"),
            ("F2-OPRITOR-MANSON", 8.35, 7.05, 10.2, 4, "POM-C", "F2"),
            ("F2-JET40-INEL", 18, 12, 11, 2, "S235JR", "F2"),
            ("LF-DIST-NMRV-L12", 18, 8.5, 12, 4, "C45", "LF"),
            ("F2-JET40-DIST", 16, 8.4, 2.5, 4, "S235JR", "F2"),
        )
    else:
        specs += (("F2-P32-DIST-BRAT", 12, 6.6, 10, 4, "C45", "F2"),)
    parts = [{
        "id": code, "D_ext": od, "D_int": bore, "L": length, "cantitate": qty,
        "material": material, "modul": module, "statut": "prototip",
        "volum_mm3": verify_step(cut_cylinder(od, bore, length), DEST/"STEP"/f"{code}.step"),
    } for code, od, bore, length, qty, material, module in specs]
    if coaxial:
        # Two tapped spacers on each of the eight support brackets.
        code = "F2-DIST-OBRAZ-M8"
        parts.append({
            "id": code, "D_ext": 16, "D_int": 6.75, "L": 16, "cantitate": 16,
            "material": "S235JR", "modul": "F2", "filet": "M8",
            "statut": "R35 prototip",
            "observatii": "Sudează câte două distanțiere pe fiecare suport. Ø6,75 reprezintă "
                          "anvelopa filetului interior în CAD. Alege pilotul după tarodul M8.",
            "volum_mm3": verify_step(cut_cylinder(16, 6.75, 16), DEST/"STEP"/f"{code}.step"),
        })
    return parts


def turned_profile(code, steps, quantity, flats=(), key=False, status="R34 prototip"):
    """Build the coaxial profile directly from axial shop dimensions."""
    origin = steps[0][0]
    solid = None
    for start, end, outer, inner in steps:
        z = start - origin
        axis = gp_Ax2(gp_Pnt(0, 0, z), gp_Dir(0, 0, 1))
        segment = BRepPrimAPI_MakeCylinder(axis, outer / 2, end - start).Shape()
        if inner:
            segment = BRepAlgoAPI_Cut(
                segment, BRepPrimAPI_MakeCylinder(axis, inner / 2, end - start).Shape()).Shape()
        solid = segment if solid is None else BRepAlgoAPI_Fuse(solid, segment).Shape()
    for start, end in flats:
        length = end - start
        z = start - origin
        for y in (8.6, -20.6):
            solid = BRepAlgoAPI_Cut(
                solid, BRepPrimAPI_MakeBox(gp_Pnt(-15, y, z), 30, 12, length).Shape()).Shape()
    if key:
        # Ø18 end, with 6 mm keyway at the same axial datum as CAD.
        pocket = BRepPrimAPI_MakeBox(gp_Pnt(-3, 5.5, 7), 6, 5, 50).Shape()
        solid = BRepAlgoAPI_Cut(solid, pocket).Shape()
    return {
        "id": code, "material": "C45", "cantitate": quantity,
        "profil_X_mm_start_sfarsit_D_ext_D_int": steps,
        "muchiile_plane_la_17_2_mm": flats,
        "volum_mm3": verify_step(solid, DEST/"STEP"/f"{code}.step"),
        "statut": status,
    }


def grooved_shaft(start, end, grooves, extensions=(), shoulders=()):
    features = [(x, x+1.3, 19) for x in grooves] + list(extensions) + list(shoulders)
    points = sorted({start, end, *(value for a,b,_ in features for value in (a,b))})
    return [(lo, hi, next((d for a,b,d in features if a <= (lo+hi)/2 < b), 20), 0)
            for lo,hi in zip(points, points[1:])]


def presser_housings():
    parts = []
    profiles = ROOT/"modules/Presoare"
    for label, flat, face, bearing, maximum, quantity in (
            ("FIX",False,461,462.2,479.9,4), ("31-2",True,461,462.2,479.9,1),
            ("COMP",False,461.2,462.2,479.9,2), ("31-5",False,456,459,479.7,1),
            ("32-1",False,456,457.5,479.7,1)):
        name = "Presor_FLG31-FLAT_bara.dxf" if flat else "Presor_FLG_bara.dxf"
        loops = source_loops(profiles/name)
        outline = max(loops,key=lambda contour:Polygon(contour[0]).area)
        flange_face = BRepBuilderAPI_MakeFace(wire(*outline)).Face()
        for side, clearance in (("ST",0),("DR",.6)):
            seat = bearing-face-clearance
            groove = bearing-face+14+clearance
            depth = maximum-face if label in ("FIX","31-2","COMP") else min(maximum-face,groove+5.65)
            solid = BRepPrimAPI_MakePrism(flange_face,gp_Vec(0,0,depth)).Shape()
            for x, diameter, z, length in ((0,41,-.1,depth+.2),(0,47,seat,depth-seat+.1),
                                            (0,49.5,groove,1.85),(-36,5,-.1,depth+.2),
                                            (36,5,-.1,depth+.2)):
                axis = gp_Ax2(gp_Pnt(x,0,z),gp_Dir(0,0,1))
                tool = BRepPrimAPI_MakeCylinder(axis,diameter/2,length).Shape()
                solid = BRepAlgoAPI_Cut(solid,tool).Shape()
            code = f"F2-PORTLAGAR-{label}-{side}"
            v = verify_step(solid,DEST/"STEP"/f"{code}.step")
            parts.append({"id":code,"material":"S235JR","cantitate":quantity,"L":round(depth,3),
                          "alezaj_mm":[41,47],"scaun_start_mm":round(seat,3),
                          "canal_siguranta_mm":[49.5,round(groove,3),1.85],
                          "gauri_pilot_mm":[-36,36,5],"volum_mm3":v,
                          "statut":"prototip prelucrat, filet M6, scaun Ø47 H7"})
    return parts


def turned_r34():
    parts = []
    for code, shift, drive, quantity in (
            ("F1-AX-R34-INFERIOR",0,False,8), ("F1-AX-R34-PRESOR",8,False,5),
            ("F1-AX-R34-ANTRENAT",0,True,2)):
        left = [436.7+shift, 456+shift]
        grooves = left+[1400-x-1.3 for x in left]
        extension = [(315,409,18)] if drive else []
        section = grooved_shaft(315 if drive else 409,991,grooves,extensions=extension)
        parts.append(turned_profile(code,section,quantity,key=drive))

    for key,start,qty in (("FIX",462.2,14),("31",459,2),("32",457.5,2)):
        section = grooved_shaft(start-9,512,[start-3.3],shoulders=[(start+14,start+16,25.8)])
        parts.append(turned_profile(f"F2-FUS-{key}-R34",section,qty))
    for diameter,qty in ((55,4),(58,5)):
        code=f"F2-TUB-{diameter}-L396"
        shell=cut_cylinder(diameter,diameter-4,396)
        parts.append({"id":code,"material":"S235JR","D_ext":diameter,"D_int":diameter-4,"L":396,"cantitate":qty,
                      "volum_mm3":verify_step(shell,DEST/"STEP"/f"{code}.step"),
                      "statut":"prototip"})
    return parts + presser_housings()


def machined_transport_flanges():
    parts = []
    for code, length in (("T34-FUS-ROLA35",96),("T34-FUS-ROLA37",111)):
        shape = cut_cylinder(25,0,length)
        parts.append({"id":code,"material":"C45","D_ext":25,"L":length,"cantitate":2,
                      "volum_mm3":verify_step(shape,DEST/"STEP"/f"{code}.step"),
                      "statut":"semifabricat strunjit; confirmă ajustajul cu rulmentul"})
    src = ROOT/"modules/Transport34/T34_Portlagar_mobil_T22.dxf"
    contours = source_loops(src)
    outer = max(contours,key=lambda c:Polygon(c[0]).area)
    face = BRepBuilderAPI_MakeFace(wire(*outer)).Face()
    shape = BRepPrimAPI_MakePrism(face,gp_Vec(0,0,22)).Shape()
    for x, diameter, z, length in ((0,45,-.1,22.2),(0,52,-.1,19.75),(0,55,2.5,2.15),
                                    (-39,9,-.1,22.2),(39,9,-.1,22.2)):
        axis = gp_Ax2(gp_Pnt(x,0,z),gp_Dir(0,0,1))
        shape = BRepAlgoAPI_Cut(shape,BRepPrimAPI_MakeCylinder(axis,diameter/2,length).Shape()).Shape()
    code = "T34-PORTLAGAR-MOBILE-ALEZAT"
    parts.append({"id":code,"material":"S355JR","L":22,"cantitate":6,
                  "alezaj_mm":[52,19.65],"canal_siguranta_mm":[55,2.5,2.15],
                  "volum_mm3":verify_step(shape,DEST/"STEP"/f"{code}.step"),"statut":"prototip prelucrat"})
    return parts


def jet40():
    source = ROOT / "modules/Presoare/F2_Jeturi.scad"
    od = scad_array(source, "f2_jet_od")[1]
    bore = scad_array(source, "f2_jet_id")[1]
    angle = scad_array(source, "f2_jet_down_degrees")[1]
    theta = math.radians(angle)
    # STEP (x, y, z) corresponds to assembly (Y, Z, X - 390).
    direction = gp_Dir(-math.cos(theta), -math.sin(theta), 0)
    holes = list(range(502, 899, 22))
    tube = cut_cylinder(od, bore, 620)
    for x in holes:
        # Starting at the tube centre keeps the opposite wall intact.
        axis = gp_Ax2(gp_Pnt(0, 0, x-390), direction)
        tool = BRepPrimAPI_MakeCylinder(axis, .6, 10).Shape()
        tube = BRepAlgoAPI_Cut(tube, tool).Shape()
    code = "F2-JET40-TUB-L620"
    return {
        "id": code, "modul": "F2", "D_ext": od, "D_int": bore, "L": 620, "cantitate": 1,
        "gauri": {"numar": len(holes), "diametru_mm": 1.2, "pas_mm": 22,
                  "X_ansamblu_mm": holes, "unghi_sub_Y_negativ_grade": angle},
        "observatii": "Găurește un singur perete. Prima și ultima gaură sunt la 112 mm de capete.",
        "volum_mm3": verify_step(tube, DEST/"STEP"/f"{code}.step"),
        "statut": "R36 prototip, material și racorduri de confirmat",
    }


def turned_coaxial():
    parts = turned_presser_spacers(coaxial=True)
    parts.append(turned_profile(
        "F1-P16-BOLT-FRONTAL", [(339,342,16,0), (342,381.2,10,0),
                                (381.2,382.3,9.3,0), (382.3,384,10,0)], 1,
        status="R35 prototip, confirmă canalul după fișa inelului de reținere"))
    for code,drive,quantity in (("F1-AX-R35",False,13),("F1-AX-ANTRENAT-R35",True,2)):
        inline=grooved_shaft(315 if drive else 409,991,[],
                             extensions=[(315,409,18)] if drive else [])
        parts.append(turned_profile(code,inline,quantity,key=drive,status="R35 prototip"))
    for code,diameter,length,quantity,drive in (
            ("MO-AX-L1512",20,1512,3,False),("MO-AX-L1545",20,1545,1,True),
            ("LF-AX-L1088",20,1088,1,True),("LF-AX-L524",20,524,1,False),
            ("F2-FUS-R35",20,62,14,False),("F2-FUS-COMUN-R35",20,86,4,False),
            ("T34-FUS-FIX-R35",25,70,9,False),
            ("T34-FUS-ROLA35",25,96,2,False),("T34-FUS-ROLA37",25,111,2,False)):
        shaft=cut_cylinder(diameter,0,length)
        status = ("Semifabricat fără canal de pană. Confirmă poziția și dimensiunile după fulia aleasă."
                  if drive else "R35 prototip, finisare ajustaj după fișa portlagărului")
        parts.append({"id":code,"material":"C45","D_ext":diameter,"L":length,"cantitate":quantity,
                      "volum_mm3":verify_step(shaft,DEST/"STEP"/f"{code}.step"),
                      "statut":status})
    for family,diameter,quantity in (("MO",47,8),("LF",53,4),):
        code=f"{family}-DOP-{diameter}-T8"
        bore=20.04 if family=="LF" else 20
        cap=cut_cylinder(diameter,bore,8)
        parts.append({"id":code,"material":"S235JR","D_ext":diameter,"D_int":bore,"L":8,
                      "cantitate":quantity,"volum_mm3":verify_step(cap,DEST/"STEP"/f"{code}.step"),
                      "statut":"R35 prototip, ajustează după alezajul țevii"})
    for family,diameter,wall,length,quantity in (
            ("MO",51,2,1370,3),("MO",51,2,1295,1),
            ("LF",58,2.5,902,1),("LF",58,2.5,396,1),
            ("F1",58,3,458,8),("F1",55,3,458,2),("F1",58,3,444,2),("F1",55,3,444,3),
            ("F2",55,2,386,4),("F2",58,2,386,5)):
        code=f"{family}-TUB-{diameter}-L{length}"
        inner=diameter-2*wall
        tube=cut_cylinder(diameter,inner,length)
        parts.append({"id":code,"material":"S235JR","D_ext":diameter,"D_int":inner,"L":length,
                      "cantitate":quantity,"volum_mm3":verify_step(tube,DEST/"STEP"/f"{code}.step"),
                      "statut":"prototip"})
    # Six ramp idlers. Bearing seats aligned with LF_Rampe.scad.
    barrel = cut_cylinder(30,22,128)
    for z in (-1,121):
        axis=gp_Ax2(gp_Pnt(0,0,z),gp_Dir(0,0,1))
        barrel=BRepAlgoAPI_Cut(barrel,BRepPrimAPI_MakeCylinder(axis,12,8).Shape()).Shape()
    ref="LF-ROLA-RAMPA-D30-L128"
    v=verify_step(barrel,DEST/"STEP"/f"{ref}.step")
    assert abs(v-math.pi/4*((30**2-22**2)*128-14*(24**2-22**2))) < .01
    parts.append(dict(id=ref,material="S235JR",D_ext=30,D_int=22,L=128,cantitate=6,
                      volum_mm3=v,statut="R36 prototip",observatii="2 alezaje Ø24 adânci de 7 pentru 61802. De confirmat ajustajul și reținerea."))
    pin=turned_profile("LF-AX-RAMPA-L147p7",
        [(358.5,368,15,6.8),(368,370,22,6.8),(370,379.5,17.5,6.8),
         (379.5,382,17.5,0),(382,488.2,15,0),(488.2,506.2,15,5)],6,
        status="R36 prototip")
    pin.update(L=147.7,D_ext=22,observatii="M8 dinspre umăr, pilot Ø6,8×21. M6 din capătul liber, pilot Ø5×18. Verifică lungimea filetelor utile.")
    parts.append(pin)
    for ref,outer,bore in (("LF-BRIDA-D25",25,8.4),("LF-RETINERE-D17p5",17.5,6.6)):
        shape=cut_cylinder(outer,bore,4)
        if outer<20:
            axis=gp_Ax2(gp_Pnt(0,0,.55),gp_Dir(0,0,1))
            shape=BRepAlgoAPI_Cut(shape,BRepPrimAPI_MakeCone(axis,3.3,6.85,3.55).Shape()).Shape()
        parts.append(dict(id=ref,D_ext=outer,D_int=bore,L=4,cantitate=6,material="C45",
                          statut="R36 prototip",observatii="Înec Ø13,5 la 90°" if outer<20 else "Sub cap M8",
                          volum_mm3=verify_step(shape,DEST/"STEP"/f"{ref}.step")))
    parts.append(jet40())
    return parts


def turned(coaxial=True):
    outputs=[]
    raw=ROOT/"modules/Transport34/R31_Date_traseu34.scad"
    axial=scad_array(raw,"trasee")[0][1]
    for number,(_,_,radius) in enumerate(axial,1):
        d=2*abs(radius)
        for name,od,id,l,qty in (("TUB",d,d-5,458,1),("DOP",d-5,25,10,2)):
            code=f"R34-{number}-{name}"
            shape=cut_cylinder(od,id,l)
            v=verify_step(shape,DEST/"STEP"/f"{code}.step")
            outputs.append({"id":code,"D_ext":round(od,4),"D_int":round(id,4),"L":l,"cantitate":qty,
                            "volum_mm3":v,"statut":"prototip"})
    shaft=cut_cylinder(25,0,97)
    key=BRepPrimAPI_MakeBox(gp_Pnt(-4,8.5,4),8,5,22).Shape()
    shaft=BRepAlgoAPI_Cut(shaft,key).Shape()
    v=verify_step(shaft,DEST/"STEP/R34-1-FUS-CUPLAJ.step")
    outputs.append({"id":"R34-1-FUS-CUPLAJ","D_ext":25,"L":97,"cantitate":1,
                    "canal_pana_mm":[8,4,22],"volum_mm3":v,"statut":"prototip"})
    # 28 mm face for 24 mm drive tape. Plain turned diameters match CAD.
    for diameter,bore,module in ((50,19,"MO"),(150,20,"MO"),(50,18,"LF"),(56,20,"LF")):
        code=f"FUL-{diameter}-T28-{bore}"
        blank=cut_cylinder(diameter,bore,28)
        key=BRepPrimAPI_MakeBox(gp_Pnt(-3,0,-1),6,bore/2+2.8,30).Shape()
        shape=BRepAlgoAPI_Cut(blank,key).Shape()
        v=verify_step(shape,DEST/"STEP"/f"{code}.step")
        outputs.append({"id":code,"D_ext":diameter,"D_int":bore,"L":28,"cantitate":1,
                        "canal_butuc_latime_adancime_mm":[6,2.8],"volum_mm3":v,
                        "modul":module,"statut":"prototip; confirmă bombarea cu furnizorul curelei"})
    if coaxial:
        return outputs + turned_coaxial() + turned_pivot35()
    return outputs + turned_presser_spacers() + turned_r34() + turned_pivot35() + machined_transport_flanges()


def sheet_specs(coaxial=True):
    sources=[WORKSHOP/"Repere.json",*sorted((ROOT/"modules").glob("*/Repere.json"))]
    if coaxial:
        sources.append(ROOT/"modules/Presoare/Repere_R35.json")
    specs=[item for origin in sources for item in json.loads(origin.read_text(encoding="utf-8-sig"))]
    if coaxial:
        retired={"F2-P31-CHEEK","F2-P32-CHEEK","F2-P31-ARM","F2-P32-ARM",
                 "F2-FLANGE6204","F2-FLANGE31-FLAT","T34-PORTLAGAR-MOBILE",
                 "F2-JET39-SUP","TR35-PLACA-PNEU","TR35-BRAT","TR35-INDEX",
                 "PN32-CRANK","PN32-LUG","PN32-WALL"}
        specs=[item for item in specs if item["id"] not in retired]
        tie_flange=next(item for item in specs if item["id"]=="F2-TRAVERSA-FLANSA-T6")
        # Two crosspieces on 31, three on 32, a flange at each end.
        tie_flange.update(cantitate=2*(2+3), statut="R35 prototip")
    assert len({spec["id"] for spec in specs})==len(specs),"Cod reper duplicat"
    return specs


def main():
    global DEST
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--numai",nargs="+")
    parser.add_argument("--coaxial",action=argparse.BooleanOptionalAction,default=True,
                        help="Folosește configurația R36 cu pivoți coaxiali, activă implicit.")
    parser.add_argument("--destinatie",type=Path,default=WORKSHOP)
    args=parser.parse_args()
    DEST=args.destinatie.resolve()
    if not args.coaxial and DEST.is_relative_to(WORKSHOP.resolve()):
        parser.error("Pentru o variantă istorică specifică o destinație separată.")
    specs=sheet_specs(args.coaxial)
    if args.numai:
        unknown=set(args.numai)-{spec["id"] for spec in specs}
        if unknown:
            parser.error("Repere de tablă indisponibile în această configurație: "+", ".join(sorted(unknown)))
    for name in ("DXF","STEP"):
        (DEST/name).mkdir(parents=True,exist_ok=True)
    report=[]
    for spec in specs:
        if args.numai and spec["id"] not in args.numai:
            continue
        entry=sheet(spec)
        report.append(entry)
        print("Verificat",spec["id"],flush=True)
    if not args.numai:
        payload={"revizie":"R36" if args.coaxial else "R34","placi":report,"strunjire":turned(args.coaxial)}
        (DEST/"Control_1la1.json").write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
