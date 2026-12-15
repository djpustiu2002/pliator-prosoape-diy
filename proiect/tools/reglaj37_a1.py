"""Repere individuale pentru locked37. Geometrie locală XY, grosimea pe Z."""
import json
import math
import re
from types import SimpleNamespace
import xml.etree.ElementTree as ET
import debitare as d

if not hasattr(d.TopoDS,"Wire_s"):
    d.TopoDS=SimpleNamespace(Wire_s=d.TopoDS.Wire)
if not hasattr(d.BRepGProp,"VolumeProperties_s"):
    d.BRepGProp=SimpleNamespace(VolumeProperties_s=d.BRepGProp.VolumeProperties)
OUT = d.ROOT / "R37/Prim_exemplar/Reglaj37"
CAD = d.ROOT / "modules/Transport34/R25_Modul_34.scad"
SPECS = {"A1-37-JUG":(58,32,22,18,16,40), "A1-37-CONS":(40,38,12,20,19,20)}


def verify_source():
    text=CAD.read_text(encoding="utf-8-sig")
    body=re.sub(r"\s+","",text.split("module locked37()",1)[1].split("module ",1)[0])
    for key in ("pair(){","box(320,y-25,105,10,50,171)","box(330,y-19,264,40,38,12)",
                "cylz(13,14,[350,y,263])","box(332,y-16,t.y-196,58,32,22)",
                "cylz(13,24,[350,y,t.y-197])","cylz(12,200,[350,y,110])",
                "ringz(24,13,2.5,[350,y,z])"):
        assert key in body, key
    assert "box(390,y-41,h+9,31,82,22)" in text
    assert "z37_max=371;" in text and "z37_min=325;" in text


def component(code):
    w,h,t,x,y,arm=SPECS[code]
    path=OUT/"DXF"/(code+".dxf")
    step=OUT/"STEP"/(code+".step")
    doc=d.ezdxf.new("R2013",units=d.ezdxf.units.MM)
    doc.header["$MEASUREMENT"]=1
    model=doc.modelspace()
    model.add_lwpolyline([(0,0),(w,0),(w,h),(0,h)],close=True)
    model.add_circle((x,y),6.5)
    doc.saveas(path)
    reread=d.ezdxf.readfile(path)
    assert reread.units==d.ezdxf.units.MM and not reread.audit().errors
    outlines=d.source_loops(path)
    line,circle=outlines
    assert len(outlines)==2 and line[1] is None and circle[1]==((x,y),6.5)
    assert d.Polygon(line[0]).is_valid and d.Polygon(line[0]).area == w*h
    assert d.Polygon(line[0]).contains(d.Polygon(circle[0]))
    face=d.BRepBuilderAPI_MakeFace(d.wire(*line))
    face.Add(d.wire(*circle,clockwise=True))
    assert face.IsDone()
    shape=d.BRepPrimAPI_MakePrism(face.Face(),d.gp_Vec(0,0,t)).Shape()
    vol=d.verify_step(shape,step)
    nominal=(w*h-math.pi*6.5**2)*t
    assert abs(vol-nominal)<.001
    # Verificare separată a centrului de masă pe fișierul recitit, sensibilă la oglindirea găurii.
    rd=d.STEPControl_Reader()
    assert rd.ReadFile(str(step))==d.IFSelect_RetDone and rd.TransferRoots()
    copy=rd.OneShape()
    props=d.GProp_GProps()
    d.BRepGProp.VolumeProperties_s(copy,props)
    measured=props.CentreOfMass().Coord()
    expected=[(w*h*a/2-math.pi*6.5**2*u)*t/nominal for a,u in ((w,x),(h,y))]+[t/2]
    assert math.dist(expected,measured)<1e-5 and abs(props.Mass()-nominal)<.001
    return dict(cod=code,cantitate=2,material_propus="S355JR",gabarit_mm=[w,h,t],
                axa_gaura_XY_mm=[x,y],diametru_mm=13,volum_teoretic_mm3=nominal,
                volum_STEP_recitit_mm3=props.Mass(),centru_masa_STEP_mm=measured,
                masa_kg_la_7850=nominal*7.85e-6,
                moment_radacina_Nm_la_1000N=arm,sigma_nominala_MPa_la_1000N=6e3*arm/(h*t*t),
                dxf=path.relative_to(OUT).as_posix(),step=step.relative_to(OUT).as_posix())


def access():
    # Coordonate locale în plan, originea pe M12, sens pozitiv X spre interior.
    # Gabaritul cheii este un disc plus o capsulă cu raza 8, lungă de 155 între centre.
    # Proiecție conservatoare a obstacolelor la toate înălțimile.
    from shapely.geometry import LineString, Point, box
    post=box(-30,-25,-20,25)
    guides=[Point(33,dy) for dy in (-34,34)]
    def available(line,r):
        return min(line.distance(post)-r,min(line.distance(p)-15-r for p in guides))
    checks=[]
    for k in range(-76,45):
        angle=math.radians(k/4)
        line=LineString([(0,0),(155*math.sin(angle),155*math.cos(angle))])
        checks.append(available(line,8))
    # Capul cheii intră cu centrul decalat 1 spre exterior, apoi se recentrează.
    insertion=LineString([(-1,180),(-1,5),(0,0)])
    # La introducere mânerul rămâne paralel cu Y în aceeași proiecție.
    data=dict(tija_fata_montant_mm=20,saiba_fata_montant_mm=8,jug_fata_montant_mm=2,
              cap_cheie_diametru_ipotetic_mm=35,cap_cheie_grosime_mm=5.8,
              joc_intre_chei_pe_piulite_suprapuse_mm=10.8-5.8,
              joc_min_insertie_cap_mm=available(insertion,17.5),
              joc_min_cap_centrat_mm=available(Point(0,0),17.5),
              latime_maner_ipotetica_mm=16,unghiuri_grade=[-19,11,.25],
              esantioane=len(checks),joc_min_maner_mm=min(checks),
              joc_filet_sub_piulita_la_Z325_mm=325-196-13.3-110,
              joc_intre_piulite_la_Z371_mm=264-13.3-(371-174+24.1),
              joc_cap_tija_fata_baza_mm=110-105,
              joc_lateral_intre_jug_si_bucsa_mm=34-16-15,
              rezerva_X_cap_tija_fata_fus_mm=370-350-6)
    assert min(checks)>0 and data["joc_min_insertie_cap_mm"]>=1.49
    return data


def plate():
    # Schiță cotată de orientare, fără efect asupra contururilor de debitare.
    s=['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="780" viewBox="0 0 1160 780">',
       '<title>34.3 • profile și acces la piulițe, A1</title>',
       '<rect width="1160" height="780" fill="#f3f6f7"/>',
       '<g font-family="Segoe UI, Arial" fill="#142d40">']
    def txt(x,y,text,n=17,w=400,anchor="start"):
        s.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{n}" font-weight="{w}">{text}</text>')
    def line(x,y,x1,y1,color="#445e72",width=1.5,dash="none"):
        s.append(f'<line x1="{x}" y1="{y}" x2="{x1}" y2="{y1}" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/>')
    def rect(x,y,w,h,fill="#d8eeee",stroke="#156e70"):
        s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
    def circle(x,y,r,fill="white",stroke="#156e70"):
        s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
    def dim(a,b,q,value,vertical=False):
        for c in (a,b):
            if vertical: line(q-6,c,q+6,c)
            else: line(c,q-6,c,q+6)
        if vertical:
            line(q,a,q,b)
            txt(q-10,(a+b)/2+5,value,16,600,"end")
        else:
            line(a,q,b,q)
            txt((a+b)/2,q-6,value,16,600,"middle")
    txt(36,47,"A1    /    Întinzătorul manual 34.3",30,700)
    txt(1120,45,"Vedere de sus   •   mm   •   S355JR propus",18,500,"end")
    for x0,(code,(w,h,t,x,y,arm)) in zip((106,700),SPECS.items()):
        r=6
        txt(x0,99,code+"    /    2 buc.    /    T"+str(t),21,700)
        x1=x0+w*r
        top=380-h*r
        cx=x0+x*r
        cy=380-y*r
        rect(x0,top,w*r,h*r)
        circle(cx,cy,6.5*r)
        line(cx,top-9,cx,398,"#46647b",1,"6 4")
        line(x0-10,cy,x1+9,cy,"#46647b",1,"6 4")
        txt(cx,cy+6,"Ø13",17,600,"middle")
        dim(x0,x1,top-20,w)
        dim(top,380,x0-52,h,True)
        dim(cy,380,x0-20,y,True)
        dim(x0,cx,412,x)
        a=x1 if "JUG" in code else x0
        line(a,top,a,380,"#be6429",6)
        txt(cx+59,cy-13,"străpuns",16)
        txt(x0,447,"Reazem la X390" if "JUG" in code else "Reazem la X330",17,600)
    line(36,470,1124,470,"#b6c8ce")
    txt(38,504,"Acces local    /    parte stângă",21,700)
    ox,oy,k=220,628,2.4
    rect(ox-30*k,oy-25*k,10*k,50*k,"#adbed0","#465f73")
    for sign in (-1,1):
        circle(ox+33*k,oy+sign*34*k,15*k,"#adbed0","#465f73")
    line(ox-k,oy-118,ox-k,oy+120,"#a34f19",1.3,"6 4")
    circle(ox,oy,17.5*k,"#f8e6d3","#a34f19")
    circle(ox,oy,12*k)
    circle(ox,oy,6*k,"#17576c")
    txt(42,633,"Montant")
    line(122,628,148,628)
    txt(354,556,"Bucșe Ø30")
    line(340,550,360,550)
    txt(355,622,"Cap SW18")
    line(265,614,346,614)
    txt(355,646,"disc Ø35 presupus",16)
    txt(520,536,"Axa M12 este la 20 de fața montantului.",19,600)
    txt(520,574,"Șaiba Ø24 lasă 8. Capul centrat lasă 2,5.")
    txt(520,606,"Muchia urechii ajunge la 2 de montant.")
    txt(520,638,"La introducere, deplasați centrul cu 1 spre exterior.")
    txt(520,670,"Rezerva geometrică minimă calculată este 1,5.")
    txt(520,711,"Confirmați profilul cheii, accesul mâinii și rosturile reale.",17,600)
    txt(38,755,"Schiță de montaj   •   Nu măsurați pe ecran   •   Fișierele DXF sunt în mm la scara 1∶1",16)
    s.append('</g></svg>')
    raw="\n".join(s)
    ET.fromstring(raw)
    (OUT/"Cote.svg").write_text(raw,encoding="utf-8")


def main():
    if not __debug__:
        raise RuntimeError("Verificările necesită Python fără -O")
    verify_source()
    for folder in ("DXF","STEP"):
        (OUT/folder).mkdir(exist_ok=True,parents=True)
    result=dict(sursa=CAD.relative_to(d.ROOT).as_posix(),placi=[component(c) for c in SPECS],
                verificari_acces=access(),limite="Verificări locale de gabarit. Modelul cheii nu reproduce conturul real.")
    plate()
    (OUT/"Control_1la1.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Verificate ambele piese.",flush=True)


if __name__=="__main__":
    main()
