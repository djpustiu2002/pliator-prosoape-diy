from pathlib import Path
import json,csv
p=Path(__file__).resolve().parents[1]/"Atelier"
a=json.loads((p/"Control_1la1.json").read_text('utf8'))
assert len(list((p/"STEP").glob("*.step")))==len(a["placi"])+len(a["strunjire"])
assert len(list((p/"DXF").glob("*.dxf")))==len(a["placi"])
with (p/"BOM_R35.csv").open("w",encoding='utf-8-sig',newline="") as out:
    table=csv.writer(out,delimiter=";")
    table.writerow(["cod","familie","buc","material","T_mm","gabarit_mm","Dext_mm","Dint_mm","L_mm","desen","solid","stare","observații"])
    for fam,rows in [("tablă",a["placi"]),("prelucrare",a["strunjire"])]:
        print(fam,len(rows),sum(i["cantitate"] for i in rows))
        for r in rows:
            step=r["id"]+".step"
            dxf=r.get('dxf','')
            assert (p/"STEP"/step).is_file() and (not dxf or (p/'DXF'/dxf).is_file())
            table.writerow([r["id"],fam,r["cantitate"],r.get("material","de confirmat"),r.get("t","")," × ".join(map(str,r.get('gabarit_xy_mm',[]))),r.get("D_ext",""),r.get('D_int',''),r.get("L",""),"DXF/"+dxf if dxf else '',"STEP/"+step,r.get("statut","prototip"),r.get("observatii","")])
