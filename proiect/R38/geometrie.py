"""LF38 | mm, model geometric cu inextensibilitate si cale peste muchii. Python 3.10+."""
from pathlib import Path
import math as m,csv,json,itertools
D=Path(__file__).resolve().parent
S={500:900,700:1400,900:1800,1000:2000}
cos=m.cos(m.radians(.4592045056033588))
def save(file,rows):
    with (D/file).open('w',encoding='utf-8-sig',newline='') as h:
        w=csv.DictWriter(h,fieldnames=rows[0],delimiter=';')
        w.writeheader()
        for row in rows:w.writerow({k:round(v,5) if isinstance(v,float) else v for k,v in row.items()})
def trace(w,side,phase,version='38',lost=0):
    # From fold to inner edge of raised belt, convex upper chain with frictionless supports.
    fold=700-w/6
    edge=(537 if w==500 else 504) if version=='38' else 507
    z=50 if version=='38' else 45
    tip=fold-(40 if w==500 and version=='38' else 32)
    top=(31.1 if side=='S' else (39.6 if version=='38' else 34.6))
    if phase=='intrare':tip=501+1/3 if version=='38' else min(tip,520)
    p=[(0,0)]
    if edge<tip: p.append((fold-tip,top))
    p += [(fold-edge,z-1.4),(fold-edge+4+lost,z)]
    hull=[]
    for c in p:
        while len(hull)>1:
            a,b=hull[-2:]
            if (b[0]-a[0])*(c[1]-b[1])<(b[1]-a[1])*(c[0]-b[0]): break
            hull.pop()
        hull.append(c)
    return sum(m.dist(a,b) for a,b in zip(hull,hull[1:])),m.degrees(m.atan2(hull[1][1],hull[1][0])),hull
def belts(takeup=0):
    p=[(0,0),(205/cos,59),(2423/cos,59),(3005.64/cos+takeup,0)]
    r=[29.7,20.7,20.7,29.7]
    ang=[];l=0
    for i in range(4):
        j=(i+1)%4; d=m.dist(p[i],p[j]); dr=r[j]-r[i]
        ang.append(m.atan2(p[j][1]-p[i][1],p[j][0]-p[i][0])+m.asin(dr/d))
        l+=m.sqrt(d*d-dr*dr)
    l+=sum((ang[i-1]-ang[i])%m.tau*r[i] for i in range(4))
    c=p[3][0]*2+m.tau*r[0]
    return dict(reglaj_mm=takeup,centru=c,lateral=l,plus=l-c,
                urcare=m.degrees(ang[0]),iesire=m.degrees(ang[2]),L0_centru=c/1.004,L0_lateral=l/1.004)
def run():
    grid=[];summary=[];secs=[];strokes=[]
    for w,L in S.items():
        wing=537 if w==500 else 504
        ready=40 if w==500 else 32
        span=w/3
        f=700-w/6
        for side,phase in itertools.product('SD',('intrare','gata')):
            length,alpha,h=trace(w,side,phase)
            secs.append(dict(W=w,latura=side,faza=phase,drum=length,unghi=alpha,contact=' '.join(f'{x:.3f}/{z:.2f}' for x,z in h)))
        for dw,dx,yaw,dL in itertools.product((-5,0,5),range(-20,21,2),(-1,-.5,0,.5,1),(-5,0,5)):
            a=m.radians(yaw); c=m.cos(a);s=m.sin(a)
            ww=w+dw;ll=L+dL
            avail=ww*c/2-ll*abs(s)/2-abs(dx)-w/6
            yy=(ll*c+ww*abs(s))/2
            y0=770-yy-5;y1=770+yy+5
            def margin(v,loss=0):
                return avail-max(trace(w,i,j,v,loss)[0] for i,j in itertools.product('SD',('intrare','gata')))
            # reflection: longitudinal midpoint shift plus yaw and width tolerance
            err=abs(ww*c-w)/2+abs(dx)+ll*abs(s)/2
            outer=700-ww*c/2-abs(dx)-ll*abs(s)/2
            r=margin('38')
            # Additional 2 mm tracking outwards + 1 mm mount + 3 mm unknown hem/path excess.
            budget=margin('38',3)-3
            grid.append(dict(W=w,L=L,dW=dw,dL=dL,dx=dx,yaw=yaw,
                R37_formula=margin('37'),R38_drum_ramas=r,contact=max(0,min(25,r)),
                R38_cu_abateri=budget,contact_cu_abateri=max(0,min(25,budget)),eroare_ideala=err,
                intrare_lama=y0+257,iesire_lama=1798-y1,dist_surub=outer-(150 if w==500 else 117)-5.5,
                contact_complet=budget>=25,eroare_sub_10=err<=10))
        batch=[x for x in grid if x['W']==w]
        mn=lambda k:min(x[k] for x in batch)
        summary.append(dict(W=w,L=L,aripa=wing,interval=1400-2*wing,banda_X=f'{wing-29}..{wing-4}',
            sablon_X=f,consola_X=max(0,542-f),v_asteptare=501+1/3,v_start=f-ready,v_sfarsit=700+w/6-4,
            cursa=700+w/6-4-(501+1/3),cazuri=len(batch),R37_calc=mn('R37_formula'),
            R38_nominal_min=mn('R38_drum_ramas'),contact_min=mn('contact'),rezerva_cu_abateri=mn('R38_cu_abateri')-25,
            sprijin_cu_abateri=mn('contact_cu_abateri'),margine_Y=min(mn('intrare_lama'),mn('iesire_lama')),
            dist_surub=mn('dist_surub'),err_max=max(x['eroare_ideala'] for x in batch),
            nr_peste_10=sum(not x['eroare_sub_10'] for x in batch)))
        for side in 'SD':
            for j in range(101):
                b=f-ready+j/100*(span+ready-4)
                # Nominal hard surface clearances inside the folding zone, entrance before fold separately.
                for t in (3,5,8,10):
                    u=max(0,(770-L/2+358-17)/cos/1809.272933)
                    former_top=max(30.4+t,30.4+14.6*(1-u)**3*(1+3*u))+4
                    h=(59 if side=='S' else 67.5)
                    strokes.append(dict(W=w,latura=side,pas=j,X_varf=b if side=='S' else 1400-b,
                        h_strat=t,garda_necesara=(1 if side=='S' else 2)*t,
                        rezerva_Z_la_suprapunere=h-former_top-(1 if side=='S' else 2)*t if b>=f else '',
                        garda_sub_aripa=76-h-2.5))
    save('Tolerante.csv',grid);save('Rezumat.csv',summary);save('Sectiuni.csv',secs);save('Curse.csv',strokes)
    save('Benzi.csv',[belts(t) for t in (-6,0,1)])
    print(*summary,belts(),sep='\n')
if __name__=='__main__': run()
