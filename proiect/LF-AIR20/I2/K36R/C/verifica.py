"""Probe B-Rep pe STEP reimportat, nu pe formele din generator. Rulare serială."""
import sys,os
sys.dont_write_bytecode=True
os.environ['OPENBLAS_NUM_THREADS']='1'
from c import b,D,P,STA,pose,L,B,Q,F,H,R,T,N,Z,ZN,ZP,YN,AA,RT,box,pi,sqrt,degrees,cos,sin,hypot,csv,json
from itertools import combinations,product,chain
from collections import Counter,defaultdict
from math import tan,acos,atan,radians
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from functools import lru_cache
from hashlib import sha256
assert __debug__
@lru_cache(maxsize=2500)
def bb(o):
    q=o.bounding_box();return tuple(q.min)+tuple(q.max)
def touch(a,c,w=2e-6):return all(a[j]<=c[j+3]+w and c[j]<=a[j+3]+w for j in range(3))
def fit(x,v,t=1e-4):assert abs(x-v)<t,(x,v);return round(x,6)
def common(a,c):
    op=BRepAlgoAPI_Common(a.wrapped,c.wrapped);assert op.IsDone()
    return sum(s.volume for s in b.Compound(op.Shape()).solids())
def sweep(A,grp=None,static=False):
    # Bucle nearticulate + puli cu suprafețe axisimetrice: faza nu schimbă solidele.
    boxes={n:bb(o) for n,o in A.items()};q=Counter();net=defaultdict(set);bad=[]
    pp=combinations(A,2) if not grp else chain(product(grp, sorted(set(A)-set(grp))),combinations(grp,2))
    for a,c in pp:
        if grp and grp.get(a)==grp.get(c):continue
        q['perechi']+=1
        if not touch(boxes[a],boxes[c]):continue
        q['AABB']+=1
        if static:
            dist=A[a].distance_to(A[c]);assert dist>=0
            if dist<1e-5:net[a].add(c);net[c].add(a);q['contacte']+=1
        if touch(boxes[a],boxes[c],-1e-6):
            q['booleene']+=1;v=common(A[a],A[c]);
            if v>1e-4:bad.append((a,c,v))
    assert not bad,bad
    if static:
        seen=set();todo=['C_Obraz_S']
        while todo:
            a=todo.pop();seen.add(a);todo.extend(net[a]-seen)
        assert not set(A)-seen,set(A)-seen
        q['noduri_conectate']=len(seen)
    q['suprapuneri']=len(bad);return q

def jet(x,r):
    return b.Solid.make_cylinder(r,hypot(106,103),b.Plane(origin=(x,2851,658),z_dir=(0,-106,-103)))
def nearest(A,tool,maxd=80):
    gap=maxd;name=''
    for n,p in sorted(A.items(),key=lambda t: max(max(bb(t[1])[i]-bb(tool)[i+3],bb(tool)[i]-bb(t[1])[i+3]) for i in range(3))):
        if touch(bb(p),bb(tool),gap):
            d=p.distance_to(tool)
            if d<gap:gap,name=d,n
    assert gap>1e-5,name
    return round(gap,5),name

def moved(k,h,A):
    y,z,t=pose(k,h);a='C_'+k+'_';p,s=STA[k];g={};U=A.copy();ax={a+'a_':b.Axis((0,p,ZP),(1,0,0)),a+'b_':b.Axis((0,p,ZP+Q),(1,0,0))};T0=b.Pos(0,y-p-s*F,h)
    for n,o in A.items():
        if n.startswith(a+'mob_'):g[n]='caseta';U[n]=T0*o
        for tag,val in ax.items():
            if n.startswith(tag):g[n]=tag;U[n]=o.rotate(val,degrees(t))
    return U,g

def main():
    model=b.import_step(D/'C.step');rows=list(csv.DictReader((D/'C.csv').open(encoding='utf8'),delimiter=';'));A={o.label:b.Solid(o.solids()[0].wrapped) for o in model.children};I=json.loads((D/'miscare.json').read_text())
    assert len(A)==len(rows)==len(model.solids()) and list(A)==[r['id'] for r in rows]
    assert all(o.label.isascii() and o.color and o.is_valid and len(o.solids())==1 and o.volume>0 for o in model.children)
    assert set(r['tip'] for r in rows)=={'STANDARD','PROPRIU','COMERCIAL'}
    mat={r['id']:r['material'] for r in rows};base=list(csv.DictReader((P/'piese.csv').open(encoding='utf8'),delimiter=';'));kept=[r for r in base if not r['id'].startswith(('C_31_','C_32_'))]
    assert rows[:len(kept)]==kept and set(A).isdisjoint({r['id'] for r in base if r not in kept})
    res=dict(solide=len(A),pastrate=len(kept),retrase=len(base)-len(kept),noi=len(A)-len(kept),min_max_XYZ=[round(t,4) for t in bb(model)],sha256={f:sha256((D/f).read_bytes()).hexdigest() for f in ('C.csv','C.step','miscare.json')})
    for n,o in A.items():
        x,y,z,X,Y,V=bb(o);assert x>=260-1e-4 and z>=400-1e-4 and V<675 and (X<=1140.0001 or n=='C_Motor_REZERVA'),(n,bb(o))
    for a,y in [('Nas',95),('Motor',3400)]:
        for x,v in zip(bb(A['C_'+a+'_rot_Manta']),(470,y-30,488.5,930,y+30,548.5)):fit(x,v)
    for y,s in product((300,1100,1900,2600,3300),'SD'):fit(bb(A[f'C_Ancora_{y}_{s}'])[2],400)
    C=A['C_Covor_440'];fit(bb(C)[-1],550)
    print('Repere',res,flush=True)
    res['static']=dict(sweep(A,static=True));print('static',res['static'],flush=True)
    r=jet(700,.6);gates=box(500,900,2793,2827,550.1,735)
    tuba=A['C_J40_Tub'];holes=[fit(tuba.distance_to(jet(x,.5)),.1) for x in range(568,833,12)]
    res['J40']={'duze':len(holes),'joc_sonda_D1':min(holes),'distanta_ax_D1.2':nearest({n:o for n,o in A.items() if n!='C_J40_Tub'},r),'Z_la_2800':658-51*103/106}
    res['aterizare']=nearest({n:o for n,o in A.items() if bb(o)[5]>550.01},gates)
    # prisma continuă de lățime X568...832 din secțiunea YZ a jetului, de rază 0.6
    from c import bar,c
    pipe_envelope=c(368,1032,2851,658,9) # plin: închide inclusiv găurile, control conservator
    tir=bar(567.4,832.6,2851,658,2745,555,.6)
    res['J40']['snop_complet_fara_tub']=nearest({n:o for n,o in A.items() if n!='C_J40_Tub'},tir)
    res['MP_L_mm']=fit(A['C_MP_Curea'].volume/20/1.8,1380)
    fit(A['C_MP_Rezerva'].distance_to(A['C_MP_rot_Cuplaj']),.5)
    res['cursa']={}; detail=[]
    rho={'Al 6082':2700,'S355':7850,'C45':7850,'PU armat':1200,'bronz sinterizat':8500}
    for k,(p,s) in STA.items():
        u='C_'+k+'_';M=u+'mob_';Belt=M+'Banda';M0=u+'a_Curea';assert I[k]['banda']==Belt
        qsum=Counter();loads=[];gaps=[];rays=[];maxz=[];at=[];lim=[];jpipe=[]
        # tangentele și arcele la fibra neutră
        Lb=2*YN+2*sqrt(YN**2+(ZN-Z)**2-(R-N)**2)+2*AA*(R+T/2)+2*(pi-AA)*(N+T/2)
        fit(A[Belt].volume/440/T,Lb);fit(A[M0].volume/16/1.8,450)
        for name in ('A','B'):
            fit(A[Belt].distance_to(A[M+name+'_rot_Tub']),0)
            for side in 'SD':fit(A[Belt].distance_to(A[M+name+'_rot_Flansa_'+side]),2)
        fit(A[Belt].distance_to(A[M+'rot_Tambur']),0)
        for side in 'SD':fit(A[M+'Tirant'].distance_to(A[M+'Portbanda_'+side]),0)
        _,groups=moved(k,0,A);mass={n:A[n].volume*1e-9*rho[mat[n]] for n in groups}
        # braț și curea: lucru virtual în Z, rotații proprii ale fuliilor coaxiale neutralizate
        for h in range(57):
            y,z,t=pose(k,h);U,g=moved(k,h,A);S={n:U[n] for n in g};belt=U[Belt]
            if h in (0,16,20,24,28,40,48,55,56):qsum.update(sweep(U,g));qsum['pozitii_BRep']+=1
            # Distinct de eșantionarea booleană, măsurile sunt repetate la pas de 1 mm
            fit(U[Belt].distance_to(C),h); fit((bb(U[M+'rot_Tambur'])[1]+bb(U[M+'rot_Tambur'])[4])/2,y)
            gap=[U[u+'b_Brat_'+side].distance_to(U[u+'Opritor_'+side]) for side in 'SD'];fit(*gap);gaps.append(gap[0]);
            if h<56:assert gap[0]>0
            else:fit(gap[0],0)
            top=max(bb(o)[5] for o in S.values());maxz.append(top);assert top<675
            lim.append(max(bb(o)[4] for o in S.values()) if k=='31' else min(bb(o)[1] for o in S.values()))
            at.append(nearest(S,gates,100)[0]);rays.append(nearest(S,tir,160)[0]);jpipe.append(nearest(S,pipe_envelope,200)[0])
            vf=9.81*sum(mass[n]*(1 if g[n]=='caseta' else (o.center(b.CenterOf.MASS).Y-p)/(y-p)) for n,o in S.items());loads.append(vf)
            detail.append([k,h,*[round(x,5) for x in (degrees(t),y,z,top,gaps[-1],at[-1],rays[-1],jpipe[-1],vf)]])
            if h%8==0:print('cursa',k,h,detail[-1],flush=True)
        assert all(a>b for a,b in zip(gaps,gaps[1:]))
        res['cursa'][k]=dict(mobile=len(groups),pozitii_masurate=57,Zmax=max(maxz),masa_kg=round(sum(mass.values()),4),masa_caseta_kg=round(sum(mass[n] for n,v in groups.items() if v=='caseta'),4),N_min_max=[round(min(loads),4),round(max(loads),4)],garda_J40=min(rays),garda_tub=min(jpipe),garda_aterizare=min(at),Y_lim=max(lim) if k=='31' else min(lim),lungime_banda_mm=Lb,**qsum)
        print('serie',res['cursa'][k],flush=True)
    res['distanta_Y_min']=res['cursa']['32']['Y_lim']-res['cursa']['31']['Y_lim'];assert res['distanta_Y_min']>100
    res['unghi_rampa']=degrees(AA);res['Z_tangente_ext']=[Z-(R+T)*cos(AA),ZN-(N+T)*cos(AA)]
    def table(name,header,data):
        with (D/name).open('w',encoding='utf-8',newline='') as f:
            w=csv.writer(f,delimiter=';',lineterminator='\n');w.writerow(header.split(';'));w.writerows(data)
    table('Cursa.csv','linie;h_mm;unghi_X_grade;Y_centru;Z_centru;Z_max;joc_opritor;garda_cadere;garda_snop_J40;garda_tub_J40;apăsare_ideală_N',detail)
    F0=max(res['cursa'][k]['N_min_max'][1] for k in STA)
    tr=[]
    for w,h6,h in [(500,16,16),(700,20,40),(700,24,48),(700,28,56)]:
        d31=2800-pose('31',h)[0];d32=pose('32',h6)[0]-2800 if w==700 else 0
        ov=350-d31-d32 if w==700 else 0;rem=(165 if w==700 else 265)-d31;loss=5+w/6*sin(radians(1))+.01*350
        tr.append([w,h6,h,*[round(x,4) for x in (d31,d32,ov,rem,rem-loss,ov-loss if w==700 else 0)]])
    table('Transfer.csv','W;h6;h31;d31;d32;suprapunere;rezerva_F1;rezerva_F1_corectata;suprapunere_corectata',tr)
    force=[]
    for w,h in [(500,16),(700,20),(700,28),(700,40),(700,48),(700,56)]:
        p=max(0,31-h);m=p/sqrt(31**2-p**2);G=w/1000*(.9 if w==500 else 1.4)*.6*9.81
        old=18.5*140/(31+140*m);mu0=old/(G+old*m)
        # Cas defavorabil: neglijez greutatea articolului și ajutorul F1; μ egal pe ambele fețe
        ang=max(AA,acos(min(1.,(ZN-550-h)/(N+T))))
        mu=tan(ang/2); ft=mu*F0;M=ft*(R+T/2)*.001
        # capstan: estimăm T0 simetric în repaus, (T0+ΔT/2)/(T0-ΔT/2)<=exp(μdos θ)
        from math import tanh
        tp=ft/(2*tanh(.45*AA))
        force.append([w,h,*[round(x,5) for x in (old,mu0,degrees(ang),mu,ft,M,tp)]])
    table('Priza.csv','W;h;F_role_N;mu_role;unghi_banda_grade;mu_ambele;Ft_sus_N;M_pe_presor_Nm;T0_min_dos_mu_045_N',force)
    (D/'Verificari.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print('OK')
if __name__=='__main__':main()
