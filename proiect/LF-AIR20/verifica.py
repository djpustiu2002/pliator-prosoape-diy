"""Verificare livrabil pe disc, independentă de biblioteca de modelare."""
from geometrie import D
import csv,json,zipfile,struct,re
import xml.etree.ElementTree as ET
def check():
    for key,n in [('Contact',2700),('Eliberare',216),('Compact',90),('Bucla19',30),('Comparatie_bare',972),('Sectiuni',756),('Reglaje_compact',180)]:
        assert len((D/(key+'.csv')).read_text(encoding='utf-8-sig').splitlines())==n+1,key
    for v,n in [('model',266),('duo',196)]:
        for w in (500,700):
            prefix='LF' if v=='model' else 'DUO'
            base=D/v/f'{prefix}_{w}_h5'
            st=json.loads(base.with_suffix('.json').read_text())
            assert st['reimport_STEP']==st['reimport_GLB']==st['piese']==n
            assert st['valid_STEP'] and st['maxim_mm3']<=.0001 and st['eroare_volum_mm3']<.1
            with zipfile.ZipFile(base.with_suffix('.zip')) as z:
                assert z.namelist()==[base.name+'.step'] and z.testzip() is None
            b=base.with_suffix('.glb').read_bytes()
            assert struct.unpack_from('<4sII',b)==(b'glTF',2,len(b))
            assert base.with_suffix('.dxf').is_file()
            ET.parse((D if v=='model' else D/v)/f'Sectiuni_{w}_h5.svg')
            with (D/v/f'Interferente_{w}.csv').open(encoding='utf-8-sig') as f:
                rows=list(csv.DictReader(f,delimiter=';'))
                assert len(rows)==st['intersectii_testate'] and max(float(k['V_mm3']) for k in rows)<=.0001
    ET.parse(D/'Compact.svg')
    missing=[]
    for path in D.rglob('*.md'):
        for target in re.findall(r'\]\(([^) ]+)\)',path.read_text(encoding='utf-8')):
            if not target.startswith(('https:','http:','#')) and not (path.parent/target.split('#')[0]).exists():
                missing.append((path.name,target))
    assert not missing,missing
    print('OK 4 modele, 5 SVG, arhive, rapoarte, trimiteri')
if __name__=='__main__':check()
