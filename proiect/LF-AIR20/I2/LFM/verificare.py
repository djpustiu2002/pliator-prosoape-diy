"""Reimport STEP I2 și examinare OCCT. Verificare geometrică nominală; nu teste fizice."""
import sys,csv,json,math
from itertools import combinations,product
from model_i2 import (b,np,D,I1,GL,BASE,CENTER,MUT,positions,RO,RB,T,H,B,AXES,POINTS,OFFSET,
                      supplier,PREFIX,SHA)
import nomenclator as nom
sys.path.insert(0,str(I1/'LFM'))
from verifica import bounds,gap,mm,equal,load,scene
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

def read_step(w):
    group=b.import_step(D/f'LFM_{w}.step')
    # Nu copiem părintele și celelalte 140 de piese la fiecare schimbare de reper.
    p={q.label.removeprefix(PREFIX):b.Solid(q.wrapped.Moved(MUT.inverse().wrapped)) for q in group.children}
    assert len(group.solids())==len(group.children)==len(p)
    assert all(q.wrapped.ShapeType().name=='TopAbs_SOLID' and q.is_valid and q.volume>0 for q in p.values())
    return p

def dist(a,c):
    op=BRepExtrema_DistShapeShape(a.wrapped,c.wrapped);assert op.IsDone()
    return op.Value()

def clear(a,c):
    common=BRepAlgoAPI_Common(a.wrapped,c.wrapped);assert common.IsDone()
    props=GProp_GProps();BRepGProp.VolumeProperties_s(common.Shape(),props)
    assert abs(props.Mass())<.0001,props.Mass()
    return dist(a,c)

def intern(p,bb):
    contacts=[];candidates=0
    for x,y in combinations(p,2):
        if gap(bb[x],bb[y])>.001:continue
        candidates+=1
        try:d=clear(p[x],p[y])
        except Exception as ex:raise AssertionError((x,y)) from ex
        if d<.0001:contacts.append([x,y])
    assert {n for pair in contacts for n in pair}==set(p)
    links={k for pair in contacts if 'Curea_160' in pair for k in pair if k!='Curea_160'}
    assert links=={'Roata_525','Roata_875',*(d+'_Falca_'+u for d in 'SD' for u in ['spate','dintata'])}
    return dict(solide_valide=len(p),perechi=math.comb(len(p),2),intersectii_OCCT_testate=candidates,
                contacte=len(contacts),suprapuneri=0,izolate=0,contacte_curea=sorted(links))

def axes(q):
    out=set()
    for f in q.faces():
        if f.geom_type==b.GeomType.CYLINDER and abs(f.axis_of_rotation.direction.Z)>.999999:
            bb=f.bounding_box();a=f.axis_of_rotation.position
            out.add(tuple(mm(v) for v in [a.X,a.Y,2*f.radius,bb.min.Z,bb.max.Z]))
    return out

def fasteners(w,p,bb):
    cylinders={}
    def expect(n,x,t,*spec):
        if n not in cylinders:cylinders[n]=axes(p[n])
        for row in spec:
            line=tuple(mm(v) for v in [x,t,*row]);assert line in cylinders[n],(n,line,cylinders[n])
    block,stock,rail=supplier()
    for k,t in zip([-1,1],AXES):
        name=f'Sina_{k}';equal(bb[name],[[560,t-7.5,80],[840,t+7.5,95]])
        equal(p[name].volume,rail.volume,.01);assert len(p[name].faces())==len(rail.faces())
        for x in range(580,821,60):
            expect(name,x,t,(4.5,80,89.7),(7.5,89.7,94.49),(7.5,94.99,95))
            expect('Traversa',x,t,(4,70,80))
            expect(f'Fixare_sina_{k}_{x}',x,t,(4,73.7,89.7),(7,89.7,93.7))
        assert len([a for a in cylinders[name] if a[2]==4.5])==5
    for x in (561,689,711,839):
        expect('Traversa',x,-89,(6,69,80));expect(f'Opritor_{x}',x,-89,(6.6,80,120),(14,80,120))
        expect(f'Tija_opritor_{x}',x,-89,(6,70,120),(10,120,126))
    for side,x in positions(w).items():
        s=side+'_';plate=s+'Sanie';sign=1 if side=='S' else -1
        equal(bb[plate],[[x-37,-100,108],[x+37,92,118]])
        equal(bb[s+'Distanta'],[[x-20,-30,68],[x+20,30,108]])
        for i,t in enumerate(AXES):
            n=s+f'Patinaj_{i}';equal(p[n].volume,block.volume,.01);assert len(p[n].faces())==len(block.faces())
            equal(bb[n][:,1:],[[t-17,84.3],[t+17,108]])
            equal((bb[n][0 if sign==1 else 1,0]-x)*sign,-37.189565)
            equal(dist(p[n],p[f'Sina_{2*i-1}']),0);equal(dist(p[n],p[plate]),0)
            assert len([f for f in p[n].faces() if f.geom_type==b.GeomType.CYLINDER and abs(f.radius-.25)<.0001
                        and abs(f.axis_of_rotation.position.Z-100.05)<.0001 and abs(f.axis_of_rotation.position.Y-t)<.0001])>=1
            for j,(u,v) in enumerate(POINTS):
                expect(n,x+u,t+v,(3.3,103,108))
                expect(plate,x+u,t+v,(4.5,108,112),(8,112,118))
                expect(s+f'Ghidare_{i}_{j}',x+u,t+v,(3.3,104,108),(4,108,112),(7,112,116))
        for i,t in enumerate([-21,21]):
            expect(s+'Bloc',x,t,(6,50,68));expect(s+'Distanta',x,t,(6.6,68,108));expect(plate,x,t,(6.6,108,118))
            expect(s+f'M6_{i}',x,t,(6,58,118),(10,118,124))
            equal(dist(p[s+f'M6_{i}'],p[s+'Distanta']),.3)
            for name,z0,z1 in [('Distanta',68,108),('Sanie',108,118)]:expect(s+name,x+11,t,(5.02,z0,z1))
            expect(s+'Bloc',x+11,t if i==0 else t-.5,(5.02,58,68))
            if i:expect(s+'Bloc',x+11,t+.5,(5.02,58,68))  # Al doilea reper este o fantă, nu o gaură excentrică.
            pin=H(x+11,t,58.1,5,135)
            assert not impediments(pin,p,bb)
            for name in ('Sanie','Distanta','Bloc'):equal(clear(pin,p[s+name]),.01,.0001)
        for i,(dx,dt) in enumerate(product([-27,27],[9.7,23.5])):
            a=x+sign*dx;c=T+sign*dt
            expect(plate,a,c,(4,108,118));expect(s+f'Faza_{i}',a,c,(4,109,164),(7,164,168))
            expect(s+f'Saiba_faza_{i}',a,c,(4.5,162,164),(9,162,164))
            fn=s+('Falca_dintata' if dt<15 else 'Falca_spate')
            equal(bb[fn][:,2],[118,162]);equal(dist(p[fn],p[s+f'Faza_{i}']),.25)
    return {'format':'număr; diametru; lungime sub cap; strâns; pătrundere nominală; rezervă față de fund sau ieșire [mm]',
            'sina':[10,4,16,9.7,6.3,3.7],'bloc_LiMo':[16,4,8,4,4,1],'cartus':[4,6,60,50,10,8],
            'faza':[8,4,55,46,9,1],'opritoare':[4,6,50,40,10,1],
            'tije_temporare_libere':4,'joc_radial_tija_centrare':.01,'tije_temporare_diametru':5,
            'cap_sina_sub_profil':1.3,'sub_dop':.79,'retragere_dop':.01,'cap_bloc_sub_placa':2,'joc_radial_cap_sina':.25,'joc_radial_cap_bloc':.5,
            'joc_radial_tija_M4':.25,'joc_radial_tija_M6':.3}

def pose(w,p,bb):
    row={};xs,xd=positions(w).values()
    for side,x in positions(w).items():
        s=side+'_';n=s+'Patina';equal(bb[n],[[x-20,-100,5],[x+20,2086,42.49436]],.001)
        ends=sorted((f.center().Y,f.center().X,f.center().Z) for f in p[n].faces()
                    if f.geom_type==b.GeomType.PLANE and abs(f.normal_at().Y)>.999999)
        equal(ends,[[-100,x,41.24434],[2086,x,6.25]])
        line,=p[n].intersect(b.Axis((x,2083,0),(0,0,1))); equal(bounds(line)[:,2],[5,7.5])
        equal(bb[s+'Talpa'][0,2],20);equal(bb[s+'Cititor'].mean(0)[0],x);equal(bb[s+'Tinta'].mean(0)[0],x)
        equal(dist(p[s+'Cititor'],p['Rigla']),1)
        row[side]={'X_cititor_intrare_varf':[mm(a) for a in [bb[s+'Cititor'].mean(0)[0],ends[0][1],ends[1][1]]],
                  't_varf':mm(ends[1][0]),'H_centru_fata_varf':mm(ends[1][2]),'H_sub_sablon_t2083':mm(bounds(line)[0,2])}
    g=bb['D_Patina'][1,0]-bb['S_Patina'][0,0];equal(g,w/3-10);equal((xs+xd)/2,700)
    row.update(g_exterior=mm(g),intre_fete=mm(g-80),centru=mm((xs+xd)/2))
    return row

def drive(p,bb):
    equal(bb['Traversa'],[[265,-123,68],[1135,100,80]])
    equal(bb['Curea_160'],[[525-RB,T-RB,132],[875+RB,T+RB,147]])
    for x in [525,875]:
        f=p['Roata_'+str(x)].faces()
        equal(bb['Roata_'+str(x)][:,0],[x-18,x+18])
        assert any(s.geom_type==b.GeomType.CYLINDER and abs(s.radius-6)<.00001 for s in f)
        assert len([s for s in f if s.geom_type==b.GeomType.CYLINDER and abs(s.radius-RO)<.00001])>=20
        heights=[bounds(q)[0,2] for q in f if q.geom_type==b.GeomType.PLANE and q.area>150 and np.ptp(bounds(q)[:,2])<1e-5]
        equal([max(z for z in heights if z<132),min(z for z in heights if z>147)],[131.25,147.75])
    equal(dist(p['Palier_tensionare'],p['Blocare_0']),.3);equal(dist(p['Palier_tensionare'],p['Ancora']),11)
    return dict(H_curea=[132,147],fata_utila=16.5,joc_axial_pe_parte=.75,placa_sub_curea=14)

def impediments(probe,p,bb):
    a=bounds(probe)
    return [n for n,o in bb.items() if gap(o,a)<=.001 and dist(probe,p[n])<.001]

def service(w,p,bb):
    # Se verifică introducerea de sus, nu doar o linie între centrele găurilor.
    # Cilindru cu Ø cap + 0,2; lungime inclusiv pentru retragerea șurubului.
    stats={};blocked={};stages={}
    for n,a in bb.items():
        kind=next((k for k in ['Fixare_sina_','Ghidare_','M6_','Faza_','Tija_opritor_'] if k in n),None)
        if not kind:continue
        x,t=a.mean(0)[:2];d=10.2 if kind in ['M6_','Tija_opritor_'] else 7.2
        hits=impediments(H(x,t,a[1,2]+.01,d,75),p,bb)
        count=stats.setdefault(kind[:-1],[0,0]);count[0]+=1;count[1]+=int(not hits)
        if hits:
            blocked[n]=hits
            if kind=='Fixare_sina_':
                # LiMo include dopurile în același solid! Verificăm traversarea cu dop neinstalat,
                # fără a debita sau a modifica STEP-ul: măsurăm cilindrul și cele două segmente accesibile.
                rail='Sina_'+n.split('_')[2]; assert rail in hits
                assert all(v.startswith(('S_','D_')) or v in ('Curea_160',rail) for v in hits),hits
                cap,=p[rail].intersect(b.Axis((x,t,0),(0,0,1)));equal(bounds(cap)[:,2],[94.49,94.99])
                equal(dist(p[n],p[rail]),0)
                assert dist(H(x,t,93.71,7.2,.77),p[rail])>.009
                assert dist(H(x,t,95,7.2,74),p[rail])>.009
                assert math.isclose((7.5-7.2)/2,.15)

            elif kind=='Ghidare_':assert all('Falca_' in v or v=='Curea_160' or 'Strangere_' in v for v in hits),hits
            else:raise AssertionError((n,hits))
        stages[kind[:-1]]=count[0]
    assert sum(stages.values())==42
    grease=[]
    for side,x in positions(w).items():
        for j,t in enumerate(AXES):
            sign=-1 if side=='S' else 1
            end=bb[side+f'_Patinaj_{j}'][0 if sign<0 else 1,0]
            probe=b.Pos(end+.01*sign,t,100.05)*b.Rot(Y=90*sign)*H(0,0,0,8,20)
            assert not impediments(probe,p,bb)
            # Acces frontal rectiliniu la −t. Pe +t o sondă lungă e obturată; încercăm cotul la W500.
            long=b.Pos(end+.01*sign,t,100.05)*b.Rot(Y=90*sign)*H(0,0,0,8,150)
            stops=impediments(long,p,bb)
            if j==0:assert not stops
            if j==1 and w==500:
                # Volum măturat al căii +t până la port: cutie 35×100×8, H96,05…104,05.
                assert not impediments(B(end+sign*17.51,107,96.05,35,100,8),p,bb)
            grease.append([side,j,mm(end),stops])
    return dict(sonde_verticale_total_libere_final=stats,libere_in_ordinea_de_montaj=stages,obstacole_finale=blocked,
                gresor_format='parte; șină 0=−t 1=+t; X; obstacole la Ø8×150. Ø8×20 liber pentru toate.',
                gresoare=grease,cutie_de_acces_lateral_plus_t_W500='liberă' if w==500 else 'netestată')

def travel(p,bb,base,io):
    moving={n for n in p if n.startswith(('S_','D_'))}
    sweep={};zero={};ends={};critical=[]
    for n,a in bb.items():
        u=a.copy()
        if n in moving:
            x0=positions(700)[n[0]];stops=io['oprire_mecanica_X_'+n[0]]
            u[:,0]+=np.array(stops)-x0
            zero[n]=b.Solid(p[n].wrapped.Moved(b.Pos(positions(600)[n[0]]-x0,0,0).wrapped))
        if n=='Curea_160':u[1,0]+=2
        sweep[n]=u
    for n in sorted(moving):
        for k in sorted(set(p)-moving):
            if gap(sweep[n],sweep[k])<=.001:
                critical.append((n,k))
                if k=='Curea_160':assert n[2:].startswith(('Falca_','Faza_')),n
                elif k=='Traversa':assert n[2:].startswith(('Bloc','M6_','Distanta')),n
                elif k.startswith(('Sina_','Fixare_sina_')):assert 'Patinaj_' in n
                else:assert k.startswith('Opritor_') and n.endswith('_Sanie'),(n,k)
    # Părțile mobile opuse: comparație inclusiv la contactul cu opritoarele.
    between=min(sweep[y][0,0]-sweep[x][1,0] for x in moving if x.startswith('S_') for y in moving if y.startswith('D_'))
    equal(between,36)
    # Anvelope conservative: secțiunea plină a șinei din STEP, extrudată; capetele șuruburilor
    # sub o prismă de 7×13,7; conturul maxim al pieselor care intră în fereastră.
    window=B(700,0,65,230,60,20);equal(clear(p['Traversa'],window),4)
    for t,k in zip(AXES,[-1,1]):
        rail=p[f'Sina_{k}'];sec,=rail.intersect(b.Plane.YZ.offset(625))
        full=b.extrude(sec,dir=(1,0,0),amount=280).moved(b.Pos(-65,0,0))
        heads=B(700,t,80,280,7,13.7)
        for s in 'SD':
            name=s+f'_Patinaj_{(1+k)//2}';q=p[name]
            equal(clear(q,full),0);equal(clear(q,heads),1.27);equal(clear(zero[name],rail),0)
            equal(clear(zero[s+'_Tinta'],p['Zero_'+str(int(positions(600)[s]))]),1)
        equal(sweep['S_Patinaj_0'][0,0]-sweep['Sina_-1'][0,0],7.810435)
        equal(sweep['Sina_-1'][1,0]-sweep['D_Patinaj_0'][1,0],7.810435)
    for side,st in zip('SD',[(561,689),(711,839)]):
        for x,j in zip(io['oprire_mecanica_X_'+side],st):
            q=p[side+'_Sanie'].moved(b.Pos(x-positions(700)[side],0,0))
            equal(clear(q,p[f'Opritor_{j}']),0);equal(dist(q,p[f'Tija_opritor_{j}']),math.sqrt(8))
            own=io['limite_X_'+side][st.index(j)];equal(abs(x-own),1.8)
            name='Limita_'+str(own).replace('.','_');equal(bb[name].mean(0)[0],own)
            equal(clear(p[side+'_Tinta'].moved(b.Pos(own-positions(700)[side],0,0)),p[name]),1)
        for w in [500,700]:equal(min(abs(positions(w)[side]-x) for x in io['oprire_mecanica_X_'+side]),10/3)
    for name,q in zero.items():
        if 'Cititor' in name:equal(dist(q,p['Rigla']),1)
    zero_bb={n:bounds(q) for n,q in zero.items()}
    zero_row=pose(600,{**p,**zero},{**bb,**zero_bb})
    # În porțiunea dreaptă din dreptul fălcii flancul se deplasează odată cu sania.
    # Nu verificăm continuu intrarea în roată, pretensionarea sau profilul comercial.
    clearance=dict(intre_sanii=mm(between),sub_bloc=mm(sweep['S_Patinaj_0'][0,2]-bb['Traversa'][1,2]),
        gresor_pana_la_capat_sina=mm(sweep['S_Patinaj_0'][0,0]-bb['Sina_-1'][0,0]),
        bloc_fata_de_prisma_cap_M4=1.27,alimentare_prin_fereastra_t=4,
        placa_pana_la_curea=mm(bb['Curea_160'][0,2]-bb['S_Sanie'][1,2]),
        falca_ramura_opusa=mm(bb['S_Falca_dintata'][0,1]-(T-RO+1.85)),
        falca_roata_la_faza_extrema=mm(sweep['S_Falca_dintata'][0,0]-3-bb['Roata_525'][1,0]),
        surub_faza_dinte=mm(RO-1.85-9.7-2),cap_opritor_lateral=2,cap_opritor_diagonala=mm(math.sqrt(8)),
        corp_palier_retras_8_la_sina=mm(bb['Palier_tensionare'][0,0]-8-bb['Sina_1'][1,0]))
    clearance['sanie_la_palier_retras_8']=mm(bb['Palier_tensionare'][0,0]-8-sweep['D_Sanie'][1,0])
    clearance['sanie_la_consola']=mm(sweep['S_Sanie'][0,0]-bb['Consola'][1,0])
    clearance['alimentare_prin_fereastra_X']=mm(sweep['S_Distanta'][0,0]-565)
    assert min(clearance.values())>0
    names=list(base);matrix=np.array(list(base.values()));joins=[]
    for n,a in sweep.items():
        gaps=np.maximum(a[0]-matrix[:,1],matrix[:,0]-a[1]).max(1)
        for j in np.where(gaps<=.001)[0]:
            assert gaps[j]>=-.001 and n=='Traversa' and names[j].startswith('LF_Stalp_'),(n,names[j],gaps[j])
            joins.append(names[j])
    assert len(joins)==2
    # Demontare cu susținere și tije temporare retrase, inclusiv distanțier ținut pe loc.
    # După H−1, limita superioară a cartușului se află sub traversă. După t+215,
    # limita posterioară e în afara tuturor pieselor LFM fixe din acest culoar.
    cart=[n for n in moving if n[2:] in ('Patina','Bloc','Talpa') or n[2:].startswith('M4_')]
    assert len(cart)==14
    v=np.array([sweep[n] for n in cart]);a=v[:,0].min(0);c=v[:,1].max(0)
    equal([a,c],[[585,-100,5],[815,2086,68]])
    fix=[n for n in p if n not in cart and n[2:5]!='M6_' and sweep[n][0,0]<c[0] and sweep[n][1,0]>a[0]]
    under=1+min(sweep[n][0,2] for n in fix)-c[2];aft=215+a[1]-max(sweep[n][1,1] for n in fix)
    equal([under,aft],[1,15])
    box=np.array([a-[0,0,1],c+[0,215,109]])
    sep=min(gap(box,ob) for ob in base.values());equal(sep,4)
    removal=dict(traseu='M6 scoase; distanțier reținut; H−1, t+215, H+110; înveliș rigid, fără dispozitive sau cabluri',
                 sub_traversa=mm(under),dupa_traversa=mm(aft),separare_baza=mm(sep))
    return dict(cursa_pe_parte_mm=mm(positions(500)['S']-positions(700)['S']),zero_fara_curea_reangrenata=zero_row,
        limite_X=[io['limite_X_S'],io['limite_X_D']],opritoare_X=[io['oprire_mecanica_X_S'],io['oprire_mecanica_X_D']],
        limita_opritor_mm=1.8,reper_opritor_mm=mm(10/3),joc_tinta_reper_mm=1,joc_cititor_rigla_mm=1,
        perechi_mobile_fixe=len(moving)*(len(p)-len(moving)),anvelope_de_detaliat=len(critical),rezerve_mm=clearance,
        extragere_cartus_mm=removal,fata_de_baza=dict(perechi=len(base)*len(p),contacte=sorted(joins),suprapuneri_neprevazute=0))

def bands(base,io):
    belts=[v[:,0].round(3) for k,v in base.items() if k.startswith('Comuna_19_')];assert len(belts)==8
    def cover(x):return sum(max(0,min(x+20,v)-max(x-20,u)) for u,v in belts)
    points={500.,600.,700.}
    for x in {u for b in belts for u in b}:
        for d in [-20,20]:
            w=round(6*(abs(x+d-700)+25),5)
            if 500<w<700:points.add(w)
    rows=[]
    for w in sorted(points):
        a,c=positions(w).values();equal(cover(a),cover(c));assert cover(a)>=33.999
        rows.append([mm(z) for z in [w,a,c,c-a+40,cover(a),a-20-508,abs(a-positions(500)['S'])]])
    for n,x in [('LF_S700',498),('LF_D700',902)]:equal(base[n][:,[0,2]],[[x-10,-8],[x+10,12]])
    for m in io['repere']:
        a,c=positions(m['W']).values();equal([a,c,c-a+40],[m['Xs'],m['Xd'],m['g']])
    for w in [499.99,700.01]:
        try:positions(w)
        except ValueError:pass
        else:raise AssertionError(w)
    assert not io['lift'] and not io['calificat']
    equal(io['origine_X'],list(positions(600).values()))
    equal(io['dinti']*io['pas_curea']/io['raport']/io['pasi_intregi_motor_rot'],io['pas_liniar_pe_parte'])
    return dict(format='W; Xs; Xd; g; sprijin pe benzi; lateral DUO; cursa de la W500 [mm]',puncte=rows)

def check():
    if not __debug__:raise RuntimeError('Fără -O')
    block,stock,rail=supplier()
    equal(clear(block,stock),0);equal(bounds(stock),[[-7.5,0,0],[7.5,500,15]])
    equal(bounds(rail),[[-7.5,110,0],[7.5,390,15]])
    equal(np.ptp(bounds(block)[:,1]),69.562)
    report={'unitati':'mm; mm³. Verificări nominale OCCT. Interferență respinsă de la 0,0001 mm³.',
            'LiMo':dict(sha256=SHA,origine_filete_Y=OFFSET,debitare_Y=[110,390],bloc_mm3=mm(block.volume),
                        sina_mm3=mm(rail.volume),distanta_originala=0,interferente_originale=0)}
    io=load(D/'interfata.json');assert io==nom.io()
    meta=load(D/'overlay.json');gm=scene(D/'overlay.glb')
    assert meta['remove_nodes']==load(I1/'LFM'/'overlay.json')['remove_nodes'] and len(meta['remove_nodes'])==13
    with (D/'BOM.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f,delimiter=';'))
    assert rows==[list(map(str,r)) for r in nom.rows()]
    names=[]
    for r in rows[1:]:
        group=r[-1].split(' | ');assert len(group)==int(r[2]);names.extend(PREFIX+v for v in group)
    assert len(names)==len(set(names))==141 and set(names)==set(gm)==set(meta['add_nodes'])
    with (D/'Repere.csv').open(encoding='utf-8-sig') as f:inventory=list(csv.reader(f,delimiter=';'))[1:]
    assert len(inventory)==len(gm) and {r[0] for r in inventory}==set(gm)
    coords={n:list(map(float,cols)) for n,*cols in inventory}
    with (D/'piese.csv').open(encoding='utf-8') as f:pieces=list(csv.reader(f,delimiter=';'))
    assert pieces==list(nom.pieces()) and set(names)=={r[0] for r in pieces[1:]}
    base={n:m.bounds for n,m in scene(BASE).items() if n not in meta['remove_nodes']};assert len(base)==1152
    report['benzi_C380_M']=bands(base,io)
    for w in [700,500]:
        p=read_step(w);bb={n:bounds(q) for n,q in p.items()};assert {PREFIX+n for n in p}==set(names)
        if w==700:
            wide=bb
            for n,q in p.items():
                vals=coords[PREFIX+n];equal(vals[1:],bb[n].reshape(-1));equal(vals[0],q.volume,.01)
                m=gm[PREFIX+n];assert m.is_volume and m.area_faces.min()>0,n
                equal(m.bounds,bb[n],.03);equal(m.volume/q.volume,1,.003)
        else:
            for n,a in bb.items():
                if n.startswith(('S_','D_')):equal(a-wide[n],[100/3 if n[0]=='S' else -100/3,0,0])
        row=intern(p,bb);row['pozitii_mm']=pose(w,p,bb);row['curea_mm']=drive(p,bb)
        row['prinderi']=fasteners(w,p,bb);row['acces']=service(w,p,bb)
        report[f'W{w}']=row
        print(w,row['solide_valide'],row['perechi'],row['contacte'],row['acces']['sonde_verticale_total_libere_final'],flush=True)
        if w==700:report['miscare']=travel(p,bb,base,io)
    return report

if __name__=='__main__':
    result=check();path=D/'Verificari.json'
    if '--check' in sys.argv:assert load(path)==result
    else:path.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
