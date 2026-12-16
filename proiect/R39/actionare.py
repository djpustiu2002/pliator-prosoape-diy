"""Control geometric LF39-B. Toate distanțele în mm, unghiurile în radiani."""
from math import pi
from itertools import product

def calc(w, correction, b=36, x0=12.5, offset=367.5, stop=4):
    g=w/3-correction
    template=700-g/2
    ready=template-b
    end=1400-template-stop
    x1,x2=ready-offset,end-offset
    return (ready,end,x1,x2,x2-x1,x1-(x0+110),x0+510-x2,
            x1-30.7-98,544-(x2+30.7))

if __name__=="__main__":
    print('W h c | Xlama0 Xlama1 Xmasa0 Xmasa1 Cursa Rmin Rmax Rghid_min Rghid_max')
    rows=[]
    for w,(h,c) in product((500,700,900,1000),((3,8),(5,10),(8,14))):
        row=calc(w,c)
        rows.append(row)
        print(w,h,c,'|',*(f'{x:.3f}' for x in row))
    print('Minime rezerve nominale',*(round(min(r[i] for r in rows),3) for i in range(5,9)))
    assert all(min(r[5:])>0 for r in rows)
    # Verificarea separată a geometriei de referință fără corecție de grosime
    print('W1000 c0',*(round(x,3) for x in calc(1000,0)))
    for x0 in (37.5,12.5,2.5):
        cases=[calc(w,c,x0=x0) for w,c in product((500,700,900,1000),(8,10,14))]
        print('X0',x0,'min',round(min(r[5] for r in cases),3),round(min(r[6] for r in cases),3))
    print('F ideala 0,5 MPa [N]',round(.5*pi*25**2/4,2))
