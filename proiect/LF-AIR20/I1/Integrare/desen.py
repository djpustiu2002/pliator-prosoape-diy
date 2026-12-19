"""Desen de integrare. Rendererele de intrare folosesc coordonate XYZ în mm, nu axele glTF."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess,sys,json,hashlib
from PIL import Image,ImageDraw,ImageFont,ImageChops
import trimesh as tr,numpy as np
from integrare import D,MODEL

def renders(p):
    sc=tr.load_scene(MODEL,process=False); vs=[];fs=[];cs=[];offset=0
    for n in sc.graph.nodes_geometry:
        mat,k=sc.graph[n]; assert np.array_equal(mat,np.eye(4))
        m=sc.geometry[k];v=m.vertices[:,[0,2,1]]*[1000,-1000,1000];vs.append(v);fs.append(m.faces+offset);offset+=len(v)
        c=m.visual.to_color().vertex_colors if m.visual.kind=='texture' else m.visual.vertex_colors
        if c.ndim==1:c=np.tile(c,(len(v),1))
        if c.shape[1]==3:c=np.column_stack([c,np.full(len(v),255)])
        cs.append(c.astype(np.uint8))
    f=p/'XYZ.glb';tr.Trimesh(np.vstack(vs),np.vstack(fs),vertex_colors=np.vstack(cs),process=False).export(str(f))
    for key,options in [('Iso','--width 3100 --height 1950 --azim -29 --elev 26'),('Side','--width 3500 --height 1550 --camera right')]:
        subprocess.run(['render','view',str(f),*options.split(),'-o',str(p/(key+'.png'))],check=True)

def sheet(p):
    v=json.loads((D/'Verificari.json').read_text());assert v['sha256']==hashlib.sha256(MODEL.read_bytes()).hexdigest()
    ink,green,faint,red,soft='#16334b','#006e65','#466478','#9b4423','#c6d4dc'
    img=Image.new('RGB',(1800,1450),'white');draw=ImageDraw.Draw(img)
    def letter(x,y,t,z=24,c=ink,b=False,a='ls'):
        f=ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',z)
        draw.text((x,y),t,font=f,fill=c,anchor=a)
    def edge(x,y,x2,y2,c=ink,w=2):draw.line((x,y,x2,y2),fill=c,width=w)
    def view(k,x,y,w):
        m=Image.open(p/(k+'.png')).convert('RGB');m=m.crop(ImageChops.difference(m,Image.new('RGB',m.size,m.getpixel((0,0)))).getbbox());h=int(w*m.height/m.width);img.paste(m.resize((w,h),Image.Resampling.LANCZOS),(x,y));return h
    letter(55,53,'ATF-01   /   C380-I1     •     W700     /     47     /     B0',24,green,True)
    letter(54,114,'Șabloane motorizate și evacuare activă',46,ink,True)
    letter(1740,107,'GABARIT ÎN mm    /    01',23,faint,True,'rs');edge(55,148,1743,148,ink,3)
    view('Iso',54,180,1200)
    for j,(t,lines) in enumerate([('01   Reglaj LFM-C',['Curea 800-5M-15, două ramuri.','Muchii exterioare: 223,33 mm.','Reglaj exclusiv fără articol.']),('02   Traseu W700',['F1, apoi F2 prin 47 → 49.','Întoarcere spre operator (−Y).','Un singur articol în proces.']),('03   Evacuare E50',['Casetă activă sub masa LF.','X359…1121  /  Y1000…1644','Z0…650. Fără stivuitor.'])]):
        a=1300;b=224+j*199;letter(a,b,t,29,green,True)
        for i,tx in enumerate(lines):letter(a,b+47+i*36,tx,22,ink)
        if j<2:edge(a,b+151,1742,b+151,soft,2)
    letter(56,861,'PROIECȚIE LATERALĂ   /   ALIMENTARE SPRE +Y →',23,green,True)
    letter(1742,861,'Lățime X = 1 650   ·   plan de referință Z0',22,faint,False,'rs')
    lo,hi=v['minim_mm'],v['maxim_mm'];L,H=v['XYZ_mm'][1:];assert L==4801.524 and H==1268
    x=177;y=889;w=1485;h=view('Side',x,y,w);b=y+h
    def tick(x,y):edge(x-8,y+8,x+8,y-8,faint,2)
    for z in [y,b]:edge(85,z,x-10,z,faint,1);tick(105,z)
    edge(105,y,105,b,faint,2)
    label=Image.new('RGB',(150,40),'white');ImageDraw.Draw(label).text((75,20),'1 268',font=ImageFont.truetype('DejaVuSans-Bold.ttf',25),anchor='mm',fill=ink);img.paste(label.rotate(90,expand=True),(53,(y+b)//2-75))
    d=b+53
    for ex in [x,x+w]:edge(ex,b+10,ex,d+10,faint,1);tick(ex,d)
    edge(x,d,x+w,d,faint,2);draw.rectangle((735,d-18,1095,d+18),fill='white');letter(915,d+9,'4 801,524 între extreme',24,ink,True,'ms')
    letter(56,1415,'STUDIU DE INTEGRARE    /    Dimensiuni nominale fără protecții și acces. Nu este desen de execuție.',23,red,True)
    img.save(D/'Ansamblu.png',optimize=True)

if __name__=='__main__':
    if len(sys.argv)==2:sheet(Path(sys.argv[1]))
    else:
        with TemporaryDirectory() as path:
            p=Path(path);renders(p);sheet(p)
