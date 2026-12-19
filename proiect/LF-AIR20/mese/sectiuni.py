"""Desen în coordonate locale 1:1, nu desfășurată. Verifică și cei 9 pași ai lui 34."""
import csv, json, math, sys
from pathlib import Path
import ezdxf
D = Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'aval'))
from traseu import scad, roof

with (D/'Paturi.csv').open(encoding='utf-8-sig') as f:
    rows=list(csv.DictReader(f, delimiter=';'))
check='--check' in sys.argv
assert len(rows)==6
doc=ezdxf.new('R2010')
doc.units=4
for layer,c in [('GABARIT',7),('REAZEM',5),('PREZON_DOS',3),('TEXT_STUDIU',1)]:
    doc.layers.add(layer,color=c)
space=doc.modelspace()
def note(x,y,label,h=10):
    space.add_text(label,dxfattribs={'layer':'TEXT_STUDIU','height':h,'insert':(x,y)})
def poly(points):
    space.add_lwpolyline(points,close=True,dxfattribs={'layer':'GABARIT'})
def line(x,y,x1,y1):
    space.add_line((x,y),(x1,y1),dxfattribs={'layer':'REAZEM'})
note(0,70,'C380-M    PLAN LOCAL (s,X) + SECTIUNE (X,Z)    mm  1:1    STUDIU - NU DEBITATI',18)
note(0,42,'Centre M5 pe dos, fara perforarea suprafetei de lucru. Colturile sunt teoretice. Cotele de montaj sunt in Paturi.csv.')
count=0
for i,r in enumerate(rows):
    y=-550*(i+1)
    g=r['grup']
    x0,w,L,H,t,beta,Y0=map(float,(r[k] for k in ('X0','latime','L','H','t','unghi','Y0')))
    beta=math.radians(beta)
    stations=[(float(v)-Y0)/math.cos(beta) for v in r['statii_Y'].split('/')]
    assert 0<min(stations) and max(stations)<L
    note(0,y+w+17,f'{g}    {L:.2f} x {w:g}   t {t:g}   H {H:g}   Y = {Y0:g}   X = {x0:g}    unghi {r["unghi"]} deg',13)
    poly([(0,y),(L,y),(L,y+w),(0,y+w)])
    for a in stations:
        line(a,y,a,y+w)
        if g.startswith('LF_'):
            for b in ([22,w/2,w-22] if g=='LF_C' else [22,w-22]):
                space.add_circle((a,y+b),2.5,dxfattribs={'layer':'PREZON_DOS'})
                count+=1
    x=L+85
    poly([(x+u,y+v+w/2) for u,v in [(0,0),(w,0),(w,-H),(w-t,-H),(w-t,-t),(t,-t),(t,-H),(0,-H)]])
assert count==91
name=D/'Sectiuni_C380M.dxf'
if not check:
    doc.saveas(name)
read=ezdxf.readfile(name)
assert read.units==4 and not read.audit().has_errors
def signature(model):
    def xy(v):return tuple(round(float(c),6) for c in v[:2])
    for e in model:
        a=e.dxf
        k=e.dxftype()
        if k=='LINE':v=xy(tuple(a.start)),xy(tuple(a.end))
        elif k=='LWPOLYLINE':v=list(map(xy,e.get_points())),e.closed
        elif k=='CIRCLE':v=xy(tuple(a.center)),a.radius
        elif k=='TEXT':v=xy(tuple(a.insert)),a.text
        else:raise ValueError(k)
        yield k,a.layer,v
assert list(signature(space))==list(signature(read.modelspace()))
poses=scad("modules/Transport34/R31_Date_traseu34.scad","trasee")
row=next(r for r in rows if r['grup']=='Evac34')
slope=math.tan(math.radians(float(row['unghi'])))
samples=[]
for p in poses:
    f=roof(p[2],0)
    gap=[f(y+380)-1.4*math.hypot(1,slope)-float(row['Z0'])-slope*(y-1730) for y in range(1730,2051)]
    samples.append([p[0],round(min(gap),5),round(max(gap),5),round(f(2880),4)])
    assert min(gap)>-.002 and max(gap)<.005
assert len(samples)==9
# Sensibilitate la apasare. Fasie de 1 mm, simplu rezemata, doua deschideri reale.
studies=[]
for t in [1.5,2.0]:
    for s in [260/math.cos(math.radians(float(rows[0]['unghi']))),180/math.cos(math.radians(float(rows[4]['unghi'])))]:
        for F in (0,20,40):
            q=9.81*(7.85*t+2.4)*1e-6
            P=F/304
            EI=210000*t**3/12
            delta=5*q*s**4/(384*EI)+P*s**3/(48*EI)
            sigma=.75*q*s**2/t**2+1.5*P*s/t**2
            studies.append([t,round(s,3),F,round(delta,4),round(sigma,3)])
report=dict(ordine_34=['p','joc_min','joc_max','Z_sup_Y2500'],pozitii=samples,
            ordine_incercari=['t','L','F_N_pe_304','sageata_mm','sigma_MPa'],fasii=studies)
dest=D/'Control.json'
if not check:
    dest.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
assert json.loads(dest.read_text())==report
print('DXF',len(space),'entitati, 91 prezoane, 9 pozitii',samples[0],samples[-1],studies)
