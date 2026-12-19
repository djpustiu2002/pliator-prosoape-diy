"""K36R AB • audit local pe STEP recitit. Probe de cursă derivate din Transport/verifica.py."""
from pathlib import Path
import os,sys,csv,math,json,hashlib,subprocess,itertools
os.environ['OPENBLAS_NUM_THREADS']='1';sys.dont_write_bytecode=True
from model import K,D,b,belt,TEND,SERVICE,LANE,COMB,parcours
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
PATH=D/'AB.step'; TMP=D/'.control';TMP.mkdir(exist_ok=True)
SHA=hashlib.sha256(PATH.read_bytes()).hexdigest()
R=dict(sha256=SHA,unitati='mm, kg, N, N·m, W, s',A={},B={})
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

def read():
    model=b.import_step(PATH)
    BOM=list(csv.DictReader((D/'AB.csv').open(encoding='utf-8'),delimiter=';'))
    global P,L,M,F,G,rows
    P={s.label:s for s in model.children};L={n:bbox(s) for n,s in P.items()};rows={r['id']:r for r in BOM}
    assert len(P)==len(model.children)==len(BOM) and set(rows)==set(P)
    for n,s in P.items():
        assert n.isascii() and n.startswith(('A_','B_','G_')) and s.color is not None and s.is_valid and len(s.solids())==1 and s.volume>0,n
    M=[n for n in P if n.startswith('B_')];F=[n for n in P if n.startswith('A_')];G=[n for n in P if n.startswith('G_')]
    R.update(solide=len(P),translatie_B=len(M),fixe_A=len(F),fixe_ghidaj=len(G),limite=limits(L.values()),buget_eur_fara_oferta=sum(float(r['eur'] or 0) for r in BOM))
    assert R['limite']==[143,45,680,1139,3645,968.5]
    for n,(x,y,z,X,Y,Z) in L.items():
        if y-(24 if n in M else 0)<3100 and Y>2540:assert x>=260 and X<=1140,n
    return

def mounting():
    for side,x in [('S',265),('D',1115)]:
        q=P['A_'+side+'_Umar_LFM'];close(L[q.label][5],950);close(common(q,box(x,330,949,x+20,370,950)),800)
    for n in F+G:
        if 'Talpa' in n or n.endswith('Baza'):
            x,y,z,X,Y,Z=L[n];close(z,680);assert (x>=260 and X<=290) or (x>=1110 and X<=1140)
    R['reazem_LFM']=dict(plan_z=950,contact_pe_fiecare_mm2=800,intervale_X=[[265,285],[1115,1135]],Y=[330,370])

def stroke(central='A_Banda_07'):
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
        rezerve_piston=[3,3],distanta_grupuri_A_B_min=min(L[n][1] for n in M)-24-max(L[n][4] for n in F),
        garda_retur_ghidaj=P['B_Retur_1_Traversa'].distance_to(P['G_S_Baza']))

def static():
    j=json.loads((TMP/'fit.json').read_text());facts=json.loads((TMP/'facts.json').read_text())['tokens'][0]
    assert SHA==facts['stepHash']==json.loads((D/'miscare.json').read_text())['step_sha256']
    assert j['ok'] and not any(j[k] for k in ('truncated','interferences','floatingSuspects','distanceFailures'))
    assert set(P)=={s['label'] for s in j['bodies']}
    for q in j['bodies']:
        n=q['label'];assert abs(q['volumeMm3']-P[n].volume)<.05,n
        assert max(abs(v-w) for v,w in zip(L[n],q['bboxMinMm']+q['bboxMaxMm']))<2.0,n # Bnd_Box conservator pe toruri
    edges={n:set() for n in P}
    for pair in j['contacts']:
        x=pair['partA'];y=pair['partB'];edges[x].add(y);edges[y].add(x)
    for anchor,subset in [('B_Tija',M+G),('A_Pat',F)]:
        todo=[anchor];seen=set()
        while todo:
            i=todo.pop();seen.add(i);todo.extend(edges[i]-seen)
        assert seen==set(subset),set(subset)-seen
    R['inspect']=dict(perechi=len(P)*(len(P)-1)//2,contacte=len(j['contacts']),interferente=0,izolate=0,erori_distanta=0,prag_contact=.001,componente_conexe=['A','B+G'])
    assert not any('_Contrapat' in k or '_Nervura_' in k or '_Cota_retur' in k for k in P)
    for k in 'AB':
        p=parcours(k);center=p['segments'];length=p['L_mm'];slots=[];arcs=[]
        for c in center:
            y,z=c['Y'],c['Z'];n=f"{k}_T{c['T']}_"
            assert L[n+'Tambur']==(292,y-30,z-30,1108,y+30,z+30)
            for side in 'SD':
                assert n+side+'_Fus' in edges[n+'Tambur'] and n+side+'_Rulment' in edges[n+side+'_Fus']
            for r in (30,31.5):arcs.append((y,z,r,round(c['wrap_deg'],4)))
        for i,x in enumerate(LANE[k],1):
            n=f'{k}_Banda_{i:02}';q=P[n];close(q.volume/(51*1.5),length);close(L[n][0],x-25.5);close(L[n][3],x+25.5);close(L[n][5],950)
            actual=[]
            for face in q.faces():
                if face.geom_type==b.GeomType.CYLINDER:
                    c=face.axis_of_rotation.position;r=face.radius;actual.append(tuple(round(v,4) for v in (c.Y,c.Z,r,math.degrees(face.area/(r*51)))))
            assert sorted(actual)==sorted(arcs),(n,actual,arcs)
            assert {f'{k}_T{j}_Tambur' for j in range(1,6)}|{k+'_Pat'} <= edges[n]
        for j,y in enumerate(COMB[k],1):
            name=k+f'_Retur_{j}_';q=P[name+'Pieptene'];beam=P[name+'Traversa'];beamZ=L[beam.label][5]
            close(beamZ,p['level']-4.75);close(beam.distance_to(P[k+'_Banda_01']),4.)
            assert q.label in edges[beam.label] and {name+'Fix_306',name+'Fix_1094'}<=edges[q.label]
            # Calibre dreptunghiulare pe verticala centrală; verifică deschiderea la fiecare deget.
            faces=[f for f in q.faces() if f.geom_type==b.GeomType.PLANE and abs(f.normal_at().X)>.999]
            planes=[f.center().X for f in faces]
            for x in LANE[k]:
                for edge in (x-26.25,x+26.25):close(min(abs(v-edge) for v in planes),0)
            close(q.distance_to(P[k+'_Banda_01']),.75)
            slots.append(len(LANE[k]))
        close(P[k+'_Bolt_reactie'].distance_to(P[k+'_Motor_rezerva']),.2)
        R[k].update(n=len(LANE[k]),L_neutra=length,contacte_tamburi=5*len(LANE[k]),arce_cilindrice_pe_banda=10,canale_inchise=slots,joc_cant=.75,joc_fata=4.,joc_bolt=.2)

def clearance():
    global DUO
    DUO={q.label:q for q in b.import_step(K/'DUO.step').children};bridge=box(300,43,947,1100,79,970)
    tol=P['A_Banda_07'].distance_to(bridge);assert tol>1
    for n in F:
        if overlap(L[n],bbox(bridge)):close(common(P[n],bridge),0)
    R['E']=dict(limita_Y=min(L[i][1] for i in F),garda_buza=tol,Z_la_Y79=918.5+math.sqrt(31.5**2-16**2))
    R['A']['cot_DUO_mm']=P['A_Banda_03'].distance_to(DUO['D_Cot_498']);R['A']['fereastra_cot']=P['A_S_Obraz'].distance_to(DUO['D_Cot_498'])
    R['B']['sub_cilindru']=P['B_Banda_05'].distance_to(P['G_Cilindru_rezerva'])
    R['B']['sub_suport_cilindru']=P['B_Banda_05'].distance_to(P['G_Traversa_cilindru'])
    R['B']['sub_traversa_forta']=P['B_Banda_05'].distance_to(P['B_Traversa_forta'])
    assert min(R['B'][key] for key in R['B'] if key.startswith('sub_'))>=10.99
    assert R['A']['cot_DUO_mm']>34.9
    count=0
    for nm,q in DUO.items():
        bb=bbox(q)
        for n in F:
            if overlap(L[n],bb):
                count+=1;v=common(q,P[n]);assert v<1.e-5,(nm,n,v)
    R['A']['perechi_OCC_cu_DUO']=count

def adjustment(k):
    # Ansambluri rigide și o bandă martor centrală; gabaritele DUO și G tratate separat.
    selected=F if k=='A' else M
    movers=[n for n in selected if n.startswith(f'{k}_T{TEND[k]}_') or ('_Reglaj_' in n and n.endswith(('_Palier','_Impingere')))]
    fixed=[n for n in selected if n not in movers and '_Banda_' not in n]
    tests=[]
    for dz in [-3,3,SERVICE[k]]:
        service=dz==SERVICE[k];delta=b.Pos(0,0,dz)
        xx={n:P[n].moved(delta) for n in movers};fixedParts={n:P[n] for n in fixed if not (service and '_Retur_' in n and '_Traversa' not in n)}
        xx['martor']=belt(k,dz).moved(b.Pos(700,0,0));q=xx['martor']
        count=0;vmax=0
        for n,s in xx.items():
            sb=bbox(s)
            for j,t in (fixedParts | ({key:y for key,y in xx.items() if key!=n} if n=='martor' else {})).items():
                if not overlap(sb,L.get(j) if j in fixedParts else bbox(t)):continue
                count+=1;v=common(s,t);vmax=max(vmax,v);assert v<1.e-5,(k,dz,n,j,v)
        p=parcours(k,dz);cnt=p['segments'][3];theta=cnt['alpha']+cnt['delta'];slope=-math.cos(theta)/math.sin(theta)
        def high(Y):return cnt['Z']+slope*(Y-cnt['Y'])+31.5*math.hypot(slope,1.)
        if k=='A':obstacles=[('DUO',1293,1317,830)]
        else:obstacles=[('G',3230,3266,789),('efort',3080,3110,789),('cilindru',3140,3254,798)]
        gaps={name:min(z-high(y) for y in (ya,yb)) for name,ya,yb,z in obstacles};assert min(gaps.values())>0,gaps
        tests.append(dict(dz=dz,service_fara_capace=service,rigide_mobile=len(movers),L=p['L_mm'],delta_L=p['L_mm']-parcours(k)['L_mm'],contact_drive_deg=p['segments'][0]['wrap_deg'],garde_min_pe_retur=gaps,candidati_OCC=count,Vmax=vmax))
    R[k]['reglaj']=tests

def save():
    (D/'control.json').write_text(json.dumps(cast(R),ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':
    for f in (read,mounting,stroke,clearance,lambda:adjustment('A'),lambda:adjustment('B'),static):
        print(f.__name__,flush=True);f();save()
    print('OK',flush=True)
