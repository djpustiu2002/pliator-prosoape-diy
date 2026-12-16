"""R39-C. Discrete CAD checks of the LF working group, mm."""
from pathlib import Path
import tempfile,json,sys,itertools
D=Path(__file__).resolve().parent
M=D.parent/'modules'/'LF39'
sys.path.insert(0,str(D.parent/'tools'))
from r16_drive_audit import run,solids
from r14_mesh import export_assembly
from r14_coliziuni import checks
GROUPS='shell structure template_proxy guide_fixed motor transfers saddles noses knife-S knife-D guide_moving cylinder_envelope'.split()
extra={'operator':(M.parent/'Alimentare'/'R17_Alimentare.scad',dict(mode='all')),
       'frame':(M.parent/'Cadru'/'Cadru_comun.scad',dict(part='all'))}
def study(quick=False):
    variants=[(w,h) for h in (5,8,3) for w in (500,1000,700,900)]
    if quick: variants=variants[:2]
    sets=[]; memo={}; tested={};problems={}; candidates=0; internal=[]; ic=0
    with tempfile.TemporaryDirectory() as tmp:
        def get(name,w,h,ph,k,t):
            nonlocal ic
            f=M/'LF_29.scad'
            kw={'part':name}
            if name in extra:f,kw=extra[name]
            if name in ('template_proxy','noses','saddles','cylinder_envelope','guide_moving','knife-S','knife-D'):kw.update(W=w,layer=h)
            if name=='shell':kw['takeup']=t
            if name in ('guide_moving','cylinder_envelope') or name=='knife-S' and ph=='left' or name=='knife-D' and ph=='right':
                if ph not in ('feed','lift','out'):kw.update(phase=ph,progress=k)
            key=name,tuple(kw.items())
            if key not in memo:
                p=Path(tmp)/f'{len(memo)}.csg'
                run(f,p,kw)
                memo[key]=(p,solids(p))
                assert memo[key][1],key
                # Check once per distinct set of bodies, including all motion positions.
                if name not in extra:
                    S=memo[key][1]
                    for i,k0 in enumerate(S):
                        a=checks('a','b',{'a':[k0],'b':S[i+1:]})
                        ic+=a['perechi_candidate']
                        for e in a['intersectii']:
                            e['corpuri']=[i+1,i+1+e['corpuri'][1]]
                            internal.append(dict(grup=name,setari=kw,**e))
            return memo[key]
        def pose(w,h,ph='feed',k=0,t=0):
            nonlocal candidates
            label=f'{w}/{h}/{ph}/{k:.3f}/{t}'
            paths={}; bodies={}
            for name in GROUPS+list(extra):
                paths[name],bodies[name]=get(name,w,h,ph,k,t)
            sets.append(label)
            for a,b in itertools.combinations(paths,2):
                if a in extra or b in extra and a not in ['noses','saddles','transfers','shell','knife-S','knife-D','template_proxy','structure','cylinder_envelope','guide_moving','guide_fixed']:continue
                key=(paths[a],paths[b])
                if key not in tested:
                    data=checks(a,b,bodies)
                    candidates+=data['perechi_candidate']
                    tested[key]=data['intersectii']
                if tested[key]:
                    desc=a+' / '+b
                    if desc not in problems:print(label,desc,tested[key][0],flush=True)
                    problems.setdefault(desc,{}).update({label:tested[key]})
            if not quick and h==5 and t==0 and (w in (500,700,900,1000) and ph=='feed' or w==500 and k==1):
                items={name:paths[name] for name in GROUPS}
                export_assembly(M/f'LF39C_{w}_{ph}.glb',items,items)
        for w,h in variants:
            pose(w,h)
            for side in ('left','right'):
                for j in ([1] if quick else range(1,7)):
                    pose(w,h,side,j if quick else j/6)
            print(w,h,len(sets),len(problems),flush=True)
        if not quick:
            for w in range(525,1000,25):
                if w not in (700,900):pose(w,5)
            for t in [-6,1]:pose(1000,8,'right',1,t)
        out=dict(revizie='R39-C',prag_mm3=0.5,cazuri=sets,teste_unice=len(tested),candidate=candidates,interferente=problems,grupe=GROUPS)
        print(len(sets),len(tested),candidates,len(problems))
        if not quick:(D/'Audit_intern.json').write_text(json.dumps(dict(candidate=ic,intersectii=internal),indent=2)+'\n')
        if not quick:(D/'Audit_CAD.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n','utf8')
    print("Interferente interne:",len(internal))
    if problems or internal:sys.exit(1)
if __name__=='__main__':study('--rapid' in sys.argv)
