"""Comparație locală: nip pasiv de studiu, 34, 32, 31A și 31B. mm."""
import json
from math import hypot, sqrt
import numpy as np
import shapely as sh
from shapely.affinity import translate
from shapely.ops import nearest_points
from sectiune import MODULES, REG, poses, gaps, channel, PIVOT

ORDER = (47,104,103,102,101,49)
PRES = {'32':(2630.,560.,160.,1), '31A':(2379.268,557.792,112.,-1),
        '31B':(2090.,575.,112.,-1)}  # C380, aval/simplificare.py
R = 31.5+1.4+.02


def contours():
    src = (MODULES/'Transport34/R31_Date_traseu34.scad').read_text(encoding='utf-8')
    rows = json.loads(src.split('trasee=')[1].split(';')[0])
    return {r[0]:translate(sh.Polygon(r[2]),-380) for r in rows if r[0] in ORDER}


def trace(poly, t, step=.25):
    # Conturul fibrei de la tangenta 34 până după 32.
    offset = poly.buffer(t/2,quad_segs=128)
    y = np.linspace(1672.08,2890.,int(np.ceil((2890.-1672.08)/step))+1)
    probe = sh.linestrings(np.stack([np.column_stack((y,200+y*0)),
                                    np.column_stack((y,710+y*0))],axis=1))
    z = sh.bounds(sh.intersection(offset.boundary,probe))[:,3]
    s = np.r_[0.,np.cumsum(np.hypot(np.diff(y),np.diff(z)))]
    assert np.all(np.isfinite(z))
    return lambda x:np.interp(x,y,z), lambda x:np.interp(x,y,s), lambda p:np.interp(p,s,y)


def arm(poly, name, b, t, details=None):
    y,z,arm_length,sign = PRES[name]
    y += b if name=='32' else 0
    lo,hi = {'32':(435,550),'31A':(470,566),'31B':(528,610)}[name]
    def segment(h):
        return sh.LineString([(y,z),(y+sign*sqrt(arm_length**2-(z-h)**2),h)])
    if not segment(lo).distance(poly)<R+t<segment(hi).distance(poly):
        raise ValueError(f'Soluție fără încadrare: {name}, t={t}')
    for _ in range(36):
        mid=(lo+hi)/2
        if segment(mid).distance(poly)>R+t:
            hi=mid
        else:
            lo=mid
    axis = segment(hi)
    roller, belt = nearest_points(axis,poly)
    assert abs(roller.y-hi)<.001
    contact = belt.x+(roller.x-belt.x)*t/(2*(R+t))
    if details is not None:
        p,k,table,w = details
        near = translate(p['b'],b) if name=='32' else p['a']
        # Raza de 6 este confirmată pe secțiunea tubului, nu pe racorduri.
        tube = translate(p['jet'],b)
        assert abs(tube.bounds[2]-tube.bounds[0]-12)<.01
        table.append(dict(W=w,B=b,pozitie=k,presor=name,grosime=t,Y_axa=roller.x,
                          Z_axa=roller.y,Y_contact=contact,
                          joc_F1=axis.distance(near)-R,joc_tub_40=axis.distance(tube)-R))
    return hi, contact


def handoff(p,b,w,t,step=.25,arms=None):
    floor = contours()
    assert sh.Polygon(p['floor'].exterior).hausdorff_distance(floor[47])<.02
    z,_,_,line,_ = channel(p)
    yc = line[-1]+b/2
    span = np.hypot(np.diff(z),np.diff(line)).sum()
    large = w==700
    length = REG[w][0]
    packet = length/(4 if large else 2)
    rows = []
    for k in (ORDER if large else (49,)):
        h,s,x = trace(floor[k],t,step)
        drop = 570-h(yc)
        if not rows:
            yfix = x(s(yc)+packet) if large else yc
            drop0 = drop
        row = dict(W=w,B=b,t6=t,pozitie=k,Y_predare=yc,canal_885_570=span,cadere=drop,
                   rest_la_aterizare=length/2-span-drop, Y_front_fix=yfix,
                   avans_fata_fixa=drop-drop0+s(yfix)-s(yc)-(packet if large else 0),
                   avans_arc_fix=drop-drop0, Y_arc_fix=x(s(yc)+packet) if large else yc)
        if large:
            h32,y32 = arm(floor[k],'32',b,t, (p,k,arms,w) if arms is not None else None)
            row.update(Z32=h32, drum_32=s(y32)-s(yc), acoperire_32=packet-s(y32)+s(yc),
                       rest_F1=length/2-packet-drop)
        else:
            row.update(Z32=None, drum_32=None, acoperire_32=None,rest_F1=None)
        rows.append(row)
    t_end = 2*t if large else t
    ya,yb = (arm(floor[49],i,b,t_end, (p,49,arms,w) if arms is not None else None)[1] for i in ('31A','31B'))
    _,s,_ = trace(floor[49],t_end,step)
    dist_a = s(yc)-s(ya)
    assert 1672.08<yb<ya<yc
    row = dict(W=w,B=b,t6=t,t_final=t_end,drum_34=s(yc),dist_31A=dist_a,
               marja_31A=packet-drop-dist_a,marja_31B=packet-s(ya)+s(yb),
               marja_tangenta_34=packet-s(yb),
               dist_libera_32_31A=dist_a-rows[-1]['acoperire_32'] if large else None,
               decalaj_noi_axe=(PIVOT[0]-400+b/2)-(PIVOT[0]-400+REG[w][1]/2))
    return rows,row


def local_nip(p,b,w,t):
    """Idlere pasive în spatele benzilor 19/20; nu sunt în GLB. Verificare 2D."""
    source=(MODULES/'F1/trasee.scad').read_text(encoding='utf-8')
    def centres(key):
        raw=json.loads(source.split('AX'+key+'=')[1].split(';')[0])
        top,bot=(1,2) if key=='19' else (0,-1)
        assert raw[top][2]==raw[bot][2]==29
        return np.array([raw[top][:2],raw[bot][:2]]) + [-380+(b if key=='20' else 0),0]
    a,c=centres('19'),centres('20')
    axis = ((a+c)/2)
    d = axis[1]-axis[0]
    n = np.array([-d[1],d[0]])/np.linalg.norm(d)
    centre = axis[0]+(670.-axis[0,1])/d[1]*d
    q = {}
    # Role Ø58, raze egale pe fiecare ramură, suma unghiurilor constantă,
    # deci variația lungimii provine din tangente.
    models = {}
    for code,ends,side,r in [('a',a,-1,30.4),('b',c,1,30.42)]:
        mid = centre+side*n*(r+t/2)
        path = sh.LineString([ends[0],mid,ends[1]])
        models[code] = path.convex_hull.buffer(r,quad_segs=256)
        q.update({code+'_Y':mid[0],code+'_Z':mid[1],code+'_abatere':sh.Point(mid).distance(sh.LineString(ends)),
                  code+'_delta_L':path.length-np.linalg.norm(ends[0]-ends[1])})
    m = {**p,'a':models['a'],'b':translate(models['b'],-b)}
    g = gaps(m,poses(p),b)
    assert abs(g['g_min']-t)<.003
    return dict(W=w,B=b,g_tinta=t,**q, g_calc=g['g_min'],
                t3_A_max=g['t3_A_max'],t3_B_max=g['t3_B_max'],
                buza_19=p['la'].distance(models['a']),buza_20=translate(p['lb'],b).distance(models['b']),
                dist_pana_la_iesire=hypot(670-570,centre[0]-(channel(p)[3][-1]+b/2)))


def test_envelope(meshes, proposals):
    """Proiecție conservatoare YZ a triunghiurilor din fâșia X a mantalei rolelor."""
    for q in proposals:
        for key in ('a','b'):
            q[key+'_minim'] = 1e6
    for name,obj in meshes.items():
        if name.startswith(('Comuna_19_', 'F1 · benzi 02')):
            continue  # aceste benzi se redesenează în ipoteza cu role
        tri = obj.triangles
        lo,hi = tri.min(axis=1), tri.max(axis=1)
        near = ((lo[:,0]<=929)&(hi[:,0]>=471)&(lo[:,1]<2610)&
                (hi[:,1]>2350)&(lo[:,2]<760)&(hi[:,2]>580))
        if not near.any():
            continue
        yz = sh.convex_hull(sh.multipoints(tri[near,:,1:]))
        for q in proposals:
            for key in ('a','b'):
                pt = sh.Point(q[key+'_Y'],q[key+'_Z'])
                margin = float(sh.distance(pt,yz).min()-29)
                if margin<q[key+'_minim']:
                    q[key+'_obstacol'],q[key+'_minim'] = name,margin
