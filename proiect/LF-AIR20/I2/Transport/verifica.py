"""Control mecanic pe AB.step recitit; fără dependență de starea generatorului.
OPENBLAS_NUM_THREADS=1 python -B verifica.py [--inspect]
Cu --inspect recalculează și controlul static extern, lent. Fără, verifică dacă există raport cu aceeași sumă de control.
"""
import os,sys,math,csv,json,hashlib,subprocess
from pathlib import Path
from collections import Counter
os.environ['OPENBLAS_NUM_THREADS']='1';sys.dont_write_bytecode=True
import build123d as b
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
D=Path(__file__).resolve().parent; TMP=D/'.control';TMP.mkdir(exist_ok=True)
PATH=D/'AB.step'; SHA=hashlib.sha256(PATH.read_bytes()).hexdigest()
R=dict(sha256=SHA,unitati='mm, kg, N, N·m, W, s',ipoteza='Static fără prosop. B se deplasează cu tot cu motor și tijă spre -Y. Fără toleranțe ori deformații.')
def common(a,c):
    op=BRepAlgoAPI_Common(a.wrapped,c.wrapped);assert op.IsDone()
    v=GProp_GProps();BRepGProp.VolumeProperties_s(op.Shape(),v);return abs(v.Mass())
def bbox(s):
    bb=s.bounding_box();return tuple(round(n,6) for n in (*bb.min,*bb.max))
def limits(B):return [min(g[i] for g in B) if i<3 else max(g[i] for g in B) for i in range(6)]
def overlap(t,u):return all(min(t[j+3],u[j+3])-max(t[j],u[j])>1e-5 for j in range(3))
def box(x,y,z,X,Y,Z):return b.Solid.make_box(X-x,Y-y,Z-z,b.Plane((x,y,z)))
def along(x,a,c,z,r):return b.Solid.make_cylinder(r,c-a,b.Plane((x,a,z),z_dir=(0,1,0)))
def close(a,b):assert abs(a-b)<1.e-4,(a,b)
def put(y,s):return s.moved(b.Location((0,y,0)))
def cast(v):
    if isinstance(v,float):return round(v,6)
    if isinstance(v,dict):return {k:cast(i) for k,i in v.items()}
    if isinstance(v,list):return [cast(i) for i in v]
    return v

def raw():
    if '--inspect' in sys.argv:
        for args,name in [(['refs','@cad[AB.step]','--facts','--planes','--positioning'],'facts2'),(['interference','AB.step','--margin','1.1','--attach-tol','0.001'],'fit2')]:
            with (TMP/name).open('w') as f:subprocess.run(['inspect']+args,cwd=D,check=True,stdout=f)
    if (TMP/'facts2').exists() and json.loads((TMP/'facts2').read_text())['tokens'][0]['stepHash']==SHA and (TMP/'fit2').exists():
        j=json.loads((TMP/'fit2').read_text());assert j['ok'] and not j['truncated'] and not j['floatingSuspects'] and not j['distanceFailures'] and not j['interferences']
        assert len(P)==len(j['bodies']) and set(P)=={g['label'] for g in j['bodies']}
        graph={n:set() for n in P}
        for pair in j['contacts']:
            x=pair['partA'];y=pair['partB'];graph[x].add(y);graph[y].add(x)
        seen=set();todo=['B_Tija']
        while todo:
            n=todo.pop();seen.add(n);todo.extend(graph[n]-seen)
        assert all(graph.values()) and {x[:1] for x in seen}=={'B','G'},set(P)-seen
        assert len(seen)==len(M)+len(G),[k for k in M+G if k not in seen]
        assert {'B_S_Obraz','B_D_Obraz'} <= graph['B_Traversa_forta']
        R['inspect']=dict(perechi=len(P)*(len(P)-1)//2,contacte=len(j['contacts']),interferente=0,izolate=0,erori_distanta=0,prag_contact=0.001,sub_1_1_fara_contact=len(j['clearancesUnderMarginMm']))
    else:
        prev=json.loads((D/'control.json').read_text()) if (D/'control.json').exists() else {}
        assert prev.get('sha256')==SHA and 'inspect' in prev,'Rulați cu --inspect după regenerare.'
        R['inspect']=prev['inspect']

def read():
    model=b.import_step(PATH)
    BOM=list(csv.DictReader((D/'piese.csv').open(encoding='utf-8'),delimiter=';'))
    global P,L,M,F,G,rows
    P={s.label:s for s in model.children};L={n:bbox(s) for n,s in P.items()};rows={r['id']:r for r in BOM}
    assert len(P)==len(model.children)==len(BOM) and set(rows)==set(P)
    for n,s in P.items():
        assert n.isascii() and n.startswith(('A_','B_','G_')) and s.color is not None and s.is_valid and len(s.solids())==1 and s.volume>0,n
    M=[n for n in P if n.startswith('B_')];F=[n for n in P if n.startswith('A_')];G=[n for n in P if n.startswith('G_')]
    R.update(solide=len(P),translatie_B=len(M),fixe_A=len(F),fixe_ghidaj=len(G),limite=limits(L.values()),buget_eur_fara_oferta=sum(float(r['eur'] or 0) for r in BOM))
    assert R['limite']==[143,45,680,1139,3645,950]
    for n,(x,y,z,X,Y,Z) in L.items():
        if y-(24 if n in M else 0)<3100 and Y>2540:assert x>=260 and X<=1140,n
    raw()

def mounting():
    for side,x in [('S',265),('D',1115)]:
        q=P['A_'+side+'_Umar_LFM'];close(L[q.label][5],950);close(common(q,box(x,330,949,x+20,370,950)),800)
    for n in F+G:
        if 'Talpa' in n or n.endswith('Baza'):
            x,y,z,X,Y,Z=L[n];close(z,680);assert (x>=260 and X<=290) or (x>=1110 and X<=1140)
    R['reazem_LFM']=dict(plan_z=950,contact_pe_fiecare_mm2=800,intervale_X=[[265,285],[1115,1135]],Y=[330,370])

def transport(k,start,end,N):
    belts=[P[f'{k}_Banda_{i+1:02}'] for i in range(N)];centers=[(start,918.5),(end,918.5),(end,735),(start,735)];drums=[]
    for h,(y,z) in enumerate(centers,1):
        nm=f'{k}_T{h}_';d=P[nm+'Tambur'];drums.append(d)
        assert L[d.label]==(292,y-30,z-30,1108,y+30,z+30)
        for side in ['S','D']:
            r=P[nm+side+'_Rulment'];f=P[nm+side+'_Fus'];x,yy,zz,X,Y,Z=L[r.label]
            assert [X-x,Y-yy,Z-zz,(Y+yy)/2,(Z+zz)/2]==[12,42,42,y,z]
            close(r.distance_to(f),0);close(d.distance_to(f),0)
            close(P[nm+side+'_Opritor'].distance_to(P[nm+side+'_Surub']),0)
            assert {round(a.radius,2) for a in r.faces() if a.geom_type==b.GeomType.CYLINDER}>={10.,21.}
    for j,q in enumerate(belts):
        x=700+54*(j-N//2);assert L[q.label]==(x-25.5,start-31.5,703.5,x+25.5,end+31.5,950)
        if j>0:close(q.distance_to(belts[j-1]),3)
        arc=[]
        for c in q.faces():
            if c.geom_type!=b.GeomType.CYLINDER:continue
            axis=c.axis_of_rotation;rr=c.radius;yy=axis.position.Y;zz=axis.position.Z
            close(c.area/(51*rr),math.pi/2);arc.append((round(yy,3),round(zz,3),round(rr,4)))
        assert sorted(arc)==sorted((y,z,r) for y,z in centers for r in (30,31.5)),(q.label,arc)
        for d in drums:close(q.distance_to(d),0)
        for item in ['Pat','Contrapat']:close(q.distance_to(P[k+'_'+item]),0)
        close(q.volume/51/1.5,2*(end-start+183.5)+math.pi*61.5)
    motor=P[k+'_Motor_rezerva'];x,y,z,X,Y,Z=L[motor.label]
    assert y>=0 and Y<=3695 and z>680 and Z<=950
    close(P[k+'_Bolt_reactie'].distance_to(motor),.2)
    R[k]=dict(n=N,contacte_tambur_banda=4*N,centre_YZ=centers,arc_pe_tambur_grade=90,L_neutra=belts[0].volume/51/1.5,
              garda_motor_fata_spate=min(y,3695-Y),garda_motor_sub= z-680, joc_bolt=.2,
              garda_manta_obraz=P[k+'_S_Obraz'].distance_to(drums[0]),
              garda_pat_manta=min(P[k+'_Pat'].distance_to(d) for d in drums[:2]),
              garda_contrapat_manta=min(P[k+'_Contrapat'].distance_to(d) for d in drums),
              rost=3,pas=54,joc_deget_lateral=(3-1.5)/2,muchie_pat=min(round(f.radius,4) for f in P[k+'_Pat'].faces() if f.geom_type==b.GeomType.CYLINDER))

def stroke(central='A_Banda_08'):
    # În reperul casetei: măturăm fiecare fix +24. Majorăm fixele prin prisme,
    # cu excepția barelor și a pistoanelor, măturate exact prin cilindri coaxiali.
    ntest=nocc=0;worst=0.;tight=[]
    def rod(delta):
        return (along(700,3186-delta,3210,829,20)+along(700,3110-delta,3186,829,6)+along(700,3110-delta,3114,829,9)+along(700,3091-delta,3110,829,5))
    t=P['B_Tija'];close(common(t,rod(0)),t.volume);close(rod(0).volume,t.volume)
    for name in F+G:
        x,y,z,X,Y,Z=L[name];bounds=(x,y,z,X,Y+24,Z)
        for n in M:
            ntest+=1
            if not overlap(bounds,L[n]):continue
            nocc+=1
            if name.endswith('_Bara'):
                close(P[name].volume,math.pi*64*(Y-y));s=along((x+X)/2,y,Y+24,712,8)
            elif n=='B_Tija' and name=='G_Cilindru_rezerva':
                v=common(rod(24),P[name]);close(v,0);worst=max(worst,v);continue
            else:s=box(*bounds)
            v=common(P[n],s);worst=max(worst,v);assert v<1.e-5,(n,name,v)
    for side in ('S','D'):
        for idx in (1,2):
            shoe=P[f'B_{side}_Sanie_{idx}'];pre=f'G_{side}_Ghidaj_{idx}_'
            for t in (0,12,24):
                close(put(-t,shoe).distance_to(P[pre+'Fata']),24-t);close(put(-t,shoe).distance_to(P[pre+'Spate']),t)
    for t in range(25):
        x=put(-t,P['B_Banda_05']);close(P[central].distance_to(x),34-t)
    R['cursa_B']=dict(interval=[0,24],sens='-Y',perechi_mobil_fix=ntest,dupa_filtru=nocc,
        volum_comun_max_mm3=worst,metoda='Anvelopă continuă: prisme conservatoare pe fixe extinse cu 24; cilindri pe bare și cursă tijă. Contacte geometrice permise.',
        fanta_F1=[34,10],axe_fanta=[2810,2798],pozitii_masurate_fanta=25,contacte_opritoare_per_capat=4,
        rezerve_piston=[3,5],distanta_grupuri_A_B_min=min(L[n][1] for n in M)-24-max(L[n][4] for n in F),
        distanta_cota_retur_baza=P['B_S_Cota_retur'].distance_to(P['G_S_Baza']))

def takeup(k):
    h1,h2=(1,4) if k=='A' else (2,3)
    def moves(n):
        return n.startswith((f'{k}_T{h1}_',f'{k}_T{h2}_')) or n.endswith(('_Bolt_reactie','_Motor_rezerva')) or ('_Reglaj_' in n and n.endswith(('_Palier','_Impingere')))
    sel=[n for n in P if n.startswith(k+'_') and '_Banda_' not in n]
    mv=[n for n in sel if moves(n)];stationary=[n for n in sel if n not in mv]+(G if k=='B' else [])
    gap=[];num=0
    for t in [-10,10]:
        for n in mv:
            q=put(t,P[n]);l=bbox(q)
            if n.endswith('_Tambur'):gap.append(q.distance_to(P[k+'_Pat']))
            for j in stationary:
                if not overlap(l,L[j]):continue
                num+=1;v=common(q,P[j]);assert v<1.e-5,(n,j,t,v)
    R[k]['reglaj']=dict(extreme_Y=[-10,10],variatie_perimetru_mm=[-20,20],solide_deplasate=len(mv),perechi_OCC=num,interferente_extreme_fara_benzi=0,garda_min_pat_manta=min(gap))

def service(k):
    # Motorul se deplasează -X după demontarea șurubului și a opritorului său axial.
    # În reperul motorului, tot ce poate intra în locașurile lui se deplasează +X.
    def shaft(x,X,y,z,r):return b.Solid.make_cylinder(r,X-x,b.Plane((x,y,z),z_dir=(1,0,0)))
    drive='A_T4_S_' if k=='A' else 'B_T3_S_'; y=95 if k=='A' else 3595
    name=k+'_Motor_rezerva';motor=P[name]; peers=F if k=='A' else M+G
    obs=[]
    for n in peers:
        if n in [name,drive+'Surub',drive+'Opritor']:continue
        x0,y0,z0,x1,y1,z1=L[n]
        if overlap(L[name],(x0,y0,z0,x1+120,y1,z1)):obs.append(n)
    assert set(obs)=={drive+'Fus',drive+'Pana',k+'_Bolt_reactie'},obs
    for s in (shaft(147,386,y,735,9),box(168,y-3,740.5,348,y+3,746.5),shaft(241,381,y,824,6)):
        close(common(motor,s),0)
    close(147-(L[name][3]-120),12)
    # Modul separat, fără benzi. Pachetele se scot spre capetele deschise pe Y.
    # Înfășurătoare continue: cutii peste portlagăre și capsule pentru tub/fusuri.
    result={}
    for h,u in [(1,-1),(2,1)]:
        end=(k=='A')==(u<0);kind='Reglaj' if end else 'Canal'
        d=P[f'{k}_T{h}_Tambur']; y=d.bounding_box().center().Y
        a=y+min(100*u,0);c=y+max(100*u,0)
        movers=[n for n in peers if n.startswith((f'{k}_T{h}_',f'{k}_T{5-h}_')) or (n.startswith(k+'_'+kind+'_') and n.endswith('_Palier'))]
        others=[n for n in peers if n not in movers and not n.endswith(('_Motor_rezerva','_Bolt_reactie')) and '_Banda_' not in n and not (n.startswith(k+'_'+kind+'_') and '_Blocare_' in n)]
        if not end:
            plate=k+'_Contrapat';others.remove(plate)
            collision=common(put(30*u,d),P[plate]);assert collision>1
        envelopes=[box(147 if end else 262,a-30,707,278,c+30,946),box(1122,a-30,707,1138,c+30,946)]
        for z in (735,918.5):
            for x,X,r in ((278,292,12.5),(292,1108,30),(1108,1122,12.5)):
                envelopes.append(box(x,a,z-r,X,c,z+r)+shaft(x,X,a,z,r)+shaft(x,X,c,z,r))
        tests=0
        for s in envelopes:
            bb=bbox(s)
            for n in others:
                if not overlap(bb,L[n]):continue
                v=common(s,P[n]);tests+=1;assert v<1.e-5,(k,h,n,v)
        result[kind]=dict(delta_Y=100*u,perechi_OCC=tests,interferente=0,volum_interzis_cu_contrapat_la_30_mm3=0 if end else collision)
    R[k]['service']=dict(motor_delta_X=-120,rezerva_pana_la_fus=12,cerinte='Modul separat. Opritor motor scos. La tamburi: fără benzi, motor, bolț și blocajele din pereche. La canal se scoate și contrapatul.',perechi_tamburi=result)

if __name__=='__main__':
    read();mounting();print('STEP / liste / reazeme OK',flush=True)
    for k,a,c,n in [('A',95,2761.5,15),('B',2858.5,3595,9)]:
        transport(k,a,c,n);takeup(k);service(k);print(k,R[k],flush=True)
    stroke();print('Cursă',R['cursa_B'],flush=True)
    (D/'control.json').write_text(json.dumps(cast(R),ensure_ascii=False,indent=2)+'\n')
