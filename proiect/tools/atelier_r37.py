"""BOM de atelier R37. Păstrează fișierele comune din Atelier, regenerează numai diferențele LF."""
import csv
import json
import math
from types import SimpleNamespace
import debitare as d

# OCP 8 expune funcțiile statice fără sufixul din 7.8.
if not hasattr(d.TopoDS, "Wire_s"):
    d.TopoDS = SimpleNamespace(Wire_s=d.TopoDS.Wire)
if not hasattr(d.BRepGProp, "VolumeProperties_s"):
    d.BRepGProp = SimpleNamespace(VolumeProperties_s=d.BRepGProp.VolumeProperties)

ROOT = d.ROOT
OUT = ROOT / "R37" / "Atelier"
LF = ROOT / "modules" / "LF37"
SOURCES = LF / "Debitare"
STATE = "R37 studiu, blocat pentru fabricație"
RETIRED = {"LF-19","LF-20","LF-24","LF-ROLA-RAMPA-D30-L128","LF-AX-RAMPA-L147p7",
           "LF-BRIDA-D25","LF-RETINERE-D17p5"}
REPLACED = {"LF-02":"LF-02","LF-18":"LF-18","LF-23":"LF-23R","LF-25":"LF-25R",
            "LF-AX-L524":"LF-AX-L570","LF-TUB-58-L396":"LF-TUB-58-L458"}
PLATES = [
    ("LF-02",5,"S355",2,"Obraz întinzător. KFL004 întors spre exterior la −55°. Fante de 12 mm, reglaj de lucru −6…+1."),
    ("LF-18",3,"Inox 304",2,"Aripă desfășurată în oglindă, degajare R12 la ieșire. R interior 17, K 0,42 de probă. Verifică îndoirea și alunecarea."),
    ("LF-23R",4,"S355",2,"Șa posterioară 78×52 cu extensie. Confirmă prinderea cuplajului și capetele șuruburilor."),
    ("LF-25R",2,"Inox 304",2,"Glisieră sub retur X476…505 și oglindă. Debavurează. Joc nominal 2,2 mm față de returul întins."),
    ("LF-26",4,"CFRP UD propus",2,"Șablon drept înainte de deformare. Două Ø6,6. Înecările lipsesc în semifabricat. Verifică delaminarea și prinderea."),
    ("LF-27",4,"S355",2,"Șa anterioară, patru Ø5,5 pe 30×38. Confirmă patina HGW15CC."),
]
COS = math.cos(math.atan2(922.80182-898.71221,3005.64))


def description(code,family,count,material,note,**values):
    return dict(cod=code,familie=family,buc=count,material=material,solid=f"STEP/{code}.step",
                stare=STATE,observații=note,**values)


def blank(code, points, t, material, count, note):
    src = OUT / "Surse" / (code+".dxf")
    drawing = d.ezdxf.new("R2013",units=d.ezdxf.units.MM)
    drawing.modelspace().add_lwpolyline(points,close=True)
    drawing.saveas(src)
    return (code,t,material,count,note),src


def rect(w,h):
    return [(0,0),(w,0),(w,h),(0,h)]


def profiles():
    for item in PLATES:
        yield item,SOURCES/(item[0]+".dxf")
    yield blank("LF-28",rect(374,2926/COS),2.6,"Inox 304 propus",1,
                "Masă centrală X513…887, Y−508…2418. Planeitatea și fixarea sunt deschise.")
    for side,top in (("S",41),("D",44.5)):
        yield blank("LF-29-"+side,[(0,0),(20,0),(20,29),(60,29),(60,top),(0,top)],20,
                    "S355 propus",2,"Consolă decalată a patinei, propunere monobloc. Fixarea și racordurile interioare rămân de definit.")


def blocks():
    for code,od,bore,length,material,note in (
        ("LF-AX-L570",20,0,570,"C45","Ax posterior X415…985. Ajustajele și reținerea axială rămân de stabilit."),
        ("LF-TUB-58-L458",58,53,458,"S235JR","Tambur posterior X471…929, dopurile LF-DOP-53-T8 rămân comune. Verifică bătaia la montaj.")):
        yield description(code,"prelucrare",1,material,note,Dext_mm=od,Dint_mm=bore or "",L_mm=length),d.cut_cylinder(od,bore,length)
    box = d.BRepPrimAPI_MakeBox
    cut = lambda a,b: d.BRepAlgoAPI_Cut(a,b).Shape()
    for code,w,h,length,count,note in [
        ("LF-30",23,22,16.4,12,"Cale sub glisieră la șase traverse pe fiecare parte. Confirmă metoda de fixare."),
        ("LF-31",24,20,87,2,"Anvelopă tijă de legătură cu masa actuatorului posterior. Prinderi deschise.")]:
        yield description(code,"prelucrare",count,"S355 propus",note,gabarit_mm=f"{w} × {h}",L_mm=length),box(w,h,length).Shape()
    tube = cut(box(432,64,30).Shape(),box(d.gp_Pnt(-1,3,3),434,58,24).Shape())
    yield description("LF-32","profil",4,"S355 propus","Traversă sub șine. Secțiune ideală fără razele colțurilor.",
                      gabarit_mm="64 × 30",T_mm=3,L_mm=432),tube
    holder = box(54,72,32).Shape()
    for dy in (-25,27):
        axis = d.gp_Ax2(d.gp_Pnt(27,36+dy/COS,-1),d.gp_Dir(0,0,1))
        holder = cut(holder,d.BRepPrimAPI_MakeCylinder(axis,3.05,17).Shape())
    yield description("LF-33","prelucrare",2,"S355 propus","Portșablon. Două anvelope Ø6,1 adânci de 16 în CAD. Soluția de fixare M6 rămâne deschisă.",
                      gabarit_mm="54 × 72",L_mm=32),holder
    # Lonjeron, găuri pentru portal și cele două degajări de traverse.
    length = 3005.64/COS+110
    beam = cut(box(52,length,65).Shape(), box(d.gp_Pnt(3,-1,3),46,length+2,59).Shape())
    for y in (-290,1835):
        beam = cut(beam,box(d.gp_Pnt(36,(y+545)/COS+55-33,40),17,66,26).Shape())
    for x in (13,39):
        for dy in (-43,43):
            axis = d.gp_Ax2(d.gp_Pnt(x,143/COS+55+dy,61),d.gp_Dir(0,0,1))
            beam = cut(beam,d.BRepPrimAPI_MakeCylinder(axis,4.5,6).Shape())
    yield description("LF-34","profil",2,"S355 propus","Lonjeron pereche în oglindă. Degajări coborâte până la Z−84. Confirmă colțurile și rigiditatea.",
                      gabarit_mm="52 × 65",T_mm=3,L_mm=round(length,4)),beam


def main():
    if not __debug__:
        raise RuntimeError("Verificările STEP necesită Python fără -O")
    for folder in ("DXF","STEP","Surse"):
        (OUT/folder).mkdir(parents=True,exist_ok=True)
    d.DEST = OUT
    with (d.WORKSHOP/"BOM_R36.csv").open("r",encoding="utf-8-sig",newline="") as src:
        reader = csv.DictReader(src,delimiter=";")
        base = list(reader)
        fields = reader.fieldnames
    old = {r["cod"]:r for r in base}
    assert len(base)==len(old)==184 and RETIRED | set(REPLACED) <= old.keys()
    assert d.source_loops(SOURCES/"LF-09.dxf") == d.source_loops(ROOT/"modules/Longitudinal/Debitare/LF-09_Nervura_comb_T3.dxf")
    cad = (LF/"LF_29.scad").read_text(encoding="utf-8-sig")
    for token in ("front?1088:570","front ? 249 : 471","[887,local_y(2418),28.8]",
                  "[505,y+22,-34.6]","432,64,30,3","[96,y-33,-84]"):
        assert token in cad, token
    common = []
    for r in base:
        if r["cod"] in RETIRED or r["cod"] in REPLACED:
            continue
        row = dict(r)
        for key in ("desen","solid"):
            if row[key]:
                row[key] = "../../Atelier/"+row[key]
        common.append(row)
    items, plates, solids = [],[],[]
    for (code,t,material,count,note),source in profiles():
        p = d.sheet(dict(id=code,t=t,material=material,cantitate=count,statut=STATE,
                         source=source.relative_to(ROOT).as_posix(),observatii=note))
        plates.append(p)
        items.append(description(code,"compozit" if code=="LF-26" else "tablă",count,material,note,
                                 T_mm=t,gabarit_mm=" × ".join(map(str,p["gabarit_xy_mm"])),desen="DXF/"+p["dxf"]))
    for row,shape in blocks():
        solids.append(dict(**row,volum_mm3=d.verify_step(shape,OUT/row["solid"])))
        items.append(row)
    rows = common + items
    assert len(rows)==len({r["cod"] for r in rows})
    assert set(REPLACED.values()) <= {r["cod"] for r in items}
    for r in rows:
        assert int(r["buc"])>0 and r["solid"]
        for key in ("desen","solid"):
            if r.get(key):
                path = (OUT/r[key]).resolve()
                assert path.is_relative_to(ROOT) and path.is_file() and path.stat().st_size>0,path
    with (OUT/"BOM_R37.csv").open("w",encoding="utf-8-sig",newline="") as target:
        writer=csv.DictWriter(target,fields,delimiter=";")
        writer.writeheader()
        writer.writerows(rows)
    counts = dict(coduri=len(rows),bucati=sum(int(r["buc"]) for r in rows),comune=len(common),
                  DXF_total=sum(bool(r.get("desen")) for r in rows),STEP_total=len(rows),
                  DXF_reimportate=len(plates),STEP_reimportate=len(items))
    payload = dict(revizie="R37",stare=STATE,rezumat=counts,retrase=sorted(RETIRED),inlocuite=REPLACED,
                   placi=plates,prelucrari=solids)
    (OUT/"Control_1la1.json").write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(counts)


if __name__=="__main__":
    main()
