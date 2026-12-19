"""Secțiuni F12-P1 cu operații în mm, rezultate de regresie (nu rețete)."""
from baza import *
from predare import handoff
from sectiune import section
import io

THICK=(14,15,16,18,20,22,24)
CLOSE=-65.

def file(name,text):
    path=HERE/name
    if '--check' in sys.argv:assert path.read_bytes()==text.encode('utf-8'),path
    else:path.write_bytes(text.encode('utf-8'))


def table(name,rows):
    f=io.StringIO(newline='');w=csv.writer(f,delimiter=';',lineterminator='\n')
    w.writerow(rows[0]);
    for row in rows:
        assert list(row)==list(rows[0]); w.writerow([round(float(q),5) if isinstance(q,(float,np.floating)) else q for q in row.values()])
    file(name+'.csv',f.getvalue())


def nip(k,g):
    pts=axes(k,g);_,length,wrap=F.loop(pts);target=F.loop(axes(k))[1]
    ids=[3,4] if k=='a' else [-1,-2]
    runs=[sh.LineString(F.tangent(a,b)) for a,b in zip(pts,pts[1:]+pts[:1])]
    gap=min(line.distance(sh.Point(y,z))-abs(r) for i,line in enumerate(runs) for j,(y,z,r) in enumerate(pts)
            if j not in (i,(i+1)%len(pts)))
    assert max(map(abs,wrap))<270 and min(abs(wrap[j]) for j in ids)>1 and gap>0
    lo,hi=-12,12
    for _ in range(28):
        t=(lo+hi)/2
        if F.loop(axes(k,g,t))[1]>target:hi=t
        else:lo=t
    assert abs(F.loop(axes(k,g,t))[1]-target)<1e-5
    return dict(banda=19 if k=='a' else 20,g=g,L0=target,L=length,delta=length-target,
                corectie_ideala_mm=t,alungire_procent=100*(length/target-1),
                infasurare_sus=abs(wrap[ids[0]]),infasurare_jos=abs(wrap[ids[1]]),
                min_segment_alta_rola=gap,reactie_sus_pe_T=2*sin(abs(radians(wrap[ids[0]]))/2),
                reactie_jos_pe_T=2*sin(abs(radians(wrap[ids[1]]))/2))


def scan(p,objs):
    old=[sh.hausdorff_distance(profile(key),p[key]) for key in 'ab'];assert max(old)<.016
    beds=[section(objs[k],677) for k in ('Pat_F1A','Pat_F1B')]
    swept=sh.union(tongue(TOP),tongue(DIP)).convex_hull
    runs=[];tests=[]
    for g in np.arange(GP,GX+.1,.5):
        q=pair(p,g)
        for key in 'ab':runs.append(nip(key,g))
        vals=dict(g=g,g_real=q['a'].distance(q['b']),j_A=swept.distance(q['a']),j_B=swept.distance(q['b']),
                  buza_A=swept.distance(q['la']),buza_B=swept.distance(q['lb']),j_buza19=q['a'].distance(q['la']),
                  j_buza20=q['b'].distance(q['lb']),pat19=q['a'].distance(beds[0]),pat20=q['b'].distance(beds[1]),
                  angajare=abs(ZU-DIP)/abs(v[1])-abs(g-GN)*abs(n[1]/n[0])/2-1.05)
        assert abs(vals['g_real']-g)<.001 and min(vals['pat19'],vals['pat20'])>.0008
        assert abs(min(vals['j_A'],vals['j_B'])-((g-TH)/2))<.0001
        tests.append(vals)
    table('Bucle',runs);table('Canal',tests)
    # Coborârea unui braț de 31P comandat înainte de încuierea în 49 ar lovi 34.
    park=sh.Point(lever(PARK)[0]);active=sh.Point(lever(pregrip(contours()[49],40)[0])[0]);rows=[]
    shaft=sh.Point(2501.,392.85).buffer(12.55)
    for a,floor,roller in stroke():
        segment=sh.LineString([PIV,lever(PARK)[0]])
        rows.append(dict(unghi35=a,j_rola31P_34=park.distance(floor)-RP,j_brat31P_34=segment.distance(floor)-9,
                    j_rola31P_35=park.distance(roller)-RP,j_brat31P_35=segment.distance(roller)-9,
                    j_rola31P_axComun=park.distance(shaft)-RP,
                    j_pretins_31P_coborat_t40=active.distance(floor)-RP))
    assert min(r['j_rola31P_34'] for r in rows)>26 and rows[0]['j_pretins_31P_coborat_t40']<0
    table('Cursa35',rows)
    area=sh.box(2390,409,2800,580)
    for s in contours().values():
        assert min(f.intersection(area).hausdorff_distance(s.intersection(area)) for _,f,_ in stroke())<.001
    floor=contours()[49];rotor=stroke()[-1][2]; lever_rows=[]
    # Triunghi ce cuprinde întregul segment pivot–rolă pe intervalul de
    # înălțimi folosit de solverul Proces, nu doar o coardă între două capete.
    def arm_sector(key):
        y,z,r,sign=PRES[key]
        lo,hi=(470,566) if key=='31A' else (435,550)
        dz=[min(lo-z,0),max(hi-z,0)]
        return sh.MultiPoint([[y,z]]+[[y+sign*r,z+h*r/sqrt(r*r-h*h)] for h in dz]).convex_hull
    a31=arm_sector('31A');a32=arm_sector('32');A=profile('a',GP);B=profile('b',GP)
    for a in np.linspace(PARK,CLOSE,201):
        e,pt,l,moment=lever(a);c=sh.Point(e);line=sh.LineString([pt,e]);act=sh.LineString([pt,FIX])
        curr=dict(unghi=a,Y=e[0],Z=e[1],interax=l,brat_util=moment,
             j_rola34=c.distance(floor)-RP,j_rola35=c.distance(rotor)-RP,j_brat34=line.distance(floor)-9,
             j_brat35=line.distance(rotor)-9,j_rola31A=c.distance(a31)-RP-R,j_rola32=c.distance(a32)-RP-R,
             j_rolaJ40=c.distance(p['jet'])-RP,
             j_raza_43=c.distance(sh.LineString([(2575,547),(2380,547-195*math.tan(radians(43)))]))-RP,j_rola19=c.distance(A)-RP,j_rola20=c.distance(B)-RP,
             j_actuator19_X=527-(501.5+8.5),j_actuator_ax31A=act.distance(sh.Point(PIV))-9-10)
        # La 31A și actuator planele X separă brațele; verificarea explicită este în verificare.py.
        assert min(x for k,x in curr.items() if k.startswith('j_'))>0,curr
        lever_rows.append(curr)
    table('Balansier',lever_rows)
    inv=gaps(pair(p,GP),sweep(66,-4),0)
    assert inv['j_banda_20']==0 and inv['j_buza_A']<1.5
    return dict(abatere_reconstructie=old,lungime_paralela=(ZU-ZD)/(-v[1]),reglaj_Y=span/(2*n[0]),
        g_pilotat=GN,unghi_verticala=degrees(atan2(v[0],-v[1])),cursa_limba=RUN,Y_Z925=med(925)[0],
        minime_31P={k:min(r[k] for r in lever_rows) for k in lever_rows[0] if k not in ('Y','Z','unghi')},
        minime_index={k:min(r[k] for r in rows) for k in rows[0] if k!='unghi35'},
        varianta_respinsa_pivot=inv)


def cases(p):
    sequence=[];results=[];witness=[]
    for t in THICK:
        q=pair(p,t);z,left,right,y,d=channel(q);zc=(z[1:]+z[:-1])/2
        length=np.hypot(np.diff(z),np.diff(y));via=length[zc<ZD].sum()
        for datum in (ZU,DIP):
            for speed in (160,220,300):
                brake=speed*.04+speed**2/(2*800)+speed*.010
                egress=length[zc<datum].sum();last_nip=egress-via
                witness.append(dict(t6=t,Z_front_origine=datum,v=speed,frana_cu_pas=brake,
                      pana_la_iesire=egress,pana_la_nip_jos=last_nip,
                      la_260_fata_de_iesire=egress-260-brake,la_125_fata_de_nip=last_nip-125-brake))
        vertical=y[-1]-lever(PARK)[0][0]-RP-t/2
        assert vertical>2
        assert abs(d[(z<810)&(z>660)].max()-t)<1e-5
        for w in (700,500):
            rows,unit=handoff(q,0,w,t);large=w==700
            for r in rows:sequence.append(r)
            last=rows[-1];den=last['acoperire_32']; da=unit['dist_31A'];db=da+(350 if large else 450)-unit['marja_31B']
            a=yp=distance=d32=overlap=slack=l=toA=None
            if large:
                a,yp=pregrip(contours()[49],2*t)
                _,s,_=trace(contours()[49],2*t);distance=s(y[-1])-s(yp);d32=den
                overlap=d32-distance;slack=350-last['cadere']-via-distance
                l=lever(a)[2];toA=350-da+distance
            else:slack=450-last['cadere']-via-da
            err=5+(w/3/2)*sin(radians(1))+.01*350
            reserve=(GX-TH-t)/2-U
            results.append(dict(W=w,t3=t/2,t6=t,t_iesire=t*(2 if large else 1),
               g_cu_limba_minim=t+TH+2*U,rezerva_per_fata=reserve,rezerva_cu_decentrare_1=reserve-1,
               suprainchidere_fata_de_liber=t-GP-U,dist_nip_iesire=via,
               rezerva_laterala_in_parcare=vertical,rest_la_aterizare=last['rest_la_aterizare'],cadere_49=last['cadere'],
               dist_31A=da,dist_31B=db,marja_31A_din_iesire=unit['marja_31A'],
               marja_31A_din_nip=unit['marja_31A']-via,unghi_31P=a,interax_31P=l,Y_contact31P=yp,
               dist_31P=distance,eliberare_32=d32,acoperire_32_31P=overlap,marja_nip_preluare=slack,
               marja_31P_31A=toA,marja_31A_31B=unit['marja_31B'],
               eroare_scenariu=err,marja_nip_cu_erori=slack-err,
               acoperire_cu_erori=overlap-err if large else None,
               interval_31P_s_la_160=distance/160 if large else None))
    table('Grosimi',results);table('Index',sequence);table('Martori',witness)
    assert min(r['la_125_fata_de_nip'] for r in witness if r['v']==160)>11
    assert max(r['la_260_fata_de_iesire'] for r in witness)<0
    # Referință din fișier propriu Proces, nu din distanțe recalculate implicit pe alt B.
    with (D/'predare.csv').open(encoding='utf-8-sig') as fd:
        prev=list(csv.DictReader(fd,delimiter=';'))
    old=next(float(r['dist_libera_32_31A']) for r in prev if (r['W'],r['B'],r['t6'])==('700','0','20'))
    valid=next(r for r in results if r['W']==700 and r['t6']==20)
    assert abs(valid['dist_31A']-valid['eliberare_32']-old)<.01
    assert valid['marja_31A_din_nip']<0<valid['marja_nip_preluare'] and valid['acoperire_32_31P']>11
    assert results[0]['acoperire_32_31P']<0 and results[-1]['rezerva_per_fata']==0
    assert abs(next(r for r in sequence if r['W']==700 and r['t6']==20 and r['pozitie']==49)['avans_arc_fix']-57.9056)<.001
    assert min(r['marja_nip_preluare'] for r in results)>45


def run():
    p,meta,o=read_machine(True)
    checks=scan(p,o);cases(p)
    checks.update(sha256=meta['sha256'],referinta='C380-M / Proces P01 / W700 la B=0, W500 alternativ B=0')
    file('Repere.json',json.dumps(checks,indent=2,ensure_ascii=False)+'\n');print('OK calcule: F12-P1')

if __name__=='__main__':run()
