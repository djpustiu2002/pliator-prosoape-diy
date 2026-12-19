"""LF-I1 • cartușe demontabile și punte; generează STEP și suprapunerea W700."""
import sys
sys.dont_write_bytecode = True
from math import degrees, hypot
from itertools import product
import json
import build123d as b
import trimesh as tr
from profil import *


def box(x,s,h,dx,ds,dh):
    return b.Pos(x,s,h+dh/2) * b.Box(dx,ds,dh)


def hole(x,s,h,d,l):
    return b.Pos(x,s,h+l/2) * b.Cylinder(d/2,l)


def screw(x,s,h,d,l):
    # Filetele sunt anvelope la diametrul nominal. Locașul pentru cheie rămâne vizibil.
    head,ac = {4:(7.,3.),6:(10.,5.)}[d]
    part = hole(x,s,h-l,d,l) + hole(x,s,h,head,d)
    hexagon = b.Plane.XY.offset(h+d*.46) * b.Pos(x,s) * b.RegularPolygon(ac/2,6,major_radius=False)
    return part - b.extrude(hexagon,amount=d)


def leaf():
    # Două perechi de arce; fețe generate la ±T/2 pe normalele fibrei medii.
    def pt(s,h): return (-B/2,s,h)
    def curve(sign):
        path=[]
        for first,last,z,dz,end in [(START,NECK,MOUTH,MOUTH-FIX,BEND),
                                     (BEND,FLAT,FIX,FIX-RUN,END)]:
            span = last-first
            r = radius(span,dz)
            for i in range(2):
                points=[]
                for f in [i/2, i/2+.25, i/2+.5]:
                    u=f*span
                    sn=min(u,span-u)/r
                    cs=sqrt(1-sn*sn)
                    points.append(pt(first+u+sign*T/2*sn, z-ramp(u,span,dz)+T/2+sign*T/2*cs))
                path.append(b.Edge.make_three_point_arc(*points))
            path.append(b.Edge.make_line(path[-1].end_point(),pt(end,z-dz+T/2*(1+sign))))
        return path
    lo,hi = curve(-1),curve(1)
    outline = b.Wire.combine([*lo,*hi,b.Edge.make_line(lo[0].start_point(),hi[0].start_point()),
                              b.Edge.make_line(lo[-1].end_point(),hi[-1].end_point())])[0]
    p = b.extrude(b.Face(outline),dir=(1,0,0),amount=B)
    # Rotunjiri distincte în plan și pe muchiile longitudinale/transversale.
    p = b.fillet(p.edges().filter_by(b.Axis.Z),TIP)
    per = [e for e in p.edges() if e.length > T + .01]
    p = b.fillet(per,EDGE)
    for x,ds in product(M4,repeat=2): p -= hole(x,CENTER+ds,FIX-1,4.5,T+2)
    return p


def bridge():
    p = box(X0,CENTER,68,870,74,10)
    for w in FORMATS:
        for x in centers(w).values():
            for ds in M6:
                p -= hole(x,CENTER+ds,67,6.6,12)
                p -= hole(x+PIN,CENTER+ds,67,5.02,12)
    return p


def cartridge():
    block = box(0,CENTER,FIX+T,B,60,68-FIX-T)
    shoe = box(0,CENTER,FIX-8,B,60,8)
    shoe = b.fillet(shoe.edges().filter_by(b.Axis.Z), 5.)
    shoe = b.fillet(shoe.faces().sort_by(b.Axis.Z)[0].edges(), 3.)
    for ds in M6:
        y = CENTER+ds
        block -= hole(0,y,50,6,19)
        if ds < 0: block -= hole(PIN,y,58,5.02,11)
        else:
            # Degajare în s pentru a doua tijă temporară: poziționează doar în X.
            slot = b.Plane.XY.offset(58)*b.Pos(PIN,y)*b.SlotOverall(6.02,5.02,rotation=90)
            block -= b.extrude(slot,amount=11)
    for x,ds in product(M4,repeat=2):
        block -= hole(x,CENTER+ds,FIX,4.5,44)
        block -= hole(x,CENTER+ds,58,8.5,11)
        shoe -= hole(x,CENTER+ds,FIX-6.5,4,7)
    parts = {'Patina':(leaf(),'d2ab65'),'Bloc':(block,'527f90'),'Talpa':(shoe,'92abba')}
    for i,ds in enumerate(M6,1):
        parts[f'M6_{i}']=(screw(0,CENTER+ds,78,6,25),'324756')
    for i,(x,ds) in enumerate(product(M4,repeat=2),1):
        parts[f'M4_{i}']=(screw(x,CENTER+ds,58,4,35),'344858')
    return parts


def generate():
    module = cartridge()
    print('Patină, volum [mm³]:',module['Patina'][0].volume,flush=True)
    beam = bridge()
    for w in FORMATS:
        parts=[]
        scene=tr.Scene()
        def add(name,p,color,x=0):
            q=p.solids()[0].moved(b.Pos(*ORIGIN)*b.Rot(X=degrees(A))*b.Pos(x,0,0))
            assert len(p.solids())==1 and q.is_valid and q.volume>0,name
            q.label='LF_I1_'+name
            q.color=b.Color('#'+color)
            parts.append(q)
            if w==700:
                v,f=q.tessellate(.025,.12)
                m=tr.Trimesh(np.asarray([list(a) for a in v])@GL.T/1000,f,process=True)
                assert m.is_volume, (name,m.volume,m.is_watertight)
                m.visual.vertex_colors=[*bytes.fromhex(color),255]
                scene.add_geometry(m,node_name=q.label,geom_name=q.label)
        add('Punte',beam,'436476')
        for side,x in centers(w).items():
            if side=="D": module = cartridge()  # etichete de produs distincte în STEP
            for n,(p,color) in module.items(): add(side+'_'+n,p,color,x)
        assembly=b.Compound(label=f'LF I1 W{w}',children=parts)
        b.export_step(assembly,OUT/f'LF_{w}.step')
        print(w, len(parts),assembly.bounding_box(),flush=True)
        if w==700:
            scene.export(str(OUT/'overlay.glb'))
            old=['LF_Punte','LF_Sablon-1','LF_Sablon1']
            for s in ('-1','1'):
                old.append('LF_Bloc'+s)
                old.extend(f'LF_Bloc{s}_{st}{suffix}' for st in (-389,-427) for suffix in ('','_cap'))
            data=dict(remove_nodes=old,add_nodes=list(scene.graph.nodes_geometry),notes=[
                'W700, h5 de referință. Patine preformate în starea liberă (fără greutate), nu joc garantat.',
                'Punte înlocuită pe aceiași doi stâlpi LF_Stalp, îmbinările la capete de definit. DUO, benzile și patul rămân neschimbate.',
                'Filete nominale simplificate; tijele temporare de indexare nu rămân în utilaj. Nu include textilul, protecții sau scule.'])
            (OUT/'overlay.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')


if __name__=='__main__': generate()
