"""C380 • analiză parametrică de acționare, fără comenzi de utilaj."""
import csv, json, math, sys
from pathlib import Path
from math import pi, expm1, radians, copysign
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from compact import F,belt

def write(name,rows):
    with (D/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as stream:
        out=csv.DictWriter(stream,fieldnames=rows[0],delimiter=';',lineterminator='\n')
        out.writeheader()
        for row in rows:
            out.writerow({k:round(v,5) if isinstance(v,float) else v for k,v in row.items()})

def paths():
    cfg,pts,_=belt(380)
    yield 'A',pts,0
    yield 'A_lateral',[pts[0],(cfg['rola_laterale'],cfg['Z_laterale'],29.7)],0
    for b in (-12,0,8,16):
        yield 'B'+str(b),[(y,z,r+copysign(.7,r)) for y,z,r in F.axes('20',b-380)],1
    raw=(D.parents[1]/'modules/Transport34/R31_Date_traseu34.scad').read_text(encoding='utf-8')
    for p,ax,*_ in json.loads(raw.split('trasee=')[1].split(';')[0]):
        if p in (47,48,49):
            yield '34_'+str(p),[(y-380,z,r+copysign(.7,r)) for y,z,r in ax],0
    z=929-27*math.cos(math.atan2(38.5,355))
    yield '28',[(-980,z-38.5,26.25),(-625,z,26.25),(-900,849,-26.25),(-808,789,26.25)],3

def ring(r,R,L):
    return pi*(R**4-r**4)*L*7850e-15/2

def inertia(r,L,t,shaft,d,cap):
    return (ring(r-t,r,L)+2*ring(d/2,r-t,cap)+ring(0,d/2,shaft))

def calculate():
    arcs=[]; speeds=[]; torque=[]
    data={}
    reference=json.loads((D.parents[1]/'modules/Transport34/R31_Audit_extensie_34.json').read_text(encoding='utf-8'))
    for name,points,j in paths():
        _,length,angles=F.loop(points)
        if name.startswith('34_'):
            ref=reference[name.split('_')[1]]
            # Aceeași condiție ca la prelungeste_traseu34.active_loop. Poziția
            # fizică a rolei 35 rămâne în CSV, fără contact, arc sau antrenare.
            if angles[4] < -270:
                _,length,angles=F.loop(points[:4]+points[5:])
                angles.insert(4,0.)
            assert bool(angles[4])==ref['rola_35_in_contact']
            assert abs(length-ref['lungime_neutra_mm'])<.001
        for k,((y,z,r),a) in enumerate(zip(points,angles)):
            beta=radians(abs(a))
            arcs.append(dict(traseu=name,pozitie=k+1,Y=y,Z=z,D_neutru=2*abs(r),arc_grade=abs(a),
                   selectie=k==j,T_slaba_la_10N_mu020_N=10/expm1(.2*beta) if beta else '',
                   T_slaba_la_10N_mu030_N=10/expm1(.3*beta) if beta else ''))
        diam=2*abs(points[j][2])
        for speed in [120,160,200]:
            rpm=60*speed/(pi*diam)
            factor=(150+2.6)/(50+2.6) if name=='28' else 1
            base=700 if name=='28' else 68.5
            speeds.append(dict(traseu=name,v_mm_s=speed,D_neutru=diam,n_tambur=rpm,
                      n_inainte_raport=rpm*factor,Hz_proportional=50*rpm*factor/base))
        active=[q for q,angle in zip(points,angles,strict=True) if angle]
        data[name]=(length,active,abs(angles[j]),diam/2)
    assert abs(arcs[0]['arc_grade']-180)<1e-5 and abs(arcs[1]['arc_grade']-5.77)<.01
    assert len(data)==10
    write('Role',arcs);write('Viteze',speeds)
    # Sensitivity only. Resistance includes all drag and any passive contact.
    for name in ('A','B0','34_47','34_49','28'):
        length,points,wrap,r=data[name]
        if name=='A':
            p=points+[next(row[1][1] for row in paths() if row[0]=='A_lateral')]
            sizes=[(800,2.5,940,20,10)]+[(458,3,582,20,8)]*5+[(414,2.5,546,20,10),(800,2.5,940,20,10)]
            area=.304*length/1000+.270*data['A_lateral'][0]/1000
        elif name.startswith('34'):
            p=points;sizes=[(458,2.5,580,25,10)]*len(p);area=.4*length/1000
        elif name=='28':
            p=points;sizes=[(1370,2,1512,20,8)]*2+[(1295,2,1512,20,8),(1370,2,1545,20,8)]
            area=.95*length/1000
        else:
            p=points;sizes=[(458,3,582,20,8)]*len(p);area=.4*length/1000
        eq_roll=sum(inertia(abs(q[2])-(.75 if name=='28' else .7),*dim)/(abs(q[2])/1000)**2
                    for q,dim in zip(p,sizes,strict=True))
        for drag in (20,50,100):
            for mu in (.15,.25,.35):
                mass=eq_roll+1.8*area+.6*.9*1.8
                force=drag+.8*mass
                motor=force*r*.001
                low=force/expm1(mu*radians(wrap))
                htd=motor/(.95*(26*.005/(2*pi))) if name=='A' else ''
                torque.append(dict(traseu=name,F_resist_N=drag,mu_tambur=mu,masa_redusa_kg=mass,
                   F_tangent_N=force,T_slaba_N=low,T_tare_N=low+force,M_tambur_Nm=motor,
                   delta_HTD_N=htd,T0_limita_inferioara_HTD_N=htd/2 if htd else '',
                   M_reductor_Nm=motor/(.95 if name=='A' else 1) if name!='28' else ''))
    write('Cupluri',torque)
    assert len(torque)==45 and len(speeds)==30
    print(len(arcs),'pozitii,',len(torque),'scenarii,',len(speeds),'viteze')
    print('Frx,delta_T_max',1824*84/(64+41.75),20*2*pi/.13)

if __name__=='__main__':calculate()
