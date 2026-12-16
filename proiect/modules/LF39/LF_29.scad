// R39-C LF, nominal comparison geometry, mm. Simulation only.
use <../Catalog/KFL.scad>
part = "all";
W = 700;
layer=5;
assert(layer==3||layer==5||layer==8);
correction = layer==3?8:layer==5?10:14;
belt_t=1.4; // reference only, no vendor thickness for the 51 mm sample
assert(belt_t==1.4);
phase = "feed";
progress = 1;
takeup = 0;

$fn = 54;

function datum_a_y() = -545;
function datum_a_z() = 898.71221;
function datum_b_y() = 2460.64;
function datum_b_z() = 922.80182;
function deck_length() = norm([datum_b_y()-datum_a_y(), datum_b_z()-datum_a_z()]);
function deck_angle() = atan2(datum_b_z()-datum_a_z(),datum_b_y()-datum_a_y());
function deck_top() = 30.4;
function bearing_pattern_angle() = 0;
function lf_bearing_mount_x(front) = front ? 213 : 447;
// Spate, X471…929. Capul M8 interior ajunge nominal la X459,3.
function lf_tube_x(front) = front ? 249 : 471;
function lf_tube_width(front) = 1400-2*lf_tube_x(front);
function lf_belt_starts() = [529,586,643,706,763,820];
function lf_belt_width() = 51;
function lf_wing_innerfold(W) = 700-W/6+correction/2;
function lf_knife_home() = 515;
function lf_knife_ready(W) = lf_wing_innerfold(W)-36;
function lf_knife_stroke(W) = 1400-lf_wing_innerfold(W)-4-lf_knife_ready(W);
function lf_knife_offset(W,active,k) = lf_knife_ready(W)-lf_knife_home()+(active?lf_knife_stroke(W)*k:0);
function lf_knife_z() = deck_top()+17+2*layer-2.5;
function local_y(y) = (y-datum_a_y())/cos(deck_angle());
function lf_rail_y() = [local_y(-225),local_y(1835)];
function floor_mounts_y() = [local_y(-460),local_y(2310)];
module on_deck() {
    translate([0,datum_a_y(),datum_a_z()]) rotate([deck_angle(),0,0]) children();
}
module mirror_pair() {
    children();
    translate([1400,0,0]) mirror([1,0,0]) children();
}
module box(p,q) { translate(p) cube(q-p); }
module disk(pt,d) { translate(pt) circle(d=d); }
module bore_x(x,y,z,d,l) { extrude_yz(x,l) disk([y,z],d); }
module bore_y(x,y,z,d,l) { translate([x,y,z]) rotate([-90,0,0]) cylinder(d=d,h=l); }
module bore_z(x,y,z,d,l) { translate([x,y,z]) cylinder(d=d,h=l); }
module extrude_yz(x,t) {
    multmatrix([[0,0,1,x],[1,0,0,0],[0,1,0,0],[0,0,0,1]]) linear_extrude(height=t) children();
}
module slot_y(p,d,travel) { hull() for(dy=[-travel/2,travel/2]) disk(p+[dy,0],d); }
module tube_yz(x,t,p,od,id) {
    extrude_yz(x,t) difference() { disk(p,od); disk(p,id); }
}
module profile_xy(z,t) { translate([0,0,z]) linear_extrude(height=t) children(); }
module rhs_y(x,y,z,w,l,h,t) {
    difference() {
        box([x,y,z],[x+w,y+l,z+h]);
        box([x+t,y-1,z+t],[x+w-t,y+l+1,z+h-t]);
    }
}
module rhs_x(x,y,z,l,w,h,t) {
    difference() {
        box([x,y,z],[x+l,y+w,z+h]);
        box([x-1,y+t,z+t],[x+l+1,y+w-t,z+h-t]);
    }
}
include <Transfer.scad>
// LF39-C. No overhead pressure devices.
module bearing(x,p,deg=0) {
    kfl004(p,x,deg);
    for(dy=[-35.5,35.5]) let(q=p+dy*[cos(deg),sin(deg)]) {
        color("#9cabb0") {
            extrude_yz(x-12.3,5.3) translate(q) circle(d=15,$fn=6);
            tube_yz(x-7,2,q,16,8.5);
            tube_yz(x+8,1.6,q,16,8.5);
            extrude_yz(x+9.6,6.5) difference() {
                translate(q) circle(d=15,$fn=6);
                disk(q,8.2);
            }
        }
        color("#879ba2") bore_x(x-7,q.x,q.y,8,25);
    }
}
module lf_shell(take=0,component="all",ramp=0) {
    on_deck() {

        for(y=[0,deck_length()+take]) let(p=[y,0],front=y==0) {
            if(component=="all" || component=="tubes") {
                color("#a4b9bf") tube_yz(lf_tube_x(front),lf_tube_width(front),p,58,53);
                mirror_pair() color("#98afb4") tube_yz(lf_tube_x(front),8,p,53,20.04);
            }
            if(component=="all" || component=="shafts")
                color("#6f939c") bore_x(front?113:415,y,0,20,front?1088:570);
            if(component=="all" || component=="bearings") mirror_pair() {
                if(front) bearing(lf_bearing_mount_x(true),p);
                else translate([899,0,0]) mirror([1,0,0]) bearing(452,p,-55);
            }
        }
        if(component=="all" || component=="belts") {
            for(x=lf_belt_starts()) color("#168576") extrude_yz(x,lf_belt_width()) difference() {
                hull() for(y=[0,deck_length()+take]) disk([y,0],60.8);
                hull() for(y=[0,deck_length()+take]) disk([y,0],58);
            }
        }
    }
}
module lf_cheek_profile(is_takeup=false) {
    difference() {
        hull() {
            for(u=[-1,1],v=[-98,11]) disk([u*(is_takeup?43:37),v],14);
            if(is_takeup) for(u=[-1,1]) disk(-35.5*[cos(-55),sin(-55)]+[6*u,0],14);
        }
        if(!is_takeup) translate([-58,14]) square([18,30]);
        if(is_takeup) slot_y([0,0],30,12); else disk([0,0],30);
        for(dy=[-35.5,35.5]) {
            if(is_takeup) slot_y(dy*[cos(-55),sin(-55)],9,12); else disk([dy,0],9);
        }
        for(y=[-23,23],z=[-87,-67]) disk([y,z],9);
    }
}
module transfer_in_tip() {
    translate([524,-571]) square([352,10]);
    translate([525,-561]) square([350,2]);
}
module comb_seat_profile() {
    difference() {
        square([16,16.7]);
        disk([7,7],4.2);
    }
}
module comb_web_profile() {
    polygon([[0,0],[7,0],[46,12.4],[46,30.4],[0,30.4]]);
}
module comb_seat() {
    // Outlet comb weld brackets reach only the inside cheek, outside both running belt fields.
    mirror_pair() {
        color("#6c9296") translate([482,2494,0]) profile_xy(947.4,4) comb_seat_profile();
        color("#6c9296") translate([452,2510.6,917]) rotate([90,0,0])
            linear_extrude(3) comb_web_profile();
        color("#a4afb3") bore_z(489,2501,947.4,4.1,5.4);
    }
}
module transfer_out_tip() {
    difference() {
        union() {
            translate([472,2475]) square([456,53]);
            for(x=[477,700,923]) hull()
                for(i=[-1,1],y=[2473.5,2474]) disk([x+i*1.9,y],2.2);
            for(x=[559,653,747,841]) hull()
                for(i=[-1,1],y=[2529,2529.4]) disk([x+i*1.9,y],2.2);
        }
        for(x=[489,911]) disk([x,2501],5.5);
    }
}
module frame_foot_profile() {
    difference() {
        square([116,68]);
        for(x=[15,101],y=[16,52]) disk([x,y],9);
    }
}
module lf_structure() {
    on_deck() {
        color("#496773") mirror_pair() difference() {
            rhs_y(60,-55,-124,52,deck_length()+110,65,3);
            for(x=[73,99],dy=[-43,43]) bore_z(x,former_belt_y()+dy,-63,9,6);
            for(y=lf_rail_y()) box([96,y-33,-84],[113,y+33,-58]);
        }
        color("#496773") mirror_pair() for(y=floor_mounts_y())
            translate([28,y-34,0]) profile_xy(-132,8) frame_foot_profile();
        color("#496773") for(y=[local_y(-395),local_y(2350)])
            difference(){
                rhs_x(112,y,-100,1176,35,42,3);
                if(y<200) mirror_pair() box([208,y-1,-101],[240,y+36,-57]);

                mirror_pair() box([447,y-1,-101],[479,y+36,-57]);
            }
        color("#496773") mirror_pair() difference() {
            rhs_y(447,54,-87,32,deck_length()-108,32,3);
            for(y=lf_rail_y()) {
                box([446,y-32,-88],[480,y+32,-65.99]);
                box([446,y-32,-66],[480,y+32,-54]);
                if(y>1000) box([446,y-34,-88],[480,y+94,-54]);
            }
        }
        color("#496773") mirror_pair() let(r=lf_rail_y()[1]){
            // bridge for the actuator link under the traverse
            for(a=[-62,94]) box([447,r+a,-221],[479,r+a+28,-87]);
            rhs_y(447,r-62,-253,32,184,32,3);
        }
        color("#496773") mirror_pair() for(y=[0,deck_length()]) translate([y==0?-239:0,0,0]) {
            translate([0,y,0]) extrude_yz(447,5) lf_cheek_profile(y>0);
            difference() {
                box([452,y-32,-97],[479,y+32,-58]);
                for(iy=[-23,23],iz=[-87,-67]) bore_x(451,y+iy,iz,9,29);
            }
            color("#708d94") box([452,y>0?y-54:y+32,-79],[479,y>0?y-32:y+54,-59]);
        }
        mirror_pair() {
            color("#496773") {
                rhs_y(208,54,-87,32,158,32,3);
                rhs_x(240,54,-87,207,32,32,3);
            }

        }

        color("#a6bdc2") for(y=[local_y(-482),local_y(-316),local_y(-20),local_y(349),local_y(430),local_y(880),local_y(1330),local_y(1780),local_y(2230)]) {
            rhs_x(519,y,16,362,22,10.2,2);
            mirror_pair() {

                box([479,y,-58],[524,y+22,-51]);
                box([519,y,-51],[524,y+22,16]);
            }
        }

        color("#b9c9cc") box([513,local_y(-508),26.2],[887,local_y(2350),28.8]);
    }
}
include <LF_Sabloane.scad>
module knife_profile() {
    difference() {
        hull() for(x=[146,lf_knife_home()-8],y=[local_y(-257),local_y(1798)]) disk([x,y],16);
        for(y=[local_y(-210):240:local_y(1710)]) disk([148,y],5.5);
    }
}
module knife_left(dx,dz) {
    color("#6d83a4") translate([dx,0,dz]) {
        profile_xy(lf_knife_z(),2.5) knife_profile();
        rhs_y(138,local_y(-263),lf_knife_z()-60,20,local_y(1850)-local_y(-263),60,2);
    }
}
module guide_base_profile() {
    difference() {
        square([446,59]);
        for(x=[20:60:440]) disk([x,29.5],3.3);
        for(x=[29,431],y=[8,51]) disk([x,y],8.5);
    }
}
module guide_caps() {
    on_deck() mirror_pair() for(y=lf_rail_y()) {
        color("#496773") rhs_x(112,y-32,-112,432,64,30,3);
        color("#859b9e") translate([98,y-29.5,0]) profile_xy(-82,6) guide_base_profile();
        color("#4e7180") difference() {
            box([98,y-7.5,-76],[544,y+7.5,-61]);
            for(x=[118:60:538]) bore_z(x,y,-77,4.5,17);
        }
    }
}
module plate23() {
    difference() {
        union(){
            translate([-53,-26]) square([78,52]);
            translate([-14,26]) square([28,47]);
        }
        for(u=[-15,15],v=[-19,19]) disk([u,v],5.5);
    }
}
module carriage(z,linked=false) {
    // HGW15CC envelope. 38 × 30 M5; saddle straddles the 15 mm rail.
    difference() {
        box([-30.7,-23.5,-58],[30.7,23.5,-36]);
        box([-31,-7.55,-59],[31,7.55,-51]);
        for(x=[-15,15],y=[-19,19]) bore_z(x,y,-45,4.2,10);
    }
    if(linked) profile_xy(-36,4) plate23();
    else difference() {
        box([-53,-26,-36],[25,26,-32]);
        for(x=[-15,15],y=[-19,19]) bore_z(x,y,-37,5.5,7);
    }
    // Dog-leg above the running return lane. The post stays outside X478.
    box([-50,-10,-32],[-30,10,-3]);
    box([-50,-10,-3],[10,10,lf_knife_z()-50+z]);
}
module lf_slides(w,ph,k) {
    on_deck() color("#7b8fa8") {
        for(y=lf_rail_y()) translate([147.5+lf_knife_offset(w,ph=="left",k),y,-10]) carriage(0,y==lf_rail_y()[1]);
        for(y=lf_rail_y()) translate([1400-(147.5+lf_knife_offset(w,ph=="right",k)),y,-10])
            mirror([1,0,0]) carriage(layer,y==lf_rail_y()[1]);
    }
}
// SMC MY1B25-400Z. Mounting envelope and interfaces, no modelling of internals.
module actuator_envelope(y) {
    x=12.5;
    color("#536e7b") box([447,y-14,-221],[479,y+14,-197]);
    color("#63899b") difference(){
        union(){
            box([x+30,y-23,-187],[x+590,y+23,-148.5]);
            for(d=[0,590]) box([x+d,y-26.5,-187],[x+d+30,y+26.5,-146.5]);
        }
        for(a=[7,613],b=[-21,21]){
            bore_z(x+a,y+b,-188,5.6,43);
            bore_z(x+a,y+b,-152,9,6);
        }
    }
    color("#718888") difference(){
        box([x,y-30,-197],[x+620,y+30,-187]);
        for(a=[7,613],b=[-21,21])bore_z(x+a,y+b,-198,4.2,12);
    }
    color("#536e7b") box([x,y-30,-212],[x+22.5,y+30,-197]);
    color("#536e7b") box([0,y-30,-127],[83,y+30,-124]);
    color("#536e7b") box([0,y-30,-212],[x,y+30,-127]);
}
module actuator_table(x,y) {
    color("#8aa7b0") difference(){
        box([x-55,y-21,-148.5],[x+55,y+21,-133]);
        for(a=[-30,30],b=[-15,15]) bore_z(x+a,y+b,-142,4.2,10);
    }
    color("#c29660") difference(){
        box([x-45,y-21,-133],[x+45,y+21,-126]);
        for(a=[-30,30],b=[-15,15]) bore_z(x+a,y+b,-134,5.5,9);
    }
    color("#c29660") box([x-12,y-10,-126],[x+12,y+10,-46]);
}
module lf_cylinders(w,ph,k) {
    // Prototype link envelope. Confirm the coupling and synchronization before manufacture.
    y=lf_rail_y()[1]+61;
    on_deck() {
        mirror_pair() actuator_envelope(y);
        actuator_table(147.5+lf_knife_offset(w,ph=="left",k),y);
        translate([1400,0,0]) mirror([1,0,0])
            actuator_table(147.5+lf_knife_offset(w,ph=="right",k),y);
    }
}
module lf_knives(w,ph,k) {
    on_deck() {
        knife_left(lf_knife_offset(w,ph=="left",k),0);
        translate([1400,0,0]) mirror([1,0,0]) knife_left(lf_knife_offset(w,ph=="right",k),layer);
    }
}
function lf_motor_yz() = [135,-166];
function output_centres(p) = [for(a=[45:90:315]) p+37.5*[cos(a),sin(a)]];
function wrap360(a) = ((a%360)+360)%360;
function tangent_pair(a,b,r,s) =
    let(d=b-a,l=norm(d),u=d/l,q=(r-s)/l,n=u*q+[-u.y,u.x]*sqrt(1-q*q))
    [a+n*r,b+n*s];
function pulley_belt(a,b,r,s) =
    let(t=tangent_pair(a,b,r,s),u=tangent_pair(b,a,s,r),
        aa=atan2((u[1]-a).y,(u[1]-a).x),ab=atan2((t[0]-a).y,(t[0]-a).x),
        ba=atan2((t[1]-b).y,(t[1]-b).x),bb=atan2((u[0]-b).y,(u[0]-b).x))
    concat([for(k=[0:72]) let(theta=aa-wrap360(aa-ab)*k/72) a+r*[cos(theta),sin(theta)]],
           [for(k=[0:72]) let(theta=ba-wrap360(ba-bb)*k/72) b+s*[cos(theta),sin(theta)]]);
module motor_plate_profile() {
    p=lf_motor_yz();
    difference() {
        translate([60,-228]) square([150,124]);
        disk(p,62);
        for(q=output_centres(p)) disk(q,6.6);
        for(y=[70,200],z=[-214,-116]) disk([y,z],9);
    }
}
module leg_motor_profile() {
    difference() {
        translate([-9,-226]) square([18,139]);
        for(z=[-214,-116]) disk([0,z],9);
    }
}
module lf_motor() {
    p=lf_motor_yz();
    on_deck() translate([-199,0,0]) {
        color("#52707f") extrude_yz(392,10) motor_plate_profile();
        color("#52707f") for(y=[70,200],z=[-214,-116]) tube_yz(402,12,[y,z],18,8.5);
        color("#52707f") for(y=[70,200]) {
            translate([0,y,0]) extrude_yz(414,8) leg_motor_profile();
        }
        // NMRV040 projection. Input points down; bolt coordinates follow output face.
        color("#3a6671") difference() {
            box([402,p.x-50,p.y-50],[480,p.x+50,p.y+50]);
            bore_x(401,p.x,p.y,18.05,80);
            for(q=output_centres(p)) bore_x(401,q.x,q.y,5.1,14);
        }
        color("#3a6671") bore_z(449,p.x,p.y-70,90,20);
        color("#3a6671") bore_z(449,p.x,p.y-214,103,144);
        color("#949eac") bore_x(362,p.x,p.y,18,134);
        color("#a3b8c0") tube_yz(364,28,p,50,18.05);
        color("#a3b8c0") tube_yz(364,28,[0,0],56,20.05);
        color("#496270") extrude_yz(366,24) difference() {
            polygon(pulley_belt([0,0],p,30.65,27.65));
            polygon(pulley_belt([0,0],p,28.05,25.05));
        }
    }
}
module lf_transfers() {
    color("#b4bdb5") profile_xy(927.45,1.35) transfer_in_tip();
    color("#b4bdb5") profile_xy(951.4,1.4) transfer_out_tip();
    comb_seat();
}

assert(W>=500&&W<=1000);
assert(phase=="out"||phase=="intrare"||phase=="feed"||phase=="left"||phase=="right");
assert(progress>=0&&progress<=1);
assert(takeup>=-6&&takeup<=1);
if(part=="all"||part=="noses") noses();
if(part=="all"||part=="saddles") {saddles(); nose_adjust();}
if(part=="all"||part=="structure") lf_structure();
if(part=="all"||part=="guide_fixed") guide_caps();
if(part=="all"||part=="guide_moving") lf_slides(W,phase,progress);
if(part=="all"||part=="cylinder_envelope") lf_cylinders(W,phase,progress);
if(part=="all"||part=="shell") lf_shell(takeup,"all");
if(part=="roll-tubes") lf_shell(takeup,"tubes");
if(part=="roll-bearings") lf_shell(takeup,"bearings");
if(part=="roll-belts") lf_shell(takeup,"belts");

if(part=="all"||part=="template_proxy") template_proxy(W);
if(part=="all"||part=="knives") lf_knives(W,phase,progress);
if(part=="all"||part=="motor") lf_motor();
if(part=="all"||part=="transfers") lf_transfers();
if(part=="dxf-cheek-front") lf_cheek_profile();
if(part=="dxf-cheek-back") lf_cheek_profile(true);
if(part=="dxf-knife") translate([-138,8-local_y(-257)]) knife_profile();
if(part=="dxf-motor") translate(-lf_motor_yz()) motor_plate_profile();
if(part=="dxf-transfer-in") translate([0,571]) transfer_in_tip();
if(part=="dxf-transfer-out") translate([-472,-2472.4]) transfer_out_tip();
if(part=="dxf-rail-plate") guide_base_profile();
if(part=="dxf-feet") frame_foot_profile();
if(part=="dxf-comb-web") comb_web_profile();
if(part=="dxf-comb-seat") comb_seat_profile();
if(part=="dxf-former-foot") former_foot_profile();
if(part=="dxf-former-moving") former_moving_profile();
if(part=="dxf-former-nema") former_motor_profile();
if(part=="dxf-former-motor-saddle") former_motor_saddle_profile();
if(part=="dxf-former-gusset") translate([51,portal_lift()]) former_gusset_profile();
if(part=="dxf-former-drive-bearing") former_bearing_profile();
if(part=="dxf-former-idler") former_idler_profile();

if(part=="dxf-leg-motor") translate([9,226]) leg_motor_profile();
if(part=="dxf-link23") translate([53,26]) plate23();
if(part=="dxf-saddle-front") difference() {
    square([78,52]);
    for(x=[38,68],y=[7,45]) disk([x,y],5.5);
}
if(part=="dxf-former-flat") former_flat();
if(part=="main-bearings") lf_shell(takeup,"bearings");

if(part=="knife-S") on_deck() knife_left(lf_knife_offset(W,phase=="left",progress),0);
if(part=="knife-D") on_deck() translate([1400,0,0]) mirror([1,0,0]) knife_left(lf_knife_offset(W,phase=="right",progress),layer);

// Review exports. Base includes both end lands, projected outlines in mm.
if(part=="dxf-nas-baza") difference(){
    square([221,28]);
    for(x=[256,354]) hull() for(d=[-1,87])disk([x-233+d,14],8.3);
}
if(part=="dxf-nas-sanie") difference(){
    square([115,20]);
    for(x=[10,108])disk([x,10],6);
}
