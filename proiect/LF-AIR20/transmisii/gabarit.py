"""Studiu separat IMB3, X axial, Y între axe, Z sus. Date interne în mm."""
import json
import sys
from itertools import combinations
from math import asin, pi, sqrt
from pathlib import Path

import manifold3d as mf
import numpy as np
import trimesh as tr
from calcul import stage

folder = Path(__file__).resolve().parent
step = 36.
C, wrap, r, R, *_ = stage('5M')
C, r, R = C*1000, r*1000, R*1000
short='--compact' in sys.argv
def pair(z,Z,lp):
    r0,R0=z*5/(2*pi),Z*5/(2*pi)
    lo,hi=R0-r0,400
    for _ in range(70):
        c=(lo+hi)/2
        L=2*sqrt(c*c-(R0-r0)**2)+pi*(R0+r0)+2*(R0-r0)*asin((R0-r0)/c)
        if L<lp:lo=c
        else:hi=c
    assert abs(L-lp)<1e-6
    return (z,Z,c,r0,R0,pi-2*asin((R0-r0)/c),lp)
pairs=[pair(24,75,600),pair(20,40,500)] if short else [pair(24,60,550)]*2
assert abs(np.prod([v[1]/v[0] for v in pairs])-6.25)<1e-8
C=pairs[0][2]
end=C+pairs[1][2]
base = 17.75
shapes, scene = {},tr.Scene()
steel, paint, brass = 'C6CCD3','1C5E7C','CC8937'


def add(name,shape,color):
    assert not shape.is_empty() and shape.status()==mf.Error.NoError, name
    shapes[name] = shape
    m=shape.to_mesh()
    v=np.asarray(m.vert_properties)[:,:3].astype(float)
    mesh=tr.Trimesh(np.column_stack((v[:,0],v[:,2],-v[:,1]))*.001,m.tri_verts,process=False)
    mesh.visual.vertex_colors=np.tile(np.array([*bytes.fromhex(color),255],np.uint8),(len(v),1))
    scene.add_geometry(mesh,node_name=name,geom_name=name)


def box(x,y,z,a,b,h):
    return mf.Manifold.cube((a,b,h)).translate((x,y,z))


def shaft(x,y,d,b):
    return mf.Manifold.cylinder(b,d/2,d/2,120).rotate((0,90,0)).translate((x,y,0))


def pulley(small,x,y,bore,name,z):
    origin=x-10.25
    d,hub,full=(37.06,27,28) if small else (94.35,50,30)
    if short and z==40:full=28 # butuc la lungimea fusului existent
    if short and z!=24:
        d=z*5/pi-1.14 # ipoteza profilului, geometrie fara dinti
    part=shaft(origin,y,d,20.5)+shaft(origin+20.5-full,y,hub,full)
    if small:
        for offset in (0,19.5):
            part+=shaft(origin+offset,y,42,1)
    add(name,part-shaft(x-25,y,bore,50),brass)


def belt(x,y,name,C,r,R):
    # Înveliș neted aproximat între vârfurile dinților și spatele curelei.
    # În secțiunea locală (-Z,Y) cercurile au tangentele externe corecte.
    def skin(offset):
        a=mf.CrossSection.circle(r+offset,192)
        b=mf.CrossSection.circle(R+offset,192).translate((0,C))
        return (a+b).hull()
    p=(skin(2)-skin(-.50)).extrude(15).rotate((0,90,0)).translate((x-7.5,y,0))
    add(name,p,'303A4B')


def build():
    # Lungime și înălțime-limită din catalog. Forma corpului și cutia
    # de borne sunt convenționale. Talpa și placa au aceleași centre.
    motor=shaft(-252,0,130,252)+box(-160,-40,40,90,80,64)
    platen=box(-160,-90,-77,150,end+140,6)
    for y in (-56,56):
        motor+=box(-151,y-14,-71,122,28,21)
        for x in (-135,-45):
            drill=mf.Manifold.cylinder(37,3.5,3.5,48).translate((x,y,-80))
            motor-=drill
            platen-=drill
    add('A_71MLA4_anvelopa',motor,paint)
    add('Talpa_comuna_studiu',platen,'758994')
    add('Motor_14x30',shaft(0,0,14,30),steel)
    add('Ax_intermediar_20_14',shaft(-104,C,20,136)+shaft(32,C,14,36),steel)
    add('Rezervare_fus_18' if short else 'Fus_tambur_A_20',shaft(-104,end,20,140)+shaft(36,end,18,27.7) if short else shaft(-104,end,20,172),steel)
    for k,y in enumerate((C,end)):
        for j,x in enumerate((-96,-32)):
            block=box(x,y-28,-71,20,56,99)-shaft(x-1,y,20,22)
            add(f'Rezervare_lagar_{k}_{j}',block,'9FB1B7')
    for j,(z,Z,c,r0,R0,_,_) in enumerate(pairs):
        x,y=base+j*step,j*C
        pulley(True,x,y,14,f'P{z}_{j+1}',z)
        pulley(False,x,y+c,18 if short and j==1 else 20,f'P{Z}_{j+1}',Z)
        belt(x,y,f'Curea_{j+1}',c,r0,R0)


def audit():
    vol={}
    for a,b in combinations(shapes,2):
        v=abs((shapes[a]^shapes[b]).volume())
        assert v<.0001,(a,b,v)
        vol[(a,b)]=v
    # Verificarea analitică a lungimii și distanțelor.
    assert step-28>=8 and min(C,end-C)>130 and (20.5-2-15)/2>0
    length=pairs[0][-1]
    path=folder/('IEC_A_Compact.glb' if short else 'IEC_A_625.glb')
    if '--check' not in sys.argv:
        scene.export(str(path),include_normals=False)
    check=tr.load(str(path),force='scene',process=False)
    assert set(check.geometry)==set(shapes) and np.isfinite(check.bounds).all()
    for name,obj in scene.geometry.items():
        other=check.geometry[name]
        assert np.array_equal(other.faces,obj.faces) and np.allclose(other.vertices,obj.vertices,atol=1e-7)
    info=dict(statut='P. Gabarit separat, lagăre și corp simplificate. Fără autorizare de debitare.',
        unitati='mm',C=round(C,6),pas_axial=step,axe_Y=[0,round(C,6),round(end,6)],
        plane_X=[base,base+step],rotire_grade=round(pairs[0][5]*180/pi,5),
        lungime_neutra=round(length,5),dinti_in_contact=round(24*pairs[0][5]/(2*pi),5),
        joc_axial_fulii_intermediare=step-28,joc_banda_flanc=(20.5-2-15)/2,
        gauri_talpa_XY=[[x,y] for x in (-135,-45) for y in (-56,56)],
        diametru_gauri=7,gabarit_XYZ_mm=(1000*check.extents[[0,2,1]]).round(3).tolist(),
        componente=len(shapes),perechi=len(vol),max_intersectie_mm3=round(max(vol.values()),6))
    if short:
        info.update(statut='P. Gabarit teoretic, cote extrapolate la 75, 20 si 40 dinti.',
                    trepte=[dict(z=z,Z=Z,C=round(c,6),unghi=round(ang*180/pi,5),dinti=round(z*ang/(2*pi),4),Lp=lp) for z,Z,c,_,_,ang,lp in pairs])
    report=path.with_suffix('.json')
    if '--check' in sys.argv:
        assert json.loads(report.read_text(encoding='utf-8'))==info
    else:
        report.write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(info))


if __name__=='__main__':
    build()
    audit()
