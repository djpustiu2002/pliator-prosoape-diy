from pathlib import Path
import sys,json,zipfile
from audit_cad import GROUPS
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'tools'))
from export_ansamblu_step import export
from recitire_step import check
if __name__=='__main__':
    config=dict(W=500,phase='feed',progress=0,layer=5)
    groups={p:('LF','LF39/LF_29.scad',dict(part=p,**config)) for p in GROUPS}
    out=D.parents[1]/'outputs'/'R39C_LF_500.step'
    out.parent.mkdir(exist_ok=True)
    export(out,dict(lf39=True,**config),False,groups=groups,revision='R39C')
    check(out)
    with zipfile.ZipFile(D/'R39C_LF_500_STEP.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in (out,out.with_suffix('.json'),D/'Control_STEP.json'):z.write(p,p.name)
