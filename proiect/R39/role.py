"""Control static LF39-C. Python și NumPy. N, mm. Nu este prescripție de tensionare."""
from math import hypot, pi
import numpy as np
from pathlib import Path
import re
cad=(Path(__file__).resolve().parents[1]/'modules/LF39/LF_29.scad').read_text('utf8')
starts=[int(v) for v in re.search(r'lf_belt_starts\(\)\s*=\s*\[([^\]]+)\]',cad)[1].split(',')]
assert starts==[529,586,643,706,763,820] and 'lf_belt_width() = 51;' in cad
assert 'box([519,y,-51],[524,y+22,16])' in cad
assert 'front ? 249 : 471' in cad and 'bearing(452,p,-55)' in cad
C=hypot(3005.64,24.08961)
A=lambda d,i=0:pi*(d**2-i**2)/4
I=lambda d,i=0:pi*(d**4-i**4)/64
E=210000.
rho=7850e-9
def rod(front,tracks,a=.25):
    # Centrele lagărelor aproximate din catalog, X plan de montaj ±8.
    support,end=(221,249) if front else (439,471)
    x=np.arange(support+a/2,700,a)
    u=x-support
    body=x>=end
    plug=body & (x<end+8)
    steel=A(20)+body*A(58,53)+plug*A(53,20.04)
    weight=steel*rho*9.81*a
    # Fără aportul arborelui la I în zona mantalei. Îmbinare perfectă la dop.
    stiff=E*np.where(body,I(58,53),I(20))
    def moment(p):
        return u*(p.sum()-np.cumsum(p))+np.cumsum(u*p)
    unit=np.array([moment(a/w*((x>=s)&(x<s+w))) for s,w in tracks])
    # Simetrie. 20 N din presor ipotetic transferați integral la un singur tambur.
    grav=moment(weight)
    mid=u/stiff*a
    return (unit@mid,grav@mid,(grav+10*u)@mid,weight.sum(),unit,
            (unit/stiff*a)@unit.T,grav, np.where(body,29,10)*E/stiff)
def run(tracks,k=5.5,eps=.4,a=.25):
    widths=np.array([w for x,w in tracks],dtype=float)
    rigid=widths*k*eps
    rods=[rod(front,tracks,a) for front in (True,False)]
    L0=(2*C+pi*(58+1.4))/(1+eps/100)
    # Compresia longitudinală a celor două ramuri la deplasarea capetelor.
    slope=100*k*widths/L0
    comp=4*(rods[0][5]+rods[1][5])
    relaxed=np.linalg.solve(np.eye(len(widths))+slope[:,None]*comp,rigid)
    assert min(relaxed)>0
    def static(t):
        R=2*sum(t)
        out=[R]
        for kernel,z0,z,w,ms,flex,g,coeff in rods:
            y=kernel@(2*t)
            m_y=(2*t)@ms
            stress=max(coeff*np.hypot(m_y, g+10*np.arange(.5,len(g)+.5)*a))
            out.extend((y,z0,z,hypot(y,z),hypot(R,w+10),stress))
        return np.array(out)
    return static(rigid),static(relaxed),relaxed
def show(name,values):
    print(name,*(f'{v:.4f}' for v in values))
if __name__=='__main__':
    new=[(s,51) for s in starts[:3]]
    old=[(475,25),(542,152)]
    print('Ry / față Y Zg Z20 modul R20 sigma / spate idem')
    for label,tracks in [('R38',old),('R39',new)]:
        rigid,relaxed,t=run(tracks)
        show(label+' rigid',rigid); show(label+' cuplat',relaxed); show('T',t)
        assert np.allclose(run(tracks,a=.125)[0],rigid,rtol=.005)
    for k,e in ((2,.3),(5.5,.4),(8,.5),(10,.6)):
        show(f'k={k} e={e}%',run(new,k,e)[0])
    for h in (1,1.4,2,3):
        length=2*C+pi*(58+h)
        show('t, L, L0 la 0.4%, garda sub portanta',(h,length,length/1.004,29-28.8))
    # Placă de alunecare echivalată cu o grindă la lățime întreagă.
    b,t=374,2.6
    q=b*t*rho*9.81
    EI=E*b*t**3/12
    for span in (488,450,180,37,166,296,369,81):
        show(f'placa {span} consola greutate, +P20, simplu greutate, +P20',
             (q*span**4/(8*EI),20*span**3/(3*EI),5*q*span**4/(384*EI),20*span**3/(48*EI)))
    # Traversă 22 × 10,2 × 2, 357 între axele montanților.
    Itr=(22*10.2**3-18*6.2**3)/12
    print('Traversă, P20 central',20*357**3/(48*E*Itr))
