"""Profile CAD de studiu, fara compensarea taierii sau simplificari pentru CNC."""
import csv
from audit_cad import D,M,run
from r16_drive_audit import dxf_segments
items={'knife':(2,2.5),'cheek-front':(2,5),'cheek-back':(2,5),'feet':(4,8),
       'rail-plate':(4,6),'former-flat':(2,4),'former-moving':(2,7),
       'former-gusset':(4,6),'former-foot':(2,6),'motor':(1,10),'transfer-in':(1,1.35),
       'nas-baza':(4,6),'nas-sanie':(4,12)}
if __name__=='__main__':
    dst=D/'atelier'/'DXF_studiu'
    dst.mkdir(parents=True,exist_ok=True)
    with (dst.parent/'Profile.csv').open('w',encoding='utf-8-sig',newline='') as f:
        wr=csv.writer(f,delimiter=';')
        wr.writerow(['profil','buc','grosime_mm','X_mm','Y_mm','contururi','segmente','statut'])
        for name,(n,t) in items.items():
            p=dst/(name+'.dxf')
            run(M/'LF_29.scad',p,dict(part='dxf-'+name))
            r=dxf_segments(p)
            a,b,c,d=max(r['limite'],key=lambda x:(x[2]-x[0])*(x[3]-x[1]))
            wr.writerow([name,n,t,round(c-a,3),round(d-b,3),r['contururi'],r['linii'],'STUDIU'])
            print(name,r['contururi'])
