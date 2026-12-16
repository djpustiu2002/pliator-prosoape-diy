"""Combined gravity estimate across a 357 mm wing and along the main support."""
E,G,L=210000.,80000.,2060.
A=20*60-16*56
I=(20*60**3-16*56**3)/12
J=4*(18*58)**2/((2*18+2*58)/2)
for t in (2.5,3):
    q=9.81*(t*7.85e-6+0.6e-6)
    qa=q*377
    qb=A*9.81*7.85e-6
    W=q*357**4/(8*E*t**3/12)
    B=5*(qa+qb)*L**4/(384*E*I)
    C=qa*(377/2-10)*L**2/(8*G*J)*(377-10)
    print(t,'mm',W,B,C,'gap',5.5-W-B-C,'kg',(qa+qb)*L/9.81)
