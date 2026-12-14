// Manufacturer CAD in its own XYZ; the mounting plane is source Z=-8.
// Run proiect/tools/genereaza_catalog_asahi.py to prepare the local STL solids.

module asahi_kfl(q,x,d,phase,axial_sign){
    stock=d==20?"KFL004":"KFL005";
    path=str("../../build/catalog_asahi/",stock);
    multmatrix([[0,0,axial_sign,x+8*axial_sign],
                [1,0,0,q.x],[0,1,0,q.y],[0,0,0,1]])
        rotate([0,0,phase]){
            color("#52786b") import(str(path,"-corp.stl"));
            // The producer's insert solid already contains the two locking screws.
            color("#a4b9bf") import(str(path,"-insert.stl"));
        }
}

module kfl004(q,x,phase=0,sign=1) asahi_kfl(q,x,20,phase,sign);
module kfl005(q,x,phase=0,sign=1) asahi_kfl(q,x,25,phase,sign);
