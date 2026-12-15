from pathlib import Path
import math as m,csv,json
from geometrie import D,S,save,cos,belts
def read(n):return json.loads((D/n).read_text('utf8'))
def readcsv(n):
    with (D/n).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter=';'))
def contact(w,adj,side,phase,loss,raise_mm=0):
    f=700-w/6+adj/2
    a=f-(537 if w==500 else 504)
    b=40 if w==500 else 32
    z=31.1 if side=='S' else 39.6
    pt=[(0,0)]
    if phase=='nas' and b-2<a:pt.append((b-2,43.1+raise_mm))
    if phase=='activ' and b<a:pt.append((b,z))
    pt.extend([(a,48.6),(a+4+loss,50)])
    p=[]
    for x,y in pt:
        while len(p)>1:
            xa,ya=p[-2];xb,yb=p[-1]
            if (yb-ya)*(x-xb)>(y-yb)*(xb-xa):break
            p.pop()
        p.append((x,y))
    return sum(map(m.dist,p,p[1:])),m.degrees(m.atan2(p[1][1],p[1][0]))
def main():
    rows=[];presets=[];sections=[];frames={};res=[];cases=[]
    for w,L in S.items():
        raw=read(f'Textil{w}.json')+read(f'Control{w}.json')
        frames.update(read(f'Cadre{w}.json'))
        fine=read(f'Rafinat{w}.json') if w in (900,1000) else []
        for r in raw+fine:
            # Heuristic numerical quality flags, not product acceptance.
            flag='instabil' if r['eroare_lungime_pct']>5 or r['eroare_locala_pct']>20 or r['penetratie']>.5 else 'evaluabil'
            rows.append(dict(**r,calcul=flag,rafinat=r in fine,tiv_10mm=flag=='evaluabil' and abs(r['deficit'])<=10))
        for t,adj in [(0,0),(3,8),(5,10),(8,14)]:
            f=700-w/6+adj/2; wing=537 if w==500 else 504
            b=40 if w==500 else 32
            xb=f-b
            xend=1400-f-4
            xg=xb+2
            q=xg-wing
            slot=min(-44-q+123, -37-(-44-q),-60-q+123,-37-(-60-q))
            # The leading edge starts on a continuous ideal incoming sheet.
            # At Y -378, from the sheet entry slope, compare a taut chord to guide top.
            dy=187/cos
            alpha=m.atan2(30,dy)+m.asin(20/m.hypot(dy,30))
            zWing=29+m.tan(alpha)*149/cos
            gap=30.4+(zWing-30.4)*min(1,(b-2)/(f-wing))-36
            zone=[]
            for side in 'SD':
                for phase in ('nas','activ'):
                    l0,an=contact(w,adj,side,phase,0)
                    l1,_=contact(w,adj,side,phase,3)
                    zone.append(dict(W=w,h=t,g=w/3-adj,faza=phase,latura=side,unghi=an,drum=l0,drum_extrem=l1))
            sections.extend(zone)
            assert slot>0 and gap>0
            d1=max(i['drum_extrem'] for i in zone)
            d0=max(i['drum'] for i in zone)
            for x in inputs[w]:
                theta=m.radians(float(x['yaw']));dw=int(x['dW']);dl=int(x['dL'])
                free=(w+dw)/2*m.cos(theta)-(L+dl)/2*abs(m.sin(theta))-abs(int(x['dx']))-(700-f)
                cases.append(dict(W=w,h=t,dW=dw,dL=dl,dx=x['dx'],yaw=x['yaw'],ramas=free-d0,
                                  cu_abateri=free-d1-3,rezerva_dupa_banda=free-d1-3-25))
            selected=[i for i in cases if i['W']==w and i['h']==t]
            Zmin=770-5-((L+5)*m.cos(m.radians(1))+(w+5)*m.sin(m.radians(1)))/2
            u=max(0,(Zmin+358)/cos/1809.272933)
            top=max(30.4+t,30.4+14.6*(1-u)**3*(1+3*u))+4
            subset=[r for r in rows if r['W']==w and r['h']==t and r['adjust']==adj and r['preset'] and r['mu']==.2 and (r['dt']==.002 or r['rafinat']) and r['calcul']=='evaluabil' and abs(r['delta'])<=3]
            nominal=sorted([r for r in subset if r['delta']==0],key=lambda r:r['latura'],reverse=True)
            if t:assert len(nominal)==2 and len(subset)==6
            presets.append(dict(W=w,h=t,corectie=adj,g=w/3-adj,sablon_X=f,consola_X=max(0,542-f),ghidaj_X=xg,
                rezerva_fanta=slot,dist_intrare_tiv=gap,lama_start_X=xb,lama_stop_X=xend,cursa=xend-xb,
                unghi_min=min(i['unghi'] for i in zone),unghi_max=max(i['unghi'] for i in zone),
                rezerva_dupa_banda=min(i['rezerva_dupa_banda'] for i in selected),Z_S=59-top-t,Z_D=67.5-top-2*t,
                joc_Y_ghidaj=Zmin+256,
                eroare_S=nominal[0]['deficit'] if t else '',eroare_D=nominal[1]['deficit'] if t else '',
                max_abs_la_3=max(abs(r['deficit']) for r in subset) if subset else ''))
    for w in S:
        for i in 'SD':
            rr=[r for r in rows if r['W']==w and r['latura']==i and r['adjust']==10 and r['mu']==.2 and r['preset'] and r['delta']==0]
            assert len(rr)==2
            res.append(dict(W=w,latura=i,pas2ms=rr[0]['deficit'],pas1ms=rr[1]['deficit'],
                diferenta=abs(rr[0]['deficit']-rr[1]['deficit'])))
    options=[]
    for shim in [2.5,2,1.5]:
        dh=2.5-shim
        for p in presets:
            w=p['W'];adj=p['corectie'];L=S[w]
            d=max(contact(w,adj,s,ph,3,dh)[0] for s in 'SD' for ph in ('nas','activ'))
            free=((w-5)*m.cos(m.radians(1))-(L+5)*m.sin(m.radians(1)))/2-20-p['g']/2
            options.append(dict(W=w,h=p['h'],cala=shim,ghidaj_lama_D=2+dh,
                dupa_sageata_aripii=2+dh-1.37092,rezerva_dupa_banda=free-d-3-25,sub_tiv=p['dist_intrare_tiv']-dh))
    save('Cale.csv',options)
    save('Retete.csv',presets);save('Tolerante_complete.csv',cases);save('Contact.csv',sections)
    save('Simulari.csv',rows);save('Convergenta.csv',res)
    limits=[r for r in rows if r['calcul']!='evaluabil']
    stats={'rulari':len(rows),'refacute':sum(r['rafinat'] for r in rows),'instabile':len(limits),'cazuri_geometrice':len(cases),
        'min_dupa_banda':min(r['rezerva_dupa_banda'] for r in presets),
        'min_intrare_tiv':min(r['dist_intrare_tiv'] for r in presets),
        'efect_pas_max_H5':max(r['diferenta'] for r in res),
        'centru':max(abs(r['deficit']) for r in rows if r['preset'] and r['adjust'] and r['mu']==.2 and not r['delta'] and r['calcul']=='evaluabil'),
        'dupa_centrare':max(r['max_abs_la_3'] for r in presets if r['h'])}
    (D/'Indicatori.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False)+'\n','utf8')
    print(stats)
    assert all(r['calcul']=='evaluabil' for r in rows if r['rafinat'])
    assert len(limits)==sum(r['rafinat'] for r in rows)
    checks=read('Textil.json')
    for rec in checks:
        assert rec in [dict((k,x[k]) for k in rec) for x in rows]
    assert stats['min_dupa_banda']>0 and stats['dupa_centrare']<10
    assert min(x['Z_S'] for x in presets)>0 and min(x['Z_D'] for x in presets)>0
    if (D/'player.tpl').exists():
        data=dict(frames=frames,settings={r['W']:r for r in presets if r['h']==5})
        (D/'Simulare_LF38.html').write_text((D/'player.tpl').read_text('utf8').replace('/*DATA*/',json.dumps(data,ensure_ascii=False,separators=(',',':'))),'utf8')
if __name__=='__main__':
    grid=readcsv('Tolerante.csv')
    inputs={w:[x for x in grid if int(x['W'])==w] for w in S}
    main()
