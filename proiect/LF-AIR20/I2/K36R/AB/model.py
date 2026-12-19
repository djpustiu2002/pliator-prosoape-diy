"""K36R / AB. Python -B model.py. Citire exclusiv K36/AB.step, AB.csv. Scriere numai local."""
import os,sys,csv,json,hashlib
from copy import deepcopy
os.environ['OPENBLAS_NUM_THREADS']='1';sys.dont_write_bytecode=True
from pathlib import Path
from geometrii import *
from traseu import *
D=Path(__file__).resolve().parent; K=D.parents[1]/'K36'
PART={}; ROW={}; OLD={}; META={}; MOT={}
HEADER='id;familie;tip;material;cod;statut;eur;observatii'.split(';')
NAVY='446983'; DARK='364353'; AMBER='bd9659'; SILVER='a8bac5'
def put(n,q,fam,mat,cod,note,col=NAVY,typ='PROPRIU',stat='PROIECT',cost=''):
    assert n.isascii() and n not in PART,n
    s,=deepcopy(q).solids(); assert s.is_valid and s.volume>0,n
    s.label=n;s.color=b.Color('#'+col) if isinstance(col,str) else col;PART[n]=s
    ROW[n]=[n,fam,typ,mat,cod,stat,cost,note]
def copyfrom(old,n=None,q=None,extra=''):
    _,fam,typ,mat,cod,stat,price,note=META[old];s=OLD[old]
    if typ=='COMERCIAL' and 'Rulment' in old:stat='INTERFATA_CATALOG / NU CAD OEM'
    put(n or old,q if q is not None else s,fam,mat,cod,note+extra,s.color,typ,stat,price)

def belt(k,dz=0):
    p=parcours(k,dz)
    def loop(out):
        arcs=[]
        for c in p['segments']:
            radius=R+T*((1-out) if c['contra'] else out)
            def point(t):
                a=c['alpha']+t*c['delta'];return (-W/2,c['Y']+radius*cos(a),c['Z']+radius*sin(a))
            arcs.append([point(i) for i in (0,.5,1)])
        edges=[]
        for i,arc in enumerate(arcs):
            edges.extend((b.Edge.make_three_point_arc(*arc),b.Edge.make_line(arc[-1],arcs[(i+1)%5][0])))
        return b.Wire(edges)
    face=b.Face(loop(1),[loop(0)])
    q=b.Solid.extrude(face,(W,0,0));assert abs(q.volume-W*T*p['L_mm'])<.0001 and q.is_valid,(k,q.volume)
    return q

def path(k):
    p=parcours(k);L=p['L_mm'];q=belt(k)
    MOT[k]=dict(p,lanes_X=LANE[k],drive=MOTOR[k],adjust=TEND[k],width=W,thickness=T)
    for i,x in enumerate(LANE[k],1):
        put(f'{k}_Banda_{i:02}',q.moved(P(x,0,0)),'Bandă continuă','textil / PU',f'51x1.5 Lm{L:.3f}',f'X{x}. Lungime neutră montată, nu debitare. Normal și contra Ø60 de validat, inclusiv joncțiunea.','5b9791' if i%2 else '548d87','COMERCIAL','REZERVARE')
    # Motor + fus + pană de la tamburul inferior: același grup rigid, întors 180° în jurul X.
    flip=b.Axis((0,p['segments'][0]['Y'],826.75),(1,0,0))
    for c in p['segments']:
        n=c['T'];drive=n==MOTOR[k];src=TEND[k] if drive else MOTOR[k] if n in (5,TEND[k]) else n
        prefix=f'{k}_T{src}_'
        for nm,s in OLD.items():
            if not nm.startswith(prefix):continue
            target=nm.replace(prefix,f'{k}_T{n}_');delta=''
            if drive:s=s.rotate(flip,180);delta=' Mutat pe antrenorul superior.'
            elif src!=n:
                s=s.moved(P(0,c['Y']-p['segments'][0]['Y'],c['Z']-918.5));delta=' T5: contact exterior.' if n==5 else ' Întinzător pe Z.'
            copyfrom(nm,target,s,delta)
    for name in ('Motor_rezerva','Bolt_reactie'):
        n=k+'_'+name;copyfrom(n,q=OLD[n].rotate(flip,180),extra=' Întors 180° pe axa X, reacție Z829,5 pe portlagăr fix. Verificați poziția de montaj și ungerea.')

def vz(a,c,y,lo,hi,r):
    return (box(a,c,y-r,y+r,lo,hi)+cx(a,c,y,lo,r)+cx(a,c,y,hi,r)).clean()
def walls(k):
    # Refacem obrazele pentru a nu rămâne urechi, alezaje ori fante de la returul P09.
    a=k=='A';p=MOT[k]['segments'];m,f,t,u=[p[i]['Y'] for i in (0,1,3,4)];h=p[4]['Z'];g=p[3]['Z']
    lo,hi=(45,2791.5) if a else (2828.5,3645);base=692 if a else 707
    win=[(255,312),(388,640),(730,1020),(1060,1340),(1400,1660),(1700,1965),(2065,2390),(2510,2560)] if a else [(3120,3200),(3280,3410)]
    plates=box(278,288,lo,hi,base,945)
    cuts=[rd(box(276,290,l,r,765,892),X,18) for l,r in win]
    if not a:cuts.append(box(276,289,2910,3555,706,730))
    for y,z in ((m,918.5),(f,918.5),(f,735)):
        cuts.extend((cx(277,289,y,z,16),box(277,289,*((lo-1,y) if y<(lo+hi)/2 else (y,hi+1)),z-16,z+16)))
    cuts.append(vz(277,289,u,h-4,h+SERVICE[k]+1,15.5))
    cuts.append(cx(277,289,t,g,15.5))
    if not a:cuts.append(box(277,289,t-15.5,t+15.5,728,g))
    for y in ((215,745,1410,2075,2470,2670) if a else (3025,3475)):
        for dy in [-13,13]:cuts.append(cx(277,289,y+dy,729 if a else 746,4))
    for zz in (771,883):cuts.append(cx(277,289,f,zz,4))
    # Două șuruburi pe grup, fără prindere în dreptul unei ferestre.
    def holes(y,z,adj=False):
        if not adj:return cx(261,279,y,z,4.5),cx(261,271,y,z,8.25)
        return tuple(vz(261,e,y,z-SERVICE[k]-.5,z+3.5,r) for e,r in [(279,4.5),(271,8.25)])
    for side in 'SD':
        def out(q):return sided(q,side)
        for tag,y,z in [('Motrice',m,918.5),('Contre',t,g),('Reglaj',u,h)]:
            n=k+'_'+tag+'_'+side+'_';reg=tag=='Reglaj';act=tag=='Motrice'
            if act:lims=(30,806,945);locs=[(y,850),(y,883)]
            elif reg:lims=(45,z-(38 if a else 32),z+33);locs=[(y+i,z+(14 if a else 8)) for i in (-34,34)]
            else:lims=(30,z-28,z+34);locs=[(y+i,z+21) for i in (-20,20)]
            w,z0,z1=lims
            q=rd(box(262,278,y-w,y+w,z0,z1),X,3)
            q=q.cut(cx(261,279,y,z,18.5)).cut(cx(265 if side=='S' else 266,279,y,z,21))
            if act and side=='S':q=q.cut(cx(261,276,y,829.5,5))
            for j,(yy,zz) in enumerate(locs,1):
                if side=='S':cuts.append(cx(277,289,yy,zz,4))
                for tool in holes(yy,zz,reg):q=q.cut(tool)
                put(n+'Blocare_'+str(j),out(cap((271,yy,zz),(1,0,0),8,16)),'Șurub CHC','8.8','ISO 4762 M8x16','Cap în lamaj 9, priză 7 în obraz. Filet neted nominal.',DARK,'STANDARD','NOMINAL',.18)
            put(n+'Palier',out(q),'Portlagăr '+tag,'Al',f'16x{w*2}x{z1-z0:g} Ø42 {side}','Reținere în umăr și obraz. '+('Fante verticale, blocare după reglaj comun pe Z.' if reg else 'Fix pe obraz.'))
        n=k+'_Reglaj_'+side+'_';z=h+33;aa=z+(43 if a else 30)
        q=box(262,278,u-13,u+13,aa,aa+16)-cz(270,u,aa-1,aa+17,4)
        put(n+'Tachet',out(q),'Consolă filetată','Al','16x26x16 M8','Sudată pe obrazul plin, tarează ambele capete la aceeași cotă.')
        put(n+'Impingere',out(cap((270,u,z+80),(0,0,-1),8,80)),'Șurub CHC','8.8','ISO 4762 M8x80','Împinge palierul în jos, numai la oprire.',DARK,'STANDARD','NOMINAL')
        q=hexbar((270,u,aa+16),(0,0,1),6.5,13)-cz(270,u,aa+15,aa+24,4)
        put(n+'Contra',out(q),'Contrapiuliță','oțel','M8','Reblocare după reglaj.',AMBER,'STANDARD','NOMINAL')
    q=plates.cut(*cuts).clean()
    for s in 'SD':put(k+'_'+s+'_Obraz',sided(q,s),'Obraz lateral','Al',f'10x{hi-lo:g}x{945-base}',f'Ferestre Y {win}. Filete M8. Reazem T5 și întindere în plin; decupaje F1 menținute.')

def comb(k):
    # Cota Z a returului este constantă între T5 și întinzător la reglaj nominal.
    z=MOT[k]['level'];top=z+4.75;bot=z-4.75;low=bot-16
    y=0;upper=rd(box(288,1112,-14,14,top,top+22),X,2.8)
    lower=rd(box(289,1111,-12,12,low,top),X,1.5)
    tools=[rd(box(x-26.25,x+26.25,-13,13,bot,top+3),Y,.6) for x in LANE[k]]
    lower=lower.cut(*tools).clean().solids()[0]
    # R0,60 la intrare și ieșire pe ambele sensuri de rotație.
    edges=[e for e in lower.edges() if e.geom_type==b.GeomType.LINE and abs(abs(e.center().Y)-12)<.001 and abs(e.center().Z-bot)<.001]
    assert len(edges)==2*len(LANE[k]); lower=lower.fillet(.6,edges)
    # Dinții fac corp comun cu capacul mobil SUPRApus. La detensionare se ridică odată cu acesta.
    plane=b.Plane((0,0,z),z_dir=(0,0,1))
    beam=upper.mirror(plane); teeth=lower.mirror(plane)
    for x in [306,1094]:
        beam=beam.cut(cz(x,0,bot-23,bot+1,3.3));teeth=teeth.cut(cz(x,0,bot-1,bot+16,3))
    for i,y in enumerate(COMB[k],1):
        nm=f'{k}_Retur_{i}_'
        put(nm+'Traversa',beam.moved(P(0,y,0)),'Prag fix de ghidare','Al','824x28x22 R2.8','Sudat între montanții plini. Închide canalele dedesubt; două treceri Ø6,6 verticale.',SILVER)
        put(nm+'Pieptene',teeth.moved(P(0,y,0)),'Pieptene superior detașabil','Al anodizat dur / PTFE',f'{len(LANE[k])}x 52.5x9.5 L822','R0,60 pe intrări, racordări la fundul canalului. Finisaj alunecos de probat. Deschidere în sus.','bd9452')
        for x in [306,1094]:
            put(nm+'Fix_'+str(x),cap((x,y,bot-22),(0,0,1),6,35),'Șurub CHC','8.8','ISO 4762 M6x35','Acces de jos. Ø6,6, priză 13 în pieptene; blocare de validat.',DARK,'STANDARD','NOMINAL')

def build():
    STEP=K/'AB.step';base=b.import_step(STEP);OLD.update({s.label:s for s in base.children})
    with (K/'AB.csv').open(encoding='utf-8-sig') as f:
        it=csv.reader(f,delimiter=';');assert next(it)==HEADER;META.update({row[0]:row for row in it})
    assert set(OLD)==set(META)
    for k in 'AB':
        print(k,'traseu + tamburi',flush=True);path(k)
        print(k,'obraze + tensionare',flush=True);walls(k)
        print(k,'piepteni',flush=True);comb(k)
    for n in META:
        if n.startswith(('A_T1_','A_T2_','A_T3_','A_T4_','B_T1_','B_T2_','B_T3_','B_T4_')):continue
        if any(t in n for t in ('_Obraz','_Reglaj_','_Banda_','_Motor_rezerva','_Bolt_reactie','_Contrapat','_Nervura_','_Cota_retur','_Retur_')):continue
        copyfrom(n)
    model=b.Compound(label='AB',children=list(PART.values()))
    print('export',len(PART),model.bounding_box(),flush=True)
    assert b.export_step(model,D/'AB.step',write_pcurves=False)
    with (D/'AB.csv').open('w',encoding='utf8',newline='') as f:
        out=csv.writer(f,delimiter=';',lineterminator='\n');out.writerow(HEADER);out.writerows(ROW.values())
    MOT.update(unitati='mm, rad, s; wrap_deg în grade',b_mm=[0,24],translatie={'B_':[0,-1,0],'A_':[0,0,0],'G_':[0,0,0]},fanta='34-b',axa_Y='2810-b/2',sens='Ordine profil de la motor spre canal; B este descris invers față de +Y. v_sup relativ la modul în mm/s; omega în rad/s. Y global B=Y-b. Rotire Tn cu excepția carcasei rulmenților; motoreductorul este fix pe modul.',ref_sha256=hashlib.sha256(STEP.read_bytes()).hexdigest(),step_sha256=hashlib.sha256((D/'AB.step').read_bytes()).hexdigest())
    (D/'miscare.json').write_text(json.dumps(MOT,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':build()
