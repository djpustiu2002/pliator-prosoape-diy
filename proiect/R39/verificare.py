"""Cross-check release data. Geometry-only, never an authorization for fabrication."""
from pathlib import Path
import json,csv,hashlib,struct,zipfile,re
D=Path(__file__).parent
def read(n):return json.loads((D/n).read_text(encoding="utf-8"))
def rows(n):
    with (D/n).open(encoding="utf-8-sig") as f:return list(csv.DictReader(f,delimiter=";"))
a=read('Audit_CAD.json')
assert a['revizie']=='R39-C' and len(a['cazuri'])==175 and not a['interferente']
assert not {'press','portic'}.intersection(a['grupe'])
b=read('Audit_intern.json')['intersectii']
assert len(b)==12 and all(i['grup']=='shell' and i['corpuri'] in [[4,6],[4,18],[32,34],[32,46]] for i in b)
f=read('Ajustaj.json')['intersectii']
assert f['20.0']['mm3']==0 and f['20.02']['mm3']>1
st=read('Control_STEP.json')
with zipfile.ZipFile(D/'R39C_LF_500_STEP.zip') as z:
    assert z.testzip()==None
    assert st['solide']==344 and hashlib.sha256(z.read(st['fisier'])).hexdigest()==st['sha256']
models=list((D.parent/'modules'/'LF39').glob('*.glb'))
assert len(models)==6
for p in models:
    raw=p.read_bytes()
    magic,rev,length,size,kind=struct.unpack_from('<4sIIII',raw)
    assert magic==b'glTF' and rev==2 and length==len(raw) and kind==0x4e4f534a
    body=json.loads(raw[20:20+size])
    assert body['meshes'] and body['nodes']
    assert all(v.get('name','') not in ('portic','press') for v in body['nodes'])
assert len(rows('atelier/Profile.csv'))==len(list((D/'atelier/DXF_studiu').glob('*.dxf')))==13
assert len(rows('cadere/Cazuri.csv'))==120 and len(rows('Retete.csv'))==12
assert len(rows('tractiune/Flexie.csv'))==48
for p in D.rglob('*.md'):
    for path in re.findall(r'\]\(([^)#]+)',p.read_text(encoding='utf-8')):
        if not path.startswith('http'):assert (p.parent/path).exists(),(p,path)
print('R39-C | 6 GLB, STEP 344, 13 DXF, 175 CAD, 12 mesh warnings reviewed, relative links OK')
