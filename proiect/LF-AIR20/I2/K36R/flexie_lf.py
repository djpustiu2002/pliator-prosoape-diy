"""Calcul de sensibilitate longitudinală. Nu confundă jocul din STEP cu starea sub greutate."""
import sys,os,csv,json,math
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1';sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parents[1]/'I1/LF'))
import contact as c
import hashlib
for w in [500,700]:
    lf=json.loads((D/f'Export{w}.json').read_text())['module']['LF']['sha256']
    assert hashlib.sha256((D.parent/'K36'/f'LF{w}.step').read_bytes()).hexdigest()==lf
assert c.B==40 and c.T==2.5
# Reper profil s: K36 Y=s+758, rădăcină Y=380. Tranziție Y400...590; ultimul punct Y2020.
origin=350-c.CENTER; c.END=2020-origin;c.C=1.;assert c.ROOT+origin==380 and c.BEND+origin==400
out=[];prof=[]
def snap(beam,w,h,tiv,front,tag):
    a,z,f,bed=beam.run(w,h,tiv,front-origin if w else None);ys=beam.s+origin
    inside=(bed>0);loaded=(f>1e-6)&inside
    e=dict(stare=tag,pas=beam.step,W=w,H=h,tiv=tiv,Y_front=front,Y_prim_contact=a['prim_s_mm']+origin,N_total=a['reactiune_N'],N_textil=a['textil_N'],N_banda=a['banda_N'],N_tiv=f[bed>h].sum(),Y_prim_textil=min(ys[loaded],default=''),Y_ultim_textil=max(ys[loaded],default=''),moment_Nmm=a['M_radacina_Nmm'],H_varf=z[-1],H_min=min(z),H_max_la_textil=max((z-bed)[inside],default=''),lateral_mm_la_1N=a['lateral_mm_la_1N'])
    out.append(e)
    if tag=='centru' and h==3 and tiv in (0,3) and beam.step==5:
        prof.extend(dict(W=w,H=h,tiv=tiv,Y=y,liber=free,suport=hh,H_contact=zz,N_nod=ff) for y,free,hh,zz,ff in zip(ys,beam.free,bed,z,f))
    return e
for step in [10,5,2]:
    a=c.Contact(step=step,flat=590-origin);assert a.L==1640 and a.free[-1]==5
    snap(a,0,0,0,0,'gol')
    for w,l in c.FORMATS.items():
        for h in [2,3,4,5,6]:
            for tiv in [0,2,3,5]:snap(a,w,h,tiv,1305+l/2,'centru')
        if step==5:
            for f in range(425,2021+l,25):snap(a,w,3,3,f,'trecere')
for name,rows in [('Flexie_LF',out),('Profil_LF',prof)]:
    with (D/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter=';',lineterminator='\n');writer.writeheader()
        for r in rows:writer.writerow({k:round(float(v),6) if isinstance(v,float) else v for k,v in r.items()})
for v in out:
    if v['pas']==2 and v['stare']!='trecere' and v['H'] in [0,3] and v['tiv'] in [0,3]:print(v)
