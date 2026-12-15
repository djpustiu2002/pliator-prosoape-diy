"""A1, calcule de sarcină pe axe. Fără comenzi externe."""
import sys, math, json
from pathlib import Path
from shapely import Polygon
D=Path(__file__).resolve().parent
M=D.parents[1]/'modules'
sys.path[:0]=[str(M/'Presoare'),str(M/'F1')]
from geometrie import loop, tangent
from simuleaza_pliul_F2 import assignment
from verifica_tractiune import tube_inertia
pi=math.pi
speed=100.
formats=[(500,900),(700,1400),(900,1800)]
p31=assignment(M/'Presoare/R35_Traseu.scad','presser_axes')[0]
r49=next(r for r in assignment(M/'Transport34/R31_Date_traseu34.scad','trasee') if r[0]==49)
p0=assignment(M/'Presoare/R35_Traseu.scad','presser_travel')[0][0][1]
gap=Polygon(r49[2]).distance(Polygon(p0))

def mass_radius(r,w,t,l,shaft,cap=8):
    a=shaft/2
    return tube_inertia(r,r-t,w)+2*tube_inertia(r-t,a,cap)+tube_inertia(a,0,l)

def group(axes,index,width,parts,h=1.4):
    neutral=[(y,z,r+math.copysign(h/2,r)) for y,z,r in axes]
    _,length,angles=loop(neutral)
    assert len(parts)==len(axes)
    mass=1.8*width*length/1000
    for (_,_,r),params in zip(axes,parts):
        mass+=mass_radius(abs(r),*params)/((abs(r)+h/2)/1000)**2
    return dict(long_mm=length,raze_mm=[abs(v[2]) for v in neutral],
          masa_echiv_kg=mass,diametru_mm=2*abs(neutral[index][2]),beta_grade=abs(angles[index]))

def model():
    modules={}
    for i in [19,20,21,22]:
        ax=assignment(M/'F1/trasee.scad',f'AX{i}')
        w,b=(458,.4) if i<21 else (444,.30)
        modules[i]=group(ax,int(i!=19),b,[(w,3,582,20)]*len(ax))
    modules[31]=group(p31[0],0,.30,[(386,2,172 if j==3 else 124,20) for j in range(5)])
    modules[31]['beta_grade']=min(abs(loop([(y,z,r+math.copysign(.7,r)) for y,z,r in p])[2][0]) for p in p31)
    ax=r49[1][:4]+r49[1][5:]
    modules[34]=group(ax,0,.4,[(458,2.5,l,25,10) for l in [147,120,202,120,120,120]])
    assert abs(modules[34]['long_mm']-3627.369)<.001
    modules[28]=group([(-980,863.657,25.5),(-625,902.157,25.5),(-900,849,-25.5),
               (-808,789,25.5)],3,.95,[(1370,2,1512,20)]*2+[(1295,2,1512,20),(1370,2,1545,20)],1.5)
    L=math.hypot(3005.64,24.08961)
    modules[29]=group([(0,0,29),(L,0,29)],0,.36,[(902,2.5,1088,20),(458,2.5,570,20)])
    _,side,beta=loop([(0,0,29.7),(205*L/3005.64,54,20.7),(2423*L/3005.64,54,20.7),(L,0,29.7)])
    modules[29].update(lateral_mm=side,beta_grade=min(abs(beta[0]),180),
           deviere_rad=math.radians(abs(beta[1])+abs(beta[2])))
    modules[29]['masa_echiv_kg']+=1.8*.05*side/1000
    assert abs(side-6204.68)<.02 and abs(modules[28]['long_mm']-1241.75)<.02
    for c in modules.values():
        c['rpm']=60*speed/(pi*c['diametru_mm'])
    return modules

def solve():
    m=model()
    # Scenarii de sensibilitate. Nu reprezintă măsurători.
    sets=[(.3,.02,3,.4,.3,.1,10,.95,.5),(.5,.04,6,.3,.2,.2,20,.90,.55),(.7,.08,12,.2,.1,.3,30,.85,.6)]
    q,p=tangent(*[(y,z,r+.7) for y,z,r in r49[1][:2]])
    ascend=math.atan2(q[1]-p[1],p[0]-q[0])
    rows=[]
    for level,(a,fr,loss,mu,mb,slide,ts,eff,density) in enumerate(sets):
        for w,l in formats:
            mass=w*l*1e-6*density
            def resistance(u):
                return loss+a*u['masa_echiv_kg']+sum(fr*1000/r for r in u['raze_mm'])
            def tmin(f,u):
                return f/math.expm1(mb*math.radians(u['beta_grade']))
            for i,j,z,slope in [(29,28,26/23,math.atan2(24.08961,3005.64)),
                    (19,21,1,0),(20,22,20/19,0),
                    (34,31,1,ascend)]:
                b,u=m[i],m[j]
                rb,ru=b['diametru_mm']/2000,u['diametru_mm']/2000
                cloth=mass*(a+9.81*math.sin(slope))
                drift=z*ru/rb-1
                assert abs(drift)<.001
                ramp=2*ts*math.expm1(slide*b['deviere_rad']) if i==29 else 0
                fb=resistance(b)+cloth+ramp
                fu=resistance(u)
                if i==29:
                    fu+=mass*(a+9.81*math.sin(math.atan2(38.5,355)))
                torque=fb*rb+fu*ru*z/eff
                end_torque=torque/(eff if i==29 else 1)
                # Caz de aderență pe o singură ramură de transport.
                rows.append(dict(nivel=level,W=w,kg=mass,grupa=i,secundar=j,eroare_pct=drift*100,
                    F_textil_N=cloth,F_rampa_N=ramp,F_baza_N=fb,F_ramura_N=fu,
                    N_activ_min_N=1.5*cloth/mu if i!=29 else None,
                    N_liber_min_N=1.5*(cloth+fu)/mu if i!=29 else None,
                    T_slaba_total_baza_N=tmin(fb,b),
                    T_slaba_total_sec_N=tmin(fu+(cloth if i!=29 else 0),u),
                    panta_grade=math.degrees(slope),mu_min_greutate=cloth/(mass*9.81*math.cos(slope)),M_reductor_Nm=end_torque,M_cu_rezerva_Nm=1.5*end_torque,
                    raport_catalog=34/(1.5*end_torque),putere_iesire_W=end_torque*b['rpm']*pi/30,
                    delta_lant_N=fu*ru*2000*math.sin(pi/(23 if i==29 else 19 if j==22 else 20))/9.525))
    assert len(rows)==36 and 11<gap<12
    for i in [19,20,29,34]:
        assert max(r['M_cu_rezerva_Nm'] for r in rows if r['grupa']==i)==next(r['M_cu_rezerva_Nm'] for r in rows if r['grupa']==i and r['nivel']==2 and r['W']==900)
    # Caz de ofertare, Forbo la 0,40% pe ambele laterale.
    alt=[]
    for r in rows:
        if r['grupa']!=29:
            continue
        _,_,_,_,mb,slide,_,eff,_=sets[r['nivel']]
        ramp=2*55*math.expm1(slide*m[29]['deviere_rad'])
        f=r['F_baza_N']+ramp-r['F_rampa_N']
        torque=r['M_cu_rezerva_Nm']+(ramp-r['F_rampa_N'])*.0297*1.5/eff
        beta=math.radians(m[29]['beta_grade'])
        alt.append(dict(W=r['W'],nivel=r['nivel'],T_lateral_N=55,F_rampa_N=ramp,F_baza_N=f,
          M_cu_rezerva_Nm=torque,raport_catalog=34/torque,
          plafon_laterale_N=220*math.tanh(mb*beta/2),T_slaba_total_baza_N=f/math.expm1(mb*beta)))
    assert len(alt)==9 and 4.04<alt[-1]['M_cu_rezerva_Nm']<4.06
    return dict(Forbo_040=alt,v_mm_s=speed,formate=formats,joc_31_mm=gap,axe=m,
          scenarii=[dict(zip(('a','M_tambur','F_ghidaj','mu_textil','mu_tambur','mu_rampa','T_lateral','eta','kg_m2'),x)) for x in sets],cazuri=rows)

if __name__=='__main__':
    data=solve()
    for i in (29,19,20,34):
        print(i,[(k,round(v,3)) for k,v in data['axe'][i].items() if isinstance(v,float)])
        print([tuple(round(r[k],2) if r[k]!=None else None for k in ('F_baza_N','F_ramura_N','F_textil_N','N_activ_min_N','N_liber_min_N','T_slaba_total_baza_N','T_slaba_total_sec_N','M_cu_rezerva_Nm','raport_catalog','delta_lant_N','F_rampa_N')) for r in data['cazuri'] if r['W']==900 and r['grupa']==i])
    (D/'Actionari.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')


