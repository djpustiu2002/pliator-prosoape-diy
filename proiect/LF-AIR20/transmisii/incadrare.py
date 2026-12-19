"""Potrivirea anvelopei IEC A pe geometria C380-M. Fără schimbări ale montajului de referință."""
from pathlib import Path
import sys,json
import numpy as np
import trimesh as tr
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from ansamblu import solids,world
def read(p):
    sc=tr.load(str(p),force='scene',process=False)
    for m in sc.geometry.values():
        m.vertices=world(m.vertices)
    return sc.geometry
sys.path.insert(0,str(D))
from calcul import stage
C=1000*stage('5M')[0]
old=read(D.parent/'mese/Mese_C380.glb')
short='--compact' in sys.argv
file='IEC_A_Compact' if short else 'IEC_A_625'
ext=read(D/(file+'.glb'))
end=json.loads((D/(file+'.json')).read_text(encoding='utf-8'))['axe_Y'][-1]
# Keep drum, end caps and existing axial supports. The stepped shaft needs a new seat.
rm=[n for n in old if (n.startswith('A_') and not n.startswith(('A_Tambur','A_Dop'))) or n=='HTD_600_5M_15']
skip=['Rezervare_fus_18' if short else 'Fus_tambur_A_20','Rezervare_lagar_1_0','Rezervare_lagar_1_1']
assert all(n in ext for n in skip)
for n in rm:del old[n]
for n in skip:del ext[n]
names=list(old)
B=np.array([old[n].bounds.flatten() for n in names])
cache={}
samples=[]
for orient in (1,-1):
    for plane in [215.75,200,180,160,140]:
        tests=0
        clash=[]
        for n,m in ext.items():
            shape=m.copy()
            v=shape.vertices
            v[:,0]+=plane-53.75
            v[:,1]=-545+orient*(end-v[:,1])
            v[:,2]+=898.71221
            if orient==1:shape.invert()
            bound=shape.bounds.flatten()
            for j in np.flatnonzero((np.minimum(bound[3:],B[:,3:])-np.maximum(bound[:3],B[:,:3])>.03).all(axis=1)):
                k=names[j]
                if k not in cache:cache[k]=solids(old[k])
                assert cache[k]
                for a,u in solids(shape):
                    for b,w in cache[k]:
                        if not (np.minimum(u[3:],w[3:])-np.maximum(u[:3],w[:3])>.03).all():continue
                        tests+=1
                        vol=abs((a^b).volume())
                        if vol>.5:clash.append([n,k,round(vol,2)])
        samples.append(dict(sens_Y=orient,plan_X=plane,X_min=plane-53.75-252,teste=tests,volume=clash))
        print(orient,plane,tests,len(clash),clash[:2])
report=dict(inlocuite=rm,excluse=skip,probe=samples)
if short:
    from math import hypot,pi
    report['rezerva_radiala_tabla']=round(hypot(26,927.3-898.71221)-(40*5/(2*pi)+2),4)
    assert report['rezerva_radiala_tabla']>4 and samples[0]['volume']==[]
    assert all(row['volume'] for row in samples[1:])
else:
    assert all(row['volume'] for row in samples)
out=D/('Incadrare_compact.json' if short else 'Incadrare.json')
if '--check' in sys.argv:assert json.loads(out.read_text(encoding='utf-8'))==report
else:out.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
