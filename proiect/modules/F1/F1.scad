// F1 cassette module, global mm, X700 centreline, textile runs toward +Y.
// See README for design constraints and machining notes.
$fn=90;
include <trasee.scad>
include <F1_Racord_B.scad>
include <../Presoare/F2_Jeturi.scad>
use <F1_Transfer.scad>
use <F1_Presoare.scad>
use <../Catalog/KFL.scad>

B=0;
H21=0;
H22=0;
swing=10;
part="general";
assert(B>=-12 && B<=16);
assert(swing>=-10 && swing<=10);
assert(H21>=pz_min(0) && H21<=pz_max(0) && H22>=pz_min(1) && H22<=pz_max(1));

left=427;
plate=8;
lower_drum_start=471;
upper_drum_start=478;
guide_x=395;
guide_z=676;
rail_start=f1_b_rail_y[0];
rail_end=f1_b_rail_y[1];
guide_centres=f1_b_block_y;
rear_tie_YZ=[3780,875];
base18=[3232.8,852];
pin18=[3232.8+B,1092];
p17=(base18+pin18)/2;
blade=p17+[-400*cos(swing),400*sin(swing)];
head_beam=[0,63];
p16=p17+[80*cos(swing),-80*sin(swing)];
anchor16=[3312.8,1241];
p10=[3290+B,765];
anchor10=[3554,765];

function upper_axes(s)=s==0?AX21:AX22;
function lower_axes(s)=s==0?AX19:AX20;
function presser_height(s)=s==0?H21:H22;
function drive_center(s)=lower_axes(s)[s==0?0:1];
function bracket_pattern(s)=s==0?[[2530,792],[2675,795],[2820,646]]:[[3070,720],[3070,744],[3280,720],[3280,744],[3480,865],[3650,865]];
function motor_wall_bolts(p)=[[p.x,p.y-42],[p.x,p.y+42]];
function jet_holes(s)=f2_jet_mounts[s];
function presser31_holes()=[[2655,680],[2655,715]];
function stop12_holes()=[[3470,754],[3490,754]];
function guide_adapter_fixings(y)=[[y-10,724],[y+10,724]];
function rear_tie_bolts(p=[0,0])=[for(dy=[-23,23],dz=[-11,11]) p+[dy,dz]];
function tension_axis(p)=p==AX19[4]?[0,-1]:p==AX20[3]?[1,0]:
                        (p==AX21[0] || p==AX22[0])?[-1,0]:[0,0];
function motor_flange_bolts(p)=
    [for(y=[-1,1],z=[-1,1]) [p.x+y*75/(2*sqrt(2)),p.y+z*75/(2*sqrt(2))]];
function head_datum(gap,angle)=[3232.8+gap/2-400*cos(angle),972+400*sin(angle)];
function drive10_mounts()=[for(y=[3270,3310],z=[751,781]) [y,z]];
function rear_mounts(y)=[for(dy=[-13,13]) [y+dy,665]];

module pair() {
    children();
    translate([1400,0,0]) mirror([1,0,0]) children();
}

module yz(x,t) { multmatrix([[0,0,1,x],[1,0,0,0],[0,1,0,0],[0,0,0,1]]) linear_extrude(t) children(); }
module disk(q,d) { translate([q.x,q.y]) circle(d=d); }
module axle(x,l,q,d) { yz(x,l) disk(q,d); }
module ringx(x,l,q,od,id) { yz(x,l) difference() { disk(q,od); disk(q,id); } }
module box(x,y,z,dx,dy,dz) { translate([x,y,z]) cube([dx,dy,dz]); }
module corner(v,d) { for(p=v) disk(p,d); }
module head_wall_window(side) {
    // The span of the raised beam crosses the walls. Account for the relative
    // movement of wall B. Add 2 mm on all four sides of the RHS.
    hull() for(gap=[-12,16], angle=[-10:1:10])
        translate(head_datum(gap,angle)-[side*gap,0]) rotate(-angle)
            translate(head_beam-[17,17]) square([34,34]);
}
module adjustable_hole(q,d,v) {
    if(norm(v)==0) disk(q,d);
    else hull() for(s=[-1,1]) disk([q.x,q.y]+s*pz_tension(0)*v,d);
}

module side_profile(s) {
    // The pair of wall profiles is cut from 8 mm S355. B translates as a rigid cassette.
    difference() {
        hull() {
            for(p=lower_axes(s)) disk(p,98);
            pz_outline(s,upper_axes(s));
            corner(bracket_pattern(s),28);
            corner(jet_holes(s),25);
            if(s==1) disk(f2_jet_axes[1],28);
            if(s==0) corner(presser31_holes(),26);
            if(s==1) {
                for(y=guide_centres) disk([y,716],70);
                disk([3232.8,1092],54);
                disk([3290,765],52);
                corner(rear_tie_bolts(rear_tie_YZ),28);
            }
        }
        for(i=[0:len(lower_axes(s))-1]) {
            p=lower_axes(s)[i];
            direction=tension_axis(p);
            adjustable_hole(p,30,direction);
            for(q=f1_bearing_points(p,f1_bearing_angles(s)[i])) adjustable_hole(q,9,direction);
        }
        corner(motor_wall_bolts(drive_center(s)),9);
        pz_fixed_cut(s,upper_axes(s));
        corner(tf_mounts(s),6.6);
        corner(bracket_pattern(s),9);
        corner(jet_holes(s),6.8);
        if(s==0) corner(presser31_holes(),9);
        if(s==1) {
            for(y=guide_centres) corner(guide_adapter_fixings(y),9);
            disk([3232.8,1092],12.3);
            corner([[3242.8,1083],[3242.8,1101]],6.6);
            corner(drive10_mounts(),9);
            corner(stop12_holes(),9);
            corner(rear_tie_bolts(rear_tie_YZ),9);
        }
        if(s==0) {
            translate([2839.5,486]) square([50,650]);
            disk(f2_jet_axes[0],f2_jet_od[0]+2);
            // Clearance for the outer KFL004 collar and projecting journal at 31.4.
            disk([2759.268,557.792],42);
        }
        if(s==1) {
            translate([2800,486]) square([57,650]);
            disk(f2_jet_axes[1],14);
        }
        head_wall_window(s);
    }
}

module end_disc(d) {
    difference() {circle(d=d);circle(d=20);}
}

module aperture(s) {
    // Frame uprights and adapters have matched M8 through holes from the side wall.
    pair() {
        if(s==0) {
            color("#586b75") translate([0,0,628]) linear_extrude(26) floor_profile(0);
            for(q=bracket_pattern(0)) color("#586b75")
                {
                    if(q.y+15>654) box(356,q.x-15,654,37,30,q.y+15-654);
                    difference() {
                        box(393,q.x-15,q.y-15,34,30,30);
                        axle(392,36,q,9);
                    }
                }
        }
        if(s==1)
            for(y=guide_centres) translate([0,B,0]) {
                color("#6a8188") difference() {
                    box(359,y-31,706,68,62,32);
                    for(q=guide_adapter_fixings(y)) axle(411,17,q,6.8);
                    for(dx=[-26.5,26.5],dy=[-20,20])
                        translate([guide_x+dx,y+dy,705]) cylinder(d=6.6,h=34);
                }
                color("#81949c"){
                    for(q=guide_adapter_fixings(y)) {
                        axle(415,12,q,6.7);
                        axle(427,8,q,7.9);
                        axle(435,8,q,13);
                    }
                    for(dx=[-26.5,26.5],dy=[-20,20])
                        translate([guide_x+dx,y+dy,698]) {
                            cylinder(d=4.95,h=8);
                            translate([0,0,8]) cylinder(d=5.9,h=32);
                            translate([0,0,40]) cylinder(d=10,h=6);
                        }
                }
            }
    }
}

module floor_profile(s) {
    difference() {
        if(s==0)
            translate([356,2495]) square([37,350]);
        else translate([361,rail_start-10]) square([66,rail_end-rail_start+20]);
        if(s==0)
            for(y=[2510,2590,2730,2800]) translate([374.5,y]) circle(d=9);
        else {
            for(x=[370,420],y=f1_b_frame_pad_y) translate([x,y]) circle(d=9);
            for(y=[rail_start+30:60:rail_end-30]) translate([guide_x,y]) circle(d=4.2);
        }
    }
}

module casing() {
    color("#6f959a") pair() for(s=[0,1]) translate([0,s*B,0]) difference() {
        yz(left,plate) side_profile(s);
        for(i=[0:len(lower_axes(s))-1]) {
            p=lower_axes(s)[i];
            for(q=f1_bearing_points(p,f1_bearing_angles(s)[i]))
                f1_bearing_countersink(left,q,tension_axis(p)*pz_tension(0));
        }
        // 90° fitted seat for rear upper presser-32 mount. DXF remains Ø9.
        if(s==1) translate([left-.03,3280,744]) rotate([0,90,0])
            cylinder(d1=16.70,d2=8.64,h=4.03);
        if(s==1) for(q=drive10_mounts())
            translate([left+plate+.03,q.x,q.y]) rotate([0,-90,0])
                cylinder(d1=16.70,d2=8.64,h=4.03);
    }
    aperture(0);
    aperture(1);
    rear_tie();
}

module rear_tie_flange() {
    difference() {
        translate([-34,-23]) square([68,46]);
        corner(rear_tie_bolts(),6.8);
    }
}

module rear_tie() {
    // The crossmember travels with B, below its return run.
    translate([0,B,0]) {
        color("#587780") difference() {
            box(443,rear_tie_YZ.x-15,rear_tie_YZ.y-15,514,30,30);
            box(442,rear_tie_YZ.x-12,rear_tie_YZ.y-12,516,24,24);
        }
        pair() {
            color("#587780") yz(435,8)
                translate(rear_tie_YZ) rear_tie_flange();
            color("#8a9ba0") for(q=rear_tie_bolts(rear_tie_YZ)) {
                axle(427,16,q,6.65);
                axle(425,2,q,15.8);
                yz(420,5) translate(q) circle(d=15,$fn=6);
            }
        }
    }
}

module band_solid(inner,outer,s) {
    starts=s==0?[472:94:848]:[482:94:858];
    for(x=starts)
        yz(x,s==0?80:60)
            difference() {polygon(outer);polygon(inner);}
}

module bands() {
    color("#31576b") band_solid(IN19,OUT19,0);
    color("#386570") translate([0,B,0]) band_solid(IN20,OUT20,0);
    color("#8f7057") translate([0,0,H21]) band_solid(IN21,OUT21,1);
    color("#a18463") translate([0,B,H22]) band_solid(IN22,OUT22,1);
}

module journals(q,drive=false,on_slide=false) {
    d=2*abs(q.z);
    drum_start=on_slide?upper_drum_start:lower_drum_start;
    // Both barrel lengths cover the outer belt edges. The bearing locks to a plain journal.
    color("#b9c9cb") ringx(drum_start,1400-2*drum_start,q,d,d-6);
    color("#849ba2") pair() ringx(drum_start,8,q,d-6,20);
    color("#a5abb2") axle(409,582,q,20);
    if(drive) color("#a5abb2") difference() {
        axle(315,94,q,18);
        box(322,q.x-3,q.y+5.5,50,6,5);
    }
}
module mounted_bearing(q,phase,on_slide=false){
    x=on_slide?443:435;
    pair() {
        kfl004(q,x,phase);
        for(p=f1_bearing_points(q,phase)) color("#758d95") {
            // M8×25 countersunk from the outer face, washer and nut on the flange ear.
            translate([x-8,p.x,p.y]) rotate([0,90,0])
                cylinder(d1=16.43,d2=7.9,h=4.265);
            axle(x-3.735,20.735,p,7.9);
            ringx(x+8,1.6,p,16,8.4);
            yz(x+9.6,6.5) translate(p) difference() {
                circle(d=15.01,$fn=6);
                circle(d=8.05);
            }
        }
    }
}

module rollers() {
    for(s=[0,1]) translate([0,s*B,0]) {
        for(p=lower_axes(s)) journals(p,p==drive_center(s));
        translate([0,0,presser_height(s)])
            for(p=upper_axes(s)) journals(p,on_slide=true);
    }
}

module bearings() {
    for(s=[0,1]) translate([0,s*B,0]) {
        for(i=[0:len(lower_axes(s))-1])
            mounted_bearing(lower_axes(s)[i],f1_bearing_angles(s)[i]);
        translate([0,0,presser_height(s)])
            for(i=[0:len(upper_axes(s))-1])
                mounted_bearing(upper_axes(s)[i],f1_bearing_angles(s,true)[i],true);
    }
}

module presser_supports() {
    pair() for(s=[0,1]) translate([0,s*B,0])
        pz_hardware(s,upper_axes(s),presser_height(s),tf_mounts(s));
}

module guides() {
    pair() {
        // HGR20R, 20 × 17.5, pitch 60 and end distance 30 on 840 mm rails.
        color("#62828e") difference() {
            box(guide_x-10,rail_start,guide_z,20,rail_end-rail_start,17.5);
            for(y=[rail_start+30:60:rail_end-30])
                translate([guide_x,y,guide_z-.1]) cylinder(d=6,h=18);
        }
        color("#627886") difference(){
            translate([0,0,guide_z-22]) linear_extrude(22) floor_profile(1);
            for(y=[anchor10.x,anchor16.x],q=rear_mounts(y)) axle(360,17,q,6.8);
        }
        // HGW20CC mounting datum H30 and four M6 faces on 53×40 mm.
        color("#b19d74") for(y=guide_centres)
            translate([0,B,0]) difference() {
                box(guide_x-31.5,y-38.75,guide_z+11,63,77.5,19);
                box(guide_x-10.2,y-39,guide_z+10.9,20.4,78,6.8);
                for(dx=[-26.5,26.5],dy=[-20,20])
                    translate([guide_x+dx,y+dy,guide_z+18]) cylinder(d=5,h=13);
            }
    }
}

module blade_bracket_profile() {
    difference() {
        hull() corner([[0,0],[-400,0],[80,0]],38);
        circle(d=20.1);
        disk([-400,0],12.2);
        disk([-388,0],6.6);
        disk([80,0],10.2);
    }
}

module lever18_profile(low,high) {
    q=high-low;
    mid=(low+high)/2;
    difference() {
        hull() corner([low,high],34);
        disk(low,16.25);
        hull() corner([high-q/norm(q)*2,high+q/norm(q)*2],16.25);
        hull() corner([mid-q/norm(q),mid+q/norm(q)],24.25);
    }
}

module compensation_lever() {
    for(x=[381,1011]) color("#607c78") yz(x,8) lever18_profile(base18,pin18);
    for(x=[381,1011]) color("#c1a06f"){
        ringx(x,8,base18,15.98,12.1);
        ringx(x,8,pin18,16,12.1);
        ringx(x,8,p17,24,20.1);
    }
    color("#c1a06f") pair(){
        ringx(389.1,.8,base18,24,12.12);
        ringx(389.1,.8,pin18,24,12.12);
        ringx(380.1,.8,p17,28,20.12);
    }
    color("#a5adb0") pair(){
        axle(376,45,base18,12);
        axle(376,45,pin18,12);
    }
    color("#a5adb0") {
        axle(342,52,p17,20);
        axle(1006,25,p17,20);
    }
    color("#506c72") pair() {
        difference() {
            box(407,base18.x-16,676,19,32,192);
            axle(406,22,base18,12.2);
        }
        difference() {
            box(390,base18.x-16,836,17,32,32);
            axle(389.99,17.1,base18,12.2);
        }
        difference() {
            box(390,pin18.x-15,pin18.y-15,37,30,30);
            axle(389.99,37.1,pin18,12.2);
            for(z=[pin18.y-9,pin18.y+9])
                axle(417,11,[pin18.x+10,z],6.6);
        }
    }
}

module head_end_profile() {
    difference() {
        hull() {
            disk([0,0],24);
            disk([12,0],14);
            translate(head_beam-[16,16]) square([32,32]);
        }
        disk([0,0],12.2);
        disk([12,0],6.6);
    }
}

function blade_fold_hole_x()=[495,597.5,700,802.5,905];
blade_fastener_y=8.8;
function blade_blank_width()=68+15-(12-(PI/2)*(3+.42*3));
module blade_blank() {
    difference() {
        square([458,blade_blank_width()]);
        for(x=blade_fold_hole_x())
            translate([x-471,blade_blank_width()-(13.5-blade_fastener_y)]) circle(d=5.5);
    }
}
module blade_nut_strip() {
    difference() {
        square([460,10]);
        for(x=blade_fold_hole_x()) translate([x-470,blade_fastener_y-2.5]) circle(d=4.2);
    }
}

module moving_head() {
    translate([0,blade.x,blade.y]) rotate([-swing,0,0]) {
        color("#768d99") pair() yz(381,8) head_end_profile();
        color("#a4aca8") pair() {
            axle(369,24,[0,0],12);
            axle(369,24,[12,0],6);
        }
        color("#708a96") difference() {
            box(389,-15,48,622,30,30);
            box(388,-12.5,50.5,624,25,25);
            for(x=blade_fold_hole_x()) translate([x,blade_fastener_y,47.9]) cylinder(d=5.5,h=2.7);
        }
        color("#526b75") difference() {
            box(470,2.5,50.5,460,10,6);
            for(x=blade_fold_hole_x()) translate([x,blade_fastener_y,50.4]) cylinder(d=5.1,h=6.2);
        }
        // Formed 3 mm blade. The bend stays above the working nose.
        color("#c2d7d9") difference() {
            yz(471,458) polygon([
                [-.6,-20],[.6,-20],[1.5,-19.1],[1.5,42],
                [1.73,43.15],[2.38,44.12],[3.35,44.77],[4.5,45],[13.5,45],
                [13.5,48],[4.5,48],[2.20,47.54],[.26,46.24],[-1.04,44.30],
                [-1.5,42],[-1.5,-19.1]
            ]);
            for(x=blade_fold_hole_x()) translate([x,blade_fastener_y,44.9]) cylinder(d=5.5,h=3.2);
        }
        color("#99aab3") for(x=blade_fold_hole_x()) {
            translate([x,blade_fastener_y,42]) cylinder(d=8.5,h=3);
            translate([x,blade_fastener_y,45]) cylinder(d=5,h=12);
        }
    }
}

module blade_motion() {
    compensation_lever();
    color("#a97c4a") pair() difference(){
        yz(373,8) translate(p17) rotate([0,0,-swing]) blade_bracket_profile();
        axle(380,1.01,p17,44);
    }
    color("#a97c4a") yz(342,8) difference() {
        hull() corner([p17,p16],32);
        disk(p17,20.2);
        disk(p16,10.2);
    }
    moving_head();
}

module p16_front_pin(b) {
    // Two 8 mm cheeks at X342 and X373. Keep both spacers on the inner ring.
    axle(339,3,b,16);
    difference() {
        axle(342,42,b,10);
        ringx(381.2,1.1,b,11,9.3);
    }
    // Removable retaining ring envelope. Check supplier groove before machining.
    ringx(381.25,1,b,13.8,9.31);
    ringx(350,3,b,14,10.1);
    ringx(367,6,b,14,10.1);
}

module cilinder32(a,b,x,blade_pin=false) {
    q=b-a;
    l=norm(q);
    u=q/l;
    n=[-u.y,u.x];
    use_length=l-242;
    assert(use_length>=0 && use_length<=50,"SC32 course hors plage");
    color("#83999b") yz(x-22.5,45) polygon([
        a+34*u-22.5*n,a+177*u-22.5*n,a+177*u+22.5*n,a+34*u+22.5*n]);
    color("#819e9f") yz(x-22.5,45) polygon([
        a+25*u-22.5*n,a+34*u-22.5*n,a+34*u+22.5*n,a+25*u+22.5*n]);
    color("#819e9f") yz(x-8,16)
        difference() {
            hull() corner([a,a+16*u],21);
            polygon([a+24.95*u-14*n,a+40*u-14*n,a+40*u+14*n,a+24.95*u+14*n]);
            disk(a,12.1);
        }
    color("#d1d6d6") yz(x-6,12)
        polygon([a+177.1*u-6*n,b-68.1*u-6*n,b-68.1*u+6*n,a+177.1*u+6*n]);
    // Axial envelope of the M10x1.25 extension and the catalog rod-end neck.
    color("#acb9bb") yz(x-8,16)
        polygon([b-68*u-8*n,b-28*u-8*n,b-28*u+8*n,b-68*u+8*n]);
    color("#9b9ba8") yz(x-6.5,13)
        polygon([b-28*u-6.5*n,b-13.05*u-6.5*n,b-13.05*u+6.5*n,b-28*u+6.5*n]);
    color("#9b9ba8") ringx(x-7,14,b,20,10);
    color("#9b9ba8") ringx(x-5.5,11,b,26,20);
    color("#c1caca") {
        if(blade_pin) p16_front_pin(b);
        else axle(x-18,39,b,10);
        difference(){
            axle(x-23,46,a,12);
            for(s=[-1,1]) ringx(x+s*21-.55,1.1,a,13,11.45);
        }
        for(s=[-1,1]) ringx(x+s*21-.5,1,a,15.2,11.46);
        for(s=[-1,1]){
            ringx(x+s*9.15-1.15,2.3,a,15.4,12.06);
            ringx(x+s*19.3-1,2,a,15.4,12.06);
        }
    }
}

module rear_ear(q,x,upper=false,right=false){
    y=q.x;
    color("#728b88") difference(){
        if(upper) box(x,y-20,1223,12,40,35);
        else box(x,y-20,676,12,40,107);
        axle(x-.1,12.2,q,22);
        if(right) axle(x+2,10.1,q,28);
        else axle(x-.1,10.1,q,28);
        ringx(right?x+10.2:x+.7,1.1,q,29.4,27.98);
    }
    seat=x+2;
    color("#a4b3b6"){
        ringx(seat,8,q,27.98,23.1);
        ringx(seat,8,q,16,12.02);
        ringx(seat+.6,6.8,q,23.1,16);
        ringx(right?x+10.25:x+.75,1,q,29.38,24);
    }
}
module rear_ear_cut(upper){
    difference(){
        translate([-20,upper?-18:-89]) square([40,upper?35:107]);
        circle(d=22);
    }
}

module console_base(y,origin){
    color("#728b88") difference(){
        box(origin,y-23,654,361-origin,46,22);
        for(q=rear_mounts(y)) axle(origin-.1,361-origin+.2,q,9);
    }
    color("#9eabad") for(q=rear_mounts(y)){
        axle(origin,361-origin,q,7.9);
        axle(361,15,q,6.75);
        axle(origin-5.3,5.3,q,13);
    }
}

module pneu() {
    cilinder32(anchor10,p10,348);
    cilinder32(anchor16,p16,360,true);
    color("#728b88") {
        translate([0,B,0]) difference() {
            box(367,3258,741,60,64,50);
            box(406.9,3257.9,740,20.2,3.8,52);
            for(q=drive10_mounts()) axle(413,15,q,6.8);
            axle(366,5,[3290,765],10.2);
        }
        for(x=[329,357]) difference() {
            yz(x,10) hull() corner([p10,p10+[-22,0]],28);
            axle(x-1,12,p10,10.2);
        }
        box(339,p10.x-34,751,18,14,28);
        box(339.7,3534,676,16.6,40,12);
        box(303,3293,676,23,40,582);
        difference(){
            box(326,3293,1236,13.7,40,22);
            axle(336.8,3,anchor16,17);
        }
        box(326,3293,1258,55,40,10);
    }
    console_base(anchor10.x,327);
    console_base(anchor16.x,303);
    rear_ear(anchor10,327.7);
    rear_ear(anchor10,356.3,false,true);
    rear_ear(anchor16,339.7,true);
    rear_ear(anchor16,368.3,true,true);
    color("#98a8aa") translate([0,B,0]) for(q=drive10_mounts()){
        axle(415,12,q,6.75);
        axle(427,4,q,7.95);
        translate([431,q.x,q.y]) rotate([0,90,0])
            cylinder(h=4,d1=7.95,d2=16.35);
    }
    translate([1400,0,0]) mirror([1,0,0]) stop12();
}

module stop12() {
    q=[353,3451];
    pin_z=B>=0?746:766;
    color("#658184") {
        box(315,q.y-18,654,46,36,22);
        box(315,q.y-18,676,12,36,143);
        difference() {
            box(327,q.y-18,788,48,36,20);
            translate([q.x,q.y,787]) cylinder(d=18.2,h=22);
        }
        translate([0,B,0]) difference() {
            box(345,3460,744,82,38,21);
            for(p=stop12_holes()) axle(416,12,p,9);
        }
    }
    color("#8eaaa9") box(q.x-22.5,q.y-22.5,819,45,45,65);
    color("#a4b9b8") translate([q.x,q.y,pin_z]) cylinder(d=18,h=819-pin_z);
}

module motor_profile(q=[0,0]) {
    mt=motor_wall_bolts(q);
    difference() {
        hull() {disk(q,98);corner(mt,20);}
        disk(q,28);
        corner(mt,9);
        corner(motor_flange_bolts(q),9);
    }
}

module motor(q,direction) {
    // Motovario NMRV040FA, machined register and catalogue bolt circle.
    mt=motor_wall_bolts(q);
    color("#567481") {
        yz(387,8) motor_profile(q);
        ringx(383,4,q,59.98,28);
        for(pt=mt) ringx(395,32,pt,15,8.5);
    }
    color("#758d8a") {
        difference() {
            ringx(380,7,q,95,60.08);
            for(pt=motor_flange_bolts(q)) axle(379,9,pt,9);
            for(pt=mt) axle(379,9,pt,11);
        }
        ringx(362,18,q,54,18.1);
        difference() {
            box(315,q.x-38,q.y-41,47,76,82);
            axle(314,49,q,18.1);
        }
        if(direction==0)
            translate([340,q.x,q.y+41]) cylinder(d=76,h=130);
        else translate([340,q.x+direction*38,q.y+10]) rotate([-direction*90,0,0])
            cylinder(d=76,h=130);
    }
    color("#9aa9ad") for(pt=mt) axle(380,55,pt,8);
}

module motors() {
    for(s=[0,1]) translate([0,s*B,0]) motor(drive_center(s),s==0?-1:1);
}

if(part=="general" || part=="carcase") casing();
if(part=="general" || part=="benzi") bands();
if(part=="general" || part=="role") rollers();
if(part=="general" || part=="lagare") bearings();
if(part=="general" || part=="presoare") presser_supports();
if(part=="general" || part=="ghidaje") guides();
if(part=="general" || part=="lama") blade_motion();
if(part=="general" || part=="pneumatica") pneu();
if(part=="general" || part=="motoare") motors();
if(part=="general" || part=="transfer") tf_assembly(B);
if(part=="dx-A") side_profile(0);
if(part=="dx-B") side_profile(1);
if(part=="dx-lever17") blade_bracket_profile();
if(part=="dx-motor") motor_profile();
if(part=="dx-floorA") translate([-356,-2495]) floor_profile(0);
if(part=="dx-floorB") translate([-361,-3000]) floor_profile(1);
if(part=="dx-brace20-end") rear_tie_flange();
if(part=="dx-end58") end_disc(52);
if(part=="dx-end55") end_disc(49);
if(part=="dx-lever18") lever18_profile([0,0],[0,240]);
if(part=="dx-head-end") head_end_profile();
if(part=="dx-blade-blank") blade_blank();
if(part=="dx-head-nuts") blade_nut_strip();
if(part=="dx-p21-slide") pz_slide(0,upper_axes(0),tf_mounts(0));
if(part=="dx-p22-slide") pz_slide(1,upper_axes(1),tf_mounts(1));
if(part=="dx-p-lug-base") pz_lug_base();
if(part=="dx-p-lug-wall") pz_lug_wall();
if(part=="dx-p-jack-pad") pz_jack_pad();
if(part=="dx-P10-ear") rear_ear_cut(false);
if(part=="dx-P16-ear") rear_ear_cut(true);
if(part=="dx-cylinder-base") difference(){
    translate([-23,-11]) square([46,22]);
    corner([[-13,0],[13,0]],9);
}
