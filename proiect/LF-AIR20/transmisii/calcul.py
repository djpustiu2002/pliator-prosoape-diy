"""C380 – comparație parametrică în SI. Fără I/O către utilaj."""
import csv
import io
import sys
from math import asin, degrees, hypot, pi, radians, sin, sqrt, tanh
from pathlib import Path

HERE = Path(__file__).resolve().parent
ACC = .8
G = 9.81
SPEEDS = (10, 20, 30, 40)
# nr. benzi și câmpuri de contact (pat, lățime însumată m, număr benzi).
DECK = {'A': (14, [('LF_C', .304,8), ('LF_S', .135,3), ('LF_D', .135,3), ('F1A',.304,8)]),
        'B0': (5, [('F1B',.400,5)]), '34_47': (5, [('Evac34',.400,5)]),
        '34_49': (5, [('Evac34',.400,5)]), '28': (10, [('R17',.950,10)])}
# μk, μs, apăsare N, deviație la fiecare capăt în grade, rezistențe
# suplimentare N, masă echivalentă presoare kg, μ tambur
SCENARIOS = {'redus': (.10, .14, 0, 0, 10, 0, .35),
             'mediu': (.20, .28, 20, 1, 25, 2, .25),
             'sever': (.35, .50, 40, 2, 60, 4, .15)}
# turație nominală, cuplu, J rotor kg·m², putere W. La 28 doar ipoteză J.
MOTORS = {'A': (1441, 2.47, .00098, 370), 'B0': (1440, 1.67, .00075, 250),
          '34_47': (1440, 1.67, .00075, 250), '34_49': (1440, 1.67, .00075, 250),
          '28': (700, 250*60/(700*2*pi), .002, 250)}


def read(name):
    with (HERE.parent / 'actionari' / (name+'.csv')).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f, delimiter=';'))


def save(name, table):
    out = io.StringIO(newline='')
    w = csv.DictWriter(out, fieldnames=table[0], delimiter=';', lineterminator='\n')
    w.writeheader()
    for row in table:
        w.writerow({k: round(v, 8) if isinstance(v, float) else v for k,v in row.items()})
    p = HERE / (name+'.csv')
    if '--check' in sys.argv:
        assert p.read_text(encoding='utf-8-sig') == out.getvalue(), name
    else:
        p.write_bytes(out.getvalue().encode('utf-8-sig'))
    print(name, len(table))


def stage(mode):
    """Interax, unghi, raze efective pentru viteză medie, anvelopă inerțială."""
    if mode == '5M':
        z, Z, p = 24, 60, .005
        r, R = z*p/(2*pi), Z*p/(2*pi)
        lo, hi = R-r, .3
        for _ in range(60):
            c = (lo+hi)/2
            length = 2*sqrt(c*c-(R-r)**2)+pi*(R+r)+2*(R-r)*asin((R-r)/c)
            if length < .55:
                lo = c
            else:
                hi = c
        assert abs(length-.55) < 1e-10
        return c, pi-2*asin((R-r)/c), r, R, .042, .09435, .028, .030, .055, .96
    if mode == '08B':
        z, Z, p = 18, 45, .0127
        x = 64-(z+Z)/2
        c = p*(x+sqrt(x*x-8*((Z-z)/(2*pi))**2))/4
        d, D = p/sin(pi/z), p/sin(pi/Z)
        return c, pi-2*asin((D-d)/(2*c)), z*p/(2*pi), Z*p/(2*pi), .081, .193, .028, .030, .65, .95
    assert mode=='R17'
    return .1547, pi-2*asin(.05/.1547), .0263, .0763, .05, .15, .028, .028, .05, .94


def disk(d, b):
    return 7850*pi*d**4*b/32


def run():
    roles = read('Role')
    selected = {k['traseu']:k for k in roles if k['selectie']=='True'}
    eq = {k['traseu']:float(k['masa_redusa_kg']) for k in read('Cupluri')}
    assert float(selected['A']['arc_grade']) == 180
    assert any(k['traseu']=='34_49' and k['pozitie']=='5' and float(k['arc_grade'])==0 for k in roles)
    assert eq['34_49'] < eq['34_47']
    rates, fric, drive, fatigue = [], [], [], []
    with (HERE.parent/'mese/Paturi.csv').open(encoding='utf-8-sig') as f:
        beds={row['grup']:row for row in csv.DictReader(f,delimiter=';')}
    beds['R17']=dict(L=hypot(355,38.5),unghi=6.19)
    for axis, (nb, fields) in DECK.items():
        area = sum(float(beds[k]['L'])*b/1000 for k,b,_ in fields)
        incline = max(abs(float(beds[k]['unghi'])) for k,_,_ in fields)
        contacts = sum(n for _,_,n in fields)
        D = float(selected[axis]['D_neutru'])
        rad = D/2000
        theta = radians(float(selected[axis]['arc_grade']))
        rated, nominal, jm, power = MOTORS[axis]
        variants = [('4p',1400,i) for i in (6,8,9,10)]
        variants += [('8p',700,4), ('NMRV040',1370,20), ('IEC71',rated if axis!='28' else 1440,6.25)]
        if axis=='28':
            variants += [('R17',700,152.6/52.6)]
        for name, motor, i in variants:
            for speed in SPEEDS:
                v = speed/60
                rpm = v*60/(2*pi*rad)
                step = pi*D/600
                stop = 1000*(.04*v+v*v/(2*ACC))
                rates.append(dict(ax=axis,tip=name,n_nom=motor,i=i,D_mm=D,v_nom_m_min=2*pi*rad*motor/i,
                    v_m_min=speed,rpm_tambur=rpm,rpm_motor=rpm*i,Hz_indicativ=50*rpm*i/motor,
                    peste_nominal=rpm*i>motor,encoder_mm_imp=step,imp_s=1000*v/step,
                    oprire_mm=stop,imp_anticipare=stop/step,t_inversare_s=2*v/ACC))
        for W,L in [(500,900),(700,1400)]:
            if W==500 and axis=='34_47':
                continue
            for gsm in (500,600):
                cloth = W*L*gsm*1e-9
                for case,(mk,ms,press,turn,other,added,mu) in SCENARIOS.items():
                    # Încărcare gravitațională completă, exclusiv ascendentă.
                    pres, extra = (0,0) if axis=='28' else (press,added)
                    m = eq[axis] - .972 + cloth + extra
                    grade = cloth*G*sin(radians(incline))
                    tag = dict(ax=axis,W=W,g_m2=gsm,caz=case)
                    for t0 in (10,20,40):
                        N = (1.8*area+cloth)*G + pres + 2*contacts*t0*sin(radians(turn))
                        F = N*mk+grade+other
                        peak = N*ms+grade+other+ACC*m
                        cap = 2*tanh(mu*theta/2)
                        # T0 apare și în N. Forța minimă implică rezolvarea
                        # inegalității în T0 la aceeași deviație de intrare.
                        k = nb*cap-2*contacts*ms*sin(radians(turn))
                        min_t = (peak-2*ms*contacts*t0*sin(radians(turn)))/k if k>0 else None
                        fric.append(dict(**tag,masa_textil_kg=cloth,masa_redusa_kg=m,benzi=nb,T0_banda_N=t0,
                            mu_k=mk,mu_s=ms,mu_tambur=mu,apasare_N=pres,unghi_dev_grade=turn,
                            pat_m2=area,contacte=contacts,N_pat=N,F_pat_N=N*mk,F_alte_N=other,F_panta_N=grade,F_mers_N=F,
                            F_varf_N=peak,M_varf_Nm=peak*rad,tractiune_limita_N=nb*t0*cap,
                            rezerva_N=nb*t0*cap-peak,T0_min_banda_N=min_t,
                            rezerva_doar_8_centrale_N=8*t0*cap-peak if axis=='A' else None))
                        if t0!=20 or gsm!=600:
                            continue
                        for mode in (('R17',) if axis=='28' else (('5M','08B','5M-A') if axis=='A' else ('5M','08B'))):
                            c,wrap,r,R,d1,d2,b1,b2,mb,eta = stage('5M' if mode=='5M-A' else mode)
                            two = mode!='R17'
                            r2,Dmid,dout=r,d2,d2
                            if mode=='5M-A':
                                # Raport neuniform. Gabarite de disc, anvelope de masă.
                                c=.171422967
                                R=75*.005/(2*pi)
                                wrap=pi-2*asin((R-r)/c)
                                r2=20*.005/(2*pi)
                                Dmid=2*R-.00114
                                dout=4*r2-.00114
                            i1=R/r
                            i2=2 if mode=='5M-A' else (i1 if two else 1)
                            i=i1*i2
                            # Volane echivalente pe fiecare arbore. Masa curelei
                            # ori lanțului se reduce la arborele pinionului mic.
                            jo = disk(dout,b2)+m*rad**2
                            ji = disk(Dmid,b2)+disk(d1,b1)+disk(.020,.18)+mb*r2*r2 if two else 0
                            jin = jm+disk(d1,b1)+mb*r*r
                            jr = jin+ji/i1**2+jo/i**2
                            ao = ACC/rad
                            mi = ji*ao*i2
                            accel_m = jin*ao*i
                            out = peak*rad + disk(dout,b2)*ao
                            lin = out/(i2 if two else i1)/eta+mi
                            pin = lin/i1/eta if two else lin
                            eta_tot = eta**(1+two)
                            cruise = F*rad/(i*eta_tot)
                            accel = cruise+(jo*ao/(i2 if two else i1)/eta+mi)/(i1*eta if two else 1)+accel_m
                            tq = pin+accel_m
                            # Oprire fără disipare prin frecare, plus termenul
                            # gravitațional în sens descendent.
                            braking = jr*ao*i+grade*rad/i
                            dt1,dt2 = pin/r,lin/r2 if two else 0
                            for speed in SPEEDS:
                                v = speed/60
                                w = v*i/rad
                                t = v/ACC
                                energy = .5*jr*w*w + grade*v*v/(2*ACC)
                                # Ipoteză locală cu două porniri și opriri în 6 s.
                                rms = sqrt((2*t*(accel**2+braking**2)+(6-4*t)*cruise**2)/6)
                                assert 4*t<6 and tq>accel>cruise and dt1>0
                                assert abs(tq-accel-(peak-F-ACC*m)*rad/(i*eta_tot))<1e-8
                                drive.append(dict(**tag,mode=mode,v_m_min=speed,i=i,C_mm=1000*c,
                                    arc_deg=degrees(wrap),v_transmisie_1_m_s=w*r,
                                    v_transmisie_2_m_s=w*r2/i1 if two else None,J_rotor=jm,
                                    J_total_motor=jr,J_sarcina_div_J_rotor=(jr-jm)/jm,
                                    P_mers_W=F*v/eta_tot,M_mers_Nm=cruise,M_acc_Nm=accel,
                                    M_varf_Nm=tq,M_frana_fara_pierderi_Nm=braking,M_RMS_Nm=rms,
                                    M_nom_Nm=nominal,raport_RMS=rms/nominal,raport_varf=tq/nominal,
                                    P_nom_W=power,rpm=w*30/pi,Hz_indicativ=50*w*30/pi/rated,
                                    E_oprire_J=energy,P_frana_varf_W=braking*w,
                                    P_frana_med_W=2*energy/6,delta_T1_N=dt1,delta_T2_N=dt2 if two else None))
                            if mode not in ('5M','5M-A'):
                                continue
                            # Pretensionare de studiu. Furnizorul va prescrie valoarea reală.
                            T1,T2 = max(60,.75*dt1),max(100,.75*dt2)
                            for dia in (18,20,25):
                                for e in (40,80):
                                    sig = 2*32*2*T2*e/(pi*dia**3)
                                    tau = 2*16*out*1000/(pi*dia**3)
                                    fatigue.append(dict(**tag,mode=mode,fus_mm=dia,consola_mm=e,
                                        T01_N=T1,T02_N=T2,T1_fort_N=T1+dt1/2,T2_fort_N=T2+dt2/2,
                                        radial_motor_N=2*T1,limita_ABB_x17_75_N=545-80*17.75/30,
                                        radial_intermediaire_majorant_N=2*(T1+T2),
                                        radial_sortie_transmission_N=2*T2,radial_bandes_N=2*nb*t0,
                                        sigma_flexion_MPa=sig,tau_MPa=tau,
                                        anduranta_necesara_n2_MPa=2*hypot(sig,sqrt(3)*tau)))
    assert [len(t) for t in (rates,fric,drive,fatigue)] == [144,162,216,162]
    assert abs(stage('5M')[0]-.167544779)<1e-8
    assert abs(next(r['oprire_mm'] for r in rates if r['v_m_min']==30)-176.25)<1e-6
    for name,table in [('Rapoarte',rates),('Frecare',fric),('Actionari',drive),('Fusuri',fatigue)]:
        save(name,table)


if __name__ == '__main__':
    run()
