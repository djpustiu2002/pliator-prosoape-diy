"""Audit independent pe STEP reimportat. Toate scrierile sunt locale. Nu include controlul întregii mașini."""
import sys,os
sys.dont_write_bytecode=True
os.environ['OPENBLAS_NUM_THREADS']='1'
import E as m, build123d as b, csv, math, json, hashlib,itertools
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
D=m.D
file=D/'E.step'; ab=D.parent/'AB'/'AB.step'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def bounds(q):
    bb=q.bounding_box();return tuple(bb.min),tuple(bb.max)
def common(a,c):
    op=BRepAlgoAPI_Common(a.wrapped,c.wrapped); assert op.IsDone()
    pr=GProp_GProps();BRepGProp.VolumeProperties_s(op.Shape(),pr,True);return abs(pr.Mass())
def audit(sh,pairs):
    vol=[]; hit=[]; total=0;box={k:bounds(q) for k,q in sh.items()}
    for i,j in pairs:
        total+=1
        a,c=box[i],box[j]
        if any(min(a[1][d],c[1][d])-max(a[0][d],c[0][d])<1e-6 for d in range(3)):continue
        v=common(sh[i],sh[j]);vol.append([i,j,round(v,8)])
        if v>1e-5: hit.append([i,j,v]);print('COLIZIUNE',i,j,v,flush=True)
    print(total,'perechi',len(vol),'candidați',len(hit),'coliziuni',flush=True)
    return dict(total=total,candidati=len(vol),coliziuni=hit,volum_comun_mm3=vol)
def load(p):
    data=b.import_step(p)
    if p==ab:return {i.label+':'+str(j):i for j,i in enumerate(data.children)}
    out={i.label:i for i in data.children};assert len(out)==len(data.children);return out
S=load(file)
with (D/'E.csv').open(encoding='utf-8') as f:rows=list(csv.DictReader(f,delimiter=';'))
assert len(rows)==len(S) and sorted(S)==sorted(r['id'] for r in rows)
assert all(n.isascii() and n.startswith('E_') and len(q.solids())==1 and q.is_valid and q.volume>0 for n,q in S.items())
R=dict(STEP=sha(file),nr_solide=len(S),build123d=b.__version__,AABB_mm=bounds(b.Compound(list(S.values()))),pozitie_de_lucru=audit(S,itertools.combinations(S,2)))
# Instrumentație pe ambele anvelope Ø63, inclusiv x dintre benzi, conservator.
C={k:m.cx(292,1108,y,918.5,31.5) for k,y in [('E',28),('A',95)]}
R['joc_la_role_mm']={n:{k:round(S[n].distance_to(q),6) for k,q in C.items()} for n in S if n.startswith('E_Punte_')}
R['jocuri_benzi_mm']={n:{k:round(S[n].distance_to(S['E_'+k]),5) for k in ('Pieptene2_Sus','Pieptene2_Jos','Pieptene_Sus','Pieptene_Jos','Pat','Punte_Inima','Punte_Buza')} for n in S if n.startswith('E_Banda_')}
free=m.box(335,1065,-1660,79,0,730)
R['evacuare']={'volum_liber_xyz':bounds(free),'joc_min_mm':min(q.distance_to(free) for q in S.values())}
# Modul AB, dacă se află lângă E. Ignoră b fiindcă se deplasează numai B la distanță de E.
if ab.exists():
    R['AB_step_citit']=sha(ab);A=load(ab)
    R['E_cu_AB']=audit(S|A,itertools.product(S,A))
    R['joc_AB_real_mm']={n:min(S[n].distance_to(q) for k,q in A.items() if k.startswith('A_Banda_')) for n in ('E_Punte_Buza','E_Punte_Inima')}
m.dump('Verificari.json',R)
# Tensionare simetrică. Control doar al perechilor în care se schimbă geometria relativă.
T={k for k in S if k.startswith('E_T1_') or k.endswith(('_Sanie','_Tensionare','_rezerva','_reactie'))}; B={k for k in S if k.startswith('E_Banda_')};F=set(S)-T-B
for d in (-10,10):
    m.y0=-1585+d; q=m.belt(31.5)-m.belt(30)
    sh={k:(v.moved(b.Pos(0,d,0)) if k in T else v) for k,v in S.items()}
    for i,x in enumerate(m.xs,1):sh[f'E_Banda_{i:02}']=q.moved(b.Pos(x,0,0))
    R[f'reglaj_dY_{d}']=audit(sh,itertools.chain(itertools.product(sorted(T),sorted(F)),itertools.product(sorted(B),sorted(T|F))))
    m.dump('Verificari.json',R)
# Calcul de ordinul I: inox, grinzi simplu rezemate + inimă în consolă, bandă efectivă 51.
E=193000;I=(40**4-34**4)/12; h=72.1; iw=51*1.5**3/12; H=5;M=20*17.5
f=lambda u:(H*u*u*(3*h-u)/6+M*u*u/2)/(E*iw)
deflection=lambda l,p,i:p*l**3/(48*E*i)
R['rigiditate']={'E_MPa':E,'I_RHS_mm4':I,'I_fasie_mm4':iw,'sageata_inima_sus_mm':f(h),'sageata_inima_la_axa_mm':f(43.5),'sigma_inima_MPa':(H*h+M)*.75/iw,'sageata_buza_20N_mm':20*17.5**3/(3*E*(51*2.5**3/12)),'sageata_rigla_100N_mm':deflection(370,100,I),'sageata_traversa_180N_mm':deflection(820,180,85000)}
m.dump('Verificari.json',R)
print(json.dumps({k:v for k,v in R.items() if k in ('rigiditate','joc_la_role_mm','joc_AB_real_mm','evacuare','AABB_mm')},indent=2))
assert not any(v.get('coliziuni') for v in R.values() if isinstance(v,dict))
