// SKF FYTB 20 TF. X=0 is the mounting face; +X is the locking side.
// Catalog fit envelope, not OEM casting geometry.
function skf_fytb20_depth() = 29.5;
function skf_fytb20_lock_face() = 37.3;
function skf_fytb20_pitch() = 90;

module skf_fytb20_x(d,l,x) {
    translate([x,0,0]) rotate([0,90,0]) cylinder(d=d,h=l);
}
module skf_fytb20_radial(x,angle,r) {
    translate([x,0,0]) rotate([angle-90,0,0]) translate([0,0,r]) children();
}
module skf_fytb20_outline() {
    difference() {
        hull() {
            circle(d=60.5);
            for(y=[-45,45]) translate([y,0]) circle(d=22);
        }
        circle(d=47);
        for(y=[-45,45]) translate([y,0]) circle(d=11.5);
    }
}
module skf_fytb20_housing() {
    color("#31596a") {
        difference() {
            multmatrix([[0,0,1,0],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
                linear_extrude(11) skf_fytb20_outline();
            skf_fytb20_x(50.8,3.3,-.1);
        }
        difference() {
            translate([11,0,0]) rotate([0,90,0])
                cylinder(d1=60.5,d2=58,h=18.5);
            skf_fytb20_x(47,18.7,10.9);
        }
    }
    color("#859198") skf_fytb20_radial(20,45,29.3) {
        cylinder(d=7/cos(30),h=2.8,$fn=6);
        translate([0,0,2.7]) cylinder(d1=6.5,d2=4.7,h=2.5);
        translate([0,0,5.1]) cylinder(d=6.5,h=1.6);
    }
}
module skf_fytb20_insert(clock=0) {
    color("#5f7783") difference() {
        skf_fytb20_x(47,14,12);
        skf_fytb20_x(28.2,14.2,11.9);
    }
    color("#a4b9be") difference() {
        skf_fytb20_x(28.2,31,6.3);
        skf_fytb20_x(20,31.2,6.2);
        for(a=[clock,clock+120])
            skf_fytb20_radial(32.8,a,9.95) cylinder(d=6,h=4.5);
    }
    // Both M6×0.75 screw sockets are recessed, AF3, axis 4.5 from the face.
    color("#45555e") for(a=[clock,clock+120])
        skf_fytb20_radial(32.8,a,10) difference() {
            cylinder(d=5.8,h=4.05);
            translate([0,0,2.0]) cylinder(d=3/cos(30),h=2.15,$fn=6);
        }
}
module skf_fytb20_unit(mount_clock=0) {
    rotate([mount_clock,0,0]) skf_fytb20_housing();
    skf_fytb20_insert();
}
