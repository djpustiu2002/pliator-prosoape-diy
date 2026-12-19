"""Comparație după ID, nu după ordinea internă OCCT. Test separat al fălcilor pe ramurile drepte."""
from ansamblu import *
from collections import Counter
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
if not __debug__:raise RuntimeError('Fără -O')
read=lambda f:json.loads((D/f).read_text())
X={};B={};O={};report={};belt='LFM_I2_Curea_160';pairs=read('Interfete.json')['reglaj']['excluderi_curea'];assert len(pairs)==6
def common(a,c):
    op=BRepAlgoAPI_Common(a.wrapped,c.wrapped);assert op.IsDone()
    m=GProp_GProps();BRepGProp.VolumeProperties_s(op.Shape(),m,True);return abs(m.Mass())
for w in (500,700):
    x=X[w]=read(f'Export{w}.json');f=src(w)['LF'].with_suffix('.step')
    assert x['sha256']==sha(file(w))==(D/f'Static{w}.sha256').read_text().strip() and x['module']['LF']['sha256']==sha(f)
    j=read(f'Static{w}.json');a=B[w]={k['label']:k['bboxMinMm']+k['bboxMaxMm'] for k in j['bodies']};assert len(a)==1065
    g=O[w]={q.label:q for q in b.import_step(f).children};assert len(g)==177
    contacts=sorted(q['partB'] if q['partA']==belt else q['partA'] for q in j['contacts'] if belt in (q['partA'],q['partB']))
    assert set(contacts)=={'LFM_I2_Roata_'+str(x) for x in (525,875)}|{f'LFM_I2_{s}_Falca_{u}' for s in 'SD' for u in ['dintata','spate']}
    checks={}
    for n,k,txt in pairs:
        assert k==belt
        v=common(g[k],g[n]);d=g[k].distance_to(g[n]);assert v<.0001,(n,v)
        if 'Falca' in n:assert d<1e-5
        else:assert d>1
        checks[n]=dict(mm3=round(v,7),joc_mm=round(d,6))
    report[w]=dict(sha_step=x['sha256'],contacte_curea=contacts,perechi_directe=checks)
assert B[500].keys()==B[700].keys()
common_modules=[m for m,v in X[500]['module'].items() if v==X[700]['module'][m]];assert set(common_modules)=={'E','Cadru','AB','DUO','C','F1'}
changed=[];parts={r['id']:r['modul'] for r in readrows(D/'BOM700.csv')}
for k,u in B[700].items():
    v=B[500][k];dx=[round(i-j,4) for i,j in zip(v,u)]
    if not any(dx):continue
    assert parts[k]=='LF';kind='altă anvelopă LF'
    for group,sign in [('S',1),('D',-1)]:
        if k.startswith('LFM_I2_'+group+'_'):
            kind='translație '+group;assert max(abs(x-(sign*100/3 if i in (0,3) else 0)) for i,x in enumerate(dx))<.0011
    changed.append(dict(id=k,modul=parts[k],tip=kind,**dict(zip(['dXmin','dYmin','dZmin','dXmax','dYmax','dZmax'],dx))))
counts=Counter(r['tip'] for r in changed);assert sorted(counts.values())==[5,37,37];table(D/'Diferente.csv',changed)
# Deplasare pe primitivă și profil poligonal conform I1/LFM/lfm.py, clamp și toothway.
# Testul se limitează la segmentele drepte: faza este definită de șablonul stâng, nu de o curea imobilă.
max_e=0;rm=1e6;opp=1e6;ax=1e6
for i in range(201):
    d=i/6;phase=(700-700/6+25+d-605)%5
    for side,sign in [('S',1),('D',-1)]:
        n='LFM_I2_'+side+'_Falca_dintata';a=B[700][n];cx=(a[0]+a[3])/2+sign*d
        rm=min(rm,a[0]+sign*d-543,857-a[3]-sign*d)
        opp=min(opp,(a[1]-410 if side=='S' else 410-a[4])+15.3416-1.85)
        for j in range(-6,7):
            t=(cx-525 if side=='S' else 875-cx)+5*j
            max_e=max(max_e,abs((t-phase+2.5)%5-2.5));assert 0<t<350
        for k in [0,2]:
            nm=f'LFM_I2_{side}_Faza_{k}';a=B[700][nm];ax=min(ax,15.3416-1.85-abs((a[1]+a[4])/2-410)-2)
assert max_e<.001 and rm>31 and ax>1.79 and opp>18
report.update(module_identice=common_modules,variatii_AABB=counts,pas_mm=5,pozitii=201,unghi_roti_final_grade=-120,locasuri_pe_falca=13,eroare_faza_max_mm=round(max_e,6),distanta_min_X_falca_flansa=round(rm,4),distanta_min_Y_falca_ramura_opusa=round(opp,4),rezerva_Y_tija_M4_dinte=round(ax,4),limita='Faza geometrică pe drepte. Nu simulează intrarea pe roată, deformarea, jocul reductorului sau profilul OEM.')
(D/'Formate.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n');print(counts,rm,ax,opp,max_e)
