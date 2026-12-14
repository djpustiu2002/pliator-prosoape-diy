// Pivot 35, two commanded stations. Global datum in mm.
include <R25_Date_traseu34.scad>
part="all";
pozitie=47;
$fn=48;
p=[2880.964541679895,392.831223562696];
mid=(76.935777251+2.589874826)/2;
station_angle=[2.589874826,76.935777251];
theta=[for (record=trasee) if(record[0]==pozitie) record[4]][0];
assert(theta>=station_angle[0] && theta<=station_angle[1], "Select a pose between 49 and 47");

// Rear centre can move along the oblique mounting line by changing the saddle.
rear_distance=325;
rear=p-rear_distance*[sin(30),cos(30)];
drive_x=306;
crank_radius=50;
eye=p+crank_radius*[cos(theta-mid-30),sin(theta-mid-30)];
axis=(eye-rear)/norm(eye-rear);
body_length=168;   // AC 93 + stroke 75
body_from_pin=19;  // F-SC50CB, CC
rod_eye_offset=64;
engagement=18;
retracted=225+body_from_pin+rod_eye_offset-engagement;
stroke_used=norm(eye-rear)-retracted;
assert(stroke_used>=3 && stroke_used<=72, "Outside cylinder travel reserve");
// Draw in the right-handed shop plane then mirror onto the driven X side.
stop_x=1136;
dog_radius=65;
dog_half_width=9;
lug_bottom=65;
rear_holes=[for (y=[-28,28], z=[87,129]) [rear.x+y,z]];
stop_holes=[for (y=[2946,3002], z=[84,128]) [y,z]];

function rad(angle)=[cos(angle),sin(angle)];
function rot90(v)=[-v.y,v.x];
function dog_vector(angle)=rad(angle-mid);
function stop_tip(angle,side)=p+dog_radius*dog_vector(angle)+side*dog_half_width*rot90(dog_vector(angle));

module across(x,t) {
    multmatrix([[0,0,1,x],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
        linear_extrude(t) children();
}
module disk(q,d) { translate(q) circle(d=d); }
module rod(x,l,q,d) { across(x,l) disk(q,d); }
module ring(x,l,outer,inner) {
    across(x,l) difference() { disk(p,outer); disk(p,inner); }
}
module key(x,l) {
    across(x,l) translate(p) rotate(theta-mid-30)
        translate([6.52,-2.99]) square([5.96,5.98]);
}
module within(yz,x,u) {
    n=rot90(u);
    multmatrix([[1,0,0,x],[0,n.x,u.x,yz.x],[0,n.y,u.y,yz.y],[0,0,0,1]]) children();
}
module keyed20(q,phase) {
    translate(q) rotate(phase) union() {
        circle(d=20.1);
        translate([8,-3]) square([4.8,6]);
    }
}
module arm_profile() {
    tip=[crank_radius,0];
    difference() {
        hull() { disk([0,0],46); disk(tip,34); }
        keyed20([0,0],0);
        disk(tip,16.2);
    }
}
module crank() {
    color("#c88a56") for(x=[282,322]) across(x,8)
        translate(p) rotate(theta-mid-30) arm_profile();
    color("#aa784f") across(290,32)
        difference() { disk(p,46); keyed20(p,theta-mid-30); }
    color("#c2ccd1") rod(278,56,eye,16);
    color("#748b91") for (x=[290,316.5]) across(x,5.5) difference() {
        disk(eye,23); disk(eye,16);
    }
    color("#9baab0") key(285,42);
    color("#879da4") {
        ring(244,11,29,20.1);
        ring(279,3,29,20.1);
        ring(330,15,29,20.1);
        ring(241,3,29,8.5);
        rod(241,19,p,8);
        across(236,5) translate(p) circle(d=15,$fn=6);
    }
}
module actuator() {
    // Pivot and rod-eye bore axes are the mounting datums. Accessories are
    // modeled as collision envelopes. Fittings and access are verified separately.
    color("#6a9ca9") within(rear,drive_x,axis) difference() {
        translate([-31,-31,body_from_pin]) cube([62,62,body_length]);
        translate([0,0,body_from_pin+body_length-1]) cylinder(d=20.1,h=2);
    }
    color("#3e6269") within(rear,drive_x,axis)
        for(x=[-20.15,10.15]) across(x,10) difference() {
            intersection() {
                hull() { disk([0,0],24); translate([-12,0]) square([24,9]); }
                translate([-12,-12]) square([24,21]);
            }
            disk([0,0],14.1);
        }
    color("#3e6269") within(rear,drive_x,axis) difference() {
        translate([-30.5,-30.5,9]) cube([61,61,10]);
        translate([-10.15,-30.7,8.9]) cube([20.3,61.4,1.1]);
        for(x=[-23.5,23.5], y=[-23.5,23.5])
            translate([x,y,8.9]) cylinder(d=6.6,h=10.2);
    }
    color("#b9c9cd") within(rear,drive_x,axis) {
        rod_length=norm(eye-rear)-rod_eye_offset-(body_from_pin+body_length);
        assert(rod_length>0,"Rod end reaches the body");
        translate([0,0,body_from_pin+body_length]) cylinder(d=20,h=rod_length);
        translate([0,0,norm(eye-rear)-rod_eye_offset]) cylinder(d=16,h=engagement);
    }
    color("#7b6377") difference() {
        union() {
            rod(drive_x-7.5,15,eye,40);
            within(rear,drive_x,axis) translate([0,0,norm(eye-rear)-rod_eye_offset])
                cylinder(d=27,h=rod_eye_offset-19,$fn=6);
        }
        rod(drive_x-15,30,eye,23);
        within(rear,drive_x,axis) translate([0,0,norm(eye-rear)-rod_eye_offset-.05])
            cylinder(d=16.1,h=28.05);
    }
    color("#bfd1d4") across(drive_x-10.5,21) difference() {
        disk(eye,23); disk(eye,16);
    }
}
module saddle_face(clearance=9) {
    difference() {
        translate([rear.x-45,lug_bottom]) square([90,83]);
        for(q=rear_holes) disk(q,clearance);
    }
}
module rear_lug_profile() {
    difference() {
        hull() {
            disk(rear,17.6);
            translate([rear.x-33,79]) square([66,8]);
        }
        disk(rear,14.1);
    }
}
module saddle() {
    // X365 plane is the outer face of the existing continuous RHS.
    color("#57747b") across(357,8) saddle_face(8.05);
    color("#57747b") across(349,8) saddle_face();
    color("#8aa9ad") across(drive_x-10,20) rear_lug_profile();
    color("#73979b") translate([drive_x-10,rear.x-33,71]) cube([349-(drive_x-10),66,8]);
    color("#73979b") for (y=[rear.x-15,rear.x+9])
        translate([drive_x+10,y,79]) cube([349-(drive_x+10),6,20]);
    color("#bcc9cd") for(q=rear_holes) {
        rod(349,16,q,8);
        across(344,5) translate(q) circle(d=15,$fn=6);
    }
    color("#bcc9cd") rod(drive_x-26,52,rear,14);
}
module dog_profile() {
    difference() {
        union() {
            disk([0,0],46);
            polygon([[0,-23],[52,-dog_half_width],[77,-dog_half_width],
                     [77,dog_half_width],[52,dog_half_width],[0,23]]);
        }
        keyed20([0,0],-30);
    }
}
module dog() {
    color("#c88a56") across(stop_x-9,18)
        translate(p) rotate(theta-mid) dog_profile();
    color("#aa784f") across(stop_x-15,6)
        difference() { disk(p,46); keyed20(p,theta-mid-30); }
    // Mirroring places this key in the 20 mm stub at X258…277.
    color("#9baab0") key(1123,19);
}
module stop_web_profile() {
    difference() {
        polygon([[2932,75],[3016,75],[3016,261],[2960,367],
                 [2960,488],[2888,488],[2888,295],[2932,250]]);
        disk(p,34);
    }
}
module stop_anchor_profile(clearance) {
    difference() {
        translate([2932,65]) square([84,91]);
        for(q=stop_holes) disk(q,clearance);
    }
}
module stop_gusset_profile() {
    polygon([[0,0],[99,0],[0,70]]);
}
module stop_plate() {
    // Fixed web and offset braces. Verification considers both adjacent modules.
    color("#57747b") across(1150,8) stop_web_profile();
    color("#73979b") across(1035,8) stop_anchor_profile(8.05);
    color("#57747b") across(1043,8) stop_anchor_profile(9);
    color("#73979b") translate([1051,2932,65]) cube([107,84,10]);
    color("#73979b") for(y=[2932,3010])
        translate([1051,y+6,75]) rotate([90,0,0])
            linear_extrude(6) stop_gusset_profile();
    color("#bcc9cd") for(q=stop_holes) {
        rod(1035,16,q,8);
        across(1051,5) translate(q) circle(d=15,$fn=6);
    }
    for (i=[0:1]) {
        angle=station_angle[i];
        side=i==0?-1:1;
        dir=side*rot90(dog_vector(angle));
        tip=stop_tip(angle,side);
        color("#73979b") within(tip,stop_x,dir) difference() {
            translate([-10,-13,15]) cube([1150-(stop_x-10),26,23]);
            translate([0,0,14]) cylinder(d=12.1,h=25);
        }
        color("#919da7") within(tip,stop_x,dir) {
            cylinder(d=12,h=38);
            translate([0,0,38]) cylinder(d=18,h=8,$fn=6);
        }
    }
}

if(part=="all" || part=="crank") crank();
if(part=="all" || part=="cylinder") actuator();
if(part=="all" || part=="saddle") saddle();
if(part=="all" || part=="dog") translate([1400,0,0]) mirror([1,0,0]) dog();
if(part=="all" || part=="stops") translate([1400,0,0]) mirror([1,0,0]) stop_plate();
if(part=="dxf-crank") arm_profile();
if(part=="dxf-cheek") translate([-rear.x+45,-lug_bottom]) saddle_face();
if(part=="dxf-receptor") translate([-rear.x+45,-lug_bottom]) saddle_face(6.8);
if(part=="dxf-rear-lug") translate([-rear.x,-71]) rear_lug_profile();
if(part=="dxf-dog") dog_profile();
if(part=="dxf-stop-web") translate([-2888,-75]) stop_web_profile();
if(part=="dxf-stop-receiver") translate([-2932,-65]) stop_anchor_profile(6.8);
if(part=="dxf-stop-cheek") translate([-2932,-65]) stop_anchor_profile(9);
if(part=="dxf-stop-base") square([107,84]);
if(part=="dxf-stop-gusset") stop_gusset_profile();
if(part=="dxf-saddle-base") square([53,66]);
if(part=="dxf-saddle-rib") square([33,20]);
if(part=="dxf-stop-block") difference() { square([24,26]); disk([10,13],10.2); }
