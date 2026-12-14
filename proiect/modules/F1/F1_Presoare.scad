// Passive vertical travel of the F1 presser. Local datum Y/Z in mm.
// Spacers keep the retaining washers clear of the fixed side wall.
function pz_min(s)=s==0?-6:0;
function pz_max(s)=s==0?10:16;
function pz_travel(s)=pz_max(s)-pz_min(s);
function pz_clamps(s)=s==0?[[2528,1010],[2610,1060],[2701,1035],[2774,1010]]:
                         [[2901,970],[3050,1020],[3275,1025],[3455,1035],[3606,1024]];
function pz_jacks(s)=s==0?[[2608,978],[2698,956]]:[[3015,957],[3455,964]];
function pz_mount(q)=[[q.x-10,q.y-45],[q.x+10,q.y-45]];
function pz_tension(i)=i==0?12:0;
function pz_four(p,dy,dz)=[[p.x-dy,p.y],[p.x+dy,p.y],[p.x-dy,p.y+dz],[p.x+dy,p.y+dz]];
function f1_bearing_angles(s,upper=false)=upper ? (s==0?[60,30]:[120,60,60]) :
                                                 (s==0?[120,75,90,90,0]:[60,0,90,90,90]);
function f1_bearing_points(p,angle)=[for(sign=[-1,1]) [p.x,p.y]+sign*35.5*[cos(angle),sin(angle)]];

module pz_yz(x,t) { multmatrix([[0,0,1,x],[1,0,0,0],[0,1,0,0],[0,0,0,1]]) linear_extrude(t) children(); }
module pz_dot(q,d) { translate(q) circle(d=d,$fn=64); }
module pz_pin(x,l,q,d) { pz_yz(x,l) pz_dot(q,d); }
module pz_hole(q,d,dy=0,dz=0) { hull() for(p=pz_four(q,dy,dz)) pz_dot(p,d); }

module f1_bearing_countersink(x,q,travel=[0,0]) {
    // ISO 10642 M8, Ø16.65 seat at the outward face over a Ø9 clearance hole.
    hull() for(sign=[-1,1])
        translate([x-.02,q.x+sign*travel.x,q.y+sign*travel.y])
            rotate([0,90,0]) cylinder(d1=16.69,d2=9,h=3.845,$fn=64);
}

module pz_outline(s,axles) {
    // Keep material around the highest settings and the fixed jack lugs.
    for(i=[0:len(axles)-1])
        for(p=pz_four(axles[i],pz_tension(i),pz_travel(s))) pz_dot(p+[0,pz_min(s)],98);
    for(q=pz_clamps(s)) pz_hole(q+[0,pz_min(s)],28,0,pz_travel(s));
    for(q=pz_jacks(s)) {
        pz_hole(q+[0,4+pz_min(s)],34,0,pz_travel(s));
        for(p=pz_mount(q)) pz_dot(p,18);
    }
}

module pz_fixed_cut(s,axles) {
    for(i=[0:len(axles)-1]) {
        pz_hole(axles[i]+[0,pz_min(s)],30,pz_tension(i),pz_travel(s));
        // The narrow opening is for the hex key. The screw head is flush in the slide.
        for(p=f1_bearing_points(axles[i],f1_bearing_angles(s,true)[i]))
            pz_hole(p+[0,pz_min(s)],9,pz_tension(i),pz_travel(s));
    }
    for(q=pz_clamps(s)) pz_hole(q+[0,pz_min(s)],10.2,0,pz_travel(s));
    for(q=pz_jacks(s)) {
        translate([q.x-10.4,q.y+pz_min(s)-.4]) square([20.8,pz_travel(s)+8.8]);
        for(p=pz_mount(q)) pz_dot(p,6.6);
    }
}

module pz_slide(s,axles,transfer_mounts) {
    difference() {
        hull() {
            for(i=[0:len(axles)-1]) {
                pz_hole(axles[i],86,pz_tension(i));
                // Leave at least 3.675 mm of stock outside each Ø16.65 countersink.
                for(p=f1_bearing_points(axles[i],f1_bearing_angles(s,true)[i]))
                    pz_hole(p,24,pz_tension(i));
            }
            for(q=pz_clamps(s)) pz_dot(q,26);
            for(q=pz_jacks(s)) pz_dot([q.x,q.y+6],28);
        }
        for(i=[0:len(axles)-1]) {
            pz_hole(axles[i],30,pz_tension(i));
            for(p=f1_bearing_points(axles[i],f1_bearing_angles(s,true)[i]))
                pz_hole(p,9,pz_tension(i));
        }
        // M8 fixes the shoulder sleeve to the moving cheek, leaving axial float.
        for(q=pz_clamps(s)) pz_dot(q,6.8);
        for(q=transfer_mounts)
            pz_hole(q-[0,pz_max(s)],24,0,pz_travel(s));
        if(s==1) hull() {
            // Clearance at the lower edge for the inside flange of roller 20.1.
            // The old B transfer fastener also cleared this flange. Keep an
            // independent relief over the full slide travel after moving it.
            pz_hole([2900,937-pz_max(s)],24,0,pz_travel(s));
            pz_dot([2913,911],12);
            pz_dot([2913,921],12);
        }
    }
}

module pz_lug_base() {
    difference() {
        square([24,34]);
        translate([11,17]) circle(d=8.6,$fn=64);
    }
}

module pz_lug_wall() {
    difference() {
        square([34,26]);
        for(y=[7,27]) translate([y,8]) circle(d=6.6,$fn=64);
    }
}

module pz_jack_pad() { square([32,20]); }

module pz_jack(q,h,stop) {
    // Two fixed plates welded edge to edge, each shoe fastened to the cheek.
    color("#617e83") {
        translate([397,q.x-17,q.y-40]) linear_extrude(10) pz_lug_base();
        pz_yz(421,6) translate([q.x-17,q.y-53]) pz_lug_wall();
    }
    color("#7b898d") {
        for(p=pz_mount(q)) {
            pz_pin(415,6,p,10);
            pz_pin(421,20,p,6);
            pz_yz(435,5) difference() {
                pz_dot(p,11.55);
                pz_dot(p,6.6);
            }
        }
        translate([408,q.x,q.y+stop-70]) cylinder(d=8,h=70,$fn=48);
        translate([408,q.x,q.y+stop-75.3]) cylinder(d=15,h=5.3,$fn=6);
        for(z=[q.y-46.5,q.y-30]) translate([408,q.x,z])
            linear_extrude(6.5) difference() {
                circle(d=15,$fn=6);
                circle(d=8.5,$fn=48);
            }
    }
    color("#557c85") translate([403,q.x-10,q.y+h]) linear_extrude(8) pz_jack_pad();
}

module pz_hardware(s,axles,h,transfer_mounts) {
    color("#557c85") difference() {
        pz_yz(435,8) translate([0,h]) pz_slide(s,axles,transfer_mounts);
        for(i=[0:len(axles)-1],p=f1_bearing_points(axles[i],f1_bearing_angles(s,true)[i]))
            f1_bearing_countersink(435,p+[0,h],[pz_tension(i),0]);
    }
    for(q=pz_jacks(s)) pz_jack(q,h,pz_min(s));
    for(q=pz_clamps(s)) let(p=[q.x,q.y+h]) color("#899095") {
        pz_yz(424.7,2) difference() {
            pz_dot(p,17);
            pz_dot(p,8.5);
        }
        pz_yz(426.7,8.3) difference() {
            pz_dot(p,8.85);
            pz_dot(p,8.1);
        }
        color("#bb926b") pz_yz(427.1,7.8) difference() {
            pz_dot(p,10);
            pz_dot(p,8.9);
        }
        pz_pin(419.4,5.3,p,13);
        pz_pin(424.7,10.3,p,8);
        pz_pin(435,8,p,6.7);
    }
}
