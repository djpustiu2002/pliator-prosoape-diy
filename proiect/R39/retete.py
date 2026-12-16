"""Offline checks for LF39-C. No I/O. All dimensions in mm. Never controls a machine."""
from pathlib import Path
import math,csv,itertools,json
D=Path(__file__).parent
def recipe(w,h):
    length={500:900,700:1400,900:1800,1000:2000}[w]
    c={3:8,5:10,8:14}[h]
    g=w/3-c
    x=700-g/2
    xi=x-36
    xt=1400-x-4
    s=xi-(700-1000/6+4-36)
    ZS=17+2*h
    ZD=17+3*h
    assert min(xi-367.5-122.5,522.5-(xt-367.5))>11
    assert -.01<=s<=86.34 and xt-xi<=400
    assert g>2*40 and ZS-2.5-(h+5+4+h)>=5.5 and ZD-2.5-(h+5+4+2*h)>=5.5
    return dict(W=w,L=length,h=h,c=c,g=g,sablon_S=x,sablon_D=1400-x,
        start_S=xi,final_S=xt,start_D=1400-xi,final_D=1400-xt,cursa=xt-xi,
        delta_nas=s,ture_Tr16x4=s/4,Z_S=ZS,Z_D=ZD,deschidere_intrare=h+5,
        capat_amonte=770-length/2,capat_aval=770+length/2)
def accept(a,dx=0,dw=0,dy=0,dl=0,ang=0):
    # Straight rectangle only. Use both long edges, not just one photocell.
    w,L=a['W']+dw,a['L']+dl
    return (abs(dx)+abs(dw)/2+L/2*abs(math.tan(math.radians(ang)))<=3 and
           abs(dy)<=10 and abs(dl)<=5 and
           abs(dy)+L/2+w/2*abs(math.sin(math.radians(ang)))<=min(770+265,1798-770))
def trace(a,failed=''):
    # All observations are synthetic. A failed gate blocks all later commands.
    events=[]
    for gate,command in [('protectii','referinta'),('LF_gol','reglaj_in_gol'),
        ('cote_achitate','alimentare'),('centrare','avans'),('pozitie_si_stop','avans_S'),
        ('S_liber','retur_S'),('S_acasa','avans_D'),('D_liber','retur_D'),
        ('D_acasa','inspectie'),('pliu_si_aval','evacuare'),('coada_libera','repaus')]:
        if failed==gate:return events+['STOP']
        events.append(command)
    return events
def main():
    allr=[recipe(w,h) for w in (500,700,900,1000) for h in (3,5,8)]
    def write(path,rows):
        with (D/path).open('w',newline='',encoding='utf-8-sig') as f:
            wr=csv.DictWriter(f,fieldnames=rows[0],delimiter=';')
            wr.writeheader()
            for row in rows:wr.writerow({k:round(v,5) if isinstance(v,float) else v for k,v in row.items()})
    write('Retete.csv',allr)
    states=[]
    for a in allr:
        for x,y,r in itertools.product((-20,-3,0,3,20),(-10,0,10),(-1,0,1)):
            ok=accept(a,x,dy=y,ang=r)
            assert ok==(abs(x)<=3 and r==0)
            states.append(dict(W=a['W'],h=a['h'],dx=x,dy=y,rot_grade=r,eligibil_geometric=int(ok)))
        assert accept(a,3,dl=5,dy=10) and not accept(a,2,4)
        assert trace(a)[-1]=='repaus'
        for i,k in enumerate(['protectii','LF_gol','cote_achitate','centrare','pozitie_si_stop',
                              'S_liber','S_acasa','D_liber','D_acasa','pliu_si_aval','coada_libera']):
            assert trace(a,k)==trace(a)[:i]+['STOP']
    write('Filtru.csv',states)
    # Interpolate endpoints only, without cloth. Height changes require setup.
    for a,b in itertools.product(allr,repeat=2):
        for t in range(101):
            r={k:a[k]+(b[k]-a[k])*t/100 for k in a}
            assert abs(r['sablon_S']-r['start_S']-36)<1e-6
            assert -1e-6<=r['delta_nas']<87 and r['cursa']<=400
    print(len(states),'cases',sum(r['eligibil_geometric'] for r in states),'admitted, 132 mocked fault paths, 144 pairs')
if __name__=='__main__':main()
