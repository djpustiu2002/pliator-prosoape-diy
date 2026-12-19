"""F2 C380. Secțiuni rigide ale casetelor cu două role, fără comenzi hardware."""
from traseu import scad, read, output, length, points, roof, m, PROJECT, sys
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import nearest_points
sys.path.insert(0,str(PROJECT/'modules'/'F1'))
from geometrie import band

# Coordinates in original F1 datum. Positive B displaces only P32 and J40.
DESIGN = {"31A": (2759.268,557.792,112,-1),
          "31B": (2470,575,112,-1),
          "32": (3010,560,160,1)}
D_ROLA = 63.0
R = D_ROLA/2 + 1.4 + .02
FLOOR = {r[0]:Polygon(r[2]) for r in scad("modules/Transport34/R31_Date_traseu34.scad","trasee")}
ORDER = [47,104,103,102,101,49]
def solve(code,b,pose,t):
    y,z,c,s = DESIGN[code]
    y += b if code=="32" else 0
    bb = FLOOR[pose]
    def capsule(v):
        return LineString([(y,z),(y+s*m.sqrt(c*c-(v-z)**2),v)])
    def gap(v):
        return bb.distance(capsule(v))-R
    lo,hi = {"31A":(470,566),"31B":(528,610),"32":(445,550)}[code]
    assert gap(lo)<t<gap(hi), (code,b,pose,t)
    for _ in range(32):
        mid=(lo+hi)/2
        if gap(mid)<t: lo=mid
        else: hi=mid
    line=capsule(hi)
    x,v=line.coords[-1]
    cf,cb=nearest_points(line,bb)
    contact=(cb.x+(cf.x-cb.x)*t/(2*(R+t)),cb.y+(cf.y-cb.y)*t/(2*(R+t)))
    assert m.dist((cf.x,cf.y),(x,v))<.01
    ff=Polygon(band("20" if s>0 else "19",b if s>0 else 0).exterior)
    j=Point(2955+b,547)
    run=2*c+2*m.pi*(D_ROLA/2+.7)
    arm=abs((x-y)*(cf.y-cb.y)-(v-z)*(cf.x-cb.x))/(R+t)
    return dict(presor=code,B=b,pozitie=pose,grosime=t,Y_pivot=y-380,Z_pivot=z,interax=c,
                Y_mobil=x-380,Z_mobil=v,unghi_fata_de_orizontala=m.degrees(m.atan2(v-z,abs(x-y))),
                joc_F1=line.distance(ff)-R,joc_J40=line.distance(j)-R-6,
                Y_contact=contact[0]-380,Z_contact=contact[1],
                brat_normal=arm,N_contact_la_1_Nm=1000/arm,bucla_neutra=run)

def run():
    data=read("docs/R36_J40.json")["candidats"]
    rows,spans,summary=[],[],[]
    for b in (-12,0,8):
        out=next(r for r in data if r['B_mm']==b and r['pozitie']==49)
        y,z=out["predare_YZ"]
        t=out['t_final']
        L=350 if b==0 else 450
        for p in ([49] if b==-12 else ORDER):
            for name in DESIGN:
                for h in [0,out['t6']] if name=='32' and b!=-12 else [0]:
                    rows.append(solve(name,b,p,h))
        for name in ('31A','31B'):
            rows.append(solve(name,b,49,t))
        a,c=[next(x['Y_contact']+380 for x in rows if x['B']==b and x['presor']==k and x['grosime']==t) for k in ('31A','31B')]
        track=roof(list(FLOOR[49].exterior.coords),t/2)
        ab=length(points(track,a,c))
        end=length(points(track,c,2052.08))
        to31=length(points(track,y,a))
        first=out['cadere_pana_la_fibra_mm']+to31
        if b!=-12:
            for p in ORDER:
                on=next(r for r in rows if r['B']==b and r['presor']=='32' and r['pozitie']==p and r['grosime']>0)
                reach=length(points(roof(list(FLOOR[p].exterior.coords),out["t6"]/2),y,on["Y_contact"]+380))
                on['rezerva_32']=L-reach
                assert reach<L
        spans.append(dict(W={-12:500,0:700,8:900}[b],L_final=L,
            predare_la_31A=to31,vertical_si_31A=first,rezerva_intrare=L-first,
            dist_31A_31B=ab,rezerva_intre=L-ab,dist_31B_50=end,rezerva_iesire=L-end,
            fara_31B_pana_la_tangenta=ab+end,lungime_fara_apasare=max(0,ab+end-L)))
    for r in rows:
        r.setdefault('rezerva_32',None)
        assert r['joc_F1']>0 and r['joc_J40']>0
    for name in DESIGN:
        vals=[r for r in rows if r['presor']==name]
        def limits(k):return min(r[k] for r in vals),max(r[k] for r in vals)
        za,zb=limits('Z_mobil')
        aa,ab=limits('unghi_fata_de_orizontala')
        summary.append(dict(presor=name,L_neutre=vals[0]['bucla_neutra'],Z_min=za,Z_max=zb,
                            cursa=zb-za,alfa_min=aa,alfa_max=ab,
                            Y_min=min(min(r['Y_mobil'],r['Y_pivot']) for r in vals)-R,
                            Y_max=max(max(r['Y_mobil'],r['Y_pivot']) for r in vals)+R,
                            joc_F1=limits('joc_F1')[0],joc_J40=limits('joc_J40')[0],
                            N_min_la_1Nm=limits('N_contact_la_1_Nm')[0],
                            N_max_la_1Nm=limits('N_contact_la_1_Nm')[1]))
    for filename,values in [('Brate',rows),('Acoperire',spans),('Gabarit',summary)]:
        output(filename,values)

if __name__=="__main__":
    run()
