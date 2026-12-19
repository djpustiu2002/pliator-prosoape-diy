"""Verificare livrabil pe disc, independentă de biblioteca de modelare."""
from geometrie import D
import hashlib,csv,json,zipfile,struct,re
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
    # Reîncărcare independentă a livrabilelor C380 și a rapoartelor CAD.
    folder=D/'ansamblu'
    for name,n,nk in [('Actionari_Q',167,6),('Presoare_scurte',214,18),('C380_700',830,24)]:
        base=folder/name
        st=json.loads(base.with_suffix('.json').read_text(encoding='utf-8'))
        b=base.with_suffix('.glb').read_bytes()
        assert struct.unpack_from('<4sII',b)==(b'glTF',2,len(b))
        size,kind=struct.unpack_from('<I4s',b,12)
        assert kind==b'JSON'
        model=json.loads(b[20:20+size])
        parts=[x['name'] for x in model['nodes'] if 'mesh' in x]
        assert len(parts)==n and sum(k.endswith('KFL004') for k in parts)==nk
        if name=='C380_700':
            assert st['noduri']==sum(st['grupe'].values())==n
            assert not (st['semnale'] or st['noduri_neconvertite'] or st['perechi_omise'])
            assert st['perechi_solide']>0 and st['setari']['B']==0
            integral=json.loads((folder/'Audit_integral.json').read_text(encoding='utf-8'))
            assert integral['sha256']==hashlib.sha256(b).hexdigest()
            assert len(st['contacte_fatetate'])==3 and all(i[-1]<.04 for i in st['contacte_fatetate'])
            assert {'A_NMRV040','B_NMRV040','T34_NMRV040'}<=set(parts)
            assert all(f'Banda_P{k}_{i}' in parts for k in ('31A','31B','32') for i in range(5))
            continue
        assert st['valid_STEP'] and st['reimport_STEP']==st['reimport_GLB']==st['piese']==n
        assert st['maxim_mm3']<=.0001 and st['delta_maxim_piesa_mm3']<.02
        if name=='Presoare_scurte':
            assert st['eroare_volum_mm3']<1e-7*st['volum_total_mm3']
        else:
            assert st['eroare_volum_mm3']<.1
        with zipfile.ZipFile(base.with_suffix('.zip')) as z:
            assert z.namelist()==[name+'.step'] and z.testzip() is None
        with (folder/('Interfete_P.csv' if name=='Presoare_scurte' else 'Interfete.csv')).open(encoding='utf-8-sig') as f:
            rows=list(csv.DictReader(f,delimiter=';'))
            assert len(rows)==st['intersectii_testate'] and max(float(k['V_mm3']) for k in rows)<=.0001
    ET.parse(D/'Compact.svg')
    missing=[]
    for path in D.rglob('*.md'):
        for target in re.findall(r'\]\(([^) ]+)\)',path.read_text(encoding='utf-8')):
            if not target.startswith(('https:','http:','#')) and not (path.parent/target.split('#')[0]).exists():
                missing.append((path.name,target))
    assert not missing,missing
    print('OK 4 modele LF, 2 subansamble și montaj C380, 5 SVG, arhive, rapoarte, trimiteri')
if __name__=='__main__':check()
