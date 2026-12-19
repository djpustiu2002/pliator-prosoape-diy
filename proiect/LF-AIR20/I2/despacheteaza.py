"""Python 3.10+, numai bibliotecă standard. Fără rețea. Rulează din orice director.
Restaurează STEP și GLB, verifică amprentele și produce K36/ATF-01.html autonom.
--doar-viewer nu extrage STEP; --actualizeaza permite refacerea exporturilor locale diferite din XZ.
"""
from pathlib import Path
import hashlib,json,base64,lzma,sys,csv,struct,re
D=Path(__file__).resolve().parent;K=D/'K36';V=K/'Viewer'
def read(p):return json.loads(p.read_text(encoding='utf8'))
def digest(a):return hashlib.sha256(a).hexdigest()
def check(test,msg):
    if not test:raise SystemExit('STOP: '+str(msg))
sha={}
for w in (500,700):
    t=read(K/f'Export{w}.json');sha[K/t['step']]=t['sha256']
    for m,d in t['module'].items():
        root={'C':D/'F2','F1':D/'F1'}.get(m,K);dest=root/d['sursa']
        check(sha.setdefault(dest,d['sha256'])==d['sha256'],m)
glb=K/'C380-I2.glb';report=read(K/'GLB.json');sha[glb]=report['sha_glb'];check(report['sha_step']==sha[K/'ATF-01_C380-I2_W700.step'],'sursa GLB')
for a in sorted(D.glob('*/*.xz')):
    p=a.with_suffix('')
    if p.suffix.lower() not in ('.step','.glb') or ('--doar-viewer' in sys.argv and p!=glb):continue
    data=lzma.decompress(a.read_bytes());h=digest(data)
    if p in sha:check(h==sha.pop(p),a)
    if not p.exists() or '--actualizeaza' in sys.argv:p.write_bytes(data)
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
cycles=read(D/'Control/cicluri.json');js='const LOT='+json.dumps(cycles,separators=(',',':'))+';\n';(V/'cicluri.js').write_text(js,encoding='utf8')
text=(V/'index.html').read_text(encoding='utf8');model='window.MODEL="'+base64.b64encode(raw).decode('ascii')+'";'
def inline(m):
    f=m.group(1);s=model if f=='model.js' else (V/f).read_text(encoding='utf8')
    return '<script>'+s.replace('</script','<\\/script')+'</script>'
text=re.sub(r'<script src="([\w.-]+)"></script>',inline,text)
text=text.replace('<title>', '<!-- '+(V/'LICENSE').read_text(encoding='utf8')+' -->\n<title>',1)
check('<script src' not in text and 'window.MODEL="Z2xU' in text,'HTML')
(K/'ATF-01.html').write_text(text,encoding='utf8');print('Deschideți local:',K/'ATF-01.html')
