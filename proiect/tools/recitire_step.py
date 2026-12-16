"""Streaming reader for the R36 faceted subset. Independent mesh checks, not a CAD kernel."""
import sys,json,re,hashlib,math
from pathlib import Path
import numpy as np
from collections import Counter

def check(path):
    info=json.loads(path.with_suffix(".json").read_text("utf8"))
    seq=19
    digest=hashlib.sha256()
    points=[];tri=[];ids=[];volumes=[];counts=[];shell=[];finished=False
    refs=re.compile(rb'#(\d+)').findall
    with path.open('rb',buffering=2**20) as f:
        for line in f:
            digest.update(line)
            if not line.startswith(b'#'):continue
            key,kind=line.split(b'=',1)
            key=int(key[1:])
            if key<=19:
                if key==10:
                    assert [int(mm) for mm in refs(kind)]==[11,*ids,12]
                    finished=True
                continue
            assert key>seq
            seq=key
            if kind.startswith(b'CARTESIAN_POINT'):
                if not points: offset=key
                assert len(points)==key-offset
                points.append([float(c) for c in kind.split(b',(')[1].split(b')')[0].split(b',')])
            elif kind.startswith(b'POLY_LOOP'):
                tri.append([int(mm)-offset for mm in refs(kind)])
            elif kind.startswith(b'FACE_OUTER_BOUND'):
                assert refs(kind)==[str(key-1).encode()]
            elif kind.startswith(b'FACE_SURFACE'):
                assert list(map(int,refs(kind)))==[key-5,key-1]
                shell.append(key)
            elif kind.startswith(b'CLOSED_SHELL'):
                assert shell==list(map(int,refs(kind))) and len(shell)==len(tri)
            elif kind.startswith(b'FACETED_BREP('):
                assert int(refs(kind)[-1])==key-1
                ids.append(key)
                t=np.asarray(tri,dtype=np.int64)
                pts=np.asarray(points)
                assert t.min()==0 and t.max()==len(points)-1 and np.isfinite(pts).all()
                edges=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]])
                m=len(pts)
                assert np.array_equal(np.sort(edges[:,0]*m+edges[:,1]),np.sort(edges[:,1]*m+edges[:,0]))
                a,b,c=(pts[t]-pts[0]).transpose(1,0,2)
                vol=np.einsum('ij,ij->',a,np.cross(b,c))/6
                assert vol>0,(len(ids),vol)
                volumes.append(vol);counts.append(len(tri))
                points=[];tri=[];shell=[]
    total=math.fsum(volumes)
    assert finished and line.strip()==b'END-ISO-10303-21;' and not points
    assert len(volumes)==info["solide"] and math.isclose(total,info['volum_sursa_mm3'],rel_tol=2e-5)
    result=dict(fisier=path.name,sha256=digest.hexdigest(),solide=len(volumes),fete=sum(counts),
                volum_reconstruit_mm3=total,volum_sursa_mm3=info['volum_sursa_mm3'],setari=info['stare'],
                metoda="Recitire STEP fațetat, triunghiuri, muchii orientate în perechi, volum pozitiv, inventar și volum total. Fără verificarea completă a suprafețelor suport sau a ansamblului în OpenCascade.")
    print(result)
    dst='R37/Prim_exemplar/Control_STEP.json' if info['stare'].get('directA1') else ('docs/R37_STEP.json' if info['stare'].get('lf37') else 'docs/R36_STEP.json')
    if info['stare'].get('lf39'): dst='R39/Control_STEP.json'
    if info['stare'].get('lf38'): dst='R38/Control_STEP.json'
    (Path(__file__).resolve().parents[1]/dst).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n','utf8')

if __name__=="__main__":check(Path(sys.argv[1]))
