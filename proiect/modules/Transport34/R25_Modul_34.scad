// Jensen Fig. 5 lower conveyor. Millimetres.
include <M34_cote.scad>
include <R31_Racord_34.scad>
use <../Catalog/KFL.scad>
part="all";
pozitie=47;
left35=270;
z37_control=undef;
directA1=false;
assert(!directA1 || pozitie==49);
$fn=64;
rec=[for (p=trasee) if(p[0]==pozitie) p][0];
axes=rec[1];
fixed=[0,1,3,5,6];
t=is_undef(z37_control)?axes[2]:[axes[2].x,z37_control,axes[2][2]];
a=axes[4];
p=[2880.964541679895,392.831223562696];
angle=rec[4];
rear=p-[0,280];
eye=p+28*[cos(angle-78.589874826),sin(angle-78.589874826)];
indexed=pozitie==47 || pozitie==48 || pozitie==49;
lock_eye=p+[-55,0];
wall_mount_y=[2005,2190,2390,2660,2825,3070,t34_cap_cadru_y-15];
cassette_tie_y=[2090,3450];
cassette_tie_z=153;
cassette_tie_pitch=60;
cassette_tie_hole_diameter=9;
z37_min=325;
z37_max=371;
z37_base_top=122;
z37_guide_top=243;
roller_flange_pitch=75;
shaft_journal_d=24.979; // Ø25 h7, lower limit represented for the sliding fit.

module pair() {
    children();
    translate([1400,0,0]) mirror([1,0,0]) children();
}

module box(x,y,z,dx,dy,dz) { translate([x,y,z]) cube([dx,dy,dz]); }
module section(x,l) {
    multmatrix([[0,0,1,x],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
        linear_extrude(height=l) children();
}
module cylx(d,x,l,q) { section(x,l) translate([q.x,q.y]) circle(d=d); }
module cyly(d,l,q) { translate(q) rotate([-90,0,0]) cylinder(d=d,h=l); }
module cylz(d,l,q) { translate(q) cylinder(d=d,h=l); }

module ringx(od,id,x,l,q) {
    section(x,l) translate([q.x,q.y]) difference() { circle(d=od); circle(d=id); }
}
module ringy(od,id,l,q) {
    translate(q) rotate([-90,0,0]) linear_extrude(height=l)
        difference() { circle(d=od); circle(d=id); }
}
module ringz(od,id,l,q) {
    translate(q) linear_extrude(height=l) difference() { circle(d=od); circle(d=id); }
}

function flange_ears(q,theta)=
    [for(k=[-1,1]) q+k*roller_flange_pitch/2*[cos(theta),sin(theta)]];

module flange_outer(q,theta) {
    hull() {
        translate(q) circle(d=60);
        for(e=flange_ears(q,theta)) translate(e) circle(d=20);
    }
}

module flange_bolts_2d(q,theta,d) {
    for(e=flange_ears(q,theta)) translate(e) circle(d=d);
}

module mounted_roller_flange(face,q,theta,through_wall=false) {
    kfl005(q,face,theta,-1);
    x=face-9.6;
    for(e=flange_ears(q,theta)) color("#5f646d") {
        ringx(16,8.4,x,1.6,e);
        section(x-8,8) translate(e) circle(d=13);
        if(through_wall) {
            cylx(8,x,25,e);
            ringx(16,8.4,face+5,1.6,e);
            section(face+6.6,6.5) translate(e) difference(){
                circle(d=14.9,$fn=6);
                circle(d=8.05);
            }
        } else {
            cylx(8,x,9.6,e);
            cylx(6.7,face,10.4,e);
        }
    }
}

module roll(i) {
    q=i==2?t:axes[i];
    d=2*abs(q[2]);
    d0=d-5;
    color("#94adb7") ringx(d,d0,471,458,q);
    pair() {
        color("#c7d0d5") ringx(d0,25,471,10,q);
        start=i==4?385:i==2?370:411;
        color("#8d9fab") {
            cylx(shaft_journal_d,start,471-start,q);
            cylx(25,471,10,q);
        }
    }
    // On the drive side roller 34.1 reaches the coupling at X382–412.
    if(i==0) color("#8d9fab") cylx(25,384,27,q);
}

module rhs_y(x,y,z,l) {
    difference() {
        box(x,y,z,52,l,40);
        box(x+3,y-1,z+3,46,l+2,34);
    }
}
module rhs_x(x,y,z,l) {
    difference() {
        box(x,y,z,l,45,40);
        box(x-1,y+3,z+3,l+2,39,34);
    }
}

module base_frame() {
    tail=t34_cap_cadru_y-45;
    color("#3e6460") pair() rhs_y(365,1977,65,t34_cap_cadru_y-1977);
    color("#3e6460") for(y=[2007,tail]) rhs_x(451,y,65,498);
    color("#3e6460") rhs_x(417,2681,65,566);
    color("#59706b") pair() for(y=wall_mount_y) {
        box(365,y-20,59,86,40,6);
        box(417,y-20,65,34,40,40);
    }
    color("#59706b") pair() for(y=[1995,tail]) {
        box(369,y,0,60,45,8);
        box(375,y+2,8,40,40,51);
    }
    color("#59706b") pair() for(y=wall_mount_y)
        difference() {
            box(429,y-16,105,15,32,40);
            cylx(8.5,428,17,[y,123]);
        }
}

module round_window(y,z,dy,dz,r=5) {
    hull() for(yy=[y+r,y+dy-r],zz=[z+r,z+dz-r])
        translate([yy,zz]) circle(r=r,$fn=32);
}

module cassette_tie_holes() {
    for (dy=[-1,1], dz=[-1,1])
        translate(cassette_tie_pitch/2*[dy,dz]) circle(d=cassette_tie_hole_diameter);
}

module cassette_tie_flange() {
    difference() {
        round_window(-42,-42,84,84);
        cassette_tie_holes();
    }
}

module cassette_ties() {
    for (y=cassette_tie_y) {
        color("#3e6460") rhs_x(455,y-22.5,cassette_tie_z-20,490);
        color("#59706b") pair() section(449,6)
            translate([y,cassette_tie_z]) cassette_tie_flange();
    }
}

module wall_blank() {
    difference() {
        polygon([[1978,105],[t34_cap_cadru_y,105],[t34_cap_cadru_y,444],
                 [t34_cap_cadru_y-100,444],[t34_cap_cadru_y-123,355],
                 [3005,355],[2960,522],[2798,522],[2710,504],[2250,504],
                 [2130,616],[1978,616]]);
        round_window(2824,373,174,134);
    }
}

module wall_rounded() {
    difference() {
        wall_blank();
        intersection() {
            translate([2935,345]) square([90,185]);
            difference() {
                wall_blank();
                offset(r=6) offset(r=-6) wall_blank();
            }
        }
    }
}

module wall_profile(motor=false) {
    difference() {
        wall_rounded();
        for(i=fixed) translate([axes[i].x,axes[i].y]) {
            circle(d=38);
            for(v=[-roller_flange_pitch/2,roller_flange_pitch/2]) translate([0,v]) circle(d=9);
        }
        round_window(2467,307,85,81);
        round_window(2467,123,85,96);
        translate([2140,166]) square([253,150]);
        translate([2660,211]) square([127,142]);
        translate([3030,153]) square([226,110]);
        for(y=wall_mount_y)
            translate([y,123]) circle(d=8.5);
        for(y=cassette_tie_y)
            translate([y,cassette_tie_z]) cassette_tie_holes();
        if(motor) for(q=m34_wall) translate(q) circle(d=9);
    }
}

module fixed_bearings() {
    pair() for(i=fixed) mounted_roller_flange(444,[axes[i].x,axes[i].y],90,true);
}

module fixed_bolts() {
    pair() {
        for(y=wall_mount_y) bolt([y,123],429,449);
        for(y=cassette_tie_y, dy=[-1,1], dz=[-1,1]) {
            q=[y,cassette_tie_z]+cassette_tie_pitch/2*[dy,dz];
            bolt(q,442.4,456.6);
            color("#5f646d") cylx(8,462.6,4.8,q);
            color("#b2bac2") {
                ringx(16,8.4,442.4,1.6,q);
                ringx(16,8.4,455,1.6,q);
            }
        }
    }
}
module bolt(q,x,end) {
    color("#5f646d") cylx(8,x,end-x,q);
    color("#5f646d") section(x-5,5) translate([q.x,q.y]) circle(d=14,$fn=6);
    color("#5f646d") section(end,6) translate([q.x,q.y]) circle(d=14,$fn=6);
}

module pivot_stand_profile() {
    difference() {
        hull() {
            translate([p.x-48,105]) square([96,16]);
            flange_outer(p,0);
        }
        translate(p) circle(d=45);
        flange_bolts_2d(p,0,6.8);
    }
}

module pivot_stand() {
    pair() {
        color("#49665c") section(382,15) pivot_stand_profile();
        mounted_roller_flange(382,p,0);
    }
    color("#9daeb7") {
        cylx(25,382,636,p);
        pair() {
            cylx(25,345,10,p);
            cylx(shaft_journal_d,355,27,p);
        }
    }
    color("#9daeb7") difference() {
        cylx(20,left35,345-left35,p);
        if(left35<270) section(251,82) translate(p)
            rotate(angle-(2.589874826+76.935777251)/2-30)
                translate([6.5,-3.02]) square([6.6,6.04]);
        if(left35<270) cylx(8.05,left35-.05,18.05,p);
    }
    color("#9daeb7") cylx(20,1055,52,p);
}
function rocker_flange_angle(q)=atan2(q.y-p.y,q.x-p.x)+90;

module rocker_profile(q) {
    difference() {
        hull() {
            translate(p) circle(d=52);
            flange_outer(q,rocker_flange_angle(q));
        }
        translate(p) circle(d=25);
        translate(q) circle(d=45);
        flange_bolts_2d(q,rocker_flange_angle(q),6.8);
    }
}

module rocker() {
    q=[a.x,a.y];
    pair() {
        color("#cf9865") section(413,21) rocker_profile(q);
        mounted_roller_flange(413,q,rocker_flange_angle(q));
    }
}

function mag(q) = sqrt(q.x*q.x+q.y*q.y);
module axis_body(x,start,end) {
    u=(end-start)/norm(end-start);
    v=[-u.y,u.x];
    multmatrix([[1,0,0,x],[0,v.x,u.x,start.x],[0,v.y,u.y,start.y],[0,0,0,1]]) children();
}
module exterior_35_profile() {
    difference() {
        translate([rear.x-44,82]) square([88,83]);
        for(y=[rear.x-24,rear.x+24],z=[rear.y+4,rear.y+32])
            translate([y,z]) circle(d=9);
    }
}
module input_arm_profile(theta) {
    e=p+28*[cos(theta-78.589874826),sin(theta-78.589874826)];
    difference() {
        hull() { translate(p) circle(d=46); translate(e) circle(d=30); }
        translate(p) circle(d=20);
        translate(e) circle(d=12.2);
    }
}
module direct_35_bracket() {
    pair() {
        // Structural folded side cheek, external cylinder, four matching M8 holes.
        color("#6f9396") section(359.5,5) exterior_35_profile();
        color("#49665c") box(359.5,rear.x-44,65,5.5,88,17);
        color("#6f8e87") difference() {
            box(353.5,rear.x-34,84,6,68,75);
            for(y=[rear.x-24,rear.x+24],z=[rear.y+4,rear.y+32]) cylx(9,353,7,[y,z]);
        }
        color("#6f8e87") box(329,rear.x-23,84,24.5,46,16);
        color("#6f8e87") section(311,18) difference() {
            hull() {
                translate(rear) circle(d=26);
                translate([rear.x-20,84]) square([40,5]);
            }
            translate(rear) circle(d=12.2);
        }
        color("#8e9da2") for(y=[rear.x-24,rear.x+24],z=[rear.y+4,rear.y+32]) {
            cylx(8,353.5,18,[y,z]);
            section(348.5,5) translate([y,z]) circle(d=15,$fn=6);
            section(364.5,6) translate([y,z]) difference() { circle(d=15,$fn=6); circle(d=8); }
        }
    }
}
module direct_35_arm() {
    pair() {
        color("#c18b59") for(x=[298,333]) section(x,9) input_arm_profile(angle);
        color("#aeb6bd") for(x=[307,326]) ringx(17,12,x,7,eye);
        color("#adb6be") cylx(12,293,54,eye);
    }
}
module direct_35_cylinders() {
    // SC40X50: 50-mm cap, 143-mm between body faces; custom 28-mm rear clevis.
    // Spherical rod end F-M12X125U, M12 x 1.25, PC12 H9.
    l=mag(eye-rear);
    u=(eye-rear)/l;
    pair() {
        color("#5f91a2") axis_body(320,rear,eye) difference() {
            box(-25,-25,28,50,50,143);
            for(x=[-18.5,18.5],y=[-18.5,18.5]) cylz(5,15,[x,y,27.9]);
        }
        color("#6d8795") axis_body(320,rear,eye) difference() {
            box(-25,-25,22,50,50,6);
            for(x=[-18.5,18.5],y=[-18.5,18.5]) cylz(6.6,6.2,[x,y,21.9]);
        }
        color("#9da9b6") axis_body(320,rear,eye) for(x=[-18.5,18.5],y=[-18.5,18.5]) {
            cylz(6,6,[x,y,22]);
            cylz(4.9,10,[x,y,28]);
            translate([x,y,17]) cylinder(d=10,h=5,$fn=6);
        }
        color("#6d8795") for(x=[301,330]) difference() {
            section(x,9) difference() {
                hull() {
                    translate(rear) circle(d=23);
                    translate(rear+22*u) circle(d=10);
                }
                translate(rear) circle(d=12.2);
            }
            axis_body(320,rear,eye) box(-29,-29,22,58,58,8);
        }
        color("#aab5c2") cylx(12,296,48,rear);
        color("#bec3c9") axis_body(320,rear,eye) translate([0,0,171])
            cylinder(d=16,h=l-171-51);
        color("#bec3c9") axis_body(320,rear,eye) translate([0,0,l-51])
            cylinder(d=12,h=23);
        color("#bec3c9") ringx(22,12,314,12,eye);
        color("#8f7d96") difference() {
            union() {
                cylx(32,310.5,19,eye);
                axis_body(320,rear,eye) translate([0,0,l-50]) cylinder(d=16,h=38.8);
            }
            cylx(22,310.3,19.4,eye);
            axis_body(320,rear,eye) translate([0,0,l-50.1]) cylinder(d=12.1,h=23);
        }
    }
}

module takeup_cheek_profile(q) {
    difference() {
        union() {
            translate(q+[-16,-174]) square([32,151]);
            flange_outer(q,0);
        }
        translate(q) circle(d=45);
        flange_bolts_2d(q,0,6.8);
    }
}

module takeup() {
    y=t.x;
    z=t.y;
    h=z-205;
    pair() {
        color("#7b8d85") difference() {
            box(365,y-46,105,52,92,z37_base_top-105);
            for(j=[-34,34]) {
                cylz(16,18,[383,y+j,104.5]);
                cylx(5,364.5,12,[y+j,112]);
            }
        }
        for(j=[-34,34]) {
            color("#a9b5b4") cylz(16,z37_guide_top-105,[383,y+j,105]);
            color("#5f646d") cylx(4.95,365,10,[y+j,112]);
            color("#7b8d85") {
                ringz(28,16,z37_min-199-z37_base_top,[383,y+j,z37_base_top]);
                difference() {
                    ringz(30,16,8,[383,y+j,z37_max-159]);
                    cylx(3.3,367,9,[y+j,z37_max-155]);
                }
            }
            color("#5f646d") cylx(3.25,369,6,[y+j,z37_max-155]);
            color("#cb905b") ringz(30,16,40,[383,y+j,h+6]);
        }
        color("#cb905b") difference() {
            box(390,y-41,h+9,31,82,22);
            for(j=[-34,34]) cylz(30,24,[383,y+j,h+8]);
        }
        color("#cb905b") section(398,22) takeup_cheek_profile([y,z]);
        mounted_roller_flange(398,[y,z],0);
    }
    color("#cb905b") difference() {
        box(421,y-18,h+8,558,36,40);
        box(420,y-15,h+11,560,30,34);
    }
}

module spring37_mounts() {
    y=t.x;
    h=t.y-205;
    pair() {
        color("#49665c") box(320,y-25,65,45,50,40);
        color("#49665c") box(320,y-25,105,10,50,171);
        color("#49665c") difference() {
            box(330,y-19,264,40,38,12);
            cylz(13,14,[350,y,263]);
        }
        color("#cb905b") box(332,y-16,h+9,58,32,22);
        color("#a4b9b8") cylz(12,282-(h+31),[350,y,h+31]);
        color("#a4b9b8") ringz(20,12,6,[350,y,276]);
        // Spring installation envelope only. Source and preload depend on bench measurement.
        color("#759989") ringz(32,20,264-(h+31),[350,y,h+31]);
    }
}

// A1. Two M12 vertical tie rods, manual adjustment with the machine isolated.
module locked37() {
    y=t.x;
    pair() {
        color("#49665c") box(320,y-25,65,45,50,40);
        color("#49665c") box(320,y-25,105,10,50,171);
        color("#49665c") difference() {
            box(330,y-19,264,40,38,12);
            cylz(13,14,[350,y,263]);
        }
        color("#cb905b") difference(){
            box(332,y-16,t.y-196,58,32,22);
            cylz(13,24,[350,y,t.y-197]);
        }
        color("#a4b9b8") cylz(12,200,[350,y,110]);
        for(plate=[[264,276],[t.y-196,t.y-174]]){
            for(z=[plate.x-2.5,plate.y])
                color("#788385") ringz(24,13,2.5,[350,y,z]);
            for(z=[plate.x-13.3,plate.y+2.5,plate.y+13.3])
                color("#d99b58") translate([350,y,z]) linear_extrude(10.8) difference(){
                    circle(d=18/cos(30),$fn=6);
                    circle(d=12.1);
                }
        }
    }
}
module index_disc(theta) {
    difference() {
        translate(p) circle(d=136);
        translate(p) circle(d=20);
        for(station=[76.935777251,112.591512749,2.589874826])
            translate(p+55*[cos(180+theta-station),sin(180+theta-station)])
                circle(d=12.4);
    }
}
module index_stand(x,t) {
    section(x,t) difference() {
        hull() {
            translate(lock_eye) circle(d=26);
            translate([lock_eye.x-13,85]) square([26,10]);
        }
        translate(lock_eye) circle(d=12.2);
    }
}
module index35() {
    color("#49665c") box(211,lock_eye.x-18,65,154,28,20);
    color("#49665c") {
        index_stand(215,6);
        index_stand(248,26);
        index_stand(287,10);
    }
    color("#b9835c") section(278,8) index_disc(angle);
    // ACQ32×20 compact body envelope. Mechanical radial load closes through guides.
    color("#5f91a2") box(155,lock_eye.x-22.5,lock_eye.y-22.5,60,45,45);
    color("#a4b9b8") {
        reach=indexed?296:276;
        cylx(12,221,reach-221-3,lock_eye);
        section(reach-3,3) translate(lock_eye) circle(d=11.8);
    }
}

if((part=="banda" || part=="all") && is_undef(z37_control))
    color("#263d51") for(x=[472:94:848]) section(x,80) difference() {
        polygon(rec[2]);
        polygon(rec[3]);
    }
if(part=="role" || part=="all") for(i=[0:6]) if(!directA1 || i!=4) roll(i);
if(part=="cadru" || part=="all") base_frame();
if(part=="pereti" || part=="all") {
    color("#6f9396") section(444,5) wall_profile(true);
    color("#6f9396") section(951,5) wall_profile();
    cassette_ties();
}
if(part=="fixe" || part=="all") fixed_bearings();
if(part=="suruburi" || part=="all") fixed_bolts();
if(!directA1) {
if(part=="pivot" || part=="all") { pivot_stand(); rocker(); }
if(part=="brat35" || part=="all") direct_35_arm();
if(part=="suport35" || part=="all") direct_35_bracket();
if(part=="pneumatic35" || part=="all") direct_35_cylinders();
if(part=="arcuri37" || part=="all") spring37_mounts();
if(part=="index35" || part=="all") index35();
}
if(part=="tensionare" || part=="all") takeup();
if(directA1 && (part=="manual37" || part=="all")) locked37();
if(part=="dxf-perete") wall_profile();
if(part=="dxf-perete-motor") wall_profile(true);
if(part=="dxf-flansa-traversa") cassette_tie_flange();
if(part=="dxf-brat-rola35") translate(-p) rocker_profile([a.x,a.y]);
if(part=="dxf-obraz-rola37") takeup_cheek_profile([0,0]);
if(part=="dxf-montant-pivot36") translate(-p) pivot_stand_profile();
if(part=="dxf-exterior35") translate([-rear.x,-82]) exterior_35_profile();
if(part=="dxf-brat35") translate(-p) input_arm_profile(78.589874826);
if(part=="dxf-index35") translate(-p) index_disc(0);
