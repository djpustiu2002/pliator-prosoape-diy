"""C380-I1. Compunere glTF 2.0 fără reexportul geometriei. Nu modifică sursele.

Formatul acceptat este strict cel al celor trei fișiere statice în reper global.
Dacă apare o altă ierarhie, transformare sau textură, oprim, nu o aplatizăm.
"""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import struct

D = Path(__file__).resolve().parent
I1 = D.parent
BASE = I1.parent / 'mese' / 'Mese_C380.glb'
BASE_SHA = '50d70f36d88744fb8c5febb2cd76cfd58bfb76b87026e9af7415f8ee75247b99'
DEFAULT_LF = 'LFM'  # LFM-C: curea dințată, fără versiune manuală în ansamblul I1.
LF_CHOICES = ('LFM',)

def modules(lf):
    need(lf in LF_CHOICES, lf)
    return {lf: (13, 141), 'E50': (2, 86)}

MODEL = D / 'C380-I1.glb'
E50_STEP = I1/'E50'/'E50.step'


def need(ok, info):
    if not ok:
        raise ValueError(info)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def glb(data):
    magic, ver, size, jlen, tag = struct.unpack_from('<4sIII4s', data)
    need((magic, ver, size, tag, jlen % 4) == (b'glTF', 2, len(data), b'JSON', 0), 'Antet GLB')
    obj = json.loads(data[20:20+jlen])
    blen, typ = struct.unpack_from('<I4s', data, 20+jlen)
    blob = data[28+jlen:]
    need(typ == b'BIN\0' and blen == len(blob) and blen % 4 == 0, 'Segment binar GLB')
    need(obj['buffers'] == [{'byteLength': blen}], 'Un singur buffer intern')
    return obj, blob


def encode(g, blob):
    header = json.dumps(g, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode('utf-8')
    header += b' ' * (-len(header) % 4)
    return (struct.pack('<4sIII4s', b'glTF', 2, 28+len(header)+len(blob), len(header), b'JSON')
            + header + struct.pack('<I4s', len(blob), b'BIN\0') + blob)


def leaves(g, root):
    """Intrările de față sunt plane: identitate la rădăcină și în fiecare piesă."""
    need(not set(g)-{'asset','scene','scenes','nodes','meshes','buffers','bufferViews','accessors','materials'},
         'Tip de scenă nou: revizuiți importul')
    need(g['scene'] == 0 and g['asset']['version'] == '2.0', 'Versiune/scenă')
    nodes = g['nodes']
    if root:
        need(g['scenes'] == [{'nodes':[0]}] and nodes[0] == {'name':'world', 'children':list(range(1,len(nodes)))},
             'Rădăcină C380-M')
        nodes = nodes[1:]
    else:
        need(g['scenes'] == [{'nodes':list(range(len(nodes)))}], 'Rădăcini modul')
    need(len(nodes) == len(g['meshes']) == len({n['name'] for n in nodes}), 'Noduri duplicate')
    for i,n in enumerate(nodes):
        m = g['meshes'][i]
        need(n == {'name':m['name'],'mesh':i}, ('Identitate sau transformare diferită', n))
        p, = m['primitives']
        need(not set(p)-{'indices','attributes','mode','material'} and p['mode']==4, n)
        need('POSITION' in p['attributes'] and all(k in {'POSITION','COLOR_0','NORMAL'} for k in p['attributes']), n)
    return {n['name']: n['mesh'] for n in nodes}


def sources(lf=DEFAULT_LF):
    data = BASE.read_bytes()
    need(sha(data) == BASE_SHA, 'Baza nu mai este Mese_C380 de la 9d49c76')
    docs = {'M': glb(data)}
    manifests = {}
    for key in modules(lf):
        docs[key] = glb((I1/key/'overlay.glb').read_bytes())
        manifests[key] = json.loads((I1/key/'overlay.json').read_text(encoding='utf-8'))
    ids = {k:leaves(g, k=='M') for k,(g,_) in docs.items()}
    return docs, ids, manifests


def placements(ids, manifests):
    """Conservăm indicii de nod ȘI de mesh ai întregii baze păstrate.
    Fiecare modul ocupă numai locurile eliberate de el; restul se adaugă la final.
    """
    old = ids['M']
    lf = DEFAULT_LF
    MOD = modules(lf)
    need(len(old)==1165 and set(manifests)==set(MOD), 'Surse C380-I1')
    result = [('M',n) for n in old]
    known, removed = set(old), set()
    for k,(nr,na) in MOD.items():
        rem, add = (manifests[k][attr] for attr in ('remove_nodes','add_nodes'))
        need(len(rem)==len(set(rem))==nr and len(add)==len(set(add))>=nr and (na is None or len(add)==na), ('Dubluri sau cantități',k))
        need(set(add)==set(ids[k]) and not known.intersection(add) and all(n.startswith(k+'_I1_') for n in add), k)
        need(set(rem)<=set(old) and not removed.intersection(rem), ('Înlocuire ambiguă',k))
        patterns = ('LF_Punte','LF_Sablon','LF_Bloc') if k==lf else ('Presoare · 50 ',)
        need(set(rem)=={n for n in old if n.startswith(patterns)}, ('Altă listă de retrageri',k))
        for target,new in zip(rem,add):
            result[old[target]] = k,new
        result.extend((k,n) for n in add[nr:])
        known.update(add)
        removed.update(rem)
    need(len(result)==1165-15+sum(len(ids[k]) for k in MOD) and {n for _,n in result}==known-removed, 'Bilanț scenă')
    return result


def merge(docs, ids, manifests):
    order = placements(ids, manifests)
    g = {'scene':0,'scenes':[{'nodes':[0]}], 'asset':{'version':'2.0', 'generator':'ATF-01 C380-I1 | W700 | 47 | B0 | LFM-C + E50'},
         'nodes':[{'name':'world','children':list(range(1,len(order)+1))}],
         'meshes':[], 'accessors':[], 'bufferViews':[], 'materials':[]}
    blob = bytearray()
    cache = {}

    def remap(group, source, idx):
        key = (group, source, idx)
        if key in cache:
            return cache[key]
        src, binary = docs[source]
        need(0 <= idx < len(src[group]), key)
        item = deepcopy(src[group][idx])
        if group == 'accessors':
            need('sparse' not in item, key)
            item['bufferView'] = remap('bufferViews', source, item['bufferView'])
        elif group == 'bufferViews':
            start, length = item['byteOffset'],item['byteLength']
            need(item['buffer']==0 and 0<=start<start+length<=len(binary),key)
            item['byteOffset'] = len(blob)
            blob.extend(binary[start:start+length])
            blob.extend(b'\0' * (-length%4))
        else:
            need('Texture' not in json.dumps(item), 'Textură neprevăzută')
        cache[key] = len(g[group])
        g[group].append(item)
        return cache[key]

    for i,(k,name) in enumerate(order):
        m = deepcopy(docs[k][0]['meshes'][ids[k][name]])
        p, = m['primitives']
        p['indices'] = remap('accessors', k, p['indices'])
        p['attributes'] = {a:remap('accessors', k, j) for a,j in p['attributes'].items()}
        if 'material' in p:
            p['material'] = remap('materials', k, p['material'])
        g['meshes'].append(m)
        g['nodes'].append({'name': name,'mesh':i})
    g['buffers'] = [{'byteLength':len(blob)}]
    return encode(g,blob)


def partial(lf=DEFAULT_LF, lf_step=None):
    # Numai cele două STEP-uri preexistente. Fără transformare, fuziune sau conversie GLB.
    import build123d as b
    source = Path(lf_step) if lf_step else I1/lf/(lf+'_700.step')
    groups = [b.import_step(f) for f in [source,E50_STEP]]
    groups[0].label = lf+'700_I1'
    groups[1].label = 'E50_I1'
    asm = b.Compound(label='PARTIAL_C380_I1_'+lf+'700_E50', children=groups)
    expected = json.loads((I1/lf/'overlay.json').read_text(encoding='utf-8'))['add_nodes']
    need({p.label for p in groups[0].children}==set(expected), 'Nume STEP diferite față de manifest')
    need(len(asm.solids())==len(expected)+86 and b.export_step(asm,D/f'C380-I1_PARTIAL_{lf}700_E50.step'), 'Export STEP')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lf', choices=LF_CHOICES,default=DEFAULT_LF)
    parser.add_argument('--lf-step',type=Path,help='Sursa STEP alternativă a modulului ales')
    parser.add_argument('--check', action='store_true', help='Compară GLB octet cu octet, fără a scrie')
    parser.add_argument('--step', action='store_true', help='Exportă și ansamblul parțial LFM700 + E50')
    args = parser.parse_args()
    if args.check and args.step:
        parser.error('Pentru verificarea STEP folosiți test_integrare.py')
    result = merge(*sources(args.lf))
    if args.check:
        need(result==MODEL.read_bytes(), 'GLB diferit de reconstrucție')
    else:
        MODEL.write_bytes(result)
        if args.step:
            partial(args.lf,args.lf_step)
    print(MODEL.name, len(result), sha(result))


if __name__=='__main__':
    main()
