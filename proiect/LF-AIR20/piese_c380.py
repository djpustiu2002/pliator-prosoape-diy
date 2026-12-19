"""C380 · module la scara 1:1, mm. Interfețe comerciale şi piese de studiu."""
from cad import *
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCone
from compact import F,belt
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
D0=D/'ansamblu'
cfg,nodes,_=belt(380)
q=cfg['rola_retur'];zq=cfg['Z_retur'];zf=nodes[0][1]
theta=atan2(nodes[1][1]-zf,nodes[1][0]-Y1)
sleeve=cfg['rola_laterale']
parts={}
def put(key,a,color='fix'):
    assert key not in parts
    parts[key]=(a,color)
def ring(x,y,z,od,id_,L):
    return hole(cyl((x,y,z),ex,od/2,L),(x-1,y,z),ex,id_/2,L+2)
def remove(a,b):return op(BRepAlgoAPI_Cut,a,b)
def join(a,b):return op(BRepAlgoAPI_Fuse,a,b)
def around(x,y,z,s,r,l):return cyl((x,y,z),(s,0,0),r,l)
def hexnut(x,y,z,s,sw,l,d):
    a=prism(min(x,x+s*l),l,[(y+sw/sqrt(3)*cos(pi*i/3),z+sw/sqrt(3)*sin(pi*i/3)) for i in range(6)])
    return hole(a,(min(x,x+s*l)-1,y,z),ex,d/2,l+2) if d else a
def key(a,x,y,z,l,outside=False):
    return remove(a,box(x,y-3,z+(0 if outside else 5.5),l,6,11.8 if outside else 5))
def shaft(tag,x,l,y,z,xkeys,flange=None):
    a=cyl((x,y,z),ex,9,l)
    if flange:a=join(a,cyl((x+l,y,z),ex,10,flange))
    # M6, diametru nominal pentru filet. Reazemul șaibei este pe butuc.
    if tag in ('A_In','A_Red'):
        s=-1 if tag=='A_In' else 1
        face=x if s<0 else x+l
        a=remove(a,around(face+s,y,z,-s,10,1.3))
        if s>0:a=join(a,around(190,y,z,1,11.5,8))
        a=remove(a,around(face+s,y,z,-s,3,18))
        put(tag+'Rondelle',ring(min(face,face+3*s),y,z,25,6.6,3))
        put(tag+'Retenue_M6',around(face+3*s,y,z,-s,3,16))
        put(tag+'Tete',around(face+3*s,y,z,s,5,6))
    for k,(u,m) in enumerate(xkeys):
        a=key(a,u,y,z,m)
        put(tag+'Pana'+str(k),box(u,y-3,z+5.5,m,6,6),'activ')
    put(tag+'Ax',a,'inox')
def asahi():
    path=D.parent/'build/catalog_asahi/KFL004.stp'
    rd=STEPControl_Reader()
    assert rd.ReadFile(str(path))==IFSelect_RetDone and rd.TransferRoots()
    refs=sorted(solids(rd.OneShape()),key=lambda a:bounds(a)[0])
    assert len(refs)==2 and abs(bounds(refs[0])[3]-45)<.001
    for name,y,z,face,alpha in [('IN',Y1,zf,435,theta),('OUT',sleeve,cfg['Z_laterale'],435,theta),('Q',q,zq,243,0)]:
        for s in (-1,1):
            t=name+str(s)+'_'
            x=700+s*face
            co,si=cos(alpha),sin(alpha)
            tr=gp_Trsf()
            tr.SetValues(0,0,s,x+s*8,co,-s*si,0,y,si,s*co,0,z)
            for i,a in enumerate(refs):
                put(t+('KFL004','Insert')[i],BRepBuilderAPI_Transform(a,tr,True).Shape(),['lagar','inox'][i])
            for j in [-1,1]:
                yj,zj=y+j*P*co,z+j*P*si
                tag=t+str(j)
                # The actual ear is 8 mm thick, the central boss is 16 mm.
                put(tag+'M8',around(x+s*8,yj,zj,-s,4,25),'inox')
                put(tag+'Cap',hexnut(x+s*8,yj,zj,s,13,5.3,0))
                put(tag+'Saiba',ring(min(x-s*5,x-s*6.6),yj,zj,16,8.4,1.6),'inox')
                put(tag+'Piulita',hexnut(x-s*6.6,yj,zj,-s,13,6.5,8))
    return hashlib.sha256(path.read_bytes()).hexdigest()
def support_q():
    put('Q_tambur',ring(493,q,zq,58,53,414),'inox')
    put('Q_arbore',cyl((422,q,zq),ex,10,556))
    for s in (-1,1):
        tx='Q'+str(s)+'_'
        put(tx+'Dop',ring(493 if s<0 else 897,q,zq,53,20,10))
        z0=767.398+(2311.058+458.942)*(922.898-898.6)/(2472.64+559)+31
        x=700+s*238
        a=box(min(x,x+5*s),q-52,z0+6,5,104,zq+33-z0-6)
        for k,r in [(0,15),(-P,4.5),(P,4.5)]:a=hole(a,(x-7,q+k,zq),ex,r,14)
        put(tx+'Ureche',a,'cadru')
        a=box(700+(209 if s>0 else -273),1900,z0,64,q+52-1900,6)
        for xx in [700+s*222,700+s*260]:
            for yy in (1912,1948):
                a=hole(a,(xx,yy,z0-1),ez,4.5,8)
                put(tx+str(xx)+'_'+str(yy)+'M8',cyl((xx,yy,z0-45),ez,4,51),'inox')
                put(tx+str(xx)+'_'+str(yy)+'Cap',cyl((xx,yy,z0+6),ez,6.5,8))
        put(tx+'Talpa',a,'cadru')
def gearbox(tag,x,y,z,d,t):
    # Body face X=x. Worm input direction +/-Y. Interfaces from VSF 60,76.
    mid=x-36.5
    body=box(x-73,y-50,z-50,73,100,121.5)
    for u in [x-75.5,x]:
        body=join(body,cyl((u,y,z),ex,30,2.5))
    body=hole(body,(x-77,y,z),ex,9,81)
    body=key(body,x-77,y,z,81,True)
    p=37.5/sqrt(2)
    for j,(a,b) in enumerate(itertools.product([-p,p],repeat=2)):
        body=hole(body,(x-11,y+a,z+b),ex,3,12)
        put(tag+'M6_'+str(j),cyl((x-8,y+a,z+b),ex,3,t+8),'inox')
        put(tag+'Imbus_'+str(j),cyl((x+t,y+a,z+b),ex,5,6))
    # PAM flange interface, through holes plus shaft and register.
    vec=(0,d,0)
    pam=cyl((mid,y+d*50,z+40),vec,45,20)
    pam=hole(pam,(mid,y+d*67.5,z+40),vec,30,4)
    for u,v in itertools.product([-p,p],repeat=2):
        pam=hole(pam,(mid+u,y+49*d,z+40+v),vec,2.75,22)
    a=join(body,pam)
    a=hole(a,(mid,y+46*d,z+40),vec,5.5,26)
    a=remove(a,box(mid-2,min(y+46*d,y+70*d),z+40,4,24,7.3))
    put(tag+'NMRV040',a,'lagar')
    m=cyl((mid,y+d*70,z+40),vec,45,10)
    for u,v in itertools.product([-p,p],repeat=2):
        m=hole(m,(mid+u,y+69*d,z+40+v),vec,2.5,12)
    m=join(m,cyl((mid,y+d*67.5,z+40),vec,30,2.5))
    m=join(m,cyl((mid,y+d*47,z+40),vec,5.5,20.5))
    m=join(m,box(mid-2,min(y+d*49,y+d*67),z+43,4,18,4))
    m=join(m,cyl((mid,y+d*80,z+40),vec,60.5,178))
    m=join(m,box(mid-37,min(y+d*99,y+d*179),z+80,74,80,64))
    put(tag+'IEC63_B14',m,'cadru')
def adapter(tag,x,y,z,t):
    A=tag=='A_'
    a=prism(x,t,[(y+i,z+j) for i,j in [(-104,-78),(95,-78),(95,-39),(48,-39),(48,50),(-104,50)]]) if A else box(x,y-46,z-54,t,92,108)
    a=hole(a,(x-1,y,z),ex,30.01,t+2)
    p=37.5/sqrt(2)
    for u,v in itertools.product([-p,p],repeat=2):
        a=hole(a,(x-1,y+u,z+v),ex,3.3,t+2)
    for j,(u,v) in enumerate([(-88,-57),(75,-58),(-88,8)] if A else [(0,-42),(0,42)]):
        Y,Z=y+u,z+v; r=5.5 if A else 4.5
        a=hole(a,(x-1,Y,Z),ex,r,t+2)
        if A:
            a=remove(a,box(x-1,Y-5,Z-r,t+2,10,2*r))
            for k in (-5,5):a=hole(a,(x-1,Y+k,Z),ex,r,t+2)
        stop=265 if A else 427
        suf=str(j)
        put(tag+'Tub'+suf,ring(x+t,Y,Z,22 if A else 15,2*r,stop-x-t),'corp')
        if A:
            put(tag+'Prindere'+suf,around(x-2,Y,Z,1,5,110),'inox')
            put(tag+'Cap'+suf,around(x-2,Y,Z,-1,8,10))
        else:
            tool=BRepPrimAPI_MakeCone(gp_Ax2(gp_Pnt(x,Y,Z),gp_Dir(*ex)),8.5,4,4.5).Shape()
            a=remove(a,tool)
            put(tag+'Cap'+suf,BRepPrimAPI_MakeCone(gp_Ax2(gp_Pnt(x+.2,Y,Z),gp_Dir(*ex)),8.25,4,4.25).Shape())
            put(tag+'Prindere'+suf,around(x+4.45,Y,Z,1,4,55.55),'inox')
            put(tag+'Saiba'+suf,ring(435,Y,Z,16,8.4,1.6),'inox')
            put(tag+'Nuca'+suf,hexnut(436.6,Y,Z,1,13,6.5,8))
        if A:
            put(tag+'Saiba'+suf,ring(x-2,Y,Z,24,10.5,2),'inox')
            put(tag+'Nuca'+suf,hexnut(270,Y,Z,1,17,8,10))
    put(tag+'Placa',a,'cadru')
def drives():
    # A and B have separate gears, shaft shoulders are defined by wall and hub.
    y=Y1+235
    gearbox('A_',174,y,zf,1,10)
    adapter('A_',174,y,zf,10)
    shaft('A_In',198,28,Y1,zf,[(200,24)],944)
    shaft('A_Red',98.5,127.5,y,zf,[(101,70),(200,24)])
    for k,yy in enumerate([Y1,y]):
        p=ring(198,yy,zf,30,18,7.5)
        p=join(p,ring(205.5,yy,zf,40.24,18,20.5))
        for xx in (205.5,224.5):p=join(p,ring(xx,yy,zf,44,18,1.5))
        put('A_HTD26_'+str(k),key(p,197,yy,zf,30,True),'corp')
    y,z,_=F.axes('20',-380)[1]
    gearbox('B_',387,y,z,1,8)
    adapter('B_',387,y,z,8)
    shaft('B_',315,94,y,z,[(316,70)],582)
    y,z=2043.9750889679715-380,561.3534994068802
    gearbox('T34_',318,y,z,-1,10)
    shaft('T34_',241,121,y,z,[(247,68),(336,25)])
    put('T34_Butuc',key(ring(334,y,z,55,18,30),333,y,z,32,True),'corp')
    # Fus unic în trepte cu pană pe partea tamburului.
    stub=join(around(384,y,z,1,12.5,27),around(411,y,z,1,24.979/2,60))
    stub=join(stub,around(471,y,z,1,12.5,10))
    put('T34_Fus',remove(stub,box(386,y-4,z+8.5,22,8,7)),'inox')
    put('T34_Pana8',box(386,y-4,z+8.5,22,8,7),'activ')
    put('T34_Butuc25',remove(ring(382,y,z,55,25,30),box(381,y-4,z,32,8,15.8)),'corp')
    # Placă motor, 4 M6 și centrare pe pilot după sudură.
    plate=hole(box(318,y-49,z-46,10,101,92),(317,y,z),ex,30.01,12)
    p=37.5/sqrt(2)
    for u,v in itertools.product([-p,p],repeat=2):
        plate=hole(plate,(317,y+u,z+v),ex,3.3,12)
    put('T34_Placa',plate,'cadru')
    put('A_Tambur',ring(300,Y1,zf,58,53,800),'inox')
    for s in [-1,1]:put('A_Dop'+str(s),ring(300 if s<0 else 1090,Y1,zf,53,20,10))
if __name__=='__main__':
    digest=asahi()
    support_q()
    drives()
    st,rows,b=check(parts)
    st['sha256_kfl004']=digest
    save('ansamblu/Coordonate',[dict(cod=k,**dict(zip(['xmin','ymin','zmin','xmax','ymax','zmax'],u))) for k,u in b.items()])
    save('ansamblu/Interfete',rows)
    export(parts,D0/'Actionari_Q',st)
    (D0/'Actionari_Q.json').write_text(json.dumps(st,indent=2)+'\n')
