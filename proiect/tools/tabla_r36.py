"""Lightening study based on reimported, net DXF volumes. mm, N, kg."""
import json,csv,math
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def main():
    report=json.loads((root/'Atelier/Control_1la1.json').read_text('utf8'))
    assert report['revizie']=='R36'
    rows=[]
    for q in report['placi']:
        if q['t']!=5:continue
        n=q['cantitate']; ident=q['id']
        rho=7.90e-6 if q["material"]=="Inox 304" else 7.85e-6
        area=n*q['volum_mm3']/5
        a,b=q['gabarit_xy_mm']
        if ident.startswith("TR34"):
            note="Studiu 3 mm cu două întoarceri de 25 pe direcția lungă, dubluri la lagăre și consola M34. Păstrează planurile de reazem."
        elif ident.startswith('R35-'):
            note="Păstrează 5 la înecuri M8 și filetul M6. La 3 cere inserții și redesenarea tuturor reazemelor."
        elif ident.startswith('IN-CHEEK'):
            note="Prim candidat după T34. Probează borduri pliate și dubluri de 2 la flanșele FYTB și legături."
        else:
            note="Piesă scurtă de legătură sau reazem. Economie redusă, controlul sudurii, al șuruburilor și al rigidității precede reducerea."
        rows.append(dict(reper=ident,buc=n,material=q['material'],A_neta_mm2_total=round(area,1),
                         kg_5=round(area*5*rho,4),kg_3=round(area*3*rho,4),
                         economie_bruta_kg=round(area*2*rho,4),decizie_R36="T5 păstrat",analiza=note))
    with (root/'docs/R36_Tabla.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],delimiter=';');w.writeheader();w.writerows(rows)
    total=sum(r['kg_5'] for r in rows)
    out=dict(placi_T5=sum(r['buc'] for r in rows),tipuri=len(rows),masa_T5_kg=total,masa_T3_kg=.6*total,
             economie_limita_kg=.4*total,I3_I5=(3/5)**3,raport_sageata=(5/3)**3,
             raport_tensiune_incovoiere=(5/3)**2)
    tr=sum(r['kg_5'] for r in rows if r['reper'].startswith('TR34'))
    # Two panels, two straight flanges each (untrimmed). 5 fixed bearings per side plus M34.
    flange=2*2*25*1647*3*7.85e-6
    patches=(10*110*75+120**2)*2*7.85e-6
    out.update(T34_5kg=tr,T34_3kg=.6*tr,reborduri_kg=flange,dubluri_kg=patches,
               T34_economie_neta_kg=.4*tr-flange-patches)
    # Sensitivity only, simply supported strip, 50 mm local effective width.
    out['exemplu']=[dict(t=t,L=L,F=100,b=50,sageata_mm=100*L**3/(4*210000*50*t**3),
                         sigma_MPa=1.5*100*L/(50*t**2)) for t,L in [(5,150),(3,150),(3,90)]]
    (root/'docs/R36_Tabla.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n','utf8')
    print(out)
if __name__=="__main__":main()
