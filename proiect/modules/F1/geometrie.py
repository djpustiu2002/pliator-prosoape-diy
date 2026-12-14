"""Section nominal dimensions and belt generation for F1, millimetres."""

import json
import itertools
from math import atan2, cos, hypot, pi, sin, sqrt
from pathlib import Path

from shapely.affinity import rotate, translate
from shapely.geometry import Polygon, box


ROOT = Path(__file__).resolve().parent
SCALE = 1286 / 843
THICKNESS = 1.4
SHIFT = (-12, 0, 16)
B_ACTIVE_EXTENSION = 170.0

# Nominal contours traced from Jensen US5540647A, Fig. 5. Diameters 58/55
# are project machining dimensions. Repeated signs encode opposite wrapping.
TRACE = {
    "19": ((496,193,29),(659,208,29),(678,410,29),(579,223,-27.5),(524,249,27.5)),
    "20": ((722,217,29),(1258,191,29),(772,243,-29),(837,250,29),(740,414,29)),
    "21": ((514,133,29),(624,157,29)),
    "22": ((758,169,27.5),(1160,149,27.5),(899,165,27.5)),
}

# Integer lateral coordinates, with 1-mm end clearance to the drum shell.
X_BELTS_LOWER = (472, 566, 660, 754, 848)
X_BELTS_UPPER = (482, 576, 670, 764, 858)
TENSION = {"19":(4,0,-1),"20":(3,1,0),"21":(0,-1,0),"22":(0,-1,0)}
TENSION_HALF_TRAVEL = 12


def axes(name, offset=0):
    centres = [(2838+(y-690.5)*SCALE+offset,929+(189-z)*SCALE,r)
               for y,z,r in TRACE[name]]
    if name == "20":
        y_in, z_in, _ = centres[0]
        y_drive, z_drive, radius = centres[1]
        dy, dz = y_drive-y_in, z_drive-z_in
        factor = B_ACTIVE_EXTENSION / hypot(dy, dz)
        centres[1] = (y_drive+dy*factor, z_drive+dz*factor, radius)
    return centres


def tangent(a,b):
    y,z,r = a
    dy,dz = b[0]-y,b[1]-z
    d = hypot(dy,dz)
    if d <= abs(r-b[2]):
        raise ValueError(f"No tangent from {a} to {b}")
    delta = (r-b[2])/d
    h = sqrt(1-delta**2)
    ny,nz = (dy*delta-dz*h)/d,(dz*delta+dy*h)/d
    return (y+r*ny,z+r*nz),(b[0]+b[2]*ny,b[1]+b[2]*nz)


def loop(pts):
    links = [tangent(a,b) for a,b in zip(pts,pts[1:]+pts[:1])]
    outline, rotation = [], []
    length = 0.
    for i, (y,z,r) in enumerate(pts):
        begin = links[i-1][1]
        end,nxt = links[i]
        a = atan2(begin[1]-z,begin[0]-y)
        b = atan2(end[1]-z,end[0]-y)
        arc = -((a-b)%(2*pi)) if r>0 else (b-a)%(2*pi)
        rotation.append(arc*180/pi)
        outline.extend((y+abs(r)*cos(a+arc*t/64),z+abs(r)*sin(a+arc*t/64))
                       for t in range(65))
        length += hypot(nxt[0]-end[0],nxt[1]-end[1])+abs(r*arc)
    return outline,length,rotation


def contour(pts,offset):
    # 0.02 mm modelling clearance compensates for tessellated roller arcs.
    return loop([(y,z,r+offset+.02-(THICKNESS+.04 if r<0 else 0)) for y,z,r in pts])


def adjusted_axes(name, shift=0, tension=0):
    pts=axes(name,shift)
    i,dy,dz=TENSION[name]
    y,z,r=pts[i]
    pts[i]=(y+dy*tension,z+dz*tension,r)
    return pts


def band(name, offset=0, tension=0):
    pts=adjusted_axes(name,offset,tension)
    body = Polygon(contour(pts,THICKNESS)[0],[contour(pts,0)[0]])
    if not body.is_valid:
        raise ValueError(f"Invalid contour {name}")
    return body


def blade_position(shift, swing):
    angle=swing*pi/180
    return 3232.8+shift/2-400*cos(angle),972+400*sin(angle)


def transport_tangent(name, shift=0):
    a,b,*_=[(y,z,r+THICKNESS+.02) for y,z,r in adjusted_axes(name,shift)]
    return tangent(a,b)


def head_shapes(shift, swing):
    y,z=blade_position(shift,swing)
    parts={
        "limba":Polygon(((-.6,-20),(.6,-20),(1.5,-19.1),(1.5,42),
                         (4.5,45),(13.5,45),(13.5,48),(4.5,48),(-1.5,42),(-1.5,-19.1))),
        "portlama":box(-15,48,15,78),
    }
    return {name:translate(rotate(shape,-swing,origin=(0,0)),y,z) for name,shape in parts.items()}


def inspect():
    rows = []
    for shift in range(SHIFT[0],SHIFT[-1]+1):
        names=list(TRACE)
        bodies = {k:band(k,shift if k in ("20","22") else 0) for k in names}
        min_belt_gap = min(bodies[a].distance(bodies[b]) for i,a in enumerate(names) for b in names[i+1:])
        if min_belt_gap <= 0:
            raise ValueError(f"Intersecting belt routes at {shift}")
        clear={"limba":float("inf"),"portlama":float("inf")}
        a=transport_tangent("19")[-1]
        b=transport_tangent("20",shift)[0]
        for step in range(-40,41):
            swing=step/4
            for name,section in head_shapes(shift,swing).items():
                gap=min(shape.distance(section) for shape in bodies.values())
                if gap<=0:
                    raise ValueError((shift,swing,name,gap))
                clear[name]=min(clear[name],gap)
        beam_feed_gap=min(
            z-(a[1]+(y-a[0])*(b[1]-a[1])/(b[0]-a[0]))
            for y,z in head_shapes(shift,-10)["portlama"].exterior.coords
        )
        throat = min(bodies["19"].distance(bodies["20"]),1e6)
        rows.append({"B_mm":shift,"rost_minim_19_20_mm":throat,
                     "rost_any_belts_mm":min_belt_gap,"lama_banda_min_mm":clear["limba"],
                     "portlama_banda_min_mm":clear["portlama"],
                     "portlama_peste_traseul_orizontal_mm":beam_feed_gap,
                     "intre_tangente_alimentare_Y_mm":b[0]-a[0]})
    return rows


def inspect_tension():
    names=list(TENSION)
    cases=0
    clearances={a+"/"+b:float("inf") for a,b in itertools.combinations(names,2)}
    settings = (-TENSION_HALF_TRAVEL, 0, TENSION_HALF_TRAVEL)
    for offset in SHIFT:
        sections = {(n,t):band(n,offset if n in ("20","22") else 0,t)
                    for n,t in itertools.product(names,settings)}
        for values in itertools.product(settings,repeat=len(names)):
            belts={n:sections[n,t] for n,t in zip(names,values)}
            for a,b in itertools.combinations(names,2):
                clearance=belts[a].distance(belts[b])
                assert clearance>0,(a,b,offset,values)
                key=a+"/"+b
                clearances[key]=min(clearances[key],clearance)
            cases+=1
    bounds = {}
    for name in TENSION:
        ls=[]
        for t in (0,*settings[::2]):
            pts=adjusted_axes(name,0,t)
            ls.append(loop([(y,z,r+(.7 if r>0 else -.7)) for y,z,r in pts])[1])
        bounds[name]={"cursă_mm":2*TENSION_HALF_TRAVEL,"L_neutra_nominal_min_max_mm":ls}
    return {"combinatii":cases,"joc_min_mm":clearances,"lungimi":bounds}


def main():
    report={"schema":"US5540647A fig. 5, engineering reconstruction",
            "scale_mm_px":SCALE,"design_datum":[700,2838,929],"shift_mm":list(SHIFT),
            "diametre_finite_mm":[55,58],"data":{}}
    scad = ["// Generated by geometrie.py. Units mm."]
    for name in TRACE:
        pts=axes(name)
        outer,_,_=contour(pts,THICKNESS)
        inner,_,_=contour(pts,0)
        _,length,arcs=loop([(y,z,r+(.7 if r>0 else -.7)) for y,z,r in pts])
        report["data"][name]={"axes_YZ_signed_r_mm":pts,"L_neutra_mm":length,"arce_grade":arcs}
        for key,data in (("AX",pts),("OUT",outer),("IN",inner)):
            scad.append(f"{key}{name}={json.dumps(data,separators=(',',':'))};")
    report["motion"]=inspect()
    report["tension"]=inspect_tension()
    (ROOT/"Audit_geometric.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    (ROOT/"trasee.scad").write_text("\n".join(scad)+"\n",encoding="utf-8")
    for row in report["motion"]:
        if row["B_mm"] in SHIFT:
            print(row)


if __name__=="__main__":
    main()
