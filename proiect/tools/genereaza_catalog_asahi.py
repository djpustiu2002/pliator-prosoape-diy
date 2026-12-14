"""Prepare local CAD references from the manufacturer STEP archives."""

import argparse
import json
from pathlib import Path
from urllib.request import urlretrieve
from zipfile import ZipFile

from OCP.BRepBndLib import BRepBndLib
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.Bnd import Bnd_Box
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader
from OCP.StlAPI import StlAPI_Writer
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer


ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/"build/catalog_asahi"
SOURCE="https://www.asahiseiko.co.jp/system/download/caddata/bearings/"


def describe(shape):
    bounds=Bnd_Box()
    BRepBndLib.AddOptimal_s(shape,bounds,False,False)
    return [round(x,4) for x in bounds.Get()]


def generate(code, download):
    archive=DEST/f"{code}.zip"
    if not archive.exists() and download:
        urlretrieve(f"{SOURCE}{code}.zip",str(archive))
    with ZipFile(archive) as source:
        exact=DEST/f"{code}.stp"
        exact.write_bytes(source.read(exact.name))
    reader=STEPControl_Reader()
    assert reader.ReadFile(str(exact))==IFSelect_RetDone and reader.TransferRoots()
    solids=TopExp_Explorer(reader.OneShape(),TopAbs_SOLID)
    models={}
    while solids.More():
        shape=solids.Current()
        envelope=describe(shape)
        name="corp" if envelope[0]<-40 else "insert"
        assert name not in models
        models[name]=envelope
        BRepMesh_IncrementalMesh(shape,.01,False,.10,True)
        writer=StlAPI_Writer()
        writer.ASCIIMode=False
        assert writer.Write(shape,str(DEST/f"{code}-{name}.stl"))
        solids.Next()
    assert set(models)=={"corp","insert"}
    return models


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--descarca",action="store_true",help="Descarcă ZIP-urile oficiale dacă lipsesc.")
    args=parser.parse_args()
    DEST.mkdir(parents=True,exist_ok=True)
    report={model:generate(model,args.descarca) for model in ("KFL004","KFL005")}
    (DEST/"Anvelope_mm.json").write_text(json.dumps(report,indent=2)+"\n",encoding="ascii")
    print(json.dumps(report))
