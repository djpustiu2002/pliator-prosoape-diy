"""Audit geometric independent al ieșirii 50 din C380. Unități mm."""
from traseu import scad, roof, m, output
from shapely.geometry import Polygon, Point

def run():
    poses = scad('modules/Transport34/R31_Date_traseu34.scad','trasee')
    feed = scad('modules/Presoare/F2_Iesire.scad','outlet_feed_yz')
    end = scad('modules/Presoare/F2_Iesire.scad','outlet_end_yz')
    slope=(feed[1]-end[1])/(feed[0]-end[0])
    angle=m.atan(slope)
    tx,tz=m.cos(angle),m.sin(angle)
    y0=2052.08
    rows=[]
    for name,dy,dz in [('initial',0,0),('numai_coborare',0,-4),('C380_50',-6,-4)]:
        def face(a):return a[0]+dy,a[1]+dz
        def skin(a):return a[0]+dy-2*tz,a[1]+dz+2*tx
        y,z=skin(feed)
        plate=Polygon([face(end),face(feed),skin(feed),skin(end)])
        assert abs(plate.area-2*m.dist(feed,end))<1e-6
        for p in poses:
            f=roof(p[2],0)
            z0=f(y0)
            extrap=z0+(f(y0+50)-z0)/50*(y-y0)
            q=p[1][0]
            dr=plate.distance(Point(q[0],q[1]))-q[2]
            clear=plate.distance(Polygon(p[2]))
            fall=extrap-z
            # Geometric sensitivity only. Relative envelope excludes cloth/load effects.
            rows.append(dict(solutie=name,pozitie=p[0],Y_int_sus=y-380,Z_int_sus=z,
                 Y_final_sus=skin(end)[0]-380,Z_final_sus=skin(end)[1],salt_Y=y0-y,
                 delta_Z=z-z0,marja_tangenta=fall,marja_per_salt_patrat=1000*fall/(y0-y)**2,
                 garda_tambur=dr,garda_banda=clear,garda_banda_abatere_2=clear-2,
                 lungime_montant=397+dz-dy*slope,
                 pas_gauri_1=108-dy/tx,pas_gauri_2=123-dy/tx,
                 amprenta_talpa_veche=1628-1597,amprenta_prelungire_100=120))
            assert abs((dr-1.42)-clear)<.12
            if name=='C380_50':
                assert clear>5 and fall>9 and abs((dz-dy*slope)+2.357894737)<1e-6
                for l in (108,123):
                    # Hole centres coincide at the new shoulder plane.
                    check=face(end)[0]+(l-dy/tx)*tx
                    assert abs(check-end[0]-l*tx)<1e-6
                    assert 1924+3.3/tx<check<1966-3.3/tx
    output('Iesire_50',rows)

if __name__=='__main__':run()
