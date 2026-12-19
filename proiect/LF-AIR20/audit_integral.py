from ansamblu import *
import hashlib
def scan():
    sc=tr.load(str(dest/'C380_700.glb'),force='scene',process=False)
    pieces=[]
    for n,m in sc.geometry.items():
        m.vertices=world(m.vertices)
        sub=solids(m)
        assert sub,n
        for k,(h,box) in enumerate(sub):
            pieces.append([n+'@'+str(k),h,box])
    print('solids',len(pieces),flush=True)
    b=np.array([p[2] for p in pieces])
    ntest=0
    leaks=[]; contacts=[]; connect=[set() for _ in pieces]
    for i,(name,h,box) in enumerate(pieces):
        overlap=np.minimum(box[3:],b[:,3:])-np.maximum(box[:3],b[:,:3])
        for j in np.where((overlap>-.25).all(axis=1))[0]:
            if j<=i:continue
            key,g,bb=pieces[j]
            ntest+=1
            if (overlap[j]>.03).all():
                common=h^g
                if common.volume()>.5:
                    leaks.append((name,key,round(common.volume(),3)))

            gap=h.min_gap(g,.26)
            if gap<.25:
                contacts.append((name,key,round(gap,3)))
                connect[i].add(j);connect[j].add(i)
    print('tested',ntest,'anomalies',len(leaks),'contacts',len(contacts))
    visited=set(); comp=[]
    for i in range(len(pieces)):
        if i in visited:continue
        queue={i};cc=set()
        while queue:
            curr=queue.pop()
            cc.add(curr)
            queue.update(connect[curr]-cc)
        visited.update(cc);comp.append([pieces[j][0] for j in cc])
    comp.sort(key=len,reverse=True)
    print('components',len(comp),[[len(c),c[:3]] for c in comp[:30]])
    target=dest/'Audit_integral.json'
    target.write_text(json.dumps(dict(sha256=hashlib.sha256((dest/'C380_700.glb').read_bytes()).hexdigest(),
        solide=len(pieces),perechi_candidate=ntest,contacte_025=len(contacts),componenta_principala=len(comp[0]),
        grupuri_separate=comp[1:],semnale=sorted(leaks,key=lambda t:-t[2])),indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
if __name__=='__main__':scan()