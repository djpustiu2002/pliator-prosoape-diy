"""R39-C. Cantilever with a preformed toe over a unilateral support. SI internally."""
from pathlib import Path
import numpy as np
from itertools import product
import csv
D=Path(__file__).parent
EI=2*200e9*.040*.0035**3/12
q=21.56
def sample(n,h,tail,lead):
    s=np.linspace(0,2.156,n+1)[1:]
    y=s*1000-358
    u=np.minimum(1,s/.258)
    form=(h+5*(1-u*u*(3-2*u)))/1000
    on=(y>=tail)&(y<=lead)
    gap=form-on*h*.001
    a=np.minimum.outer(s,s)
    b=np.maximum.outer(s,s)
    C=a*a*(3*b-a)/(6*EI)
    # Continuous gravity load. Positive deflection down. Active-set contact.
    free=q*s*s*(6*s[-1]**2-4*s[-1]*s+s*s)/(24*EI)
    z=free-gap
    contact=[]
    R=np.zeros(n)
    for it in range(10*n):
        if contact:
            S=np.ix_(contact,contact)
            v=np.linalg.solve(C[S],z[contact])
            if v.min() < -1e-8:
                contact.pop(v.argmin())
                continue
            R[:]=0
            R[contact]=v
        else:R[:]=0
        residual=z-C@R
        if residual.max()<1e-9:break
        assert residual.argmax() not in contact
        contact.append(residual.argmax())
    else: raise ArithmeticError("Contact did not converge")
    assert R.min()>-1e-7 and np.max(np.abs(residual*R))<1e-7
    return [R[on].sum(),R[~on].sum(),R.max(),q*s[-1]-R.sum(),q*s[-1]**2/2-R@s]
def run():
    data=[]
    for w,L in [(500,900),(700,1400),(900,1800),(1000,2000)]:
        for h in (3,5,8):
            for phase,a in [('liber',-3000),('intrare',-637),('pliere',770-L/2),('iesire',1912-L)]:
                load,empty,peak,F,M=sample(154,h,a,a+L)
                chk=sample(77,h,a,a+L)
                data.append([w,h,phase,a,a+L,*[round(x,4) for x in [load,empty,peak,F,M,abs(load-chk[0]),load*.40,load*.4/(L/1000)]]])
    with (D/'Flexie.csv').open('w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f,delimiter=';')
        wr.writerow('W h faza muchie_spate muchie_fata N_textil N_banda_goala nod_max_N reactie_radacina_N moment_radacina_Nm diferenta_pas_N capacitate_X_ideal_N capacitate_X_N_m'.split())
        wr.writerows(data)
    for phase in ('liber','intrare','pliere','iesire'):
        a=np.array([r[5:] for r in data if r[2]==phase])
        print(phase,a.min(axis=0),a.max(axis=0))
if __name__=='__main__':run()
