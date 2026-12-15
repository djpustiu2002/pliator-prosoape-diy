"""Derive review list. Do not feed to procurement or cutting."""
from pathlib import Path
import csv,os,re
D=Path(__file__).resolve().parent
P=D.parents[1]
def write(name,rows):
    with (D/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter=';')
        w.writeheader();w.writerows(rows)
def make():
    old=D.parent/'Atelier'
    keep=[];retired=[]
    scale={'F2-TRAVERSA-FLANSA-T6':4,'F2-CAP54':2,'F2-FUS-R35':8,'F2-FUS-COMUN-R35':2,'F2-TUB-58-L386':1,
        'F2-INTINZATOR-BUCSA':4,'F2-INTINZATOR-MANSON':4,'F2-INTINZATOR-SAIBA':8,
        'F2-OPRITOR-BUCSA':2,'F2-OPRITOR-MANSON':2,'F2-DIST-OBRAZ-M8':8}
    for r in csv.DictReader((old/'BOM_R37.csv').open(encoding='utf-8-sig'),delimiter=';'):
        c=r['cod']
        if c.startswith(('F2-P32','R35-P32','T35-','R34-5-','T34-BRAT-ROLA35','T34-MONTANT-PIVOT36','T34-FUS-ROLA35','F2-JET','LAT-')):
            retired.append(dict(cod=c,buc=r['buc'],motiv='măsurare manuală propusă' if c.startswith('LAT-') else 'F2 exclus din A1'))
            continue
        if c in scale:r['buc']=scale[c]
        for col in ['desen','solid']:
            if r[col]:
                p=(old/r[col]).resolve()
                assert p.is_file(),p
                r[col]=Path(os.path.relpath(p,D)).as_posix()
        r['stare']='A1 STUDIU / FĂRĂ DEBITARE'
        if c.startswith(('IN-MOTOR','IN-CASETA','FUL-','F1-Adaptor','F1-DIST-NMRV','LF-DIST-NMRV','M34-','LF-07','F1-AX','F2-FUS','T34-FUS','R34-1-FUS')):
            r['stare']='INTERFAȚĂ ISTORICĂ / DE RECONCILIAT CU ACȚIONĂRILE'
        keep.append(r)
    for code,t,x,y in [('A1-37-CONS',12,40,38),('A1-37-JUG',22,58,32),('G01',2,1100,74)]:
        row=dict.fromkeys(keep[0],'')
        row.update(cod=code,familie='control' if code=='G01' else 'prelucrare',buc=1 if code=='G01' else 2,
            material='policarbonat transparent' if code=='G01' else 'S355JR propus',T_mm=t,gabarit_mm=f'{x} × {y}',
            desen='G01_centrare.dxf' if code=='G01' else f'Reglaj37/DXF/{code}.dxf',
            solid='' if code=='G01' else f'Reglaj37/STEP/{code}.step',stare='A1 STUDIU / FĂRĂ DEBITARE')
        keep.append(row)
    for row in keep:
        for col in ['desen','solid']:
            if row[col]:assert (D/row[col]).is_file(),row[col]
    assert len(set(q['cod'] for q in keep))==len(keep)
    write('BOM_A1.csv',keep);write('Excluse_A1.csv',retired)
    print(len(keep),sum(int(r['buc']) for r in keep),len(retired),sum(bool(r['desen']) for r in keep),sum(bool(r['solid']) for r in keep))
def cots():
    rows=[]
    def add(i,q,c,source,note):
        rows.append(dict(ID=i,buc_studiu=q,varianta=c,sursa=source,confirmare=note,achizitie='BLOCATĂ'))
    h='https://tdm.habasit.com/PDS/en-us/Food%20Belts/CNB-5E-A1-en-us.pdf'
    l='https://www.forbo.com/media/document/d9664ea6-ac93-41ac-9661-1cda0b11dc43#page=16'
    for r in csv.DictReader((P/'Atelier/R36_Comercial.csv').open(encoding='utf-8-sig'),delimiter=';'):
        i=r['ID']
        if i.startswith(('LAG-','LF-S','LF-P','F1-S','F1-P','F1-C','F1-U','LF-C','T34-K','F1-11')):
            q={'LAG-F2':12,'LAG-T34':12}.get(i,r['cantitate'])
            url=r['fisa_sau_link']
            c=r['producator']+' '+r['cod_sau_standard']
            if i=='F1-11':
                c='AirTAC ACQ32X20B'
                url='https://www.airtacs.com/products/airtac-acq-compact-cylinder-double-acting-acq32x20b'
            add('LAG-31' if i=='LAG-F2' else i,q,c,url,'Concordanță cu produsul, sarcini, toleranțe și acces. '+r['interfata_tolerante_mm'])
        if i.startswith('BZ-') and i!='BZ-32':
            code,url=('Forbo 900103',l) if i=='BZ-29' else ('Habasit ENB-8EL-U2','https://tdm.habasit.com/PDS/en-us/Light%20Conveyor%20Belts/ENB-8EL-U2-en-us.pdf') if i=='BZ-28' else ('Habasit CNB-5E-A1',h)
            add(i,r['cantitate'],code,url,r['interfata_tolerante_mm']+' mm geometrie. Verifică îmbinarea, patinarea, tensiunea și curbura inversă')
    add('BZ-29S',2,'Forbo 900103',l,'25 × 1,4. L neutră 6204,68. Uzură și îmbinare la lățime mică')
    for nr,name in [(2,'0959012200'),(12,'452850212'),(8,'464100612')]:
        url=re.search(r'Würth '+name+r'\]\(([^)]+)\)',(P/'docs/R37_Benzi.md').read_text('utf8'))[1]
        add('37-'+name,nr,'Würth '+name,url,'Cursa, încovoiere, acces contrapiuliță, efort real')
    add('M',4,'Motovario NMRV040 i40 IEC 63B 4 poli 0,18 kW','https://my.motovario.com/uploads/pdf_static/TECHNICAL%20CATALOGUE_VSF_IEC_STD_EN_rev0_2017.pdf#page=96','Confirmă configurația, flanșele și regimul de inversări')
    add('TR',4,'Familia 06B-1, pas 9,525','https://www.renold.com/upload/renoldswitzerland/roller_chain_designer_guide.pdf#page=9','Numărul de dinți și ghidajele rămân de revizuit. Nu comanda lanțurile')
    doc=(D/'Automatizare.md').read_text('utf8').split('## Componente comerciale candidate')[-1]
    for i,line in enumerate(doc.splitlines()):
        match=re.match(r'\| (.*?) \| \[(.*?)\]\((https?://[^)]+)\)(.*?) \| (.*) \|',line)
        if match:
            a,b,c,d,e=match.groups()
            add('EL-'+str(i),'după alocare I/O',b,c,a+' '+d+' '+e)
    print('cots',len(rows));write('COTS_A1.csv',rows)
if __name__=='__main__':cots();make()
