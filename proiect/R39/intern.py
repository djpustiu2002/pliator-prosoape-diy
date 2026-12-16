"""Control suplimentar între solide din același grup, fără excluderi automate."""
from audit_cad import D,M,GROUPS,run,solids,checks
import tempfile,json
def report():
    clashes=[]
    n=0
    with tempfile.TemporaryDirectory() as d:
        for name in GROUPS:
            cases=[(500,5,'feed')]
            if name in ('noses','saddles','cylinder_envelope','guide_moving','template_proxy'):
                cases.extend([(1000,3,'left'),(500,8,'right')])
            for w,h,ph in cases:
                p=__import__('pathlib').Path(d)/'q.csg'
                run(M/'LF_29.scad',p,dict(part=name,W=w,layer=h,phase=ph,progress=1))
                s=solids(p)
                for i,k in enumerate(s):
                    r=checks('a','b',{'a':[k],'b':s[i+1:]})
                    n+=r['perechi_candidate']
                    for j in r['intersectii']:
                        j['corpuri']=[i+1,i+1+j['corpuri'][1]]
                        clashes.append(dict(grup=name,W=w,h=h,faza=ph,**j))
    (D.parent/'build/Audit_intern_scurt.json').write_text(json.dumps(dict(candidate=n,intersectii=clashes),indent=2)+'\n')
    print(n,len(clashes))
if __name__=='__main__':report()
