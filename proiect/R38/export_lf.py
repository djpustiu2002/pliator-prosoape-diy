"""Export LF38 module only. No F1/F2 in the assembly."""
from pathlib import Path
import sys,json,zipfile
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'tools'))
from export_ansamblu_step import export
from recitire_step import check
if __name__=='__main__':
    a=json.loads((D.parent/'modules/LF38/LF_Audit_geometric.json').read_text('utf8'))
    assert a['correction']==10 and not a['audit_cazuri']['500/feed/1']
    config=dict(W=500,phase='feed',progress=1,correction=10)
    names='structure shell wings template_proxy knives guide_fixed guide_moving motor transfers cylinder_envelope deflector'
    groups={p:('LF','LF38/LF_29.scad',dict(part=p,**config)) for p in names.split()}
    out=D.parents[1]/'outputs'/'R38_LF_500.step'
    out.parent.mkdir(exist_ok=True)
    export(out,dict(lf38=True,**config),False,groups=groups,revision='R38')
    check(out)
    with zipfile.ZipFile(D/'R38_LF_500_STEP.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in (out,out.with_suffix('.json'),D/'Control_STEP.json'):z.write(p,p.name)
