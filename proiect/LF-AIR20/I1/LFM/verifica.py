"""Reimportă exporturile C și verifică în reperul înclinat al benzii. Necesar: Python fără -O."""
import sys,json,csv
from itertools import combinations
import numpy as np
from lfm import b,tr, D,GL,MUT,local,CENTER,BASE,positions,RO,RB,T

def load(f):return json.loads(f.read_text(encoding='utf-8'))
def equal(a,b,tol=.001):assert np.allclose(a,b,atol=tol,rtol=0),(a,b)
def bounds(p):
    bb=p.bounding_box();return np.array([tuple(bb.min),tuple(bb.max)])
def gap(a,b):return np.maximum(a[0]-b[1],b[0]-a[1]).max()
def mm(f):return round(float(f),4)

def scene(f):
    sc=tr.load_scene(f,process=False);r={}
    for n in sc.graph.nodes_geometry:
        mat,key=sc.graph[n];m=sc.geometry[key]
        equal(mat,np.eye(4));m.vertices=local(m.vertices@GL*1000)-[0,CENTER,0];r[n]=m
    return r

def intern(parts,bb):
    contacts=[]
    for x,y in combinations(parts,2):
        if gap(bb[x],bb[y])>.001: continue
        a,c=parts[x],parts[y];common=a.intersect(c);v=0 if common is None else sum(s.volume for s in common.solids())
        assert abs(v)<.0001,(x,y,v)
        if a.distance_to(c)<.0001:contacts.append([x,y])
    assert {n for p in contacts for n in p}==set(parts)
    links={k for p in contacts if 'Curea_160' in p for k in p if k!='Curea_160'}
    assert links=={'Roata_525','Roata_875',*(d+'_Falca_'+u for d in 'SD' for u in ['spate','dintata'])},links
    return dict(perechi=len(parts)*(len(parts)-1)//2,contacte=len(contacts),interferente=0,izolate=0,contacte_curea=sorted(links))

def check():
    if not __debug__:raise RuntimeError('Nu folosiți -O')
    meta=load(D/'overlay.json');io=load(D/'interfata.json');source=scene(BASE);gm=scene(D/'overlay.glb')
    assert len(source)==1165 and len(gm)==len(meta['add_nodes'])==141 and set(gm)==set(meta['add_nodes'])
    assert meta['remove_nodes']==load(D.parent/'LF'/'overlay.json')['remove_nodes']
    assert len(meta['remove_nodes'])==13 and set(gm).isdisjoint(source)
    with (D/'BOM.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.reader(f,delimiter=';'))[1:]
    labels=[]
    for r in rows:
        partNames=r[-1].split(' | ');assert len(partNames)==int(r[2]);labels.extend('LFM_I1_'+v for v in partNames)
    assert len(labels)==len(set(labels))==141 and set(labels)==set(gm)
    for k in meta['remove_nodes']:del source[k]
    old={n:m.bounds for n,m in source.items()};del source
    belts=[v[:,0].round(3) for k,v in old.items() if k.startswith('Comuna_19_')]
    assert len(belts)==8
    xsets=[v for a in belts for v in a];assert len(xsets)==16
    def cover(x):return sum(max(0,min(x+20,v)-max(x-20,u)) for u,v in belts)
    for n,x in [('LF_S700',498),('LF_D700',902)]:equal(old[n][:,[0,2]],[[x-10,-8],[x+10,12]])
    report={'noduri_retrase':13,'adaugate':len(gm),'cazuri':{}}
    for w in [700,500]:
        asm=b.import_step(D/f'LFM_{w}.step');p={q.label.removeprefix('LFM_I1_'):q.moved(MUT.inverse()) for q in asm.children}
        assert len(asm.solids())==len(p)==141 and set(gm)=={'LFM_I1_'+n for n in p}
        bb={n:bounds(q) for n,q in p.items()}
        for n,q in p.items():
            assert q.is_valid and q.volume>0,n
            if w==700:
                m=gm['LFM_I1_'+n];assert m.is_volume and m.area_faces.min()>0,n
                equal(m.bounds,bb[n],.03);equal(m.volume/q.volume,1,.003)
        print('W',w,'topologie OK; verificare perechi',flush=True)
        row=intern(p,bb); report['cazuri'][str(w)]=row
        equal(bb['Traversa'],[[265,-123,68],[1135,100,80]])
        equal(bb['Curea_160'],[[525-RB,T-RB,132],[875+RB,T+RB,147]])
        for x in (525,875):
            q=p['Roata_'+str(x)];equal(bounds(q)[:,0],[x-18,x+18])
            assert len([f for f in q.faces() if f.geom_type==b.GeomType.CYLINDER and abs(f.radius-RO)<1e-5])>=20
            # Măsurăm planele interioare reale ale flanșelor, în reperul H al suportului.
            heights=[bounds(f)[0,2] for f in q.faces() if f.geom_type==b.GeomType.PLANE and abs(bounds(f)[1,2]-bounds(f)[0,2])<1e-5 and f.area>150]
            lo=max(z for z in heights if z<132);hi=min(z for z in heights if z>147)
            vals=[hi-lo,bb['Curea_160'][0,2]-lo,hi-bb['Curea_160'][1,2]]
            equal(vals,[16.5,.75,.75]);assert any(f.geom_type==b.GeomType.CYLINDER and abs(f.radius-6)<1e-5 for f in q.faces())
            row['roata_'+str(x)+'_fata_joc_jos_sus_mm']=[mm(v) for v in vals]
        equal(bb['Sina_1'].mean(0)[1]-bb['Sina_-1'].mean(0)[1],114)
        equal(p['Palier_tensionare'].distance_to(p['Blocare_0']),.3)
        equal(p['Palier_tensionare'].distance_to(p['Ancora']),11)
        for side,x in positions(w).items():
            k=side+'_'; equal(bb[k+'Patina'],[[x-20,-100,5],[x+20,2086,42.5]],.015)
            equal(bb[k+'Talpa'][0,2],20);equal(bb[k+'Sanie'][:,0],[x-37,x+37]);equal(bb[k+'Cititor'].mean(0)[0],x)
            equal(p[k+'Cititor'].distance_to(p['Rigla']),1)
            equal(p[k+'M6_1'].distance_to(p[k+'Distanta']),.3)
            equal(p[k+'Falca_dintata'].distance_to(p[k+'Faza_0']),.25)
            near=561 if side=='S' else 839
            equal(p[k+'Sanie'].distance_to(p['Opritor_'+str(near)]),abs(x-near)-44)
        row['g_exterior_mm']=mm(bb['D_Patina'][1,0]-bb['S_Patina'][0,0]);equal(row['g_exterior_mm'],w/3-10)
        row['intre_fete_mm']=mm(p['S_Patina'].distance_to(p['D_Patina']));equal(row['intre_fete_mm'],w/3-90)
        if w==700:wide=bb
        else:
            for n,a in bb.items():
                if n.startswith(('S_','D_')):equal(a-wide[n],[33.333333 if n[0]=='S' else -33.333333,0,0])
    # Înveliș conservator pentru întregul interval până la opritoare, nu doar W500/W700.
    sweep={};joins=[]
    for n,a in wide.items():
        u=a.copy()
        if n.startswith(('S_','D_')):
            start=605 if n[0]=='S' else 755
            u[:,0]+=np.array([start,start+40])-positions(700)[n[0]]
        if n=='Curea_160':u[1,0]+=2;u[0,0]-=0.01
        sweep[n]=u
        for v,ob in old.items():
            dist=gap(u,ob)
            if dist<=.001:
                assert dist>-.001 and n=='Traversa' and v.startswith('LF_Stalp_'),(n,v,dist)
                joins.append(v)
    assert len(joins)==2
    report['baza']=dict(piese=len(old),perechi=len(old)*len(p),contacte=sorted(joins),suprapuneri_neprevazute=0)
    # Rosturi: suportul este liniar pe porțiuni; testăm exact schimbările de pantă.
    ws={500.,600.,700.}
    for x in sorted({coord for a in belts for coord in a}):
        for d in [-20,20]:
            w=round(6*(abs(x+d-700)+25),5)
            if 500<w<700:ws.add(w)
    r=[]
    for w in sorted(ws):
        a,c=positions(w).values();equal(cover(a),cover(c));assert cover(a)>=33.999
        r.append([mm(z) for z in [w,a,c,c-a+40,cover(a),a-20-508,abs(a-positions(500)['S']),round((w-500)/.3)]])
    for item in io['repere']:
        a,c=positions(item['W']).values();equal([a,c,c-a+40],[item['Xs'],item['Xd'],item['g']])
    for w in [499.9,700.1]:
        try:positions(w)
        except ValueError:pass
        else:raise AssertionError('W invalid acceptat')
    assert not io['lift'] and not io['calificat']
    equal(io['dinti']*io['pas_curea']/io['raport']/io['pasi_intregi_motor_rot'],io['pas_liniar_pe_parte'])
    assert not set(io['origine_X'])-set(positions(600).values())
    for side in 'SD':
        for z in io['limite_X_'+side]:equal(wide['Limita_'+str(z).replace('.','_')].mean(0)[0],z)
    report['pozitii']=r;report['unitati_pozitii']='W; Xs; Xd; g; sprijin; lateral DUO; cursa de la W500 [mm]; pași întregi'
    extract=np.array([[585,-100,4],[815,2086+215,180]])
    sep=min(gap(extract,o) for o in old.values());assert sep>=3.99,sep
    report['extragere_sustinuta']=dict(pasi=['M6 scoase','H−1','t+215','H+110'],separare_baza_mm=mm(sep),
        rezerva_t_traversa_mm=mm(115-wide['Traversa'][1,1]))
    left,right=sweep['S_Sanie'],sweep['D_Sanie']
    q={'intre_sanii':mm(right[0,0]-left[1,0]),'sub_bloc_ghidaj':mm(sweep['S_Patinaj_0'][0,2]-wide['Traversa'][1,2]),
       'oriz_ghidaj_capat':mm(sweep['S_Patinaj_0'][0,0]-wide['Sina_1'][0,0]),
       'clema_ramura_opusa':mm(wide['S_Falca_dintata'][0,1]-(T-RO+1.85)),
       'ramura_peste_placa':mm(wide['Curea_160'][0,2]-wide['S_Sanie'][1,2]),
       'falca_roata_la_faza_3':mm(sweep['S_Falca_dintata'][0,0]-3-wide['Roata_525'][1,0]),
       'sanie_palier_cu_retragere_8':mm(wide['Palier_tensionare'][0,0]-8-right[1,0]),
       'sanie_consola':mm(left[0,0]-wide['Consola'][1,0]),
       'sanie_ghidaj_cu_retragere_8':mm(wide['Palier_tensionare'][0,0]-8-wide['Sina_1'][1,0]),
       'liber_perete_fereastra_t':mm(34-wide['S_Distanta'][1,1]),
       'liber_perete_fereastra_X':mm(sweep['S_Distanta'][0,0]-565)}
    assert min(q.values())>=2.999,q
    report['limite_geometrice_mm']=q
    return report

if __name__=='__main__':
    result=check();path=D/'Verificari.json'
    if '--check' in sys.argv:assert load(path)==result
    else:path.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=1,ensure_ascii=False))
