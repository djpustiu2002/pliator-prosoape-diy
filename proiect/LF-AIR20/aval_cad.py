"""Reconstruiește modulele aval. Punct de intrare pentru prosop 700 × 1400."""
from pathlib import Path
import tempfile,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'tools'))
import asambleaza as base
cfg=dict(p=47,b=0,c31=0,c32=0,swing=10,W=700,h21=-3,h22=2)
def run():
    out=D.parent/'build'/'C380'
    out.mkdir(exist_ok=True,parents=True)
    spec=base.sources(cfg,single_cylinder=True,coaxial=True)
    with tempfile.TemporaryDirectory(dir=out) as folder:
        paths={}
        for name,(group,source,settings) in spec.items():
            if group not in ('PF2','F1','T34'):continue
            t=Path(folder)/f'{len(paths)}.csg'
            base.run(base.MOD/source,t,settings)
            paths[name]=t
        print(len(paths),flush=True)
        a=base.export_assembly(out/'Aval700.glb',paths,paths)
        print(a['noduri_geometrie'])
if __name__=='__main__':run()
