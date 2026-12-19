"""C380-I2, LFM-C. X/t/H [mm] conform I1. Ghidaje: LiMo Bearing (vezi OEM/README.md).
Nicio intervenție în I1. Fără -O. Python model_i2.py [700|500].
"""
from pathlib import Path
from functools import lru_cache
from itertools import product
from copy import deepcopy
import csv, hashlib, json, sys
sys.dont_write_bytecode = True
D = Path(__file__).resolve().parent
I1 = D.parents[1]/'I1'
sys.path.insert(0, str(I1/'LFM'))
import lfm as v1
from lfm import (b, np, tr, lf, MUT, GL, CENTER, BASE, local, positions, RO, RB, T,
                 B, H, tx, ring, screw, DARK, STEEL, BASECOL, TEAL, ORANGE, ALU)

SRC = D/'OEM'/'LiMo_HGH15CA.step'
SHA = '07009eeb0bb3da5c309a1d80033ae8d06d0f3af6f40da96a9dd9686ef99d3ec3'
PRODUCT = 'https://limobearing.com/hgh15ca-hgw15cc-precision-linear-bearing'
PREFIX = 'LFM_I2_'
AXES = (-57, 57)
POINTS = tuple(product((-13,13), repeat=2))
OFFSET = 70.701                   # centru al filetelor, nu al gabaritului cu gresor
LEVEL = 80                       # reazem șină pe traversă
SEAT = LEVEL + 28                # față de montaj HG15
TOP = SEAT + 10
FLOOR = SEAT + 4                 # fund lamaj placă: 4 mm material sub cap

@lru_cache(None)
def supplier():
    assert hashlib.sha256(SRC.read_bytes()).hexdigest() == SHA
    block, stock = sorted(b.import_step(SRC).solids(),key=lambda s:s.volume)
    assert block.is_valid and stock.is_valid
    # Tronson de comandat la LiMo: debitare simetrică. Păstrăm integral profilul și toate găurile din interval.
    rail, = stock.intersect(B(0,250,-1,30,280,18))
    assert rail.is_valid
    return block, stock, rail


def track(beam,add):
    rail=supplier()[2]
    for sign,t in zip((-1,1),AXES):
        loc=tx(700,t,LEVEL)*b.Rot(Z=-90)*tx(0,-250,0)
        add(f'Sina_{sign}',loc*deepcopy(rail),STEEL)
        for x in range(580,821,60):
            beam-=H(x,t,70,4,11)
            add(f'Fixare_sina_{sign}_{x}',screw(x,t,LEVEL+9.7,4,16),DARK)
    for x in [561,689,711,839]:
        beam-=H(x,-89,69,6,13)
        add(f'Opritor_{x}',ring(x,-89,80,14,6.6,40),ORANGE)
        add(f'Tija_opritor_{x}',screw(x,-89,120,6,50),DARK)
    # Ridicăm perechea riglă–cititor; păstrăm capetele. Cele 6 repere includ soclul în anvelopă.
    add('Soclu_rigla',B(700,-113,80,300,16,23),BASECOL)
    add('Rigla',B(700,-113,103,294,12,1),TEAL)
    for x in [606.8,625,643.2,756.8,775,793.2]:
        zero=x in [625,775]
        add(('Zero_' if zero else 'Limita_')+str(x).replace('.','_'),
            B(x,-86,80,7,12,24),TEAL if zero else ORANGE)
    return beam


def guide_screw(x,t):
    # ISO 4762 nominal M4×8, CHC Ø7×4; convenție Ø3,30 numai în blocul LiMo.
    # Trunchiul liber rămâne Ø4. Miezul nu e cota de strunjit a șurubului!
    return screw(x,t,FLOOR,4,4)+H(x,t,FLOOR-8,3.3,4)


def clamp(x,side,plate,add):
    # Păstrăm dinții, fantele, strângerea și cota curelei din I1. Numai baza fălcilor se scurtează.
    sign = 1 if side=='S' else -1
    def lift_mount(n,p,c):
        if n.startswith('Falca_'):
            p,=p.intersect(B(x,T,TOP,100,100,60))
        elif n.startswith('Faza_'):
            v=p.bounding_box().center()
            p=screw(v.X,v.Y,164,4,55)
        add(n,p,c)
    # Găurile de fazare devin străpunse, M4 la Ø nominal. M4×55 strânge 44+2 și intră 9 mm.
    plate=v1.clamp(x,sign,plate,lift_mount)
    for dx,dt in product([-27,27],[9.7,23.5]):
        plate-=H(x+sign*dx,T+sign*dt,SEAT-1,4,12)
    return plate


def carriage(x,side,add):
    for n,(p,c) in lf.cartridge().items():
        if not n.startswith('M6'): add(n,tx(x,-CENTER,0)*p,c)
    spacer=B(x,0,68,40,60,SEAT-68)
    plate=B(x,-4,SEAT,74,192,TOP-SEAT)
    for i,t in enumerate([-21,21]):
        for dx,d in [(0,6.6),(11,5.02)]:
            cutter=H(x+dx,t,67,d,TOP-66)
            spacer-=cutter;plate-=cutter
        add(f'M6_{i}',screw(x,t,TOP,6,60),DARK)
    add('Distanta',spacer,ALU)
    for j,t in enumerate(AXES):
        # Gresor spre exterior. Pe D piesa se rotește, nu se oglindește.
        loc=tx(x,t,LEVEL)*b.Rot(Z=-90 if side=='S' else 90)*tx(0,-OFFSET,0)
        add(f'Patinaj_{j}',loc*deepcopy(supplier()[0]),TEAL)
        for k,(a,d) in enumerate(POINTS):
            u,v=x+a,t+d
            plate-=H(u,v,SEAT-1,4.5,12);plate-=H(u,v,FLOOR,8,7)
            add(f'Ghidare_{j}_{k}',guide_screw(u,v),DARK)
    add('Tinta',B(x,-86,105,2,10,3),ORANGE)
    add('Cititor',B(x,-110,105,22,20,13),TEAL)
    plate=clamp(x,side,plate,add)
    add('Sanie',plate,STEEL)


def make(w,drive=v1.drive,idler=v1.idler,pulley=v1.pulley):
    """Contracte în X/t/H: drive și idler (traversă,add,w) -> traversă; pulley(w,x,add).
    add(nume,solid,culoare_hex); numele este local, fără prefix. Nu încărcăm opțiuni neverificate.
    """
    if not __debug__ or w not in [500,700]:raise ValueError('Exclusiv W500/700; fără -O')
    data=[]
    def add(n,p,c):
        solid,=p.solids()
        assert solid.is_valid and solid.volume>0, n
        data.append((n,solid,c))
    beam=B(700,-11.5,68,870,223,12)
    window=B(700,0,67,270,68,14)
    beam-=b.fillet(window.edges().filter_by(b.Axis.Z),6)
    beam=drive(beam,add,w);beam=idler(beam,add,w);beam=track(beam,add)
    add('Traversa',beam,BASECOL)
    for x in (v1.S,v1.DREAPTA):pulley(w,x,add)
    add('Curea_160',v1.belt(w),DARK)
    for side,x in positions(w).items():carriage(x,side,lambda n,p,c:add(side+'_'+n,p,c))
    assert len(set(n for n,p,c in data))==len(data)
    return data


def mesh(n,p,c):
    # Doar GLB. OCCT produce uneori triunghiuri coliniare pe conurile de burghiu.
    # Retriangulăm exclusiv cele patru conuri cu vârfurile și contururile din același solid.
    verts,faces=p.tessellate(.025,.12)
    m=tr.Trimesh(np.array([list(v) for v in verts]),faces,process=True)
    if 'Patinaj_' in n:
        for dx,dt in POINTS:
            x=positions(700)[n[0]]+dx;t=AXES[int(n[-1])]+dt
            r=np.linalg.norm(m.vertices[:,:2]-[x,t],axis=1)
            subset=(r<=1.6501)&(m.vertices[:,2]<103-1e-6)&(m.vertices[:,2]>102)
            apex=np.where(subset & (r<.0001))[0];assert len(apex)==1
            mask=np.any(subset[m.faces],axis=1)
            edges=tr.geometry.faces_to_edges(m.faces[mask]);edge=edges[tr.grouping.group_rows(np.sort(edges,axis=1),require_count=1)].reshape((-1,2))
            assert np.allclose(m.vertices[edge,2],103) and np.allclose(r[edge],1.65)
            m.faces=np.vstack([m.faces[~mask],np.column_stack((edge,np.full(len(edge),apex[0])))])
        m.remove_unreferenced_vertices()
    assert m.is_volume and m.area_faces.min()>0,(n,len(m.faces),m.area_faces.min())
    m.vertices=(m.vertices@np.array([[1,0,0],[0,np.cos(v1.A),np.sin(v1.A)],[0,-np.sin(v1.A),np.cos(v1.A)]])+
                np.array(list(MUT.position)))@GL.T/1000
    m.visual.vertex_colors=[*bytes.fromhex(c),255]
    return m


def save(w):
    data=make(w); print('W',w,'solide',len(data),flush=True)
    parts=[]
    for n,p,c in data:
        q=p.moved(MUT);q.label=PREFIX+n;q.color=b.Color('#'+c);parts.append(q)
    assembly=b.Compound(label=f'LFM_I2_W{w}_LiMo_Bearing_HG15',children=parts)
    assert b.export_step(assembly,D/f'LFM_{w}.step')
    if w!=700:return
    scene=tr.Scene()
    for n,p,c in data:
        scene.add_geometry(mesh(n,p,c),node_name=PREFIX+n,geom_name=PREFIX+n)
    scene.export(str(D/'overlay.glb'))
    meta=json.loads((I1/'LFM'/'overlay.json').read_text(encoding='utf-8'))
    meta.update(add_nodes=[q.label for q in parts],notes=[
        'W700, X/Z/−Y în metri. Reglaj motorizat pe curea, frână cu arc și control I1. Fără ridicare sau indexare manuală.',
        'Ghidaje: LiMo Bearing, HGH15CA. Șine scurtate la 280; patine OEM integrale. LiMo nu aprobă proiectul. https://limobearing.com/3d-step-files',
        'Motorul, reductorul, frâna, cititoarele, lagărele și dantura sunt reprezentări condiționale. Nu este un aviz de fabricație.'])
    (D/'overlay.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    with (D/'Repere.csv').open('w',encoding='utf-8-sig',newline='') as f:
        wr=csv.writer(f,delimiter=';');wr.writerow(['Nod_W700','Volum_mm3','X_min','t_min','H_min','X_max','t_max','H_max'])
        for n,p,c in data:
            bb=p.bounding_box();wr.writerow([PREFIX+n,*[round(z,4) for z in [p.volume,*bb.min,*bb.max]]])


if __name__=='__main__':
    for w in ([int(v) for v in sys.argv[1:]] or [700,500]):save(w)
