"""AB K36R — tangențe în YZ. Toate dimensiunile în mm, unghiuri interne în radiani."""
from math import *
LANE={'A':[350,404,458,*range(538,863,54),942,996,1050],'B':list(range(484,917,54))}
MOTOR={'A':1,'B':2}; TEND={'A':4,'B':3}; SERVICE={'A':38,'B':12}
COMB={'A':[685,1370,2015],'B':[3035]}
W,T,R=51.,1.5,30.
def parcours(k,dz=0):
    # Ordinea de descriere: motor sus -> intrare F1 -> ieșire F1 -> contra -> întinzător.
    a=k=='A';s=1 if a else -1;out,f,u,h,t=(95.,2761.5,207.,825.,2608.5) if a else (3595.,2858.5,3479.,808.,2924.5)
    chain=[1,2,3,5,4] if a else [2,1,4,5,3]
    ctr=[(out,918.5),(f,918.5),(f,735.),(t,h-2*R-T),(u,h+dz)]
    r=[(1 if n!=5 else -1)*(R+T/2) for n in chain]
    angle=[];span=[]
    for i,(y,z) in enumerate(ctr):
        j=(i+1)%5;Y,Z=ctr[j];d=hypot(Y-y,Z-z);dr=r[i]-r[j]
        angle.append(atan2(Z-z,Y-y)-s*asin(dr/d)+s*pi/2);span.append(sqrt(d*d-dr*dr))
    seg=[];L=0.
    for i,n in enumerate(chain):
        sign=1 if n!=5 else -1; turn=-s*sign;start=angle[i-1]+(pi if n==5 else 0)
        da=turn*((turn*(angle[i]-angle[i-1]))%(2*pi))
        assert 0<abs(da)<pi
        y,z=ctr[i];arc=abs(da*r[i]);L+=arc+span[i]
        seg.append(dict(T=n,Y=y,Z=z,R=R,contra=n==5,alpha=start,delta=da,wrap_deg=degrees(abs(da)),arc_mm=arc,tangent_mm=span[i],omega_X_par_v_sup=(-sign/(R+T/2))))
    return dict(L_mm=L,segments=seg,level=h-R-T/2)
if __name__=='__main__':
    for k in 'AB':
        for t in [-3,0,3,SERVICE[k]]:
            p=parcours(k,t);print(k,t,p['L_mm'],p['L_mm']-parcours(k)['L_mm'],[round(c['wrap_deg'],3) for c in p['segments']]);
