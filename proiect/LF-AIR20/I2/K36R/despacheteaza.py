"""Python 3.10+, numai bibliotecă standard. Fără rețea. Rulează din orice director.
Restaurează STEP și GLB, verifică amprentele și produce ATF-01-K36R.html autonom.
--doar-viewer nu extrage STEP; --actualizeaza permite refacerea exporturilor locale diferite din XZ.
"""
from pathlib import Path
import hashlib,json,base64,lzma,sys,csv,struct,re
K=Path(__file__).resolve().parent;D=K.parent;V=K/'Viewer';lib=D/'K36'/'Viewer'
def read(p):return json.loads(p.read_text(encoding='utf8'))
def digest(a):return hashlib.sha256(a).hexdigest()
def check(test,msg):
    if not test:raise SystemExit('STOP: '+str(msg))
sha={}
for w in (500,700):
    t=read(K/f'Export{w}.json');sha[K/t['step']]=t['sha256']
    for m,d in t['module'].items():
        root={'C':K/'C','AB':K/'AB','E':K/'E','F1':D/'F1'}.get(m,D/'K36');dest=root/d['sursa']
        check(sha.setdefault(dest,d['sha256'])==d['sha256'],m)
glb=K/'C380-I2R.glb';report=read(K/'GLB.json');sha[glb]=report['sha_glb'];check(report['sha_step']==sha[K/'ATF-01_C380-I2R_W700.step'],'sursa GLB')
alt=K/'C380-I2R_W500.glb';report5=read(K/'GLB_W500.json');sha[alt]=report5['sha_glb'];check(report5['sha_step']==sha[K/'ATF-01_C380-I2R_W500.step'],'sursa GLB500')
for p in list(sha):
    if '--doar-viewer' in sys.argv and p not in (glb,alt):continue
    a=Path(str(p)+'.xz')
    parts=[Path(str(a)+v) for v in ('.001','.002')] if p in (glb,alt) else [a]
    data=lzma.decompress(b''.join(v.read_bytes() for v in parts));h=digest(data)
    check(h==sha.pop(p),a)
    if not p.exists() or ('--actualizeaza' in sys.argv and K in p.parents):p.write_bytes(data)
    check(digest(p.read_bytes())==h,f'{p} diferă de arhivă. Salvați modificările înainte de restaurare.');print('OK',p.relative_to(D),h)
check(not sha or '--doar-viewer' in sys.argv,sha)
raw=glb.read_bytes();check(digest(raw)==report['sha_glb'],'GLB');magic,version,size,lenj,kind=struct.unpack('<4sIIII',raw[:20]);check((magic,version,size,kind)==(b'glTF',2,len(raw),0x4e4f534a),'antet GLB')
g=json.loads(raw[20:20+lenj]);ns=g['nodes'];leaves={}
for node in ns:
    if 'mesh' in node:continue
    check(node['name'] in t['module'] and len(node['children'])==t['module'][node['name']]['solide'],node['name'])
    for ix in node['children']:
        n=ns[ix];check(n['name'] not in leaves,n['name']);leaves[n['name']]=node['name']
        mat=g['meshes'][n['mesh']]['primitives'][0]['material'];check(g['materials'][mat]['pbrMetallicRoughness']['baseColorFactor'][3]>0,n['name'])
with (K/'BOM700.csv').open(encoding='utf8') as f:check(leaves=={row['id']:row['modul'] for row in csv.DictReader(f,delimiter=';')},'arbore BOM')
print('GLB',len(leaves),'repere,',len(g['materials']),'materiale')
cycles=read(K/'Control/cicluri.json');mot={i:read(K/i/'miscare.json') for i in ['E','AB','C']};js='const MOT='+json.dumps(mot,separators=(',',':'))+';\n'+'const LOT='+json.dumps(cycles,separators=(',',':'))+';\n';(V/'cicluri.js').write_text(js,encoding='utf8')
text=(V/'index.html').read_text(encoding='utf8').replace('../../K36/Viewer/','');model='window.MODEL="'+base64.b64encode(raw).decode('ascii')+'";'
# Înlocuim toate cele 177 geometrii LF cu cele din al doilea STEP, inclusiv faza curelei.
# Restul modulelor sunt identice binar la nivel de STEP sursă.
t5=read(K/'Export500.json');check(all(t5['module'][m]['sha256']==t['module'][m]['sha256'] for m in t['module'] if m!='LF'),'module comune')
r5=alt.read_bytes();magic,version,size,lenj,kind=struct.unpack('<4sIIII',r5[:20]);check((magic,version,size,kind)==(b'glTF',2,len(r5),0x4e4f534a),'antet W500')
u=json.loads(r5[20:20+lenj]);buf=memoryview(r5)[28+lenj:];piese={};num=0
for obj in u['nodes']:
    if 'mesh' not in obj:continue
    k=obj['name'];prim=u['meshes'][obj['mesh']]['primitives'][0];num+=1
    if leaves[k]!='LF':continue
    check('matrix' not in obj and prim['mode']==4,k);arr=[]
    for ai,typ,comp in [(prim['attributes']['POSITION'],'VEC3',5126),(prim['indices'],'SCALAR',5125)]:
        ac=u['accessors'][ai];bv=u['bufferViews'][ac['bufferView']];off=bv.get('byteOffset',0)+ac.get('byteOffset',0);ln=ac['count']*(12 if typ=='VEC3' else 4)
        check(ac['type']==typ and ac['componentType']==comp and not bv.get('byteStride') and off+ln<=len(buf),k)
        arr.append(base64.b64encode(buf[off:off+ln]).decode('ascii'))
    piese[k]=arr
check(num==len(leaves) and set(piese)=={n for n,m in leaves.items() if m=='LF'},'LF500')
model+='window.LF500='+json.dumps(piese,separators=(',',':'))+';'
def inline(m):
    f=m.group(1);s=model if f=='model.js' else ((V if f in ('app.js','cicluri.js') else lib)/f).read_text(encoding='utf8')
    return '<script>'+s.replace('</script','<\\/script')+'</script>'
text=re.sub(r'<script src="([\w.-]+)"></script>',inline,text)
text=text.replace('<title>', '<!-- '+(lib/'LICENSE').read_text(encoding='utf8')+' -->\n<title>',1)
check('<script src' not in text and 'window.MODEL="Z2xU' in text,'HTML')
(K/'ATF-01-K36R.html').write_text(text,encoding='utf8');print('Deschideți local:',K/'ATF-01-K36R.html')
