"""A1. Verificare geometrică LF, F1 și transport direct 34. Toate lungimile în mm."""
import sys,math as m,json,csv
from pathlib import Path
from itertools import product
D=Path(__file__).resolve().parent
P=D.parents[1]
sys.path.insert(0,str(P/'tools'))
import f2_r37 as f
import margini_r37 as lf
from shapely import Polygon
from shapely.ops import substring
from shapely.geometry import LineString
from shapely.affinity import translate
V=100
def save(name,rows):
    with (D/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as h:
        w=csv.DictWriter(h,fieldnames=rows[0],delimiter=';');w.writeheader()
        w.writerows({k:round(v,5) if type(v)==float else v for k,v in r.items()} for r in rows)
def edge(w,L,real,dx,yaw):
    a=m.radians(yaw)
    span=.5*(real*m.cos(a)-L*abs(m.sin(a)))-w/6
    return min(span+t*dx-lf.section(w,phase,side)['drum_mm']
               for phase in ('intrare','pregatire') for side,t in (('S',-1),('D',1)))
def trial(w,L):
    # Reperul frontal se citește între două puncte depărtate la W-20.
    # ±0.8 și ±1.5 includ incertitudinea de citire.
    maxyaw=m.degrees(m.atan(1.6/(w-20)))
    center=1.5+.5*L*m.sin(m.radians(maxyaw))
    assert maxyaw<=.25 and center<=5
    worst=min(edge(w,L,w-5,x*center,a*maxyaw) for x,a in product((-1,1),repeat=2))
    for dw,dx,yaw in product((-5,0,5),(-20,0,20),(-1,0,1)):
        before=edge(w,L,w+dw,dx,yaw)
        transverse=w/6+abs(dx)+L/2*m.sin(m.radians(abs(yaw)))+5
        after=w/6+center+L/2*m.sin(m.radians(maxyaw))+5
        assert worst>=25 and after<190
        yield dict(W=w,L=L,W_real=w+dw,dx_initial=dx,rot_initial=yaw,
            eroare_centru_tiv_initial_max_mm=abs(dx)+L/2*m.sin(m.radians(abs(yaw))),
            LF_rezerva_brut=before,LF_contact_brut=max(0,min(25,before)),fara_corectie_25=before>=25,
            yaw_dupa_grade=maxyaw,dx_dupa_max=center,LF_rezerva_dupa_min=worst,
            marja_X_brut_31=190-transverse,marja_X_dupa_31=190-after,
            decizie='reperare manuală, remăsurare obligatorie')
def main():
    rows=[];phase=[];report=[]
    floor=Polygon(f.records[49][2])
    for case in f.formats[:3]:
        w,L=case['W_mm'],case['L_mm']
        rows.extend(trial(w,L))
        t=case['grosime_semipliu_ipoteza_mm']*2
        y,z=case['canal'][-1]
        lower=f.line(floor,y,2052.08,t)
        gate=f.assess(lower,t,f.p31)
        first=f.contact(lower,f.p31[0][1],t)
        gap=z-lower.coords[0][1]
        channel=LineString(case['canal'])
        path=LineString(list(channel.coords)+list(lower.coords))
        s0=channel.length+gap
        # Sensibilitate la pierderea controlului la ieșirea din canal.
        available=L/2-gap-first
        t0=(s0+lower.length+L/2)/V
        for frame in range(m.ceil(t0/.02)+1):
            time=min(frame*.02,t0)
            s=time*V;lo=max(0,s-L/2);hi=min(s,path.length)
            y1,z1=path.interpolate(hi).coords[0]
            y2,z2=path.interpolate(lo).coords[0]
            phase.append(dict(W=w,t_s=time,front_Y=y1,front_Z=z1,coada_Y=y2,coada_Z=z2,
                contact_canal_mm=max(0,min(hi,channel.length)-lo),
                pe_34_mm=max(0,hi-max(lo,s0)),dupa_primul_contact_31_mm=max(0,hi-max(lo,s0+first)),
                front_dupa_limita_model_mm=max(0,s-path.length)))
        sw=case['cursa_limba']
        assert len(sw)==81 and gate['trece'] and available>0
        report.append(dict(W=w,B=case['B_initial_mm'],t=t,lf_initial_min=min(r['LF_rezerva_brut'] for r in rows if r['W']==w),
            lf_final_min=rows[-1]['LF_rezerva_dupa_min'],dx_limita_mm=rows[-1]['dx_dupa_max'],unghi_limita_grade=rows[-1]['yaw_dupa_grade'],
            joc_suplimentar_rost_F1=case['rezerva_rost_doua_semipliuri_mm'],rezerva_B=case['rezerva_in_spate_mm'],
            pozitii_lama=len(sw),cedare_B=max(q['cedare_mm'] for q in sw),compresie_B=max(q['compresie_B_mm'] for q in sw),
            cadere_34=gap,s_pana_la_31=first,rezerva_canal_ideala=available,**gate,
            t_front_canal_contact_s=(first+gap)/V,lungime_traseu_34=lower.length,
            depasire_iesire_la_eliberare=max(0,L/2-lower.length)))
    save('Centrare',rows);save('Traseu',report);save('Secventa_20ms',phase)
    print(len(rows),len(phase))
    for r in report:print([round(n,2) for n in r.values()])
if __name__=='__main__':main()
