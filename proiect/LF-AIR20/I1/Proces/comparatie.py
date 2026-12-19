"""DUO: aceeași bară la două lungimi. Comparație de modele, fără setări reale."""
import sys
from math import exp, sin, cos, radians
from itertools import product
from sectiune import LF, REG
sys.path.insert(0,str(LF/'aer'))
import calcul_aer as gas


def wing(rates, n, length, window, pause, tau, steps):
    dt = .001/steps
    # Aproximăm întârzierile de debit, NU identificăm o valvă comercială.
    k = 1 if tau==0 else 1-exp(-1000*dt/tau)
    pressure = gas.ATM
    vol = length/1000*gas.area(17)+gas.PIPE_L*gas.area(gas.PIPE_ID)
    entry = jets = vent = state = 0.
    for i in range((window+pause)*steps):
        ms = i//steps
        state += k*(int(ms<window and ms%60<40)-state)
        qin,qout = rates(pressure)
        m1 = qin*state*dt
        m2 = qout*(1-state)*dt
        m3 = gas.gas(pressure,gas.ATM,n*gas.CD*gas.area(1.5))*dt
        if m2+m3:
            frac = min(1,((pressure-gas.ATM)*vol/(gas.R*gas.T)+m1)/(m2+m3))
            m2 *= frac
            m3 *= frac
        pressure += gas.R*gas.T/vol*(m1-m2-m3)
        entry += m1
        jets += m3
        vent += m2
    residual = (pressure-gas.ATM)*vol/(gas.R*gas.T)
    assert abs(entry-jets-vent-residual)<1e-9
    return gas.free(entry),gas.free(jets),gas.free(residual)


def duo():
    rates=gas.paths(13)
    for w,n,l,half_span in [(500,32,1580,740),(700,32,1580,740),(500,22,1080,490)]:
        length=REG[w][0]
        def covered(dx,dy,angle,sign):
            a = radians(angle)
            x = sign*(202 if n==32 else 160)-dx
            ys = [half_span*(2*i/(n-1)-1)-dy for i in range(n)]
            return sum(abs(x*cos(a)+y*sin(a))<=w/2 and abs(y*cos(a)-x*sin(a))<=length/2 for y in ys)
        counts=[covered(*q) for q in product((-20,0,20),(-10,0,10),(-1,0,1),(-1,1))]
        mid = covered(0,0,0,1)
        for tau in (0,10,20):
            def pair(steps):
                left=wing(rates,n,l,160,150,tau,steps)
                right=wing(rates,n,l,220,80,tau,steps)
                return tuple(a+b for a,b in zip(left,right))
            loaded,jet,residue = pair(20)
            error = abs(loaded-pair(10)[0])/loaded
            assert error<.005
            yield dict(W=w,tip='DUO' if n==32 else 'scurta_comparatie',n=n,lungime=l,
                       tau_ms=tau,axe_acoperite_centrat=mid,minim=min(counts),maxim=max(counts),
                       aport_L20=loaded,prin_duze_L20=jet,reziduu_L20=residue,
                       jet_proiectat_centrat_L20=jet*mid/n,eroare_pas_pct=error*100)
