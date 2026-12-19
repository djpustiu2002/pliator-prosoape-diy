"""Derivă revizia de montaj din BOM și contractul de mișcare I1, fără a le schimba."""
import csv,json
from pathlib import Path
D=Path(__file__).resolve().parent
I1=D.parents[1]/'I1'/'LFM'
PRODUCT='https://limobearing.com/hgh15ca-hgw15cc-precision-linear-bearing'

def rows():
    with (I1/'BOM.csv').open(encoding='utf-8-sig') as f:
        reader=csv.reader(f,delimiter=';'); cols=next(reader);table=list(reader)
    cols[-1]='Noduri STEP fără prefixul LFM_I2_'
    # ID-uri păstrate pentru corespondența cu revizia I1. Separăm opritoarele de palier.
    for r in table:
        i=int(r[0][-2:])
        if i==18:r[1:8]=['Șină profilată',2,'CAD LiMo Bearing, tronson de comandat','LiMo Bearing HGR15 pentru HGH15CA, fără placare','280 × 15 × 15, E20/20, 5 × Ø4,5 la pas 60, lamaj Ø7,5 de la H89,7','Două patine Z0 pe fiecare șină. Capete și montaj de confirmat. Dopuri modelate solidar cu șina, nu piese suplimentare.',PRODUCT]
        if i==19:r[1:8]=['Bloc pe șină',4,'CAD LiMo Bearing integral','LiMo Bearing HGH15CA, Z0 la cerere','Lungime cu gresor 69,562 × 34 × 23,7, H montat 28. 4 × miez Ø3,30 adâncime cilindrică 5, pas 26 × 26.','De confirmat M4 util, preîncărcare, joc, eforturi și momente, precizie și gresare. Nu se folosește codul sursei de 500 mm.',PRODUCT]
        if i==20:r[5]='Ø14 × 40, Ø6,6. Reazem pe toată grosimea saniei.'
        if i==21:r[5]='300 × 16 × 23'
        if i==23:r[5]='22 × 20 × 13, H105…118, joc 1'
        if i in (24,25):r[5]=r[5].replace('× 19','× 24')+', inclusiv suport'
        if i==26:r[5]='2 × 10 × 3, H105…108'
        if i==27:r[5]='74 × 192 × 10, H108…118, 8 × Ø4,5 cu lamaj Ø8 ad. 6, 4 × M4 străpunse pentru fază'
        if i==28:r[5]='40 × 60 × 40, H68…108'
        if i in (29,30):r[5]=r[5].replace('× 49','× 44')+', bază H118'
        if i==38:
            groups=r[-1].split(' | ');r[1:3]=['Palier și ancoră',4];r[-1]=' | '.join(groups[:4]);extra=r.copy()
            extra[0:3]=['LFM-C-47','Tije opritoare',4];extra[5]='M6 × 50, 40 strâns, 10 angajat, rezervă 1';extra[-1]=' | '.join(groups[4:])
        if i==40:r[5]='M4 × 16, cap Ø7 × 4, 9,7 strâns, 6,3 angajat, rezervă 3,7'
        if i==42:r[5]='M6 × 60, 50 strâns, 10 angajat, rezervă 8'
        if i==43:
            r[5]='M4 × 8, cap Ø7 × 4, 4 strâns, 4 angajat, rezervă 1'
            r[6]='CHC nominal. Ø3,30 convențional în filet în STEP, nu piesă strunjită. Confirmați cu LiMo lungimea utilă, cuplul, clasa și rezistența.'
        if i==46:r[5]='M4 × 55, 44 + 2 strâns, 9 angajat, retras 1 în placa străpunsă'
    return [cols,*table,extra]

def io():
    d=json.loads((I1/'interfata.json').read_text(encoding='utf-8'))
    d['revizie']='LFM-C / I2, ghidare LiMo, contract de mișcare I1, fără comandă hardware'
    return d

def pieces():
    """Un rând per solid. Codurile comerciale condiționale nu devin coduri de comandă."""
    yield ['id','familie','tip','material','cod','statut','eur','observatii']
    for code,name,_,status,supplier,dims,limits,url,parts in rows()[1:]:
        typ=('PROPRIU' if status=='Proiect propriu' else 'STANDARD' if status.startswith('Fixare nominală') else 'COMERCIAL')
        material='De confirmat'
        if typ=='STANDARD':material='Oțel, clasă de confirmat'
        if code[-2:] in ('18','19'):material='Oțel pentru rulmenți, finisaj fără placare solicitat'
        for n in parts.split(' | '):
            symbol=code if typ=='PROPRIU' else (dims.split(',')[0] if typ=='STANDARD' else supplier)
            yield ['LFM_I2_'+n,name,typ,material,symbol,status,'',dims.rstrip('.')+'. '+limits]

if __name__=='__main__':
    with (D/'BOM.csv').open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f,delimiter=';').writerows(rows())
    (D/'interfata.json').write_text(json.dumps(io(),indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    with (D/'piese.csv').open('w',encoding='utf-8',newline='') as f:
        csv.writer(f,delimiter=';').writerows(pieces())
