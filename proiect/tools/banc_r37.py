"""F2 R37. Variante izolate, exclusiv pentru verificări CAD statice."""
from asambleaza import ROOT, MOD, sources, solids, run, checks, export_assembly
import itertools, json, tempfile, argparse
from pathlib import Path

def study(drop=46, save=False):
    out=ROOT/'R37'/'Banc_F2'
    out.mkdir(parents=True,exist_ok=True)
    records={}
    with tempfile.TemporaryDirectory() as temp:
        cache={}
        for tag,b,q,r in [('Intrare',-12,0,0),('Baie',0,30,12),('Mare',8,38,16),('Piscina',16,62,32),('Repaus',16,0,0),('Limita',16,66,70)]:
            s=dict(p=49,b=b,c31=q,c32=r,swing=10,W=1000,h21=5,h22=10,lf37=True,drop32=drop)
            spec=sources(s,True,True)
            entries={};files={}
            for name,(group,source,options) in spec.items():
                if group in ('MO','LF'): continue
                ident=(source,str(options))
                if ident not in cache:
                    path=Path(temp)/f'{len(cache)}.csg'
                    run(MOD/source,path,options)
                    cache[ident]=(path,solids(path))
                files[name],entries[name]=cache[ident]
            contacts={}
            for i,j in itertools.combinations(files,2):
                if not any(n.endswith(('32R','32G','jeturi')) for n in (i,j)):continue
                hits=checks(i,j,entries)['intersectii']
                if hits: contacts[i+' / '+j]=hits
            records[tag]=dict(setari=s,interferente=contacts)
            print(tag,{k:len(v) for k,v in contacts.items()},flush=True)
            if tag in ('Piscina','Baie') and save and not contacts:
                selection=[n for n in files if spec[n][0] in ('T34','PF2') or spec[n][0]=='F1' and n.endswith(('carcase','benzi','role','lagare','lama'))]
                export_assembly(out/f'Banc_{tag}.glb',selection,files)
            (out/'Audit.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n','utf8')
    return records
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--drop',default=46,type=float)
    p.add_argument('--glb',action='store_true')
    a=p.parse_args()
    result=study(a.drop,a.glb)
    if any(v['interferente'] for v in result.values()):raise SystemExit(1)
