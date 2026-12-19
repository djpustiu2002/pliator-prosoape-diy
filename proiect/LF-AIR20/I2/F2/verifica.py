"""Regresie geometrică offline C/F2, fără retușarea STEP. Necesită c.py, interfata.json și piese.csv.
OPENBLAS_NUM_THREADS=1 python -B verifica.py [--check]
"""
import sys
sys.dont_write_bytecode=True
from c import b,I,F,M,Z,k,belt,D,J,K,JD,JB,J1,K1,cx,cyl,box,YX
import csv,json,math,itertools,collections
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
assert __debug__

from functools import lru_cache
@lru_cache(maxsize=460)
def size(o):
    bb=o.bounding_box();return tuple(bb.min)+tuple(bb.max)

def fit(a,v,eps=.00002):
    assert abs(a-v)<eps,(a,v);return round(a,5)

def close(a,b,t=2e-6):
    return all(a[i]<b[i+3]+t and b[i]<a[i+3]+t for i in range(3))

def common(a,b1):
    op=BRepAlgoAPI_Common(a.wrapped,b1.wrapped);assert op.IsDone()
    return sum(s.volume for s in b.Compound(op.Shape()).solids())

def sweep(A,G=None):
    """G = nume -> grup cinematic. Nu se retestează două piese din același corp rigid după transformare."""
    overlaps=[];q=collections.Counter();g=collections.defaultdict(set)
    bb={name:size(o) for name,o in A.items()}
    pairs=itertools.combinations(A,2) if G is None else itertools.chain(itertools.product(G,list(set(A)-set(G))),itertools.combinations(G,2))
    for m,n in pairs:
        if G is not None and G.get(m)==G.get(n): continue
        q['perechi']+=1
        if not close(bb[m],bb[n]):continue
        q['aproape_AABB']+=1
        a,c=A[m],A[n];d=a.distance_to(c);assert math.isfinite(d)
        if d<=1e-5:
            g[m].add(n);g[n].add(m);q['contacte']+=1
        if close(bb[m],bb[n],-1e-6):
            q['volume_comune_testate']+=1;v=common(a,c)
            if v>.0001:overlaps.append((m,n,v))
    q['interferențe_peste_0.0001_mm3']=len(overlaps)
    assert not overlaps,overlaps
    if G is None:
        assert not set(A)-set(g),set(A)-set(g)
        visited=set(); todo=['C_Obraz_S']
        while todo:
            n=todo.pop(); visited.add(n); todo.extend(g[n]-visited)
        assert len(visited)==len(A),set(A)-visited
        q['în_rețeaua_de_contact']=len(visited)
    return dict(q)

def probe(A,tool,exclude=(),limit=20):
    tb=size(tool);r=1e7;nm=None
    for n,q in A.items():
        if n in exclude or not close(size(q),tb,limit):continue
        v=tool.distance_to(q)
        if v<r:r=v;nm=n
    return [nm,round(r,5)]

def main():
    B=b.import_step(D/'C.step'); A={p.label:p for p in B.children};R={}
    rows=list(csv.DictReader((D/'piese.csv').open(encoding='utf-8'),delimiter=';'))
    mat={r['id']:r['material'] for r in rows}; names=[r['id'] for r in rows]
    assert names==list(A) and len(A)==len(B.children)==len(B.solids())==226
    assert all(len(p.solids())==1 and p.is_valid and p.volume>0 and n.isascii() and p.color for n,p in A.items())
    assert all(r['tip'] in {'PROPRIU','STANDARD','COMERCIAL'} for r in rows)
    R['identitate']=dict(solide=len(A),tip=dict(collections.Counter(r['tip'] for r in rows)),eur_ipotetic=round(sum(float(r['eur']) for r in rows),2))
    # Eliminăm referința la arborele STEP înainte de rotații (nu copiem tot ansamblul la fiecare reper).
    A={n:b.Solid(p.solids()[0].wrapped) for n,p in A.items()}
    R['minXYZ_maxXYZ']=[fit(u,v) for u,v in zip(size(B),(347,25,400,1250,3473,674))]
    for n,p in A.items():
        x,y,z,X,Y,H=size(p)
        assert x>=260-1e-5 and z>=400-1e-5 and H<=675+1e-5 and (X<=1140+1e-5 or (n=='C_Motor_REZERVA' and y>3320))
        if z<=400.001:assert 'Ancora' in n and any(y>=s-20 and Y<=s+20 for s in YX)
    for yy in YX:
        for s in 'SD':
            fit(size(A[f'C_Ancora_{yy}_{s}'])[2],400)
    # Verificări de cote independente de generator.
    C=A['C_Covor_440']; flange=A['C_Motor_Placa']
    for a,v in zip(size(C),(480,63.5,487,920,3431.5,550)):fit(a,v)
    for name,y in [('Nas',95),('Motor',3400)]:
        for a,v in zip(size(A[f'C_{name}_rot_Manta']),(470,y-30,488.5,930,y+30,548.5)):fit(a,v)
        for side in 'SD':
            x0,y0,z0,x1,y1,z1=size(A[f'C_{name}_6204_{side}'])
            for a,v in zip((x1-x0,y1-y0,z1-z0,(y1+y0)/2,(z1+z0)/2),(14,47,47,y,518.5)):fit(a,v)
            fit(A[f'C_{name}_rot_Arbore'].distance_to(A[f'C_Obraz_{side}']),3)
            fit(A[f'C_{name}_6204_{side}'].distance_to(A[f'C_{name}_Capac_{side}']),0 if side=='S' else .5)
            fit(A[f'C_{name}_6204_{side}'].distance_to(A[f'C_{name}_rot_Arbore']),0)
    for name in ('C_Pat','C_Nas_rot_Manta','C_Motor_rot_Manta','C_Retur1_rot_Tub','C_Retur2_rot_Tub','C_31_mob_rot_Invelis','C_32_mob_rot_Invelis'):
        fit(A[name].distance_to(C),0)
    R['lungime_neutra_mm']=fit(C.volume/440/1.5,6610+61.5*math.pi)
    R['static']=sweep(A);print('Static',R['static'],flush=True)
    for r in ['31_mob','32_mob','Retur1','Retur2']:
        fit(A[f'C_{r}_6001_D'].distance_to(A[f'C_{r}_Dist_D']),.5)
        fit(A[f'C_{r}_6001_S'].distance_to(A[f'C_{r}_Dist_S']),0)
        for side in 'SD':
            x,y,z,X,Y,H=size(A[f'C_{r}_6001_{side}']);fit(X-x,8);fit(Y-y,28);fit(H-z,28)
            fit(A[f'C_{r}_6001_{side}'].distance_to(A[f'C_{r}_Ax']),0)
    # Numai obstacolele proeminente deasupra planului de primire.
    R['gabarit_cadere']=probe({n:p for n,p in A.items() if size(p)[5]>550.001},box(500,900,2793,2827,550.1,735),limit=45)
    print('Fereastră',R['gabarit_cadere'],flush=True)
    assert R['gabarit_cadere'][1]>=15-.00001
    R['canal_iesire']=probe(A,box(480,920,-10,55,460,660),limit=30)
    assert R['canal_iesire'][1]>0
    for name,(y,z) in I['optic_YZ'].items():
        # Poziția dedusă din cele două axe M3 și planul median al carcasei întoarse.
        for suff,x,face in [('L',450,453),('D',950,947)]:
            part=A['C_PE_'+name+'_'+suff];bb=size(part);pos=[]
            for f in part.faces():
                if f.geom_type!=b.GeomType.CYLINDER or abs(f.radius-1.5)>1e-6:continue
                xx,j,h=f.axis_of_rotation.position;fit(xx,x);pos.append(j)
            fit(min(pos),y-12.7);fit(max(pos),y+12.7);fit((bb[2]+bb[5])/2,z)
            fit(bb[3 if suff=='L' else 0],face);fit(abs(x-face),3)
        R[name+'_optic_D12']=probe(A,cx(453.01,946.99,y,z,6),exclude=['C_PE_'+name+'_L','C_PE_'+name+'_D'])
        assert R[name+'_optic_D12'][1]>0
        R[name+'_optic_D8']=probe(A,cx(453.01,946.99,y,z,4),exclude=['C_PE_'+name+'_L','C_PE_'+name+'_D'])
        assert R[name+'_optic_D8'][1]>0
    # Admisie și perforații radiale J40. Controlul tirului e geometric, nu CFD.
    holes=[]
    for x in range(568,833,12):
        holes.append(cyl((x,J,K),JD,.50,JB).distance_to(A['C_J40_Tub']))
    R['J40']=dict(gauri=len(holes),joc_calibru_D1=fit(min(holes),.1),unghi_sub_minus_Y=round(math.degrees(math.atan2(K-K1,J-J1)),5),Z_la_Y2800=round(K+(2800-J)*(K1-K)/(J1-J),3))
    ray=cyl((700,J,K),JD,.6,JB)
    R['J40']['liber_la_tinta']=probe(A,ray,['C_J40_Tub'])
    assert R['J40']['liber_la_tinta'][1]>0
    print('Jet',R['J40'],flush=True)
    fit(A['C_Motor_rot_Iesire'].distance_to(A['C_Motor_REZERVA']),.5)
    # Cote de pilot și de pană controlate pe fețele cilindrice și plane ale exportului.
    for name,r in [('C_Motor_Placa',30.05),('C_Motor_REZERVA',30),('C_Motor_rot_Iesire',9),('C_Motor_rot_Arbore',9)]:
        assert any(f.geom_type==b.GeomType.CYLINDER and abs(f.radius-r)<1e-6 for f in A[name].faces())
    key=A['C_Motor_rot_Pana'];fit(size(key)[5],530)
    slot=[f for f in A['C_Motor_rot_Iesire'].faces() if abs(size(f)[2]-size(f)[5])<1e-5 and size(f)[2]>529]
    fit(min(f.distance_to(key) for f in slot),.3)
    # Piesele neaxisimetrice se rotesc împreună.
    # Verificăm numeric trei faze suplimentare.
    R['rotation_MC']={}
    for ang in (37,119,241):
        P=dict(A);g={}
        for n,p in A.items():
            if n.startswith(('C_Motor_rot_','C_Nas_rot_')):
                y=M if n.startswith('C_Motor_rot_') else F;P[n]=p.rotate(b.Axis((700,y,Z),(1,0,0)),ang);g[n]=y
        R['rotation_MC'][ang]=sweep(P,g);print('Rotație',ang,flush=True)
    R['reglaj_Y_mm']={}
    gate=box(480,920,-10,55,460,660)
    for delta in [-6,-3,3,6,10.174289,12,16.923403,18]:
        P=dict(A);g={}
        for n,p in A.items():
            if (n.startswith('C_Nas_') and '_M6_' not in n) or n.startswith('C_Intinzator_Impinge_'):
                P[n]=b.Pos(0,delta,0)*p;g[n]='translation'
        P['C_Covor_440']=belt(F+delta);g['C_Covor_440']='elastic'
        info=sweep(P,g);info['L_mm']=fit(P['C_Covor_440'].volume/660,6610-2*delta+61.5*math.pi)
        for side in 'SD':
            fit(P['C_Nas_rot_Arbore'].distance_to(P['C_Obraz_'+side]),3)
            fit(P['C_Intinzator_Impinge_'+side].distance_to(P['C_Nas_Lagar_'+side]),0)
        info['fus_console_min_mm']=round(min(P['C_Nas_rot_Arbore'].distance_to(P[n]) for n in P if '_Console_' in n),4)
        info['pat_nas_mm']=round(P['C_Pat'].distance_to(P['C_Nas_rot_Manta']),4)
        info['liber_pana_la_Y55_mm']=fit(P['C_Covor_440'].distance_to(gate),8.5+delta)
        R['reglaj_Y_mm'][delta]=info;print('Tensionare',delta,info,flush=True)
    # Grupuri independente. Pentru toate h31 și h32 rulăm aceeași grilă, nu presupunem sincronism mecanic.
    # Corpurile din grupuri diferite sunt separate pe Y pe tot intervalul (maxim 2749 și minim 2889).
    stro=[]; detail=[];R['cursa']={};R['gravitate']={}
    hlist=range(57)
    for code in ('31','32'):
        tag='C_'+code+'_mob_'; pivot=I[code]['pivot_YZ']; ax=b.Axis((700,*pivot),(1,0,0)); grp={n:code for n in A if n.startswith(tag)}
        parts={n:A[n] for n in grp}; rho={'C45':7850,'S235JR':7850,'bronz':8700,'Al 6082':2700,'PU elastic':1200,'8.8':7850,'oțel / elastomer':7850}
        mass={n:p.volume*rho[mat[n]]*1e-9 for n,p in parts.items()}
        print('Încep linia',code,flush=True); calls=collections.Counter(); loads=[]; gaps=[]; zmax=0
        for h in hlist:
            y,z,t=k(code,h);P=dict(A)
            if h%10==0: print('h',code,h,flush=True)
            for n in grp:P[n]=A[n].rotate(ax,t)
            calls.update(sweep(P,grp))
            r=P[tag+'rot_Invelis'];x,u,v,X,U,V=size(r);fit((u+U)/2,y);fit((v+V)/2,z);fit(X-x,436);fit(V-v,62);fit(r.distance_to(C),h)
            zmax=max(zmax,V)
            if code=='31':assert U<=2749+1e-5
            else:assert u>=2889-1e-5
            force=9.81*sum(mass[n]*abs(P[n].center(b.CenterOf.MASS).Y-pivot[0]) for n in grp)/abs(y-pivot[0]);loads.append(force)
            gap=[]
            for s in 'SD':
                fit(P[tag+'Brat_'+s].distance_to(P['C_'+code+'_Piedestal_'+s]),.25)
                fit(P[tag+'Bucsa_'+s].distance_to(P['C_'+code+'_Pivot_'+s]),.05)
                gap.append(P[tag+'Brat_'+s].distance_to(P['C_'+code+'_Limita_'+s]))
            fit(gap[0],gap[1]);jet=ray.distance_to(r);assert jet>0
            if h<56:assert min(gap)>0
            else:fit(min(gap),0)
            gaps.append(min(gap));detail.append([code,h,*[round(a,5) for a in (t,y,z,V,gap[0],jet,force)]])
        assert all(a>b for a,b in zip(gaps,gaps[1:]))
        R['cursa'][code]=dict(piese_mobile=len(grp),posturi=len(hlist),Z_max=fit(zmax,668),**dict(calls))
        R['gravitate'][code]=dict(masa_aprox_kg=round(sum(mass.values()),4),apasare_statica_min_max_N=[round(min(loads),4),round(max(loads),4)])
        print('Linia',code,R['cursa'][code],R['gravitate'][code],flush=True)
    # Modelul de transfer: proiectăm în Y. Fibră fără întindere, contact fără alunecare.
    trans=[];F0=R['gravitate']['31']['apasare_statica_min_max_N'][0]
    for w,g,h in [(500,12,12),(500,16,16),(500,24,24),(500,32,32),(700,12,24),(700,16,32),(700,20,40),(700,22,44),(700,24,48),(700,28,56),(700,20,56),(700,30,60)]:
        if h>56:
            trans.append([w,g,h,'respins: peste opritor']+['']*12);continue
        y31=k(31,h)[0];y32=k(32,g)[0];a=2800-y31;b32=y32-2800;loss=5+w/6*math.sin(math.radians(1))+.01*350
        f1=(165 if w==700 else 265)-a
        overlap=350-b32-a if w==700 else None
        # Față verticală ideal rigidă la primul contact; pentru h>=R primul contact are normală orizontală.
        slope=max(31-h,0)/math.sqrt(31**2-max(31-h,0)**2)
        force=F0*140/(31+140*slope);W=w/1000*(.9 if w==500 else 1.4)*.6*9.81
        mu=force/(W+force*slope);ramp=80/h;framp=140*F0/(31+140*ramp);muramp=framp/(W+framp*ramp)
        row=[w,g,h,'geometric',y31,y32 if w==700 else None,a,b32 if w==700 else None,350-b32 if w==700 else None,overlap,overlap-loss if w==700 else None,f1,f1-loss,force,mu,muramp]
        trans.append(['' if v is None else round(v,3) if isinstance(v,float) else v for v in row])
    R['limita_independenta_mm']={'dist_axe_Y_max':round(k(32,56)[0]-k(31,56)[0],5),'suprapunere_min_350':round(350-(k(32,56)[0]-k(31,56)[0]),5)}
    R['J40']['degajare_min_rola31_mm']=min(r[7] for r in detail if r[0]=='31')
    R['J40']['degajare_min_rola32_mm']=min(r[7] for r in detail if r[0]=='32')
    def save(name,header,data):
        import io
        stream=io.StringIO();w=csv.writer(stream,delimiter=';',lineterminator='\n');w.writerow(header.split(';'));w.writerows(data)
        check(name,stream.getvalue())
    def check(name,txt):
        p=D/name
        if '--check' in sys.argv:
            if name.endswith('.json'): assert json.loads(p.read_text())==json.loads(txt),name
            else: assert p.read_text()==txt,name
        else:p.write_text(txt,encoding='utf-8')
    save('Cursa.csv','linie;ridicare_mm;rot_X_grade;Y_mm;Z_mm;Z_varf_mm;joc_opritor_mm;joc_raza_J40_D1.2_mm;N_static_aprox',detail)
    save('Transfer.csv','format;h6_mm;h31_mm;stare;Y31;Y32;preluare_31_mm;preluare_32_mm;pierdere_32_la_r_mm;suprapunere_32_31_mm;suprapunere_dupa_erori_mm;rezerva_F1_31_mm;rezerva_F1_31_dupa_erori_mm;F_orizontal_treapta_N;mu_min_treapta;mu_min_rampa80',trans)
    check('Verificari.json',json.dumps(R,ensure_ascii=False,indent=2)+'\n')
    print('OK',R['identitate'])
if __name__=='__main__':main()
