"""R37. Analiză de sensibilitate pentru banc, fără validare de fabricație."""
from pathlib import Path
import math, json, csv, sys
R=Path(__file__).resolve().parents[1]
P=R/'modules/Presoare'
D=R/'docs'
sys.path.insert(0,str(P))
from genereaza_trasee_elastice import neutral_length
axes=json.loads((P/'R35_Traseu.scad').read_text('ascii').split('presser_axes=')[1].split(';')[0])
def calc(k,h):
    rear=axes[k][0][3][:2]
    nose=axes[k][0][0 if k else 4][:2]
    dy,dz=(a-b for a,b in zip(nose,rear))
    r=math.hypot(dy,dz)
    if k==0:
        y=2696-rear[0]
        z=y*dz/dy
    else:
        y=3320-rear[0]
        z=-89+(y+38)*(dz+34)/(dy+80)
    a=math.asin(dz/r)-math.asin((dz+h)/r)
    sy=y*math.cos(a)-z*math.sin(a)
    sz=z*math.cos(a)+y*math.sin(a)
    length=math.hypot(y-sy,z+130-sz)
    return 130-length, math.degrees(math.atan2(y-sy,z+130-sz))
def length_move(k,row,h):
    q=[pt.copy() for pt in row]
    j=0 if k else 4
    pivot=q[3][:2]; nose=axes[k][0][j][:2]
    q[j][1]=nose[1]+h
    q[j][0]=pivot[0]-math.sqrt(math.dist(pivot,nose)**2-(q[j][1]-pivot[1])**2)
    return neutral_length(q)
def springs():
    rate=79000*1.5**4/(8*16**3*20)  # G, d, D, active turns
    for k,data in enumerate(axes):
        for i,row in enumerate(data):
            h=i*2
            x,tilt=calc(k,h)
            ratio=(calc(k,h+.01)[0]-calc(k,h-.01)[0])/.02
            dL=(length_move(k,row,h+.01)-length_move(k,row,h-.01))/.02
            for adjust in (0,8):
                free=111
                L=91-adjust-x
                assert L>22*1.5 and ratio>0
                spring=2*rate*(free-L)*ratio
                o=29 if k else 27.5
                mass=math.pi*7850e-9*((o**2-(o-2)**2)*386+((o-2)**2-100)*16+100*124)
                for tension in (5,10,20):
                    up=-5*tension*dL
                    net=spring+mass*9.81-up
                    yield dict(presor=k+31,h_mm=h,reglaj_mm=adjust,T_pe_banda_N=tension,comprimare_supl_mm=x,
                        inclinatie_deg=tilt,raport_diferential=ratio,k_N_mm=rate,L_mm=L,rezerva_spire_mm=L-33,
                        doua_arcuri_echiv_N=spring,greutate_tambur_N=mass*9.81,ridicare_benzi_N=up,
                        bilant_partial_N=net,masa_echiv_lipsa_contact_kg=max(-net/9.81,0),
                        deficit_pasiv_N=max((60 if k else 70.7)-net,0))
def outputs():
    rows=list(springs())
    with (D/'R37_Arcuri.csv').open('w',encoding='utf-8-sig',newline='') as f:
        csvout=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter=';')
        csvout.writeheader()
        csvout.writerows({k:round(v,5) for k,v in r.items()} for r in rows)
    f2=json.loads((D/'R37_F2.json').read_text('utf8'))['cursa_47_49']
    results={}
    for name in ('baie','baie_mare','piscina'):
        start=f2[0][name]['z34']
        dz=start-f2[-1][name]['z34']
        first=next(v for v in f2 if v[name]['g32']>0)
        results[name]=dict(coborare_mm=dz,prima_pierdere_32_proc=first['procent'],
            coborare_ramasa_fara_32_mm=first[name]['z34']-f2[-1][name]['z34'],
            t_limita_cos_s=math.pi*math.sqrt(dz/(2*9810)),
            cos=[dict(t_s=t,a_max_m_s2=dz*math.pi**2/(2*t*t*1000),
                      N_min_pe_mg=1-dz*math.pi**2/(2*t*t*9810)) for t in (.15,.2,.3,.5)])
    (D/'R37_Stabilitate.json').write_text(json.dumps(results,indent=2)+'\n','utf8')
    for k in (31,32):
        sub=[r for r in rows if r['presor']==k]
        print(k,'Lmin',min(r['L_mm'] for r in sub),'tilt',max(abs(r['inclinatie_deg']) for r in sub))
        for r in sub:
            if r['T_pe_banda_N']==20 and r['h_mm'] in (0,6,12,30,32,62,66,70):
                print(*(round(r[t],2) for t in ('h_mm','reglaj_mm','doua_arcuri_echiv_N','greutate_tambur_N','ridicare_benzi_N','bilant_partial_N')))
    print(results['piscina'])
if __name__=='__main__':outputs()
