// Jensen 31, 32, 43 and 50; dimensions in mm, factory datum F1.
include <F2_Trasee_elastice.scad>
include <F2_Jeturi.scad>
include <F2_Iesire.scad>
use <F2_Axial.scad>
part="all";
b=0;
c31=0;
c32=0;
J39=false;
J40=true;
// R37 bench only. B wall and its bolts keep their original height.
drop32=0;
$fn=64;
assert(b>=-12 && b<=16, "B outside current approved CAD range");
assert(c31>=0 && c31<=presser_max_opening[0] && c32>=0 && c32<=presser_max_opening[1],
       "Floating roller above mechanical limit");

function fixed_offset(k)=k==0?[0,0]:[b,0];
function g(k,j)=[[ [2340,660],[2655,730] ],[ [3070,755],[3310,740] ]][k][j];
function sidewallB(j)=j==0?3070:3280;
function wall_fasteners(k,j)=k==1?[for(z=[720,744]) [sidewallB(j),z]]:
    j==1?[[2655,680],[2655,715]]:[];
function guide32_fixings()=[[3192,655],[3192,669]];
function beam(k,j)=[[ [2330,701],[2597,745] ],[[3100,699],[3247,718]]][k][j];
function tie_holes(q=[0,0])=[q+[-22,0],q+[22,0]];
function floating(k)=k==0?4:0;
function detour()=2;
function opening(k)=k==0?c31:c32;
function steps(k)=len(presser_axes[k]);
function state_segment(k)=min(floor(opening(k)/2),steps(k)-2);
function lerp(a,b,f)=(1-f)*a+f*b;
function a(k,j,step=undef)=is_undef(step)?
    lerp(presser_axes[k][state_segment(k)][j],presser_axes[k][state_segment(k)+1][j],opening(k)/2-state_segment(k)):
    presser_axes[k][step][j];
function vec(k,j,step=undef)=[a(k,j,step).x,a(k,j,step).y];
function route_outline(k,idx)=let(s=state_segment(k),p=presser_travel[k][s][idx],q=presser_travel[k][s+1][idx])
    [for(i=[0:len(p)-1]) lerp(p[i],q[i],opening(k)/2-s)];
function ears(q)=[q+[-36,0],q+[36,0]];
function flange_angle(k,j)=(k==0 && (j==1 || j==3)) || (k==1 && j==detour())?90:0;
function installed_ears(k,j,q,step=undef)=
    let(angle=j==floating(k)?rocker_angle(k,step):flange_angle(k,j))
    [for(s=[-1,1]) q+s*36*[cos(angle),sin(angle)]];
function carrier_holes(k,j)=[for(y=[-12,12]) g(k,j)+[y,0]];
function takeup_dir(k)=k==0?[0,1]:[1,0];
function takeup_limit(k,j)=vec(k,detour(),j==0?0:steps(k)-1);
function arm_bore()=18;
function arm_x(k)=k==0?449:440;
function arm_t()=6;
function stop_angle(k)=k==0?90:55;
function rocker_stop(k)=presser_pivot[k]+31*[cos(stop_angle(k)),sin(stop_angle(k))];
function rocker_angle(k,s=undef)=let(p=presser_pivot[k],q=vec(k,floating(k),s)-p,r=vec(k,floating(k),0)-p)
    atan2(q.y,q.x)-atan2(r.y,r.x);

module pair(){ children(); translate([1400,0,0]) mirror([1,0,0]) children(); }
module section(x,t){
    multmatrix([[0,0,1,x],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
      linear_extrude(height=t) children();
}
module cyl(d,x,t,q) { section(x,t) translate(q) circle(d=d); }
module disk(q,d) { translate(q) circle(d=d); }
module slot(q,d,travel) { hull() for(v=[-travel,travel]) disk(q+v,d); }
module ring(od,id,x,t,q) {
    section(x,t) translate(q) difference(){ circle(d=od); circle(d=id); }
}
module hexnut_m8(x,q) {
    section(x,6.5) translate(q) difference(){
        circle(d=15.01,$fn=6);
        circle(d=8.05);
    }
}
module wall_bolt(k,j,q) {
    if(k==1 && j==1 && q.y==744) {
        // Bossard BN 2100 3808893, ISO 10642; face flush with X427.
        translate([427.01,q.x,q.y]) rotate([0,90,0])
            cylinder(d1=16.43,d2=8,h=4.215);
        cyl(7.9,431.225,20.775,q);
        ring(16,8.4,440,1.6,q);
        hexnut_m8(441.6,q);
     } else if(k==0 && j==1 && q.y==680) {
        // ISO 7380-1 M8x25, inside face. Allow the full 14 x 4.4 head envelope.
        difference(){
            cyl(14,441.6,4.4,q);
            section(443.4,2.7) translate(q) circle(d=5/cos(30),$fn=6);
        }
        ring(16,8.4,440,1.6,q);
        cyl(7.9,416.6,25,q);
        ring(16,8.4,425.4,1.6,q);
        hexnut_m8(418.9,q);
    } else if(k==1 && j==0) {
        section(441.6,5.3) translate(q) circle(d=15.01,$fn=6);
        ring(16,8.4,440,1.6,q);
        cyl(7.9,416.6,25,q);
        ring(16,8.4,425.4,1.6,q);
        hexnut_m8(418.9,q);
    } else {
        section(420.1,5.3) translate(q) circle(d=15.01,$fn=6);
        ring(16,8.4,425.4,1.6,q);
        cyl(7.9,425.4,25,q);
        ring(16,8.4,440,1.6,q);
        hexnut_m8(441.6,q);
    }
}
module block(x,q,w,h,t) { translate([x,q.x-w/2,q.y-h/2]) cube([t,w,h]); }
module flange_pose(k,j,q,step=undef){
    angle=j==floating(k)?rocker_angle(k,step):flange_angle(k,j);
    translate(q) rotate(angle)
        if(k==0 && j==1) flange31_flat2d();
        else flange2d([0,0]);
}
module flange_bolts(k,j,q,face){
    moving=j==floating(k);
    wall_x=moving?arm_x(k):456;
    under_head=moving?wall_x:wall_x-1.6;
    length=moving && k==1?25:16;
    for(e=installed_ears(k,j,q)){
        if(moving){
            ring(12,6.6,wall_x+arm_t(),face-wall_x-arm_t(),e);
            translate([wall_x+.02,e.x,e.y]) rotate([0,90,0])
                cylinder(d1=12.16,d2=6,h=3.08);
            cyl(5.9,wall_x+3.1,face-wall_x-3.1,e);
        } else {
            ring(12,6.5,under_head,1.6,e);
            cyl(10,under_head-6,6,e);
            cyl(5.9,wall_x,face-wall_x,e);
        }
        cyl(4.95,face,under_head+length-face,e);
    }
}
module carriers2d(k){
    difference(){
        // Round the tips at the swept opening before drilling any mounting hole.
        offset(r=6) offset(r=-6) difference(){
            hull(){
                for(j=[0:len(presser_axes[k][0])-1])
                    for(q=installed_ears(k,j,vec(k,j,0))) disk(q,22);
                for(j=[0:len(presser_axes[k][0])-1])
                    if(j!=detour() && j!=floating(k)) disk(vec(k,j,0),68.2);
                for(j=[0,1]){
                    for(q=carrier_holes(k,j)) disk(q,32);
                    for(q=tie_holes(beam(k,j))) disk(q,24);
                }
            for(i=[0,1]){
                disk(takeup_limit(k,i),46);
                for(e=installed_ears(k,detour(),takeup_limit(k,i))) disk(e,27);
            }
                disk(presser_pivot[k],54);
                disk(rocker_stop(k),24);
            }
            hull() for(s=[0:steps(k)-1])
                translate(vec(k,floating(k),s)) rotate(rocker_angle(k,s))
                    flange_blank2d([0,0],1.5);
            if(k==1)
                translate([2905,628]) offset(r=6) square([58,148],center=true);
        }
        for(j=[0:len(presser_axes[k][0])-1]){
            if(j==detour()){
                takeup_slot(k);
                for(s=[0,1])
                    hull() for(i=[0,1],travel=[-1,1])
                        disk(installed_ears(k,j,takeup_limit(k,i))[s]+travel*takeup_dir(k),10.3);
            }
            else if(j!=floating(k)){
                q=vec(k,j,0);
                disk(q,30);
                for(e=installed_ears(k,j,q)) disk(e,6.6);
            }
        }
        for(j=[0,1],q=carrier_holes(k,j)) disk(q,9);
        for(j=[0,1],q=tie_holes(beam(k,j))) disk(q,6.6);
        disk(presser_pivot[k],13);
        disk(rocker_stop(k),5);
        if(k==1)
            for(q=guide32_fixings()) disk(q,6.6);
    }
}
module tie_plate(){
    difference(){
        offset(r=4) square([48,32],center=true);
        for(q=tie_holes()) disk(q,5);
    }
}
module carrier(k){
    translate([0,fixed_offset(k).x,0]){
        color("#526e76") pair() section(456,5) carriers2d(k);
        for(j=[0,1]) let(q=beam(k,j)){
            color("#496063") difference(){
                block(467,q,30,30,466);
                block(466,q,26,26,468);
            }
            pair(){
                color("#496063") section(461,6) translate(q) tie_plate();
                color("#8d999a") for(p=tie_holes(q)){
                    cyl(10,450,6,p);
                    cyl(5.9,456,5,p);
                    cyl(4.95,461,6,p);
                }
            }
        }
    }
}
module route(k){
    translate([0,fixed_offset(k).x,0])
        color("#25465d") for(x=presser_belt_x()) section(x,presser_belt_width())
            difference(){ polygon(route_outline(k,1)); polygon(route_outline(k,2)); }
}
module flange_blank2d(q,clearance=0){
    hull(){ disk(q,60+2*clearance); for(p=ears(q)) disk(p,16+2*clearance); }
}
module flange2d(q,bore=40){
    difference(){
        flange_blank2d(q);
        disk(q,bore);
        for(p=ears(q)) disk(p,5);
    }
}
module flange31_flat2d(){
    intersection(){
        flange2d([0,0]);
        square([92,55],center=true);
    }
}
module takeup_slot(k){
    hull() for(i=[0,1],travel=[-1,1])
        disk(takeup_limit(k,i)+travel*takeup_dir(k),29.5);
}
module circlip47(x,q){
    color("#95a5a9") ring(49.48,41,x,1.75,q);
}
module clip20(x,q){
    color("#788a8f") ring(27,19.02,x,1.19,q);
}
module groove20(x,q){
    ring(24,19,x,1.3,q);
}
module roller_bearing(k,j,q,face,float=0){
    // Two-bolt removable flanged housing, with its bearing inside the cheek plane.
    fixed=j!=floating(k);
    start=fixed?462.2:face+(k==0?3:1.5);
    stop=start+14+float;
    lip=fixed?479.9:min(479.7,stop+5.65);
    color("#789398") difference(){
        section(face,lip-face) flange_pose(k,j,q);
        cyl(41,face-1,lip-face+2,q);
        cyl(47,start-float,lip-start+float+.1,q);
        cyl(49.5,stop,1.85,q);
    }
    color("#c9d0d5") ring(47,20,start,14,q);
    circlip47(stop+.1,q);
    color("#789398") difference(){
        cyl(20,start-9,presser_journal_end()-start+9,q);
        groove20(start-3.3,q);
    }
    color("#789398") ring(25.8,20,start+14,2,q);
    ring(25.8,20.05,start-2,2,q);
    clip20(start-3.19,q);
    if(j==detour()){
        for(e=installed_ears(k,j,q)){
            color("#a98359") ring(10,6.12,455.8,5.4,e);
            color("#879498"){
                ring(18,6.4,454.2,1.6,e);
                cyl(10,448.2,6,e);
                cyl(5.9,454.2,7,e);
                cyl(4.95,461.2,9,e);
            }
        }
    } else flange_bolts(k,j,q,face);
}
module internals(k){
    translate([0,fixed_offset(k).x,0]) for(j=[0:len(presser_axes[k][0])-1]){
        q=vec(k,j);
        d=2*abs(a(k,j)[2]);
        face=j==floating(k)?456:j==detour()?461.2:461;
        color("#929fa3") ring(d,d-4,presser_drum_x(),presser_drum_length(),q);
        for(i=[0,1])
            translate([i*1400,0,0]) scale([1-2*i,1,1]){
                color("#789398") ring(d-4,20,presser_drum_x(),8,q);
                roller_bearing(k,j,q,face,i*.6);
            }
    }
}
module route_parts(k){
    route(k); carrier(k); internals(k);
}
function bracket_holes(k,j)=[for(q=carrier_holes(k,j)) q-[0,k==1?drop32:0]];
module guide2d(k,j){
    difference(){
        hull(){
            for(q=bracket_holes(k,j)) disk(q,28);
            for(q=wall_fasteners(k,j)) disk(q,k==0?25:27);
        }
        for(q=bracket_holes(k,j)) disk(q,9);
        for(q=wall_fasteners(k,j)) disk(q,9);
    }
}
module fixed_mounts(k){
    translate([0,fixed_offset(k).x,fixed_offset(k).y]) pair()
      for(j=[0,1]){
        color("#4b6469") section(435,5) guide2d(k,j);
        color("#5d7681") {
            for(q=bracket_holes(k,j)) {
                // Weld a tapped spacer onto the bracket, then insert M8×20
                // from the removable cheek. Minor-cylinder thread envelope.
                ring(16,6.75,440,16,q);
                cyl(6.7,442.6,13.4,q);
                cyl(7.9,456,6.6,q);
                ring(16,8.4,461,1.6,q);
                section(462.6,5.3) translate(q) circle(d=15.01,$fn=6);
            }
            for(q=wall_fasteners(k,j)) wall_bolt(k,j,q);
        }
    }
}
module base31(){
    color("#496269") pair() {
        q=g(0,0);
        difference(){
            block(374,[q.x,(105+q.y+17.5)/2],38,q.y+17.5-105,44);
            block(377,[q.x,(105+q.y+17.5)/2],32,q.y+17.5-103,38);
        }
        block(418,[q.x,q.y],52,35,17);
    }
}
module rocker2d(k,pilot=false){
    q=vec(k,floating(k),0);
    p=presser_pivot[k];
    difference(){
        if(k==0) hull(){
            disk(p,82); disk(q,57);
            for(e=ears(q)) disk(e,22);
        } else {
            elbow1=[q.x+42,p.y+5];
            elbow2=[p.x-52,p.y+5];
            hull(){ disk(q,62); for(e=ears(q)) disk(e,22); disk(elbow1,23); }
            hull(){ disk(elbow1,23); disk(elbow2,23); }
            hull(){ disk(elbow2,23); disk(p,82); }
        }
        disk(p,pilot?17:arm_bore());
        disk(q,38);
        for(e=ears(q)) disk(e,6.6);
        start=stop_angle(k);
        end=start-rocker_angle(k,steps(k)-1);
        for(i=[0:ceil(end-start)-1]) hull()
            for(a=[start+i,min(end,start+1+i)]) disk(p+31*[cos(a),sin(a)],8.6);
    }
}
module rocker(k){
    p=presser_pivot[k];
    x=arm_x(k);
    q=rocker_stop(k);
    color("#586862") difference(){
        section(x,arm_t()) translate(p) rotate(rocker_angle(k)) translate(-p) rocker2d(k);
        for(e=installed_ears(k,floating(k),vec(k,floating(k))))
            translate([x-.01,e.x,e.y]) rotate([0,90,0])
                cylinder(d1=12.38,d2=6.6,h=2.89);
    }
    // igus GFM-1618-06, press-fit Ø18; axial faces run on polymer.
    color("#bb926b"){
        // Nominal Ø18. The 0.02 mm preview relief avoids intersecting mesh facets.
        ring(17.98,16.03,x,5,p);
        ring(24,16.03,x-1,1,p);
        ring(24,16.2,x+arm_t()+.2,.8,p);
    }
    color("#879498") {
        collar_start=x+arm_t()+1;
        if(collar_start<456) ring(24,16.2,collar_start,456-collar_start,p);
        // The M12 clamp load closes against the fixed sleeve and cheek.
        // The arm has .1 mm at the outside and .2 mm at its inner thrust washer.
        pin_start=x-1.1;
        ring(16,12.25,pin_start,456-pin_start,p);
        cyl(18,pin_start-7,7,p);
        cyl(11.9,pin_start,k==0?30:40,p);
        ring(26,12.5,461,1.6,p);
        section(462.6,10) translate(p) difference(){
            circle(d=20.8,$fn=6);
            circle(d=12.1);
        }
        cyl(6,x-1,457-x,q);
        cyl(4.95,456,5,q);
        cyl(14,x-4,3,q);
    }
    color("#bb926b") ring(8.35,6.1,x-.2,arm_t()+.4,q);
}
module local_motion(k){
    translate([0,fixed_offset(k).x,0]) pair(){
        rocker(k);
    }
}
module guide32_slots(){
    difference(){
        translate([466,637]) square([468,40]);
        for(x=presser_belt_x()) hull()
            for(u=[x-1,x+61],v=[646,667])
                disk([u,v],4);
    }
}
module guide32_ear(){
    difference(){
        translate([3185,637]) square([18,40]);
        for(q=guide32_fixings()) disk(q,6.6);
    }
}
module guide32(){
    // Closed windows on the upper return. The welded guide is removable as a unit.
    translate([0,b,0]){
        color("#90aaae")
            multmatrix([[1,0,0,0],[0,0,1,3200],[0,1,0,0],[0,0,0,1]])
                linear_extrude(3) guide32_slots();
        pair(){
            color("#90aaae") section(461,5) guide32_ear();
            color("#6b8184") for(q=guide32_fixings()){
                cyl(5.9,456,18,q);
                cyl(10,450,6,q);
                ring(12,6.5,466,1.6,q);
                section(467.6,5) translate(q) difference(){
                    circle(d=11.55,$fn=6);
                    circle(d=6.1);
                }
            }
        }
    }
}
function outlet_slope()=outlet_feed_yz-outlet_end_yz;
function outlet_z(y)=outlet_end_yz.y+(y-outlet_end_yz.x)*outlet_slope().y/outlet_slope().x;
module outlet_plate_datum(){
    s=outlet_slope();
    translate([475,outlet_end_yz.x,outlet_end_yz.y]) rotate([atan2(s.y,s.x),0,0])
        children();
}
module outlet(){
    color("#b1c8cc") outlet_plate_datum()
        linear_extrude(height=2) outlet2d(true);
    color("#759096") pair(){
        block(374,[1948,109],120,8,43);
        difference(){
            block(383,[1945,311.5],40,397,30);
            block(386,[1945,311.5],34,399,24);
        }
        block(383,[1945,513],42,6,111);
        difference(){
            section(478,13) translate([1924,516]) outlet_head_2d();
            outlet_plate_datum()
                for(y=[108,123]) translate([9,y,-13]) cylinder(d=5,h=16);
        }
    }
}
module flange_blank(){
    flange2d([0,0]);
}
module roller_cap(d){
    difference(){ circle(d=d); circle(d=20); }
}
module outlet2d(cut=false){
    difference(){
        square([450,norm(outlet_slope())]);
        if(cut) for(x=[9,441],y=[108,123]) translate([x,y]) circle(d=6.6);
    }
}
module outlet_head_2d(){
    polygon([[0,0],[42,0],[42,outlet_z(1966)-516],[0,outlet_z(1924)-516]]);
}
function nozzle(k)=f2_jet_axes[k];
function nozzle_mounts(k)=f2_jet_mounts[k];
module nozzle2d(k){
    q=nozzle(k);
    difference(){
        hull(){
            disk(q,f2_jet_od[k]+6);
            for(s=nozzle_mounts(k)) disk(s,20);
        }
        disk(q,f2_jet_od[k]+.1);
        for(s=nozzle_mounts(k)) disk(s,9);
        if(k==1) disk([2913.512,556.762],14);
    }
}
module air_manifold(k){
    q=nozzle(k);
    od=f2_jet_od[k];
    id=f2_jet_id[k];
    translate([0,fixed_offset(k).x,0]){
        color("#9b9ba0") pair(){
            section(421,6) nozzle2d(k);
            ring(od+6,od,410,11,q);
            // End fittings and supply lines pending vendor selection.
            for(p=nozzle_mounts(k)){
                // M8x16 into the tapped F1 cheek, 2.5 mm spacer under head.
                cyl(13,410.5,8,p);
                ring(16,8.4,418.5,2.5,p);
                cyl(7.9,418.5,8.5,p);
                cyl(6.7,427,7.5,p);
            }
        }
        color("#bcb9a5") difference(){
            ring(od,id,390,620,q);
            for(x=[502:22:898])
                translate([x,q.x,q.y]) rotate([(k==0?-1:1)*(90+f2_jet_down_degrees[k]),0,0])
                    translate([0,0,id/2-1]) cylinder(d=1.2,h=5);
        }
    }
}
if(part=="all" || part=="31R") route_parts(0);
if(part=="all" || part=="32R") route_parts(1);
if(part=="all" || part=="31G") { base31(); fixed_mounts(0); local_motion(0); }
if(part=="all" || part=="32G") { fixed_mounts(1); local_motion(1); guide32(); }
if(part=="31fix") { base31(); fixed_mounts(0); }
if(part=="32fix") { fixed_mounts(1); translate([0,0,-drop32]) guide32(); }
if(part=="all" || part=="50") outlet();
if(part=="all" || part=="jeturi") {
    if(J39) air_manifold(0);
    if(J40) air_manifold(1);
}
if(part=="DXF-31") carriers2d(0);
if(part=="DXF-32") carriers2d(1);
if(part=="DXF-31G1") guide2d(0,0);
if(part=="DXF-31G2") guide2d(0,1);
if(part=="DXF-32G1") guide2d(1,0);
if(part=="DXF-32G2") guide2d(1,1);
if(part=="DXF-31ARM") rocker2d(0,true);
if(part=="DXF-32ARM") rocker2d(1,true);
if(part=="DXF-TIE") tie_plate();
if(part=="DXF-32GC") guide32_slots();
if(part=="DXF-32GU") guide32_ear();
if(part=="DXF-50") outlet2d(true);
if(part=="DXF-39") nozzle2d(0);
if(part=="DXF-40") nozzle2d(1);
if(part=="DXF-FLG") flange_blank();
if(part=="DXF-FLG31-FLAT") flange31_flat2d();
if(part=="DXF-CAP51") roller_cap(51);
if(part=="DXF-CAP54") roller_cap(54);
if(part=="DXF-31POST") square([38,572.5]);
if(part=="DXF-31LUG") square([52,35]);
if(part=="DXF-50BASE") square([43,120]);
if(part=="DXF-50SHOE") square([111,42]);
if(part=="DXF-50HEAD") outlet_head_2d();
