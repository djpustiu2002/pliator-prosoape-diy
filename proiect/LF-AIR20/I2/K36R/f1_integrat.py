#!/usr/bin/env python3
"""F1 K36R • adaptat din ../F1/verifica.py | control pe STEP reimportat. Nu corectează datele și nu trimite comenzi.
python -B f1_integrat.py; procedura inspect stroke este separată.
"""
import os,sys,json,csv,hashlib,math,lzma
os.environ['OPENBLAS_NUM_THREADS']='1';sys.dont_write_bytecode=True
from pathlib import Path
RDIR=Path(__file__).resolve().parent;sys.path.insert(0,str(RDIR.parent/"F1"))
from model import D,I,b,P,X,Y,Z,cub,RHO
from pathlib import Path
from math import sqrt,hypot,pi,asin,sin,cos,atan2,degrees
from itertools import product,combinations

BASE=False
AB=RDIR/'AB'/'AB.step';CADRU=D.parent/'K36'/'Cadru.step'; STEP=D/'F1.step'; T=RDIR/'.control'; T.mkdir(exist_ok=True)
EPS=2e-5;A='F1_21_mob_';B='F1_22_mob_';V='F1_Z_';TIP=V+'Limba';R=31;L=hypot(140,30)

def restored(path):
    if path.is_file():return path
    if not Path(str(path)+'.xz').is_file():raise FileNotFoundError(path)
    t=T/(path.parent.name+'_'+path.name)
    t.write_bytes(lzma.decompress(Path(str(path)+'.xz').read_bytes()))
    return t

def read(path):
    o=b.import_step(restored(path)); Q={s.label:s for s in o.children}
    assert len(Q)==len(o.children)==len(o.solids()) and all(k and len(q.solids())==1 for k,q in Q.items())
    return Q

def sha(p):return hashlib.sha256(restored(p).read_bytes()).hexdigest()
def save(n,r): (RDIR/"F1_integrat.json").write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def delta(h):return asin((h-30)/L)-atan2(-30,140)
def yreach(h):return sqrt(L*L-(h-30)**2)
def group(k):return next((g for g in (A,B,V) if k.startswith(g)),None)
def bbox(s):
    q=s.bounding_box(); return tuple(q.min)+tuple(q.max)
def sweep(a,w):return tuple(a[k]+min(0,w[k]) for k in range(3))+tuple(a[k+3]+max(0,w[k]) for k in range(3))
def gap(a,c):return math.sqrt(sum(max(0,a[i]-c[i+3],c[i]-a[i+3])**2 for i in range(3)))
def must(a,c):assert abs(a-c)<EPS,(a,c)
def fmt(q):return round(q,5)

def static(F,U):
    Q={k:bbox(s) for k,s in F.items()};D2={k:bbox(s) for k,s in U.items()}
    for k,q in Q.items():
        assert q[1]>=2540-EPS and q[4]<=3100+EPS and q[2]>=680-EPS
        if q[2]<950-EPS:assert 220-EPS<=q[0] and (q[3]<=260+EPS or q[0]>=1140-EPS) and q[3]<=1180+EPS
    for i,q in enumerate([540,2808,1010,860,2812,1190]):must(Q[TIP][i],q)
    for g,y in [(A,2730),(B,2890)]:
        for i,q in enumerate([525,y-31,950,875,y+31,1012]):must(Q[g+'rot_Mantaua'][i],q)
    assert all(k.isascii() and p.color is not None and p.is_valid and p.volume>0 for k,p in F.items())
    con=[];minsep=1e5
    for k,l in combinations(F,2):
        if gap(Q[k],Q[l])>.51:continue
        d=F[k].distance_to(F[l]);assert math.isfinite(d)
        if d<EPS:
            ss=F[k].intersect(F[l]);excess=0 if not ss else sum(abs(s.volume) for s in ss.solids())
            assert excess<.0001,(k,l,excess)
            con.append((k,l))
        else:minsep=min(d,minsep)
    anchor={'F1_Picior_S_21'}
    for _ in F:
        for x,y in con:
            if x in anchor or y in anchor:anchor.update([x,y])
    assert len(anchor)==len(F),set(F)-anchor
    # Excepție urmărită: același pivot, suprafață de reținere axială. Joc radial citit separat.
    for p in ['21','22']:
        for t in ['S','D']:
            a='F1_'+p+'_mob_';shaft=F['F1_'+p+'_Pivot_'+t];u=F[a+'Bucsa_'+t];arm=F[a+'Brat_'+t]
            diam=lambda s:{round(e.radius*2,4) for e in s.edges() if e.geom_type==b.GeomType.CIRCLE}
            assert 12.1 in diam(u) and 12 in diam(shaft) and 16 in diam(arm) and 6.6 in diam(arm)
            must(u.distance_to(F['F1_Ureche_'+p+'_'+t]),.25)
            must(arm.distance_to(F['F1_Punte_'+p]),1.25)
            must(arm.distance_to(F[a+'Ax']),.2)
            must(F[a+'Distantier_'+t].distance_to(F[a+'Ax']),.1)
    assert 10 in [round(e.radius*2,4) for e in F['F1_Z_Tija'].edges() if e.geom_type==b.GeomType.CIRCLE]
    must(F[V+'Tija'].distance_to(F['F1_SMC_Corp']),.1)
    out={'nr_solide':len(F),'validitate':True,'perechi_F1':len(F)*(len(F)-1)//2,'contacte_F1':len(con),'intersectii_volumice_F1':0,'coerenta_retea_contact':True,'joc_min_departajat':fmt(minsep)}
    return Q,D2,out

def positions(F,Q):
    # Anvelope pe întregul interval: bornele funcțiilor monotone în h ∈ [0,15].
    # Braț: capsula Ø32; talonul coboară, rola urcă. X este invariant. Corpurile de la rolă
    # sunt axe de revoluție sau (capetele CHC) incluse în cilindrul plin echivalent.
    E={}
    for k,q in Q.items():
        g=group(k)
        if not g:E[k]=q;continue
        if g==V:E[k]=sweep(q,[0,0,-141.5]);continue
        yp=I[g[3:5]]['pivot_YZ'][0];sgn=1 if g==A else -1
        if 'Bucsa' in k:E[k]=q
        elif 'Brat' in k:
            yi,yj=sorted([yp-sgn*31.5/140*yreach(15),yp+sgn*yreach(15)])
            E[k]=(q[0],yi-16,965,q[3],yj+16,1033.75)
        else:E[k]=sweep(q,[0,sgn*(yreach(15)-140),15])
    cand=[]
    for k,l in combinations(F,2):
        if group(k)==group(l):continue
        if gap(E[k],E[l])<EPS:
            # Alunecare ideală sau reținere axială a pivotului; invariante prin simetrie.
            if ('Pivot' in k+l and ('Brat' in k+l or 'Bucsa' in k+l)) or ('SMC_Corp' in l and ('Tija' in k or 'Ghidaj' in k)):
                cand.append([k,l]);continue
            raise RuntimeError((k,l,E[k],E[l]))
    structural=min(p[2] for k,p in E.items() if group(k) in [A,B] and 'rot_Mantaua' not in k)
    assert structural>=951-EPS
    arm_z=min(p[2] for k,p in E.items() if '_Brat_' in k)
    assert arm_z>=965-EPS
    y_min=min(p[1] for p in E.values());y_max=max(p[4] for p in E.values())
    for k,p in E.items():assert p[1]>=2540-EPS and p[4]<=3100+EPS,k
    # Măsurători independente pe BRep, inclusiv în poziții intermediare.
    md=[]
    for i in range(61):
        h=i/4
        for m in [A,B]:
            yp,zp=I[m[3:5]]['pivot_YZ'];sgn=1 if m==A else -1
            r=b.Axis((700,yp,zp),(1,0,0));t=sgn*degrees(delta(h))
            skin=F[m+'rot_Mantaua'].rotate(r,t);sa=bbox(skin)
            must(sa[2],950+h);must((sa[1]+sa[4])/2,yp+sgn*yreach(h))
            arm=F[m+'Brat_S'].rotate(r,t)
            must(arm.distance_to(F['F1_Punte_'+m[3:5]]),1.25+31.5*h/140)
            if i%4==0:
                blade=P(0,0,-140)*F[TIP];d=skin.distance_to(blade)
                must(d,abs(yp-2810)-yreach(h)-33);md.append(d)
    return E,{'joc_invelis_limba':fmt(min(md)),'interval_h':[0,15],'unghi_max_abs_grade':fmt(degrees(delta(15))),'deriva_pana_la_h15':fmt(yreach(15)-140),'esantioane_h_pe_rola':61,'h_limita_talon':fmt(-1.25*140/31.5),'rezerva_Z_brate':fmt(arm_z-950),'Y_dinamic':[fmt(y_min),fmt(y_max)],'rezerva_Z_fara_strat_PU':fmt(structural-950),'perechi_neexcluse_din_anvelope':cand}

def transport(F,U,Q,D2,E):
    # Coordonate reale: toate benzile în registru, A fix, B mișcat inclusiv motoarele.
    # Control explicit inclusiv motoarele care depășesc cota mesei. Nicio excludere din produsul E×W.
    high={n:v for n,v in D2.items() if v[5]>950+EPS}
    assert set(high)=={'A_Motor_rezerva','B_Motor_rezerva'}
    centres=list(range(322,1079,54)) if BASE else [350,404,458,*range(538,863,54),942,996,1050]
    ac='A_Banda_08' if BASE else 'A_Banda_07'
    for g,xc,edge in [('A',centres,2793),('B',range(484,917,54),2827)]:
        for i,centre in enumerate(xc):
            x=D2[f'{g}_Banda_{i+1:02}'];must(x[0],centre-25.5);must(x[3]-x[0],51);must(x[5],950);must(x[4 if g=='A' else 1],edge)
    W={k:(sweep(q,[0,-24,0]) if k.startswith('B_') else q) for k,q in D2.items()}
    motor={k:min(gap(W[k],v) for v in E.values()) for k in high}
    assert all(d>400 for d in motor.values()),motor
    holds=[]; min_other=1e5
    for k,v in product(E,W):
        if k==TIP:continue
        d=gap(E[k],W[v]);
        if d<EPS:
            assert 'rot_Mantaua' in k and v.startswith(('A' if group(k)==A else 'B')+'_Banda_'),(k,v)
            must(F[k].distance_to(U[v]),0);holds.append([k,v])
        else:min_other=min(d,min_other)
    assert len(holds)==14
    # Atât timp cât z < 950, b≤14. Cu z≥1010 se poate parcurge b=0..24.
    for k,v in W.items():
        wall=sweep(D2[k],[0,-14,0]) if k.startswith('B_') else D2[k]
        assert gap(E[TIP],wall)>=1-EPS,k
        assert gap(Q[TIP],v)>=60-EPS,k
    lo=P(0,0,-140)*F[TIP];dmin=[]
    for a in [0,5,7,10,14,15,18,24]:
        bt=P(0,-a,0)*U['B_Banda_05'];d=lo.distance_to(bt)
        must(d,max(15-a,0));must(lo.distance_to(U[ac]),15)
        ov=lo.intersect(bt);ov=0 if not ov else sum(s.volume for s in ov.solids());dmin.append([a,fmt(d),fmt(ov)])
    assert dmin[6][2]>0
    for k,v in [(A,ac),(B,'B_Banda_05')]:
        yp,zp=I[k[3:5]]['pivot_YZ'];s=1 if k==A else -1
        for h,a in product(range(16),[0,12,24]):
            skin=F[k+'rot_Mantaua'].rotate(b.Axis((700,yp,zp),(1,0,0)),s*degrees(delta(h)))
            must(skin.distance_to(P(0,-a if k==B else 0,0)*U[v]),h)
    # Măsurăm reazemul plan, nu doar capătul rotunjit. La B cazul limită este b=0.
    rA=D2['A_Pat'][4]-1.15-(2590+yreach(15))
    rB=(3030-yreach(15))-(D2['B_Pat'][1]+1.15)
    assert min(rA,rB)>4
    assert not any('Contrapat' in k for k in D2)
    return {'margine_de_pat_plan_AB':[fmt(rA),fmt(rB)],'contrapat_vertical':False,'priza_textila':'neverificată','distante_min_AABB_F1_motoare_mm':{k:fmt(v) for k,v in motor.items()},'corpuri_AB':len(U),'perechi_F1_AB':len(W)*len(E),'contacte_manta_benzi':holds,'joc_min_rest_fara_limba_si_contacte':fmt(min_other),'joc_sub_limba_parcata':60,'limba_jos_b_joc_B_suprapunere_mm3_pe_1_banda':dmin}

def maintenance(F,U,Q,D2):
    # Mișcări separate, fără material, B deschisă, portal susținut. Mostre și scule nu se exportă.
    ret={}
    for m in [A,B]:
        i=1 if m==A else -1
        shift=[0,-i*300,0];mc={n:v for n,v in Q.items() if n.startswith(m)}
        # La repaus pe benzi se ridică grupul sprijinit paralel cu 0,7 după scoaterea pivoților.
        lo=1e5
        for k,q in mc.items():
            bx=sweep(sweep(q,[0,0,.7]),shift)
            for l,x in Q.items():
                if l in mc or l.startswith('F1_'+m[3:5]+'_Pivot'):continue
                lo=min(lo,gap(bx,x))
            for l,x in D2.items():
                assert gap(bx,x)>EPS or ('Mantaua' in k and '_Banda_' in l),(k,l)
                assert q[2]>=x[5]-EPS or gap(bx,x)>EPS
        assert lo>=.24,(m,lo)
        ret['joc_iesire_'+m[3:5]]=fmt(lo)
        assert all(gap(tuple(q[j]+shift[j%3] for j in range(6)),(0,2540,0,1400,3100,2000))>EPS for q in mc.values())
    # Chei de sus prin ambele profile și șuruburi retrase cu cap Ø13.
    for x,y in product((240,1160),(2590,3030)):
        probe=Z(x,y,1000.01,14,215)
        for n in Q:
            if n.startswith(('F1_Portal_','F1_Picior_','F1_Talpa_')):continue
            if gap(Q[n],bbox(probe))<1.95:assert F[n].distance_to(probe)>=1.99,n
    # Extragem limba după cele patru M5. Alunecare prin canalul L01 (joc selectat la montaj).
    # O ieșire directă pe X după coborâre lovește grinda laterală. Evităm și capetele celor patru M6.
    path=[[0,0,-28],[0,-32,0],[0,0,66],[670,0,0]];a=Q[TIP];g=[]
    for step,travel in enumerate(path):
        bx=sweep(a,travel);min_out=1e5
        for l,x in (Q|D2).items():
            if l.startswith(V+'Fix_limba') or l==TIP or (step==0 and l==V+'Suport'):continue
            min_out=min(min_out,gap(bx,x));assert gap(bx,x)>=1-EPS,(step,l,gap(bx,x))
        g.append(fmt(min_out));a=tuple(a[j]+travel[j%3] for j in range(6))
    ret['iesire_limba']=dict(incremente_XYZ=path,joc_min_inclusiv_capete=g)
    return ret

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Fără -O')
    initial=[sha(STEP),sha(AB)]+([] if BASE else [sha(CADRU)])
    F,U=read(STEP),read(AB)
    with (D/'piese.csv').open(encoding='utf-8') as f:rows=list(csv.DictReader(f,delimiter=';'))
    assert list(rows[0])=='id familie tip material cod statut eur observatii'.split() and list(F)==[r['id'] for r in rows]
    Q,D2,a=static(F,U);print(a,flush=True)
    E,po=positions(F,Q);print(po,flush=True)
    n=transport(F,U,Q,D2,E);print(n,flush=True)
    su=maintenance(F,U,Q,D2);print(su,flush=True)
    rep={'STEP_SHA256':sha(STEP),'AB_SHA256':sha(AB),'static':a,'dinamic':po,'vecini':n,'service':su}
    if not BASE:
        frame=read(CADRU);fc=[]
        for n,x in frame.items():
            box=bbox(x)
            for k,q in E.items():
                if gap(q,box)>EPS:continue
                assert k.startswith('F1_Picior_') and n=='R_'+k.split('_')[2]+'_Lonjeron',(k,n)
                must(F[k].distance_to(x),0);must(box[5],680);must(q[2],680);fc.append([k,n])
        assert len(fc)==4;rep.update(Cadru_SHA256=sha(CADRU),reazeme=fc)
    assert initial==[sha(STEP),sha(AB)]+([] if BASE else [sha(CADRU)]),'Repere modificate între timp'
    save('control_contract.json' if BASE else 'control.json',rep)
