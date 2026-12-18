"""Parametri de studiu pentru transport comun LF–19. Niciun I/O real."""
from dataclasses import dataclass, replace, fields
from math import isfinite, radians, sin, hypot
from geometrie import save
from control.secventa import Timpi
from compact import F,belt
LIMIT=belt(380)[0]['segment_coborare']

@dataclass(frozen=True)
class Program:
    w:int
    length:int
    velocity:float=200.  # mm/s
    decel:float=800.     # mm/s²
    latency_ms:float=40.
    sensor_y:float=-700.
    center_y:float=650.
    center_offset:float=0.
    fold_offset:float=0.   # positive if front advances further
    beam_y:float=1713.
    witness_limit:float=260.
    gain_a:float=1.
    gain_b:float=1.
    velocity_tol:float=2.
    travel_tol:float=1.
    jets:Timpi=Timpi()
    def __post_init__(self):
        if not isinstance(self.jets,Timpi) or any(type(getattr(self,f.name)) not in (int,float) or
                not isfinite(getattr(self,f.name)) for f in fields(self) if f.name!='jets'):
            raise ValueError('Tip sau valoare')
        if (self.w,self.length) not in ((500,900),(700,1400),(700,1800),(900,1800)):
            raise ValueError('Format')
        if min(self.velocity,self.decel,self.gain_a,self.gain_b,self.travel_tol,self.velocity_tol)<=0 or self.latency_ms<0:
            raise ValueError('Viteze / accelerații')
        if not (abs(self.center_offset)<=10 and abs(self.fold_offset)<=15 and
                0.97<=self.gain_a<=1.03 and 0.97<=self.gain_b<=1.03):
            raise ValueError('În afara domeniului simulat')
        if self.center_y!=650 or self.beam_y!=1713 or self.sensor_y!=-700:
            raise ValueError('Reverifică mecanica la mutarea unui reper fix')
        if self.brake_lf<self.length+5 or self.brake_f1<=0:
            raise ValueError('Nu se poate măsura coada înainte de frânare')
        if not self.witness_limit+self.stop_distance<LIMIT or self.witness_limit<=0:
            raise ValueError('Lipsește distanța de oprire de proces')
    @property
    def stop_distance(self):
        v=self.velocity
        return v*self.latency_ms*.001+v*v/(2*self.decel)
    @property
    def brake_lf(self):
        # R17 projected + inclined feed + LF. Ignore local roller wrap until calibrated.
        slope=(922.897983-898.71221)/(2161.289442+545)
        a=(-625-self.sensor_y)*hypot(1,38.5/355)
        b=(self.center_y+545+self.length/2+self.center_offset)*hypot(1,slope)
        return a+80+b-self.stop_distance
    @property
    def knife_y(self):
        return F.blade_position({500:-12,700:0,900:8}[self.w],0)[0]-380
    @property
    def brake_f1(self):
        return self.knife_y-self.center_y-self.center_offset+self.fold_offset-self.stop_distance
    def release(self,slip):
        if not 0<=slip<1:raise ValueError('Verifică imobilizarea')
        lag=10+2.5+self.w/2*sin(radians(1))+15
        tail=self.knife_y-self.length/2+self.fold_offset-lag
        return max(0,self.beam_y-tail)/(1-slip)
    def drift(self,ka,kb,d):
        # factors k measured with the textile loaded. No correction of random slip.
        return abs(ka*self.gain_a-kb*self.gain_b)*d

def run():
    data=[]
    for w,l in [(500,900),(700,1400),(700,1800),(900,1800)]:
        for v in (120,160,200):
            for correction in (-15,0,15):
                for slip in (0,.05,.1,.2,.4):
                    p=Program(w,l,velocity=v,fold_offset=correction)
                    d=p.release(slip)
                    data.append(dict(W=w,L=l,v=v,corectie_F1=correction,slip=slip,Y_senzor=p.sensor_y,Y_lama=p.knife_y,anticipare=p.stop_distance,
                        prag_LF_de_la_intrare=p.brake_lf,prag_F1_de_la_restart=p.brake_f1,drum_martor=d,
                        rezerva_martor=p.witness_limit-d,rezerva_oprire=LIMIT-p.witness_limit-p.stop_distance,
                        decalaj_din_alunecare=d*slip,trece_martor=d<=p.witness_limit))
    save('Reglaje_compact',data)
    assert len(data)==180 and all(r['rezerva_oprire']>0 for r in data)
    p=Program(900,1800)
    assert [round(Program(w,l).knife_y,1) for w,l in [(500,900),(700,1400),(900,1800)]]==[2446.8,2452.8,2456.8]
    assert abs(p.stop_distance-33)<1.e-6 and p.release(.1)<p.witness_limit<p.release(.4)
    q=replace(p,gain_a=1/.99)
    assert p.drift(.99,1.,260)>p.travel_tol and q.drift(.99,1.,260)<1e-6
    bad=[dict(velocity=300),dict(fold_offset=16),dict(gain_b=.9),dict(velocity=float('nan')),
         dict(decel=0),dict(witness_limit=295),dict(center_offset=-11),dict(w=1000),dict(sensor_y=0)]
    for patch in bad:
        try:replace(p,**patch)
        except ValueError:continue
        raise AssertionError(patch)
    print('OK 180 scenarii, 9 refuzuri, corectie viteza repetabila')
if __name__=='__main__':run()
