"""R36. Two continuous side belts. Signed-radius tangents, Y/Z and X section budgets."""
from pathlib import Path
import math as m
import json
from verifica_lf import LF_A,LF_B,FORMATS,main as update_lf

HERE=Path(__file__).parent
ANGLE=m.atan2(LF_B[1]-LF_A[1],LF_B[0]-LF_A[0])
def y(v):
    return (v-LF_A[0])/m.cos(ANGLE)

def distance(p,a,b):
    v=[b[i]-a[i] for i in range(2)]
    t=max(0,min(1,sum((p[i]-a[i])*v[i] for i in range(2))/sum(u*u for u in v)))
    return m.dist(p,[a[i]+t*v[i] for i in range(2)])

def loop(t):
    c=[(0,0),(y(-340),111.5),(y(1878)+t,111.5),(y(-320),78.3)]
    r=[29.7,15.7,15.7,-15.7]
    straight=[]
    theta=[]
    for i,j in [(0,1),(1,2),(2,3),(3,0)]:
        d=m.dist(c[i],c[j])
        straight.append(m.sqrt(d*d-(r[i]-r[j])**2))
        theta.append(m.atan2(c[j][1]-c[i][1],c[j][0]-c[i][0])+m.asin((r[j]-r[i])/d))
    arcs=[((theta[i-1]-theta[i])*m.copysign(1,r[i]))%m.tau for i in range(4)]
    length=sum(straight)+sum(a*abs(b) for a,b in zip(arcs,r))
    beta=m.atan2(97.3,y(2040)-y(1878))
    # LF-20 is now at the outlet. Both its lower face and the rounded drum are tested.
    underside=[(y(u),29+(y(2040)-y(u))*m.tan(beta)-2/m.cos(beta)) for u in (1902,2040)]
    gap=distance(c[2],*underside)-16.4
    assert gap>3 and abs(arcs[0]+arcs[1]+arcs[2]-arcs[3]-m.tau)<1e-8
    # From the tangent at the main drum (common entry station) to the top of A.
    excess=straight[0]+(r[1]-r[0])*theta[0]-c[1][0]
    return dict(reglaj_mm=t,axe_YZ_local_mm=c,lungime_geometrica_neutra_mm=length,
                segmente_drepte_mm=straight,infasurari_grade=list(map(m.degrees,arcs)),
                panta_fata_de_centru_grade=m.degrees(theta[0]),panta_absoluta_grade=m.degrees(theta[0]+ANGLE),
                diferenta_coale_tangente_mm=c[1][0]*(1/m.cos(theta[0])-1),
                diferenta_avans_arce_incluse_mm=excess,joc_LF20_banda_mm=gap)

def shoulder(w,l,offset,yaw):
    # Project both transverse hems. Fixed fold line, no side slip or textile stretch.
    a=m.radians(yaw)
    half=w/2*m.cos(a)
    shifts=[offset+u*l/2*m.sin(a) for u in (-1,1)]
    f=700-w/6
    direct=m.hypot(f-502,127.9-30.4)
    via=m.hypot(f-512,126.3-30.4)+m.hypot(10,1.6)
    result=[]
    for side in (-1,1):
        reach=half+min(side*d for d in shifts)
        margin=reach-w/6
        result.append(dict(aripă_proiecție_mm=min(404,max(0,reach-188)),
            bandă_proiecție_mm=min(100,max(0,reach-198)),
            rezervă_directă_semnată_mm=margin-direct,rezervă_peste_aripă_semnată_mm=margin-via,
            bandă_direct_mm=min(100,max(0,margin-direct)),
            bandă_peste_aripă_mm=min(100,max(0,margin-via))))
    return dict(W=w,L=l,abatere_mm=offset,oblic_grade=yaw,
                decalaje_la_tivuri_mm=shifts,stânga_dreapta_minime_la_tivuri=result)

def check():
    update_lf()
    def at_lf05(z):
        return (-16*m.cos(ANGLE)+(z-LF_A[1])*m.sin(ANGLE),
                (z-LF_A[1])*m.cos(ANGLE)+16*m.sin(ANGLE))
    bridge=[at_lf05(927.45),(0,36.75-1.35),(y(-527),29-1.35)]
    bridge_gap=min(distance((0,0),e,f) for e,f in zip(bridge,bridge[1:]))-30.65
    a=at_lf05(928.8)
    bend=m.atan2(36.75-a[1],-a[0])+m.atan2(36.75-29,y(-527))
    bd=2*4.05*m.tan(bend/2)-(2.7+.42*1.35)*bend
    cases=[shoulder(w,l,d,k) for w,l in FORMATS for d in (-20,0,20) for k in (-1,0,1)]
    loops=[loop(t) for t in (-3,0,3)]
    assert bridge_gap>1.5 and all(loops[i]["lungime_geometrica_neutra_mm"]<loops[i+1]["lungime_geometrica_neutra_mm"] for i in (0,1))
    out=dict(revizie="R36",axa_primara_YZ=LF_A,buclă_continuă=loops,
        X_benzi_mm=[[402,502],[898,998]],X_aripi_mm=[[108,512],[888,1292]],
        role_pe_parte=3,rola_D_L_mm=[30,128],rulment_gabarit_mm=[15,24,5],
        Z_local_mm=dict(tur=127.9,aripă=126.3,retur_intrados_min=93.3,LF25_intrados=91.2,lamă_dreaptă_extrados=88),
        joc_LF25_lamă_dreaptă_mm=3.2,joc_LF22_anvelopa_fulie_mm=bridge_gap,
        LF22_rotație_grade=m.degrees(bend),LF22_axa_indoire_mm=m.dist(a,(0,36.75))-bd/2,
        LF18_inclinari_grade=[m.degrees(m.atan2(97.3,y(-340)-y(-527))),m.degrees(m.atan2(97.3,y(2040)-y(1878)))],
        cazuri=cases,limite="În plan, minime la tivurile unui dreptunghi rotit, pe laturi. În secțiune, prosop inextensibil de la linia de pliu Z30,4 la banda X502 Z127,9, direct sau via X512 Z126,3. Valoare negativă = deficit. Contactul real depinde de tiv, presiune, șablon, frecare, deformări și migrare laterală. Fără validare pe material.")
    (HERE/'Audit_rampe_R36.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n','utf8')
    print(loops,{k:v for k,v in out.items() if isinstance(v,float)},out["LF18_inclinari_grade"])
    for case in cases:
        if case["abatere_mm"]>=0 and case["oblic_grade"]>=0:
            print(case["W"],case["abatere_mm"],case["oblic_grade"],*[round(v,2)for v in case["stânga_dreapta_minime_la_tivuri"][0].values()])
if __name__=='__main__':check()

