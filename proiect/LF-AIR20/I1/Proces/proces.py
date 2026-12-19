"""C380-I1 / analiză offline, fără I/O industrial. Vezi README.md."""
import argparse
import csv
import json
import io
import numpy as np
from shapely.affinity import translate
from sectiune import HERE, REG, read_machine, angle_grid, lips, bridge, fit, U
from predare import local_nip, handoff, test_envelope
from capacitate import skew, timing, split, braking, footprint
from comparatie import duo


def cases(p, grid):
    for w,(length,b,h21,h22,t) in REG.items():
        for three,free in [(t,2*t),(t,30 if w==500 else 36),(12,24),(15,30)]:
            options = fit(grid,three,three,2*three,free)
            g = next(v for v in grid if v['B']==b)
            y21=p['a'].distance(translate(p['u'],0,h21+3))
            y22=p['b'].distance(translate(p['v'],0,h22-2))
            yield dict(W=w,B=b,t3=three,t6_sarcina=2*three,t6_liber=free,H21=h21,H22=h22,
                       j21=y21,j22=y22, t3_minus_j21=three-y21,t3_minus_j22=three-y22,
                       marja_A_brut=min(g['j_banda_19'],g['j_buza_A'])-three,
                       marja_B_brut=min(g['j_banda_20'],g['j_buza_B'])-three,
                       marja_A=g['t3_A_max']-three, marja_B=g['t3_B_max']-three,
                       lipsa_contact_g_min=g['g_min']-free,
                       B_min_insertie=options[0][0] if options[0] else None,
                       B_max_local=options[1][-1] if options[1] else None,
                       B_max_segment=options[2][-1] if options[2] else None,
                       opritoare_segment=' '.join(str(k) for k in (-12,0,16) if k in options[2]) or 'niciunul')


def normalise(item):
    if isinstance(item,(np.floating,float)):
        if not np.isfinite(item):
            raise ValueError(item)
        result=round(float(item),4)
        return result or 0.
    return item


def as_csv(rows):
    rows=list(rows)
    stream=io.StringIO(newline='')
    writer=csv.DictWriter(stream,fieldnames=list(rows[0]),delimiter=';',lineterminator='\n')
    writer.writeheader()
    for r in rows:
        writer.writerow({k:normalise(v) for k,v in r.items()})
    return stream.getvalue()


def study(draw=True):
    p,meta,models=read_machine(True)
    grid=angle_grid(p)
    summaries=list(cases(p,grid))
    lip=lips(p)
    # B intermediar numai pentru comparație, fără modificarea rețetei.
    studies=[(500,-12,15),(500,-12,24),(500,-7,15),(700,0,20),(700,0,24),(700,-2,20)]
    indices, chain, trial, cycles, arms = [],[],[],[],[]
    for w,b,t in studies:
        curves,row = handoff(p,b,w,t,arms=arms)
        indices.extend(curves)
        chain.append(row)
        if (w,b,t) in [(500,-7,15),(700,0,20)]:
            nip = local_nip(p,b,w,t)
            nip['marja_nip_31A'] = row['marja_31A']-nip['dist_pana_la_iesire']
            trial.append(nip)
        if b==REG[w][1] and t==2*REG[w][-1]:
            cycles.extend(timing(curves[0],row))
    test_envelope(models,trial)
    for r in trial:
        r['marja_exceptand_benzi'] = min(r[k+'_minim'] for k in ('a','b')) - abs(r['B'])
    meta.update(revizie='C380-I1 / P01', buget_joc_mm=U)
    sets={'B':grid,'loturi':summaries,'buze':lip,'traversare':bridge(p,grid),'presoare':arms,'indexare':indices,'predare':chain,
          'role_studiu':trial,'abateri':skew(meta['benzi_X_mm'],chain), 'franare':braking(),
          'ritm':cycles,'separare':split(next(x for x in cycles if x['W']==700)), 'duo':duo(),'gabarit':footprint(meta)}
    files={k+'.csv':as_csv(v) for k,v in sets.items()}
    files['referinta.json']=json.dumps(meta,ensure_ascii=False,indent=2)+'\n'
    if draw:
        from plansa import drawing
        files['F1.svg']=drawing(p,grid)
    return files


def main():
    if not __debug__:
        raise SystemExit('Rulați fără -O.')
    args=argparse.ArgumentParser(description=__doc__)
    group=args.add_mutually_exclusive_group()
    group.add_argument('--check',action='store_true',help='compară toate fișierele fără scriere')
    group.add_argument('--lot',type=float,nargs=4,metavar=('T3A','T3B','T6_SARCINA','T6_LIBER_MIN'),
                       help='mm, pentru un lot măsurat; nu generează o rețetă')
    o=args.parse_args()
    if o.lot:
        p,_=read_machine()
        result = fit(angle_grid(p),*o.lot)
        print('Doar preselecție geometrică. B în mm; fără validarea forței, a transportului ori a opritoarelor.')
        for label, data in zip(('Inserție','Inserție + contact local','Inserție + contact pe segment'),result):
            print(label,':',data or 'niciun punct', '| opritoare existente:',[v for v in (-12,0,16) if v in data] or 'niciunul')
        return
    for name,content in study().items():
        f=HERE/name
        if o.check:
            if not f.is_file() or content.encode('utf-8')!=f.read_bytes():
                raise SystemExit('Fișier diferit: '+name)
        else:
            f.write_bytes(content.encode('utf-8'))
        print('OK',name)


if __name__=='__main__':
    main()
