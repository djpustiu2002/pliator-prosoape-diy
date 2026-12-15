"""LF38 | supraveghere offline, fără ieșiri hardware. Coordonate locale în mm."""
from geometrie import S,save,D
import math as m
import itertools,json
def gate(w,edges,u,setup,zero,clear,align=True):
    """edges = pairs of left/right measured X (minus 700), support over full length."""
    if w not in S or not align or not setup or not zero or not clear or len(edges)<2:return 'BLOCAT'
    if not m.isfinite(u) or u<0:return 'DATE'
    worst=0
    for a,b in edges:
        if not m.isfinite(a+b) or a>=b:return 'DATE'
        worst=max(worst,abs(a+w/2),abs(b-w/2))
    return 'ELIGIBIL_GEOMETRIC' if worst+u<=3 else 'REALINIERE'
def controls():
    runs=[]
    for w,L in S.items():
        for dw,off,yaw in itertools.product((-5,0,5),range(-20,21,2),(-1,-.5,0,.5,1)):
            a=m.radians(yaw);half=(w+dw)*m.cos(a)/2
            d=[off+k*(L+5)*m.sin(a)/2 for k in (-1,1)]
            err=abs(half-w/2)+max(map(abs,d))
            result=gate(w,[(x-half,x+half) for x in d],.5,True,True,True)
            assert (result=='ELIGIBIL_GEOMETRIC')==(err+.5<=3+1e-10)
            runs.append(dict(W=w,dW=dw,dx=off,yaw=yaw,eroare=err,cu_incertitudine=err+.5,decizie=result,
                             corectie_X_fata=-d[0],corectie_X_spate=-d[1],dupa_centrare_ideala=abs(dw)/2+.5))
    assert gate(500,[],.5,True,True,True)=='BLOCAT'
    for i in range(4):
        state=[True]*4;state[i]=False
        assert gate(500,[(-250,250)]*2,.5,*state)=='BLOCAT'
    assert gate(500,[(float('nan'),0)]*2,.5,True,True,True)=='DATE'
    assert gate(500,[(-250,250)]*2,.5,True,True,True)=='ELIGIBIL_GEOMETRIC'
    save('Reperare.csv',runs)
    return sum(x['decizie']=='REALINIERE' for x in runs),len(runs)
def rigid():
    q=7850*9.81e-9
    f=lambda L,t:q*t*L**4/(8*210000*t**3/12)
    model={'aripa_T3_sageata':f(387,3),'lama_T2_5_sageata':f(357,2.5),
        'joc_ghidaj_lama_D_fara_deflectie_lama':2-f(387,3),
        'joc_lama_S_1000_h8_fara_deformare_sablon_aditionala':2.30802-f(357,2.5),
        'forta_banda_C_0_4_pct':5.5*152*.4,'forta_banda_L_0_4_pct':5.5*25*.4,
        'T_total':2*5.5*(152+25)*.4,
        'Rmax_benzi_doua_ramuri':4*5.5*(152+25)*.4,
        'rezistenta_aripa_mu_0_30':110*m.expm1(.30*m.radians(13.63764+4.90151))}
    (D/'Rigiditate.json').write_text(json.dumps(model,indent=2)+'\n','utf8')
    return model
if __name__=='__main__':print(controls(),rigid())
