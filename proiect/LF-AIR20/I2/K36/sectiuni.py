"""Secțiuni de studiu extrase din STEP. Python 3, build123d 0.13, matplotlib."""
from ansamblu import *
import matplotlib as mpl
mpl.use('Agg');mpl.rcParams.update({'font.size':11,'svg.fonttype':'path','svg.hashsalt':'k36p09','font.family':'DejaVu Sans'})
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon,Circle
out=D/'Vederi';out.mkdir(exist_ok=True)
navy='#19384b';blue='#43718a';teal='#087c76';gold='#c35e22';slate='#576d79';grey='#9aadb3';steel='#ccdade';light='#eff4f5'
lookup={};source=json.loads((D/'Export700.json').read_text());assert sha(file(700))==source['sha256']
for m,path in src(700).items():
    if m=='Cadru':continue
    f=path.with_suffix('.step');assert sha(f)==source['module'][m]['sha256']
    lookup.update({q.label:q for q in b.import_step(f).children})

def sheet(title,n):
    fig=plt.figure(figsize=(15.6,10.6),facecolor='white');fig.text(.045,.94,'ATF-01    /    C380-I2     •     K36    /    P09',color=teal,weight='bold',size=12);fig.text(.955,.94,'SECȚIUNI     '+n+'  /  02',ha='right',size=12,color=teal,weight='bold');fig.text(.045,.877,title,weight='bold',size=25,color=navy)
    fig.text(.045,.030,'W700   •   Cote în mm   •   Contururi la scară în fiecare detaliu   •   Fără prosop, fără sarcină sau toleranțe',color=slate,size=10);fig.text(.955,.030,'STUDIU   /   NU PENTRU EXECUȚIE',ha='right',color=gold,size=10,weight='bold');return fig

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
fig=sheet('Traseul de la inserția F1 la returul C','01')
a=axes(fig,[.04,.1,.555,.74],(2520,3100),(445,1105))
parts=[]
for p,dr in [('A',[2,3]),('B',[1,4])]:
    parts += [(p+'_Pat',steel),(p+'_Contrapat',blue),(p+('_Banda_07' if p=='A' else '_Banda_05'),teal)]
    parts += [(f'{p}_T{i}_Tambur',blue) for i in dr]
for i in [21,22]:parts.extend([(f'F1_{i}_mob_rot_Tub',grey),(f'F1_{i}_mob_rot_Mantaua',gold),(f'F1_{i}_mob_Ax',blue)])
for i in [31,32]:parts.extend([(f'C_{i}_mob_rot_Tub',grey),(f'C_{i}_mob_rot_Invelis',gold),(f'C_{i}_mob_Ax',blue)])
parts+=[('C_J40_Tub',gold),('C_Pat',steel),('C_Covor_440',teal),('F1_Z_Limba',gold)]
section(a,0,700,parts);section(a,0,700,[('F1_Z_Limba',gold)],dy=-140,ghost=True)
for y,z,id in [(2730,981,'21'),(2890,981,'22'),(2718,581,'31'),(2920,581,'32')]:
    label(a,y,z+49,id);line(a,y-12,z,y+12,z);line(a,y,z-12,y,z+12)
line(a,2851,658,2745,555,gold,'--',1.5);label(a,2894,658,'J40',gold)
label(a,2594,978,'A');label(a,3025,978,'B');label(a,2602,519,'C  /  retur')
dim(a,2730,2890,1015,1072,'160');dim(a,2718,2920,550,482,'202');dim(a,550,735,2761.5,2550,'185',True);dim(a,870,1010,2812,3069,'140',True)
line(a,2793,837,2827,837,teal);line(a,2793,830,2793,844,teal);line(a,2827,830,2827,844,teal);line(a,2827,837,2907,837,teal);label(a,2956,837,'34 liber',teal)
note(fig,.628,.763,'A–A   /   X = 700   •   plan YZ',['Z950: alimentare pe A, apoi pe B.','La inserție, A și B trag spre partea de jos.','Linia întreruptă: lama coborâtă la Z870.'])
note(fig,.628,.587,'Rost F1  /  B se deplasează spre A',['Rostul gol este 34 − b, cu b între 0 și 24.','La b = 14 rămâne 1 mm liber lângă lamă.','La b = 18 cu lama jos apare interferență.','Limita fără material nu este cotă de strângere.'])
note(fig,.628,.384,'Predare la C  /  Z550',['185 mm separă axa de jos de covor.','W500: retur direct, fără impuls J40.','W700: index 350 după contact și inversare.','Jetul poate lovi întâi materialul suspendat.'])
note(fig,.628,.185,'Control nominal',['Role pasive Ø62. Tamburi Ø60. Lamă 4.','Sunt omise structura și fixările din afara traseului.'])
save(fig,'01_F1_C')
fig=sheet('Șabloane longitudinale și prinderi revizuite','02')
fig.text(.045,.803,'B–B    /    Secțiune transversală la Y1042    •    profil liber W700',size=13,color=teal,weight='bold')
a=axes(fig,[.045,.548,.91,.238],(390,1010),(898,995))
section(a,1,1042,[('A_Pat',steel)]+[(f'A_Banda_{i:02}',teal) for i in range(2,13)]+[('LFM_I2_S_Patina',gold),('LFM_I2_D_Patina',gold),('D_Bara_498',blue),('D_Bara_902',blue)])
dim(a,588.333333,811.666667,959,981,'223,33  /  W700');dim(a,498,902,928,910,'404  /  axe DUO')
for x,sg in [(498,1),(902,-1)]:
    a.annotate('',xy=(x+sg*18,965),xytext=(x,939),arrowprops=dict(arrowstyle='->',color=gold,lw=1.2));label(a,x-sg*18,971,'Ø20')
label(a,700,936,'Benzi de 51  /  pas local 54',slate,10)
fig.text(.045,.528,'Șablon 40 × 2,5 la Z955 în stare liberă.  W500: deschidere 156,67.  La ambele formate rămân 29 mm între fâșiile care încadrează fiecare țeavă.',size=11,color=navy)
fig.text(.045,.452,'C–C    /    Intrare A la X700',size=13,color=teal,weight='bold');fig.text(.55,.452,'D–D    /    Traversă B la Y3235',size=13,color=teal,weight='bold')
a=axes(fig,[.045,.175,.405,.253],(35,235),(875,979))
section(a,0,700,[('A_T1_Tambur',blue),('A_Banda_07',teal),('A_Pat',steel),('A_NervPat_700',grey),('A_Traversa_01',blue)])
section(a,0,700,[('A_T1_Tambur',gold)],dx=18,ghost=True)
dim(a,95,135,950,967,'40');label(a,95,918.5,'T1',blue,10);line(a,113,902,113,929,gold,'--');label(a,177,929,'25 × 30 × 2',slate,9)
a=axes(fig,[.54,.17,.23,.26],(646,754),(782,876));section(a,1,3235,[('G_Traversa_cilindru',steel)])
dim(a,681,719,848,861,'38');dim(a,810,848,681,666,'38',True);line(a,676,829,724,829,slate,'--');line(a,700,806,700,852,slate,'--')
note(fig,.775,.356,'4 × Ø6,6',['Centre X700 / Z829','Grosime: 12 mm','Fără găuri pe pas 46.'])
fig.text(.045,.124,'Linia întreruptă: +18 la montaj, fără bandă întinsă.',size=11,color=navy);fig.text(.045,.095,'Distanța minimă măturată între tambur și pat: 5,68.',size=11,color=navy)
fig.text(.55,.124,'Se înlocuiește traversa de studiu, nu se dublează găurile.',size=11,color=navy);fig.text(.55,.095,'Corpul cilindrului rămâne o rezervare geometrică.',size=11,color=navy)
save(fig,'02_LF_AB')
