"""R35. Nominal rigid section check of the powered shoulders, mm."""
from pathlib import Path
import math as m
import json
from verifica_lf import LF_A,LF_B,FORMATS,main as update_lf

HERE=Path(__file__).parent

def distance(p,a,b):
    v=[b[i]-a[i] for i in range(2)]
    t=max(0,min(1,sum((p[i]-a[i])*v[i] for i in range(2))/sum(u*u for u in v)))
    return m.dist(p,[a[i]+t*v[i] for i in range(2)])

def check():
    update_lf()
    angle=m.atan2(LF_B[1]-LF_A[1],LF_B[0]-LF_A[0])
    y=lambda v:(v-LF_A[0])/m.cos(angle)
    c=(y(-375),37)
    d=m.hypot(*c)
    r1,r2=29.7,32.7
    a=m.asin((r2-r1)/d)
    theta=m.atan2(c[1],c[0])+a
    length=2*m.sqrt(d*d-(r2-r1)**2)+m.pi*(r1+r2)+2*a*(r2-r1)
    # Calculate clearances to both the rotating nose and the outboard transmission.
    bridge=[(y(-558.75),30.201-1.35),(y(-545),34-1.35),(y(-527),29-1.35)]
    bridge_gap=min(distance((0,0),e,f) for e,f in zip(bridge,bridge[1:]))-30.65
    beta=m.atan2(93.5-64.75,y(-286)-y(-352))
    top=[(y(-352),64.75),(y(-286),93.5)]
    gap=distance(c,*[(u,v-2/m.cos(beta)) for u,v in top])-33.4
    first=m.degrees(m.atan2(34-30.201,y(-545)-y(-558.75)))
    second=m.degrees(m.atan2(34-29,y(-527)-y(-545)))
    bend=m.radians(first+second)
    bd=2*4.05*m.tan(bend/2)-(2.7+.42*1.35)*bend
    cases=[]
    for w,l in FORMATS:
        for error in (-20,0,20):
            xa,xb=700+error-w/2,700+error+w/2
            def span(b):
                return max(0,min(b+100,xb)-max(b,xa))
            margins=[span(x) for x in (390,910)]
            cases.append(dict(W=w,L=l,abatere_mm=error,sprijin_stanga_dreapta_mm=margins,pliuri_transversale=1 if w==500 else 2))
            assert min(margins)>=20
    assert min(bridge_gap,gap)>.6,(bridge_gap,gap)
    # Project the two tangent runs on Y. A common drive synchronizes belt speed, not the projected displacement.
    out=dict(axa_primara_YZ=LF_A,axa_rampa_YZ_local=c,interax_mm=d,lungime_geometrica_neutra_mm=length,
        panta_fata_de_centru_grade=m.degrees(theta),panta_absoluta_grade=m.degrees(theta+angle),
        diferenta_teoretica_avans_oriz_mm=y(-375)*(1/m.cos(theta)-1),
        joc_LF20_banda_mm=gap,coborare_coroana_la_LF20_mm=37+33.4-64.75,
        inclinare_LF20_grade=m.degrees(beta),joc_LF22_anvelopa_fulie_mm=bridge_gap,
        LF22_rotație_grade=first+second,LF22_axa_indoire_mm=m.dist(*bridge[:2])-bd/2,
        LF18_inclinari_grade=[m.degrees(m.atan2(64.5,y(-286)-y(-527))),m.degrees(m.atan2(64.5,y(2040)-y(1858)))],
        cazuri=cases,limite="Șablon rigid și prosop centrat sau deplasat lateral. Nu modelează frecarea, deformarea tivului, rigiditatea tablei sau aderența.")
    (HERE/'Audit_rampe_R35.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n','utf8')
    print({k:round(v,3) for k,v in out.items() if isinstance(v,float)})
if __name__=='__main__':check()
