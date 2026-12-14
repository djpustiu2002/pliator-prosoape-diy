// R36 · LF 29 · longitudinal station. Global units are millimetres.
// Research geometry: Jensen Tematic Pro, lateral fold section. See README.md.
use <../Catalog/KFL.scad>
part = "all";
W = 700;
phase = "feed";
progress = 1;
takeup = 0;
ramp_takeup = 0; // ±3 mm along local Y, both ramp bearings move together
$fn = 54;

function datum_a_y() = -545;
function datum_a_z() = 898.71221;
function datum_b_y() = 2460.64;
function datum_b_z() = 922.80182;
function deck_length() = norm([datum_b_y()-datum_a_y(), datum_b_z()-datum_a_z()]);
function deck_angle() = atan2(datum_b_z()-datum_a_z(),datum_b_y()-datum_a_y());
function deck_top() = 30.4;
function bearing_pattern_angle() = 0;
function lf_bearing_mount_x(front) = front ? 213 : 452;
function lf_tube_x(front) = front ? 249 : 502;
function lf_tube_width(front) = 1400-2*lf_tube_x(front);
function lf_belt_starts() = [514,706];
function lf_belt_width() = 180;
function lf_wing_edge() = 512;
function lf_wing_innerfold(W) = 700-W/6;
function lf_knife_home() = 515;
function lf_knife_ready(W) = lf_wing_innerfold(W)-32;
function lf_knife_stroke(W) = 700+W/6-4-lf_knife_ready(W);
function lf_knife_offset(W,active,k) =
    // intrare: both knives outside the cloth line. Progress 0 = park, 1 = ready
    // with towel stopped. Standard feed view is the ready-to-fold endpoint.
    lf_knife_ready(W)-lf_knife_home()+(active?lf_knife_stroke(W)*k:0)
    -(phase=="intrare"?max(0,lf_knife_ready(W)-535)*(1-k):0);
function lf_knife_z() = 82;
function local_y(y) = (y-datum_a_y())/cos(deck_angle());
function lf_rail_y() = [local_y(-290),local_y(1835)];
function floor_mounts_y() = [local_y(-460),local_y(2310)];
function lf_wing_z() = 123.3;
function lf_wing_mounts() = [for(y=[-130,250,610,970,1330,1710]) local_y(y)];
function lf_wing_exit() = local_y(2040);
function lf_wing_entry() = local_y(-527);
function lf_wing_bend_a() = local_y(-340);
function lf_wing_bend_b() = local_y(1878);
function lf_wing_fold_angle(run) = atan((lf_wing_z()-26.0)/run);
function lf_wing_bend_deduction(a) = 2*7.5*tan(a/2)-(4.5+0.42*3)*a*PI/180;
function lf_wing_blank_a() =
    norm([lf_wing_bend_a()-lf_wing_entry(),lf_wing_z()-26.0])
    -lf_wing_bend_deduction(lf_wing_fold_angle(lf_wing_bend_a()-lf_wing_entry()))/2;
function lf_wing_blank_b() = lf_wing_blank_a()+lf_wing_bend_b()-lf_wing_bend_a()
    -(lf_wing_bend_deduction(lf_wing_fold_angle(lf_wing_bend_a()-lf_wing_entry()))
     +lf_wing_bend_deduction(lf_wing_fold_angle(lf_wing_exit()-lf_wing_bend_b())))/2;
function lf_wing_blank_end() = lf_wing_blank_b()
    +norm([lf_wing_exit()-lf_wing_bend_b(),lf_wing_z()-26.0])
    -lf_wing_bend_deduction(lf_wing_fold_angle(lf_wing_exit()-lf_wing_bend_b()))/2;
function wing_bottom(y) =
    y<local_y(-340)?26.0+(lf_wing_z()-26.0)*(y-local_y(-527))/(local_y(-340)-local_y(-527)):
    y<=local_y(1878)?lf_wing_z():lf_wing_z()+(26.0-lf_wing_z())*(y-local_y(1878))/(local_y(2040)-local_y(1878));

module on_deck() {
    translate([0,datum_a_y(),datum_a_z()]) rotate([deck_angle(),0,0]) children();
}
module mirror_pair() {
    children();
    translate([1400,0,0]) mirror([1,0,0]) children();
}
module box(p,q) { translate(p) cube(q-p); }
module disk(pt,d) { translate(pt) circle(d=d); }
module bore_x(x,y,z,d,l) { translate([x,y,z]) rotate([0,90,0]) cylinder(d=d,h=l); }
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
include <LF_Rampe.scad>
module bearing(x,p) {
    kfl004(p,x);
    for(dy=[-35.5,35.5]) let(q=p+[dy,0]) {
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
        ramp_pair(component,ramp);
        for(y=[0,deck_length()+take]) let(p=[y,0],front=y==0) {
            if(component=="all" || component=="tubes") {
                color("#a4b9bf") tube_yz(lf_tube_x(front),lf_tube_width(front),p,58,53);
                mirror_pair() color("#98afb4") tube_yz(lf_tube_x(front),8,p,53,20.04);
            }
            if(component=="all" || component=="shafts")
                color("#6f939c") bore_x(front?113:438,y,0,20,front?1088:524);
            if(component=="all" || component=="bearings") mirror_pair() bearing(lf_bearing_mount_x(front),p);
        }
        if(component=="all" || component=="belts") {
            for(x=lf_belt_starts()) color("#355464") extrude_yz(x,lf_belt_width()) difference() {
                hull() for(y=[0,deck_length()+take]) disk([y,0],60.8);
                hull() for(y=[0,deck_length()+take]) disk([y,0],58.06);
            }
        }
    }
}
module lf_cheek_profile(is_takeup=false) {
    difference() {
        hull() for(u=[-1,1],v=[-98,11]) disk([u*(is_takeup?43:37),v],14);
        if(!is_takeup) translate([-58,14]) square([18,30]);
        if(is_takeup) slot_y([0,0],30,12); else disk([0,0],30);
        for(dy=[-35.5,35.5]) {
            if(is_takeup) slot_y([dy,0],9,12); else disk([dy,0],9);
        }
        for(y=[-23,23],z=[-87,-67]) disk([y,z],9);
    }
}
module transfer_in_tip() {
    translate([108,-571]) square([1184,10]);
    translate([344,-561]) square([712,2]);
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
module wing_fastener_profile(y) {
    if(abs(y-local_y(970))<0.01) disk([117,y],6.6);
    else hull() for(dy=[-1.2,1.2]) disk([117,y+dy],6.6);
}
module wing_blank_profile() {
    difference() {
        square([lf_wing_edge()-108,lf_wing_blank_end()]);
        // Clearance for two ascending belts. Local coordinates in the developed blank.
        translate([236,-1]) square([169,lf_wing_blank_a()+31]);
        translate([236,lf_wing_blank_b()-30]) square([169,lf_wing_blank_end()-lf_wing_blank_b()+31]);
        translate([-108,lf_wing_blank_a()-lf_wing_bend_a()])
            for(y=lf_wing_mounts()) wing_fastener_profile(y);
    }
}
module lf_wings() {
    ramp_cap();
    lip22();
    color("#80a6ae") on_deck() mirror_pair() {
        translate([370,lf_wing_bend_a()+50,0]) profile_xy(91.2,2) ramp_slide();
        box([370,lf_wing_bend_a()+50,93.2],[376,lf_wing_bend_b()-30,lf_wing_z()]);
    }
    color("#a9bbbd") on_deck() mirror_pair() difference() {
        extrude_yz(108,lf_wing_edge()-108) polygon([
            [local_y(-527),26.0],[local_y(-340),lf_wing_z()],[local_y(1878),lf_wing_z()],
            [local_y(2040),26.0],[local_y(2040),29.0],[local_y(1878),lf_wing_z()+3],
            [local_y(-340),lf_wing_z()+3],[local_y(-527),29.0]]);
        box([344,local_y(-533),0],[lf_wing_edge()+1,lf_wing_bend_a()+30,lf_wing_z()+4]);
        box([344,lf_wing_bend_b()-30,0],[lf_wing_edge()+1,lf_wing_exit()+1,lf_wing_z()+4]);
        profile_xy(lf_wing_z()-1,5) for(y=lf_wing_mounts()) wing_fastener_profile(y);
    }
}
module lf_structure() {
    on_deck() {
        color("#496773") mirror_pair() difference() {
            rhs_y(60,-55,-124,52,deck_length()+110,65,3);
            for(x=[73,99],dy=[-43,43]) bore_z(x,former_belt_y()+dy,-63,9,6);
            for(y=lf_rail_y()) box([96,y-33,-74],[113,y+33,-58]);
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
            color("#496773") rhs_x(112,local_y(1965),-87,335,32,32,3);
            color("#65818b") for(back=[false,true]) extrude_yz(358,10) ramp_seat(back);
        }

        color("#78999a") mirror_pair() for(y=[local_y(-435),local_y(-130),local_y(250),local_y(610),
                                          local_y(970),local_y(1330),local_y(1710),local_y(1920)]) {
            difference() {
                extrude_yz(112,10) polygon([[y-7,-64],[y+7,-64],
                                            [y+7,wing_bottom(y+7)],[y-7,wing_bottom(y-7)]]);
                if(y>=local_y(-130)&&y<=local_y(1710)) bore_z(117,y,lf_wing_z()-14,5,15);
            }
        }
        color("#a6bdc2") for(y=[local_y(-20),local_y(430),local_y(880),local_y(1330),local_y(1780),local_y(2230)]) {
            rhs_x(510,y,16,380,22,10.2,2);
            mirror_pair() {
                box([479,y,-58],[510,y+22,-51]);
                box([509,y,-51],[514,y+22,16]);
            }
        }
        color("#b9c9cc") box([511,local_y(-508),26.2],[889,local_y(2418),28.8]);
    }
}
include <LF_Sabloane.scad>
module knife_profile() {
    difference() {
        hull() for(x=[146,507],y=[local_y(-257),local_y(1798)]) disk([x,y],16);
        for(y=[local_y(-230):240:local_y(1710)]) disk([148,y],5.5);
    }
}
module knife_left(dx,dz) {
    color("#6d83a4") translate([dx,0,dz]) {
        profile_xy(lf_knife_z(),2.5) knife_profile();
        rhs_y(138,local_y(-298),lf_knife_z()-60,20,local_y(1850)-local_y(-298),60,2);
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
        color("#496773") rhs_x(112,y-32,-112,432,64,40,3);
        color("#859b9e") translate([98,y-29.5,0]) profile_xy(-72,6) guide_base_profile();
        color("#4e7180") difference() {
            box([98,y-7.5,-66],[544,y+7.5,-51]);
            for(x=[118:60:538]) bore_z(x,y,-67,4.5,17);
        }
    }
}
module plate23() {
    difference() {
        union(){
            translate([-25,-26]) square([50,52]);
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
        box([-25,-26,-36],[25,26,-32]);
        for(x=[-15,15],y=[-19,19]) bore_z(x,y,-37,5.5,7);
    }
    box([-10,-10,-32],[10,10,lf_knife_z()-60+z]);
}
module lf_slides(w,ph,k) {
    on_deck() color("#7b8fa8") {
        for(y=lf_rail_y()) translate([147.5+lf_knife_offset(w,ph=="left",k),y,0]) carriage(0,y==lf_rail_y()[1]);
        for(y=lf_rail_y()) translate([1400-(147.5+lf_knife_offset(w,ph=="right",k)),y,0])
            mirror([1,0,0]) carriage(3.5,y==lf_rail_y()[1]);
    }
}
module actuator_envelope(y) {
    // SMC MY1B25-400Z. Body design envelope L620 × W53; table at H54.
    // Subplate carries levelling adjustments. Drill cylinder positions after CAD confirmation.
    color("#63899b") box([37.5,y-26.5,-187],[657.5,y+26.5,-146]);
    color("#718888") box([37.5,y-30,-197],[657.5,y+30,-187]);
    color("#536e7b") extrude_yz(37.5,22.5) polygon([
        [y-30,-197],[y+30,-197],[y+30,-212],[y-30,-212]]);
    color("#536e7b") box([25,y-30,-127],[72,y+30,-124]);
    color("#536e7b") box([25,y-30,-212],[37.5,y+30,-127]);
}
module actuator_table(x,y) {
    color("#8aa7b0") box([x-55,y-21,-146],[x+55,y+21,-133]);
    color("#c29660") box([x-12,y-10,-133],[x+12,y+10,-36]);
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
        translate([1400,0,0]) mirror([1,0,0]) knife_left(lf_knife_offset(w,ph=="right",k),3.5);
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
assert(phase=="intrare"||phase=="feed"||phase=="left"||phase=="right");
assert(progress>=0&&progress<=1);
assert(takeup>=-6&&takeup<=1);
assert(ramp_takeup>=-3&&ramp_takeup<=3);
if(part=="all"||part=="structure") lf_structure();
if(part=="all"||part=="guide_fixed") guide_caps();
if(part=="all"||part=="guide_moving") lf_slides(W,phase,progress);
if(part=="all"||part=="cylinder_envelope") lf_cylinders(W,phase,progress);
if(part=="all"||part=="shell") lf_shell(takeup,"all",ramp_takeup);
if(part=="roll-tubes") lf_shell(takeup,"tubes");
if(part=="roll-bearings") lf_shell(takeup,"bearings");
if(part=="roll-belts") lf_shell(takeup,"belts");
if(part=="all"||part=="wings") lf_wings();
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
if(part=="dxf-wing-blank") wing_blank_profile();
if(part=="dxf-former-drive-bearing") former_bearing_profile();
if(part=="dxf-former-idler") former_idler_profile();

if(part=="dxf-ramp-cap") square([156,cap_length()]);
if(part=="dxf-leg-motor") translate([9,226]) leg_motor_profile();
if(part=="dxf-ramp-seat") translate([-local_y(-395),58]) ramp_seat();
if(part=="dxf-ramp-rear") translate([-local_y(1878)+16,55]) ramp_seat(true);
if(part=="dxf-ramp-slide") ramp_slide();
if(part=="ramp-tubes"||part=="ramp-belts"||part=="ramp-bearings") on_deck() ramp_pair(part,ramp_takeup);
if(part=="main-bearings") lf_shell(takeup,"bearings");

if(part=="dxf-lip22") square([236,lip22_length()]);

if(part=="dxf-link23") translate([25,26]) plate23();
