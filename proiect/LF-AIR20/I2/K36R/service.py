"""K36R. Control suplimentar al deschiderii ghidajelor și al interfețelor. Fără acționări."""
from ansamblu import *
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
if not __debug__:raise RuntimeError('Fără -O')
def volume(x,y):
    op=BRepAlgoAPI_Common(x.wrapped,y.wrapped);assert op.IsDone()
    p=GProp_GProps();BRepGProp.VolumeProperties_s(op.Shape(),p,True);return abs(p.Mass())
def sep(x,y):return max(max(x[i]-y[i+3],y[i]-x[i+3]) for i in range(3))
def swept(q,i,d):
    c=list(q);c[i]+=min(0,d);c[i+3]+=max(0,d);return c
read=lambda p:json.loads((D/p).read_text())
result={};bodies={}
for mod in ['AB','E']:
    f=D/mod/(mod+'.step');assert sha(f)==read('Export700.json')['module'][mod]['sha256']
    bodies.update({x.label:x for x in b.import_step(f).children})
for w in [500,700]:
    exp=read(f'Export{w}.json');assert exp['sha256']==sha(file(w))==(D/f'Static{w}.sha256').read_text().strip()
    assert all(exp['module'][m]['sha256']==read('Export700.json')['module'][m]['sha256'] for m in ['AB','E'])
    boxes={x['label']:x['bboxMinMm']+x['bboxMaxMm'] for x in read(f'Static{w}.json')['bodies']}
    modules={x['id']:x['modul'] for x in readrows(D/f'BOM{w}.csv')};assert len(boxes)==len(modules)==1065
    z={};result[w]=z;z['step']=exp['sha256']
    # În afară de AB și F1 (teste dedicate), anvelopa rigidă B la b=0…24.
    twins=[(sep(swept(v,1,-24),s),k,n) for k,v in boxes.items() if k.startswith('B_') for n,s in boxes.items() if modules[n] not in ('AB','F1')]
    z['B_extern_perechi']=len(twins);z['separare_AABB_min_B']=min(twins);assert min(twins)[0]>.002
    # Coloana de înălțime maximă a fiecărei casete C include ambele biele și nasurile.
    for i in ('31','32'):
        p='C_'+i+'_';g=[v for k,v in boxes.items() if k.startswith((p+'a_',p+'b_',p+'mob_'))];assert len(g)==53
        # Anvelopă conservatoare: 8 mm pe Y, verificare independentă față de planul Z675.
        env=[min(v[0] for v in g),min(v[1] for v in g)-8,550,max(v[3] for v in g),max(v[4] for v in g)+8,674.551]
        low=min((sep(env,v),k)for k,v in boxes.items() if modules[k]!='C');assert low[0]>.002
        z['presa_'+i]={'cutie':env,'min_sep_AABB':low}
    for y in [-105,-38]:
        beam=[290.01,y-.5,951.5,1109.99,y+.5,952.5]
        z['fascicul_'+str(y)]=min((sep(beam,v),k)for k,v in boxes.items() if not k.startswith('E_PE_'))
        assert z['fascicul_'+str(y)][0]>0
    # Spațiu sub capul șuruburilor, incluzând capul Ø10 pe lungimea de extragere.
    fast=[k for k in boxes if ('_Retur_' in k and '_Fix_' in k) or (k.startswith('E_Pieptene') and '_M6_' in k)]
    assert len(fast)==16;z['M6']=[]
    for k in fast:
        a=boxes[k];tool=[a[0]-1,a[1]-1,a[2]-70,a[3]+1,a[4]+1,a[2]-.01]
        ob=[n for n,v in boxes.items() if n!=k and sep(tool,v)<-.0001];assert not ob,(k,ob)
        z['M6'].append(k)
    z['deschidere']={}
    for n,a in boxes.items():
        if not (n.endswith('_Pieptene') or n.startswith('E_Pieptene') and n.endswith('_Jos')):continue
        sign=-1 if n.startswith('E_') else 1
        neighbours=[k for k,v in boxes.items() if n!=k and k not in fast and sep(swept(a,2,sign*12),v)<-.0001]
        assert all(k.startswith(n[0]+'_Banda_') or k==n.replace('Pieptene','Traversa') for k in neighbours),neighbours
        if w==500:continue
        samples=[]
        for d in (1,5,9,12):
            sh=bodies[n].moved(b.Pos(0,0,sign*d));v=max(volume(sh,bodies[k]) for k in neighbours);assert v<.0001,(n,d,v)
            samples.append([sign*d,v])
        z['deschidere'][n]=dict(vecini=len(neighbours),dz_Vmax=samples)
    if w==500:z['deschidere']='Aceleași module E și AB ca W700, vecini verificați în ambele ansambluri.'
assert len(result[700]['deschidere'])==6
(D/'Service.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n');print(result[700])
