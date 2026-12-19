"""LF-I1: contact normal unilateral în lung, o singură patină; fără presiuni de lucru."""
from math import pi
import csv,sys,io,os
# Determinism numeric între rulări cu BLAS.
if __name__=='__main__': os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from scipy.linalg import solve
from profil import *


def section(t=T,r=EDGE):
    """A, Ix, Iz; secțiune cu 4 colțuri rotunjite Rr, dimensiuni exterioare B × t."""
    assert 2*r<=t
    def lost(h):
        a=h/2-r
        return a*a*r*r*(1-pi/4)+a*r**3/3+r**4*(1/3-pi/16)
    return B*t-(4-pi)*r*r, B*t**3/12-4*lost(t), t*B**3/12-4*lost(B)


class Contact:
    """Funcția Green a consolei, contacte punctuale unilaterale pe grilă."""
    def __init__(self,step=8,E=69000.,rho=2700.,t=T,flat=FLAT,run=RUN):
        self.flat,self.base=flat,run
        self.t,self.E,self.rho,self.step=t,E,rho,step
        self.area,self.inertia,self.lat=section(t)
        self.q=self.area*rho*1.e-9*9.81*C
        self.EI=E*self.inertia
        self.L=L=END-ROOT
        self.s=st=np.arange(ROOT+step,END+.01,step)
        assert st[-1]==END
        x=st-ROOT
        self.free=np.array([underside(u,flat,run) for u in st])-(t-T)
        # Bloc identic: fața superioară la h=30,5; decalajul variantelor pornește de aici.
        self.gravity=self.free-self.q*x*x*(6*L*L-4*L*x+x*x)/(24*self.EI)
        a,b=np.minimum(x,x[:,None]),np.maximum(x,x[:,None])
        self.M=a*a*(3*b-a)/(6*self.EI)

    def run(self,w=0,h=0.,hem=0.,front=None):
        s=self.s
        if w:
            front = 650+FORMATS[w]/2 if front is None else front
            inside = np.minimum(front-s,s-front+FORMATS[w])
            bed = np.where(inside>=0,h+hem*(inside<24.),0.)
        else:
            bed = np.zeros_like(s)
        d = bed-self.gravity
        force = np.zeros_like(s)
        # Maximizare duală cu mulțime activă (tip Lawson–Hanson).
        # Pătrunderea ponderată cu flexibilitatea alege reazemul următor.
        gain = np.sqrt(self.M.diagonal())
        active = np.zeros_like(s,dtype=bool)
        for _ in range(3*len(s)):
            gap=self.M@force-d
            if min(gap)>=-1e-6: break
            active[np.argmin(gap/gain)]=True
            while True:
                idx=np.flatnonzero(active)
                new=solve(self.M[np.ix_(idx,idx)],d[idx],assume_a='pos',check_finite=False)
                if min(new)>=0:
                    force[idx]=new
                    break
                negative=new<0
                sub=idx[negative]
                alpha=force[sub]/(force[sub]-new[negative])
                i=np.argmin(alpha)
                force[idx]+=alpha[i]*(new-force[idx])
                force[sub[i]]=0.; active[sub[i]]=False
        else: raise RuntimeError('Contactul nu a convergat')
        assert min(gap)>-1e-5 and min(force)>-1e-8 and np.max(abs(gap*force))<1e-5
        z=gap+bed
        reaction=force.sum()
        return dict(W=w,h_mm=h,tiv_plus_mm=hem,front_s_mm=front,pas_mm=self.step,E_MPa=self.E,
            rho_kg_m3=self.rho,t_mm=self.t,s_plat_mm=self.flat,h_plat_mm=self.base,arie_mm2=self.area,I_mm4=self.inertia,q_N_mm=self.q,
            delta_liber_mm=self.free[-1]-self.gravity[-1],
            prim_s_mm=s[force>1.e-6][0],reactiune_N=reaction,
            textil_N=force[bed>0].sum(),banda_N=force[bed==0].sum(),
            H_minus50_mm=np.interp(-50,s,z),h650_mm=np.interp(650,s,z),h_varf_mm=z[-1],
            F_radacina_N=self.q*self.L-reaction,
            M_radacina_Nmm=self.q*self.L**2/2-force@(s-ROOT),
            lateral_mm_la_1N=self.L**3/(3*self.E*self.lat)),z,force,bed


def dump(name,rows):
    buf=io.StringIO()
    writer=csv.DictWriter(buf,fieldnames=rows[0],delimiter=';',lineterminator='\n')
    writer.writeheader()
    for row in rows:
        writer.writerow({k:round(float(v),7) if isinstance(v,(float,np.floating)) else v for k,v in row.items()})
    path=OUT/name
    if '--check' in sys.argv:
        # Tolerăm numai zgomot numeric minor în rezolvarea sistemelor liniare.
        data=list(csv.reader(io.StringIO(buf.getvalue()),delimiter=';'))
        prev=list(csv.reader(io.StringIO(path.read_text(encoding='utf-8-sig')),delimiter=';'))
        assert data[0]==prev[0] and len(data)==len(prev)
        for a,b in zip(data[1:],prev[1:]):
            assert len(a)==len(b) and all(x==y or abs(float(x)-float(y))<1e-4 for x,y in zip(a,b)),(a,b)
    else: path.write_bytes(buf.getvalue().encode('utf-8-sig'))


def analyze():
    summary=[]
    for setting in ({},{'E':55000},{'E':83000},{'rho':3000},{'t':2.},{'t':3.},
                    {'flat':10.,'run':2.},{'flat':190.,'run':5.}):
        m=Contact(step=4,**setting)
        summary.append(m.run()[0])
        for w in FORMATS:
            for h,hem in ((3,0),(5,0),(5,3),(8,0),(8,6)):
                summary.append(m.run(w,h,hem)[0])
    dump('contact.csv',summary)
    rows=[]
    for args in ((),(500,5),(700,5),(500,8,6),(700,8,6)):
        cases=[Contact(step=step).run(*args)[0] for step in [8,4,2]]
        rows.extend(cases)
        assert abs(cases[1]['reactiune_N']-cases[2]['reactiune_N'])<.1
    dump('pas.csv',rows)
    rows=[]; m=Contact(step=4)
    for w in FORMATS:
        for fr in range(-350,int(END+FORMATS[w])+1,24):
            d,*_=m.run(w,8,6,fr)
            rows.append(d)
    dump('tiv.csv',rows)
    print('Situații statice:',len(summary),'| Fronturi cu tiv:',len(rows))
    for w in FORMATS:
        print('W',w,'max. pe textil (N, s):',max((float(r['textil_N']),r['front_s_mm']) for r in rows if r['W']==w))
    # Verificare independentă: o forță la vârf, fără greutate, închide exact 1 mm la capăt.
    a=Contact(step=8,rho=0.)
    a.gravity[:]=a.free
    a.gravity[-1]=-1.
    d,z,f,_=a.run()
    assert abs(d['reactiune_N']-3*a.EI/a.L**3)<1.e-10 and abs(z[-1])<1.e-7
    assert d['prim_s_mm']==END and len(f[f>0])==1


if __name__=='__main__': analyze()
