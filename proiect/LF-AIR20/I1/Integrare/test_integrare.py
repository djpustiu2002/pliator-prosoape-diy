"""Verifică GLB recitit. Opțional verifică și STEP-ul parțial și varianta W500."""
import argparse
from copy import deepcopy
import json
import numpy as np
import trimesh as tr
from integrare import DEFAULT_LF, LF_CHOICES, MODEL, D, I1, sources, glb, merge, need, sha, leaves, placements


def signature(doc, idx):
    # Înlocuiește toate referințele locale cu datele adresate, înainte de comparație.
    g,b = doc
    def raw(i):
        a = g['accessors'][i].copy()
        v = g['bufferViews'][a.pop('bufferView')].copy()
        start = v.pop('byteOffset')
        end = start+v['byteLength']
        need(start%4==0 and end<=len(b), 'Lungime sau aliniere')
        return a, v, sha(b[start:end])
    obj = deepcopy(g['meshes'][idx])
    p, = obj['primitives']
    p['indices'] = raw(p['indices'])
    p['attributes'] = {k:raw(v) for k,v in p['attributes'].items()}
    if 'material' in p:
        p['material'] = g['materials'][p['material']]
    return obj


def xyz(mesh):
    return mesh.vertices[:,[0,2,1]]*[1000,-1000,1000]


def pairs(a,b):
    keys = list(b)
    bbs = np.array(list(b.values()))
    for name,box in a.items():
        gaps = np.linalg.norm(np.maximum(0, np.maximum(box[0]-bbs[:,1],bbs[:,0]-box[1])),axis=1)
        for j,g in enumerate(gaps):
            yield float(g), name, keys[j]


def check(lf, with_step, lf500):
    docs, ids, meta = sources(lf)
    data = MODEL.read_bytes()
    need(merge(docs,ids,meta)==data, 'Reconstrucția diferă')
    out = glb(data)
    actual = leaves(out[0],True)
    old = set(ids['M'])-set(meta[lf]['remove_nodes'])-set(meta['E50']['remove_nodes'])
    need(len(old)==1150 and set(actual)==old|set(ids[lf])|set(ids['E50']), 'Nume diferite')
    need(not any(n.startswith('F12') for n in actual),'F12 este altă opțiune')
    need(not any(n.startswith('LF_I1_') for n in actual), 'LF manual nu aparține I1')
    need({'LFM_I1_Motor','LFM_I1_Curea_160','LFM_I1_Encoder','LFM_I1_Frana_arc',
          'LFM_I1_S_Cititor','LFM_I1_D_Cititor','E50_I1_01_Covor'} <= set(actual), 'Acționare incompletă')
    unique = set()
    for k,names in [('M',old),(lf,ids[lf]),('E50',ids['E50'])]:
        for n in names:
            if k=='M': need(ids[k][n]==actual[n], n)
            ref = signature(docs[k],ids[k][n])
            need(signature(out,actual[n])==ref, ('Date modificate',n))
            p, = ref['primitives']
            key = p['attributes']['POSITION'][2],p['indices'][2]
            need(key not in unique, ('Dublură geometrică',n))
            unique.add(key)
    # Teste negative: înlocuirea unui element reținut și repetarea unui ID.
    for field in ['remove_nodes','add_nodes']:
        bad=deepcopy(meta)
        bad[lf][field][0]='LF_S700' if field=='remove_nodes' else bad[lf][field][1]
        try: placements(ids,bad)
        except ValueError: pass
        else: raise AssertionError(field)
    scene=tr.load_scene(MODEL,process=False)
    need(len(scene.geometry)==len(actual) and set(scene.graph.nodes_geometry)==set(actual),'Scenă')
    parts,stats={},{}
    for k,names in [('M',old),(lf,ids[lf]),('E50',ids['E50'])]:
        t=deg=open_count=0
        for n in sorted(names):
            mat,key = scene.graph[n]; m=scene.geometry[key]
            need(np.array_equal(mat,np.eye(4)),n)
            m.vertices=xyz(m)
            t+=len(m.faces); deg+=int(np.count_nonzero(m.area_faces==0));open_count+=int(not m.is_volume)
            parts[n]=m
        if k!='M': need(deg==open_count==0, k)
        stats[k]=dict(noduri=len(names),triunghiuri=t,degenerate=deg,fara_volum_brut=open_count)
    allbb=np.array([p.bounds for p in parts.values()]); lo=allbb[:,0].min(0);hi=allbb[:,1].max(0)
    need(np.allclose([lo,hi],[[-125,-1050,0],[1525,3751.524,1268]],atol=.001,rtol=0), 'Gabarit schimbat')
    for n,x in [('LF_S700',498),('LF_D700',902)]:
        need(abs(parts[n].bounds[:,0].mean()-x)<.001,n)
    box={k:{n:parts[n].bounds for n in names} for k,names in [(lf,ids[lf]),('E50',ids['E50'])]}
    glb_pairs=sorted(pairs(box[lf],box['E50']))
    need(glb_pairs[0][0]>0, 'Se cere detalierea interfeței dintre module')
    r=dict(sha256=sha(data),varianta=lf,total=len(actual),grupe=stats,pozitii_unice=len(unique),
           minim_mm=lo.round(3).tolist(),maxim_mm=hi.round(3).tolist(),XYZ_mm=(hi-lo).round(3).tolist(),
           LF_E50_GLB=dict(perechi=len(glb_pairs), intersectii=0, limita_cutii_mm=round(glb_pairs[0][0],3)))
    if with_step:
        import build123d as b
        asm=b.import_step(D/f'C380-I1_PARTIAL_{lf}700_E50.step')
        left,right=asm.children
        need(len(asm.solids())==len(actual)-1150,'Numărul solidelor')
        for k,grp in [(lf,left),('E50',right)]:
            need({p.label for p in grp.children}==set(ids[k]),'Numele pieselor')
            for p in grp.children:
                need(p.is_valid and p.volume>0 and abs(parts[p.label].volume/p.volume-1)<.003,p.label)
        for w,grp in [(700,left),(500,b.import_step(lf500 or I1/lf/f'{lf}_500.step'))]:
            u={p.label:p for p in grp.children};v={p.label:p for p in right.children}
            def boxes(s):
                return {n:np.array([tuple(bb.min),tuple(bb.max)]) for n,p in s.items() for bb in [p.bounding_box()]}
            aabb=sorted(pairs(boxes(u),boxes(v)))
            need(aabb[0][0]>0,'Interferență posibilă')
            q=dict(perechi=len(aabb),intersectii=0,limita_cutii_mm=round(aabb[0][0],3),minim_mm=round(grp.distance_to(right),3))
            if w==700: need(q['minim_mm']>=r['LF_E50_GLB']['limita_cutii_mm']-.15,'Abatere STEP/GLB')
            if lf=='LFM':
                a,c=boxes(u)['LFM_I1_S_Patina'],boxes(u)['LFM_I1_D_Patina']
                q['g_mm']=round(float(c[1,0]-a[0,0]),3)
                need(abs(q['g_mm']-(w/3-10))<.001,w)
            r['LF_E50_STEP_W'+str(w)]=q
    return r

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lf',choices=LF_CHOICES,default=DEFAULT_LF)
    parser.add_argument('--step',action='store_true')
    parser.add_argument('--lf500',type=str)
    parser.add_argument('--write',action='store_true')
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    result=json.dumps(check(args.lf,args.step,args.lf500),indent=2,ensure_ascii=False)+'\n'
    path=D/'Verificari.json'
    if args.check: need(result==path.read_text(encoding='utf-8'),'Raportul nu se reproduce')
    elif args.write: path.write_text(result,encoding='utf-8')
    print(result)
