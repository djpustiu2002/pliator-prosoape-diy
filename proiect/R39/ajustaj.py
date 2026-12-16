"""Check the nominal shaft in the original ASAHI STEP, without triangulating the bore."""
from pathlib import Path
import json,hashlib
from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.gp import gp_Ax2,gp_Pnt,gp_Dir
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
D=Path(__file__).parent
p=D.parent/'build/catalog_asahi/KFL004.stp'
r=STEPControl_Reader()
assert r.ReadFile(str(p))==IFSelect_RetDone and r.TransferRoots()
s=r.OneShape()
results={}
for diam in [19.98,20.,20.02]:
    shaft=BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(0,0,-30),gp_Dir(0,0,1)),diam/2,60).Shape()
    op=BRepAlgoAPI_Common(s,shaft)
    op.Build()
    assert op.IsDone()
    it=TopExp_Explorer(op.Shape(),TopAbs_SOLID)
    n=0
    vol=0.
    while it.More():
        n+=1
        g=GProp_GProps()
        BRepGProp.VolumeProperties_s(it.Current(),g)
        vol+=g.Mass()
        it.Next()
    results[str(diam)]=dict(solide_comune=n,mm3=round(vol,9))
print(results)
(D/'Ajustaj.json').write_text(json.dumps(dict(STEP=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),intersectii=results),indent=2)+'\n')
assert results['20.0']['mm3']<1e-5 and results['20.02']['mm3']>1
