"""Export piese.csv (un rând per solid, nu listă de comandă)."""
from pathlib import Path
import sys, csv
sys.dont_write_bytecode=True
from palier import D,NSK,ROTOR,components


def data():
    own={'Palier_tensionare':('Carcasă','P875-01','40×68×36. Două fante de blocare M6. M30×0,75 și M6 nominale.'),
         'Ax_liber':('Arbore','P875-02','Ø12 js5 la rulmenți. Canal Ø11, R0,6. Umăr Ø15.'),
         'P875_Distantier':('Distanțier interior','P875-03','Ø15/12,2 × 12,5. Selecție pe stivă măsurată.'),
         'P875_Saiba_conica':('Șaibă de reazem','P875-04','Ø15/12,1. Rectificare selectivă. Fața conică spre inel.'),
         'P875_Capac_sus':('Capac filetat','P875-05','M30×0,75. Inel exterior de referință.'),
         'P875_Capac_jos':('Capac filetat','P875-05','M30×0,75. Opritor inel exterior liber axial.')}
    for n,p,c in components():
        key='LFM_I2_'+n
        if n in own:
            family,code,note=own[n]
            yield (key,family,'PROPRIU','Oțel C45 propus',code,'Studiu de montaj','',note)
        elif n.startswith('P875_NSK_'):
            i=n.split('_')[3]
            mat='Elastomer + armătură' if '_DDU_' in n else 'Oțel'
            lead=n.endswith('_Interior')
            yield (key,'Rulment X875 / '+i,'COMERCIAL',mat,'NSK 6001DDUCM','Reconstrucție din cote, interne indicative','3.58' if lead else '',
                   '1 rulment complet per indice 0/1, 14 solide fiecare. Nu se comandă separat. '+NSK+(' | Cost net/buc. completă: https://www.2rs.bg/en-gb/6001dducm-nsk.html' if lead else ''))
        else:
            assert n=='P875_RotorClip_CRS_12ST_OIL'
            yield (key,'Siguranță pe arbore','COMERCIAL','SAE 1070–1090, ulei','Rotor Clip CRS-12ST OIL',
                   'Reconstrucție din cote, fantă montată calculată','','Sârmă Ø1, Dg 11 ±0,05, R0,6. '+ROTOR)

if __name__=='__main__':
    with (D/'piese.csv').open('w',encoding='utf-8',newline='') as f:
        wr=csv.writer(f,delimiter=';');wr.writerow('id;familie;tip;material;cod;statut;eur;observatii'.split(';'));wr.writerows(data())


def actualizeaza_bom(rows):
    """Intrare nomenclator.rows() I2/LFM. Cantitatea CAD = număr de solide, nu unități fizice."""
    from palier import REMOVE
    result=[rows[0].copy()];seen=[]
    for row in rows[1:]:
        names=row[-1].split(' | ');left=[k for k in names if k not in REMOVE];seen.extend(k for k in names if k in REMOVE)
        if len(names)==len(left):result.append(row.copy())
        elif left:
            assert left==['Rulment_motor_0','Rulment_motor_1']
            result.append([row[0],'Rulmenți reductor',len(left),row[3],row[4],'12 × 28 × 8','Aparțin conceptual reductorului, fără selecție NSK.',row[7],' | '.join(left)])
    assert sorted(seen)==sorted(REMOVE)
    names=[x[0].removeprefix('LFM_I2_') for x in data()]
    result.extend([
        ['LFM-C-13','Palier culisant',1,'Propriu','P875-01','40 × 68 × 36, 2 fante 24,6 × 6,6; locașuri Ø28','Vezi Palier/README.md','','Palier_tensionare'],
        ['LFM-C-14','Arbore liber',1,'Propriu','P875-02','Ø12 js5, umăr Ø15, canal Ø11 R0,60','Joc impus prin selecție.','','Ax_liber'],
        ['LFM-C-15','Inel pe arbore',1,'Din cote oficiale','Rotor Clip CRS-12ST OIL','Ø1, Dg 11 ±0,05','Fantă montată calculată. Sarcină de probat.',ROTOR,names[6]],
        ['P875-03','Distanțier',1,'Propriu','','Ø15/12,2 × 12,5','Selecție pe stivă.','',names[4]],
        ['P875-04','Șaibă conică',1,'Propriu','','Ø15/12,1','Selecție pe stivă.','',names[5]],
        ['P875-05','Capace filetate',2,'Propriu','','M30 × 0,75','Filet convențional, verificați blocarea.','',' | '.join(names[2:4])],
        ['P875-06','Rulmenți palier · 2 buc. complete',28,'Din cote oficiale','NSK 6001DDUCM','12 × 28 × 8; fiecare 14 solide','Interne ilustrative. Comandați 2 rulmenți, nu 28.',NSK,' | '.join(names[7:])]])
    return result
