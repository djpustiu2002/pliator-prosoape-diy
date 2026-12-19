"""Control suplimentar între poziții pentru 31/32. Numai mecanism rigid nominal, fără textil.
Premisă: verifica.py trecut pe exact același STEP (neintersectat la pornire).
"""
import sys
sys.dont_write_bytecode=True
import json, math, itertools
from verifica import b,D,I,k,fit,size
from c import stopper
assert __debug__
B=b.import_step(D/'C.step');A={o.label:b.Solid(o.solids()[0].wrapped) for o in B.children}
assert len(A)==226
P={c:[n for n in A if n.startswith('C_'+c+'_mob_')] for c in ['31','32']}
fixed=[n for n in A if n not in P['31']+P['32']];assert len(fixed)==196
R={}
seps={}
for code,group in P.items():
    short='C_'+code+'_';pre=short+'mob_';yp,zp=I[code]['pivot_YZ'];sgn=I[code]['semn_osc_X'];axis=b.Axis((700,yp,zp),(1,0,0))
    y,z,angle=k(code,56); end=abs(math.radians(angle));L=math.hypot(140,31)
    assert 0<end<math.pi/4 and zp==550
    stats={'piese_mobile':len(group),'piese_fixe':len(fixed),'separate_din_X':0,'prin_coarda':0,'exceptii_contact':0,'coaxiale_cilindrice':0,'subintervale_certificate':0,'distante_BRep':0,'adancime_max':0}
    R[code]=stats
    # Proiecția opritorului pe normala la segment: d(t) = .6 L sin(t) + 20 cos(t),
    # t rămas până la limită. Derivata d'(t) este pozitivă. Proiecția pe segment cade între 0 și L.
    dmin=.6*L*math.cos(end)-20*math.sin(end)
    assert dmin>0 and .6*L<L and 31<87<L
    stats['min_derivata_dist_opritor_mm_rad']=round(dmin,6)
    ys,zs=stopper(code)
    for side in ('S','D'):
        stop=A[short+'Limita_'+side];arm=A[pre+'Brat_'+side]; p=size(stop)
        fit((p[1]+p[4])/2,ys); fit((p[2]+p[5])/2,zs);fit(p[4]-p[1],12);fit(p[5]-p[2],12)
        assert sum(f.geom_type==b.GeomType.CYLINDER and abs(f.radius-14)<1e-6 for f in arm.faces())>=2
        fit(arm.distance_to(stop),.6*L*math.sin(end)+20*(math.cos(end)-1))
        fit(arm.rotate(axis,angle).distance_to(stop),0)
    roller=A[pre+'rot_Invelis'];fit(size(roller)[2],550);fit(size(roller)[5],612);fit(size(A['C_Covor_440'])[5],550)
    # Coliziuni între cele două grupuri: 2 R sin(theta/2) mărginește deplasarea oricărui punct.
    def radius(o):
        a=size(o);return max(math.hypot(v-yp,w-zp) for v,w in itertools.product((a[1],a[4]),(a[2],a[5])))
    def shift(o):return 2*radius(o)*math.sin(end/4)
    seps[code]=max(size(A[n].rotate(axis,angle/2))[4]+shift(A[n]) for n in group) if sgn==1 else min(size(A[n].rotate(axis,angle/2))[1]-shift(A[n]) for n in group)
    # Pentru o pereche acceptată pe [a,b], limita de deplasare de la mijloc este
    # 2 R sin((b-a)/4), cu R mărginit de colțurile AABB inițiale. Se subdivide doar ce nu se poate separa.
    for n in group:
        o=A[n];bb=size(o);r=radius(o); cache={};
        def bound(m,a,c,j):
            assert j<14,(n,m,a,c)
            mid=(a+c)/2;budget=2*r*math.sin((c-a)/4)+1.e-5
            if mid not in cache:cache[mid]=o.rotate(axis,sgn*math.degrees(mid))
            obj=cache[mid]; qa=size(obj); qb=size(A[m]); stats['adancime_max']=max(stats['adancime_max'],j)
            if max(max(qa[i]-qb[i+3],qb[i]-qa[i+3]) for i in [1,2])>budget:
                stats['subintervale_certificate']+=1;return
            dist=obj.distance_to(A[m]);stats['distante_BRep']+=1
            if dist>budget:
                stats['subintervale_certificate']+=1;return
            bound(m,a,mid,j+1);bound(m,mid,c,j+1)
        for m in fixed:
            bf=size(A[m]);
            if bb[0]>bf[3]+1.e-5 or bf[0]>bb[3]+1.e-5:
                stats['separate_din_X']+=1;continue
            if (n==pre+'rot_Invelis' and m=='C_Covor_440') or (n.startswith(pre+'Brat_') and m==short+'Limita_'+n[-1]):
                stats['exceptii_contact']+=1;continue
            # Pinul înscris complet într-un manșon de control, centrat pe pivot, fără locașul cheii.
            # Distanța la acest manșon de revoluție e invariantă la rotația în +X sau -X.
            if m.startswith(short+'Pivot_'):
                from c import cx
                pin=cx(394,404,yp,zp,4).fuse(cx(404,412.5,yp,zp,6),cx(412.5,418.5,yp,zp,10))
                if m.endswith('_D'):pin=pin.mirror(b.Plane.YZ.offset(700))
                from verifica import common
                fit(common(A[m],pin),A[m].volume)
                assert o.distance_to(pin)>.04999,(n,m)
                stats['coaxiale_cilindrice']+=1;continue
            bound(m,0,end,0); stats['prin_coarda']+=1
    assert stats['separate_din_X']+stats['prin_coarda']+stats['exceptii_contact']+stats['coaxiale_cilindrice']==len(fixed)*len(group) and stats['exceptii_contact']==3
    print(code,stats,flush=True)
R['separare_intergrup_Y_min_mm']=round(seps['32']-seps['31'],6);assert R['separare_intergrup_Y_min_mm']>0
text=json.dumps(R,ensure_ascii=False,indent=2)+'\n'
if '--check' in sys.argv:assert (D/'Traiectorii.json').read_text()==text
else:(D/'Traiectorii.json').write_text(text)
print('OK',R['separare_intergrup_Y_min_mm'])
