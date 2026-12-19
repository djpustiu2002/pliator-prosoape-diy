"""Secțiuni de studiu extrase din STEP. Python 3, build123d 0.13, matplotlib."""
from ansamblu import *
import matplotlib as mpl
mpl.use('Agg');mpl.rcParams.update({'font.size':11,'svg.fonttype':'path','svg.hashsalt':'k36rp11','font.family':'DejaVu Sans'})
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon,Circle
out=D/'Vederi';out.mkdir(exist_ok=True)
navy='#19384b';blue='#43718a';teal='#087c76';gold='#c35e22';slate='#576d79';grey='#9aadb3';steel='#ccdade';light='#eff4f5'
lookup={};source=json.loads((D/'Export700.json').read_text());assert sha(file(700))==source['sha256']
for m,path in src(700).items():
    if m in ('Cadru','LF','DUO'):continue
    f=path.with_suffix('.step');assert sha(f)==source['module'][m]['sha256']
    lookup.update({q.label:q for q in b.import_step(f).children})

def sheet(title,n):
    fig=plt.figure(figsize=(15.6,10.6),facecolor='white');fig.text(.045,.94,'ATF-01    /    C380-I2     •     K36R    /    P11',color=teal,weight='bold',size=12);fig.text(.955,.94,'SECȚIUNI     '+n+'  /  02',ha='right',size=12,color=teal,weight='bold');fig.text(.045,.877,title,weight='bold',size=25,color=navy)
    fig.text(.045,.030,'W700   •   Cote în mm   •   Secțiuni selective, fără cadru, LF sau DUO   •   Fără sarcină sau toleranțe',color=slate,size=10);fig.text(.955,.030,'STUDIU   /   NU PENTRU EXECUȚIE',ha='right',color=gold,size=10,weight='bold');return fig

def axes(fig,box,xlim,ylim):
    a=fig.add_axes(box);a.set(xlim=xlim,ylim=ylim,aspect='equal');a.axis('off');return a

def label(a,x,y,s,c=navy,size=11):
    a.text(x,y,s,ha='center',va='center',color=c,weight='bold',size=size,bbox=dict(facecolor='white',pad=1.2,edgecolor='none'),zorder=12)

def line(a,x,y,u,v,c=slate,style='-',lw=.8):a.plot([x,u],[y,v],style,color=c,lw=lw,zorder=7)

def dim(a,start,end,off,z,s,vert=False):
    pt=lambda p,t:(t,p) if vert else (p,t)
    for v in [start,end]:line(a,*pt(v,off),*pt(v,z),grey)
    a.annotate('',pt(start,z),pt(end,z),arrowprops=dict(arrowstyle='<->',lw=1.1,color=teal,shrinkA=0,shrinkB=0),zorder=9)
    a.text(*pt((start+end)/2,z),s,color=teal,rotation=90 if vert else 0,ha='center',va='center',bbox=dict(facecolor='white',pad=1.5,edgecolor='none'),weight='bold',size=11,zorder=11)

def section(a,axis,value,names,dx=0,dy=0,ghost=False):
    ij=((1,2),(0,2),(0,1))[axis];v=[0,0,0];v[axis]=1;plane=b.Plane(tuple(value*t for t in v),z_dir=tuple(v))
    for name,color in names:
        obj=lookup[name];res=obj.intersect(plane);assert res and len(res.faces()),name
        for f in res.faces():
            for wi,w in enumerate([f.outer_wire(),*f.inner_wires()]):
                epts=[]
                for e in w.edges():
                    count=1 if e.geom_type==b.GeomType.LINE else min(160,max(10,int(e.length*1.3)))
                    epts.append(np.array([[tuple(p)[i] for i in ij] for p in e.positions(np.linspace(0,1,count+1).tolist())]))
                pts=epts.pop().tolist()
                while epts:
                    d,j,side=min((np.linalg.norm(p[t]-pts[-1]),i,t) for i,p in enumerate(epts) for t in [0,-1]);assert d<.001,(d,name)
                    c=epts.pop(j);pts+=(c if side==0 else c[::-1]).tolist()[1:]
                assert np.linalg.norm(np.array(pts[0])-pts[-1])<.001
                a.add_patch(Polygon(np.array(pts)+[dx,dy],closed=True,edgecolor=gold if ghost else navy,lw=1 if ghost else .72,linestyle='--' if ghost else '-',facecolor='none' if ghost else ('white' if wi else color)))

def note(fig,x,y,h,rows):
    fig.text(x,y,h,color=teal,size=13,weight='bold')
    for i,t in enumerate(rows):fig.text(x,y-.034*(1+i),t,color=navy,size=11)

def save(fig,n):
    fig.savefig(out/(n+'.svg'),metadata={'Date':None});fig.savefig(out/(n+'.png'),dpi=125);plt.close(fig)
fig=sheet('Coborârea F1 și preluarea pe covorul C','01')
a=axes(fig,[.035,.105,.57,.745],(2480,3140),(443,1115));parts=[]
for p,dr in [('A',[2,3,5]),('B',[1,4,5])]:
    parts += [(p+'_Pat',steel),(p+('_Banda_07' if p=='A' else '_Banda_05'),teal)]
    parts += [(f'{p}_T{i}_Tambur',gold if i==5 else blue) for i in dr]
for i in [21,22]:parts.extend([(f'F1_{i}_mob_rot_Tub',grey),(f'F1_{i}_mob_rot_Mantaua',gold),(f'F1_{i}_mob_Ax',blue)])
for i in [31,32]:parts.extend([(f'C_{i}_mob_rot_Tambur',blue),(f'C_{i}_mob_Banda',gold)]+[(f'C_{i}_mob_{j}_rot_Tub',blue) for j in 'AB'])
parts+=[('C_J40_Tub',gold),('C_Pat',steel),('C_Covor_440',teal),('F1_Z_Limba',gold)]
section(a,0,700,parts);section(a,0,700,[('F1_Z_Limba',gold)],dy=-140,ghost=True)
for y,z,id in [(2730,981,'21'),(2890,981,'22'),(2670.809,571.8,'31'),(2960.191,571.8,'32')]:
    label(a,y,z+(48 if z>900 else 68),id);line(a,y-12,z,y+12,z);line(a,y,z-12,y,z+12)
line(a,2851,658,2745,555,gold,'--',1.5);label(a,2898,668,'J40',gold)
label(a,2594,978,'A');label(a,3025,978,'B');label(a,2602,519,'C  /  retur')
dim(a,2730,2890,1015,1072,'160');dim(a,2670.809,2960.191,550,482,'289,38');dim(a,550,735,2550,2510,'185',True);dim(a,870,1010,2812,3100,'140',True)
for y,z in [(2608.5,763.5),(2924.5,746.5)]:label(a,y,z,'T5',gold,9)
line(a,2793,841,2827,841,teal);line(a,2827,841,2910,841,teal);label(a,2956,841,'34 liber',teal)
note(fig,.628,.773,'A–A   /   X = 700   •   plan YZ',['Z950: A avansează, B inversează la inserție.','Linia întreruptă: limba la Z870, fără pachet.','Ramuri verticale libere pe 183,5 mm.'])
note(fig,.628,.592,'Deviație T5   /   contraflexie Ø60',['A: 33,83° la T5, retur la Z794,25.','B: 76,52° la T5, retur la Z777,25.','Nu sunt montate contrapaturi verticale.','Fanta este 34 − b. Cu lama jos, b < 15.'])
note(fig,.628,.380,'F2   /   acționare comună MP',['Presa 31 preia direct articolul W500.','W700: 32, frânare, inversare, J40, apoi 31.','Jos, ambele benzi au sensul covorului C.','Rampa este de 34,09° la ambele capete.'])
note(fig,.628,.166,'Citirea secțiunii',['Linia jetului este teoretică. Selecție de piese;','structura laterală nu este reprezentată.'])
save(fig,'01_F1_F2')
fig=sheet('Transferul E–A și ghidarea ramurilor de retur','02')
a=axes(fig,[.036,.493,.558,.328],(-16,139),(871,977));section(a,0,700,[('E_T2_Tambur',blue),('A_T1_Tambur',blue),('E_Banda_07',teal),('A_Banda_07',teal),('E_Punte_Rigla',steel),('E_Punte_Inima',gold),('E_Punte_Buza',gold)])
for y,v in [(28,'E / T2'),(95,'A / T1')]:label(a,y,919,v);line(a,y-4,918.5,y+4,918.5)
dim(a,28,95,950,971,'67 axe');dim(a,44,79,950,960,'35');label(a,61.5,883,'riglă',slate,9)
note(fig,.626,.763,'B–B   /   X = 700   •   plan YZ',['Suprafață Z950. Buză inox la Z949,6.','R1,85 sus, R0,55 jos. Inimă de 1,5 mm.','Joc minim la benzi: 1,25 mm la inimă,','1,47 mm la buză. Punte fixată doar de E.'])
note(fig,.626,.551,'Poziția de pregătire',['Y−1585 până la Y−105: 1.480 mm utili.','W700: 80 mm la axă, 30 mm pe pat.'])
for idx,(name,lev,cs,titles) in enumerate([('E',887.75,-400,('C–C   /   E la Y−400   •   identic la Y−1050','52,4 × 5   •   joc lateral 0,7')),('A',794.25,685,('D–D   /   A la Y685','52,5 × 9,5   •   joc lateral 0,75'))]):
    off=.045+idx*.472;fig.text(off,.405,titles[0],size=13,weight='bold',color=teal);fig.text(off,.368,titles[1],size=11,color=navy)
    a=axes(fig,[off,.127,.436,.21],(603,797),(lev-33,lev+32));names=[('E_Pieptene_Sus',blue),('E_Pieptene_Jos',gold)] if idx==0 else [('A_Retur_1_Traversa',blue),('A_Retur_1_Pieptene',gold)]
    if idx==0:
        for k,c in names:
            q=lookup[k];q2=lookup[k.replace('Pieptene_', 'Pieptene2_')];r=q.moved(b.Pos(0,-650,0))
            assert abs(r.volume-q2.volume)<1e-5 and all(abs(i-j)<1e-5 for i,j in zip(bbox(r),bbox(q2)))
            assert sum(s.volume for s in (r-q2).solids())<.0001
    section(a,1,cs,names+[(f'{name}_Banda_{i:02}',teal) for i in (5,6,7,8,9)])
    dim(a,674.5,725.5,lev,lev+25,'51');fig.text(off,.093,'Talpă detașabilă în jos, 4 × M6 pe pieptene.' if idx==0 else 'Capac demontabil spre sus, 2 × M6.',size=11,color=navy)
save(fig,'02_E_AB')
