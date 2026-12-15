"""Reacțiuni statice la repaus și sensibilitate structurală. Unități N, mm."""
from pathlib import Path
import math as m,csv,json,sys
D=Path(__file__).resolve().parent
P=D.parents[1]
sys.path.insert(0,str(P/'modules/F1'))
from geometrie import tangent
E=210000
rho=7850e-9
def tube(a,b,l):
    return m.pi*(a*a-b*b)*l*rho
axes0=next(i[1] for i in json.loads((P/'modules/Transport34/R31_Date_traseu34.scad').read_text('utf8').split('trasee=')[1].strip().rstrip(';')) if i[0]==49)
ix=(1,2,3,4,6,7)
axes=[(*axes0[i-1][:2],axes0[i-1][2]+m.copysign(.7,axes0[i-1][2])) for i in ix]
a=[tangent(p,q) for p,q in zip(axes,axes[1:]+axes[:1])]
unit=[tuple((v-u)/m.dist(l,r) for u,v in zip(l,r)) for l,r in a]
def solve(T):
    pair=[]
    for i,(y,z,r) in enumerate(axes):
        R=abs(r)-.7
        j=ix[i]
        m0=tube(R,R-2.5,458)+tube(R-2.5,12.5,20)+tube(12.5,0,(222 if j==3 else 140)+(27 if j==1 else 0))
        fy,fz=(5*T*(v-u) for u,v in zip(unit[i-1],unit[i]))
        g=9.81*m0
        # Both supports equal for the centrally applied belt forces and approx. gravity.
        pair.append(dict(rola=j,Y_mm=y,Z_mm=z,T_N_pista=T,masa_kg=m0,Fy_N=fy,Fz_N=fz,
           Fy_reazem_N=fy/2,Fz_reazem_N=(fz-g)/2,R_N_lagar=m.hypot(fy,fz-g)/2))
    for k in ('Fy_N','Fz_N'): assert abs(sum(r[k] for r in pair))<1e-5
    return pair
def main():
    rows=[r for t in (120,160,208,260) for r in solve(t)]
    with (D/'Reactiuni.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],delimiter=';');w.writeheader()
        w.writerows({k:round(v,5) for k,v in row.items()} for row in rows)
    # Sensitivity of an out-of-plane local strip under radial load eccentricity.
    # A cantilever strip with a terminal moment. No claim to resolve the actual boundary.
    Rmax=max(r['R_N_lagar'] for r in solve(208) if r['rola']!=3)
    plates=[]
    for t,b,l in [(5,90,90),(3,90,90),(3,90,45),(5,90,45)]:
        I=b*t**3/12
        M=Rmax*15
        plates.append(dict(t=t,b=b,l=l,M=M,I=I,deformatie=M*l*l/(2*E*I),sigma_MPa=M*t/(2*I),p_lag_MPa=Rmax/(2*8*t)))
    I=(52*40**3-46*34**3)/12
    L=3580+22.5-(1995+22.5)
    frame=[]
    # reaction sensitivity for equivalent per-side loads at midspan, simply supported.
    for load in [500,1000,1500]:
        frame.append(dict(P_N=load,L_mm=L,I_mm4=I,f_mm=load*L**3/(48*E*I),sigma_MPa=load*L*20/(4*I),
            f_reazem_intermediar_mm=load*(L/2)**3/(48*E*I)))
    weight=sum(r['masa_kg'] for r in solve(208))
    # Motor flange reaction due to torque alone, equally stiff four-hole group
    motors=[dict(cuplu_Nm=t,tangential_N_surub=1000*t/(4*m.hypot(45,33))) for t in (2,10.06,32,34)]
    out=dict(placi=plates,cadru=frame,masa_tamburi_kg=weight,Rmax=Rmax,motor=motors,
             baza='Tensiune egală în toate cele cinci piste, fără tracțiune, la repaus. E și densitate ipotetice. Sensibilități, fără FEM.')
    (D/'Structura.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n','utf8')
    print(Rmax,weight,[(q['rola'],round(q['R_N_lagar'],1),round(q['Fz_reazem_N'])) for q in solve(208)])
    print([(q['t'],round(q['deformatie'],3),round(q['sigma_MPa'],2)) for q in plates],frame[1],motors[-1])
if __name__=='__main__':main()
