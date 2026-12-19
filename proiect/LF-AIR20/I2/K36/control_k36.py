"""Regresie pe STEP real, fără modificare, Python fără -O. Rulare după ansamblu.py."""
from ansamblu import *
from collections import Counter,defaultdict
import importlib.util
if not __debug__:raise SystemExit('Fără -O')
for name in ['Transport/AB','K36/AB','K36/DUO','K36/Cadru','K36/LF500','K36/LF700']:
    if Path(str(ROOT/name)+'.step.xz').exists():restore(Path(str(ROOT/name)+'.step'))
spec=importlib.util.spec_from_file_location('upper',ROOT/'Transport/verifica.py');u=importlib.util.module_from_spec(spec);spec.loader.exec_module(u)
R={};L={};P={};M={}
def check(q,a):assert abs(q-a)<.0001,(q,a)
def save(): (D/'Interfete.json').write_text(json.dumps(u.cast(R),ensure_ascii=False,indent=2)+'\n')
def dims(w):
    idx=json.loads((D/f'Export{w}.json').read_text());assert sha(restore(file(w)))==idx['sha256']
    for name,base in src(w).items():
        f=restore(base.with_suffix('.step'));assert sha(f)==idx['module'][name]['sha256']
        if w==500 and name!='LF':continue
        model=b.import_step(f)
        for q in model.children:
            n=q.label;P[n]=q;L[n]=u.bbox(q);M[n]=name
    assert len(P)==791
    a,c=[L['LFM_I2_'+s+'_Patina'] for s in 'SD'];check(c[3]-a[0],w/3-10)
    for x in [a,c]:
        for k,val in [(1,250),(4,2020),(2,955)]:check(x[k],val)
    for n in ('A','B'):
        centers=[(v[0]+v[3])/2 for j,v in L.items() if j.startswith(n+'_Banda_')]
        if n=='A':
            assert centers==[350,404,458,*range(538,863,54),942,996,1050]
            def coverage(g,h):return sum(max(0,min(x+25.5,h)-max(x-25.5,g)) for x in centers)
            cov=coverage(700-w/2,700+w/2)
            contact=min(coverage(588+idx/10,628+idx/10) for idx in range(540))
            assert contact>=37
            R['LF'+str(w)]={'g':c[3]-a[0],'Y':[a[1],a[4]],'rezerva_LF_Y':[1305-{500:450,700:700}[w]-590,2020-1305-{500:450,700:700}[w]],'margine_textil_axa_DUO':w/2-202,'sprijin_benzi_X_mm':cov,'sprijin_procent':100*cov/w,'sprijin_sub_patina_X_mm':coverage(a[0],a[3]),'min_patina_scan_01':contact,'joc_liber_Z':P['LFM_I2_S_Patina'].distance_to(P['A_Banda_05']) if w==700 else P['LFM_I2_S_Patina'].distance_to(P['A_Banda_06'])}
    assert R['LF'+str(w)]['joc_liber_Z']>4.999
    R[f'W{w}_sha']=idx['sha256'];save()

def transport():
    u.P={n:p for n,p in P.items() if M[n]=='AB'};u.L={n:L[n] for n in u.P};u.R={'A':{},'B':{}}
    u.F,u.M,u.G=([n for n in u.P if n.startswith(t+'_')] for t in 'ABG')
    u.stroke('A_Banda_07');u.mounting()
    for k,nn in [('A',13),('B',9)]:
        count=0
        for j in range(1,nn+1):
            q=P[f'{k}_Banda_{j:02}'];check(q.volume/(51*1.5),2*((2666.5 if k=='A' else 736.5)+183.5)+math.pi*61.5)
            for h in (1,2,3,4):
                check(q.distance_to(P[f'{k}_T{h}_Tambur']),0);count+=1
            for p in ('Pat','Contrapat',('Retur_3_' if k=='A' else 'Retur_1_')+'Pieptene'):check(q.distance_to(P[k+'_'+p]),0)
            arc=[c for c in q.faces() if c.geom_type==b.GeomType.CYLINDER];assert len(arc)==8
            for c in arc:check(c.area/(c.radius*51),math.pi/2)
        u.R[k]['contacte_tamburi']=count;u.R[k]['unghi']=90;u.takeup(k)
    from service import audit
    R['service_A_TG38']=audit(P,L,u)
    u.R['cursa_B']['rezerve_piston']=R['service_A_TG38']['B_rezerve']
    R['AB']=u.R;print('AB',u.R);save()
def duo():
    for x,side,d in [(498,'S',1),(902,'D',-1)]:
        tubo=P['D_Bara_'+str(x)];cot=P['D_Cot_'+str(x)];ob=P[f'A_{side}_Obraz']
        def cyl(pt,dir,l,r):return b.Solid.make_cylinder(r,l,b.Plane(pt,z_dir=dir))
        def sond(a,q):check(u.common(a,q),0)
        check(cot.distance_to(tubo),0)
        # Cilindri martori Ø12,8 la Ø13, Ø16,8 în galerie; 32 ace Ø1,40 pe fiecare axă.
        h=cyl((x-294*d,1305,842),(d,0,0),294,6.4);v=cyl((x,1305,842),(0,0,1),97,6.4)
        for t in [tubo,cot]:
            for q in [h,v]:sond(t,q)
        sond(tubo,cyl((x,518.1,939),(0,1,0),1573.8,8.4))
        a=math.radians(55)
        for j in range(32):
            needle=cyl((x,565+1480*j/31,939),(d*math.cos(a),0,math.sin(a)),16,.70)
            for t in [tubo,P['A_Pat'],P['A_Banda_04' if d==1 else 'A_Banda_10']]:sond(t,needle)
        clear={'obraz_cot':cot.distance_to(ob),'cadru_cot':min(cot.distance_to(P[k]) for k in P if M[k]=='Cadru'), 'tub_pat':tubo.distance_to(P['A_Pat']),'tub_banda':min(tubo.distance_to(P['A_Banda_'+s]) for s in (['03','04'] if d==1 else ['10','11'])),'jonctiune':cot.distance_to(tubo),'duze_D1_4':32,'garda_Z_la_benzi':950-L[tubo.label][5]}
        for k in ('obraz_cot','cadru_cot','tub_pat','tub_banda'):assert clear[k]>1.9,(k,clear[k])
        for i in (2,5,9):
            n=f'D_Seaua_{x}_{i}';q=P[n];check(q.distance_to(tubo),0);check(q.distance_to(P[f'A_Traversa_{i+1:02d}']),0)
            y=(L[n][1]+L[n][4])/2
            # Cheie Ø10 de jos, între benzile de retur.
            gauge=cyl((x,y,681),(0,0,1),226,5)
            for k in P:
                if u.overlap(u.bbox(gauge),L[k]):sond(P[k],gauge)
        R['DUO_'+side]=clear;print('DUO',clear);save()
    for h in [1,2]:
        vals=[P[f'A_T{h}_Tambur'].distance_to(P[n]) for n in P if n.startswith('A_NervPat_')];assert min(vals)>5
        R['joc_nervuri_T'+str(h)]=min(vals)
    save()

def lf():
    # Control cu volum măturat AABB conservator între W500 și W700, apoi distanțe pe perechile neeliminate.
    def grp(n):return 1 if n.startswith('LFM_I2_S_') else -1 if n.startswith('LFM_I2_D_') else 0
    unsure=[];nt=0;tested=[]
    for n,k in itertools.combinations(P,2):
        if grp(n)==grp(k):continue
        nt+=1;v=(grp(n)-grp(k))*100/3
        x,y,z,X,Y,Z=L[n];env=(x+min(0,v),y,z,X+max(0,v),Y,Z)
        if not u.overlap(env,L[k]):continue
        if not grp(n):n,k=k,n;v=-v
        # Dinții din curea urmează falca de pe fiecare ramură; un STEP de curea fix nu reprezintă rularea.
        if k.endswith('Curea_160'):
            unsure.append((n,k,'contact fazat, câte o ramură'));continue
        # Sonde OCC la 21 de poziții, inclusiv limitele. Pentru reazeme extrudate profilul este constant între fixări.
        for j in range(21):
            a=P[n].moved(b.Pos(v*j/20,0,0));ov=u.common(a,P[k]);assert ov<.0001,(n,k,j,ov)
        tested.append([n,k]);print('LF',n,k)
    R['reglaj']={'perechi_relative':nt,'teste_21_pozitii':tested,'excluderi_curea':unsure,'dx_pe_parte_mm':100/3};save()
if __name__=='__main__':
    dims(700);print('W700');transport();duo();lf();dims(500);print('W500 OK')

