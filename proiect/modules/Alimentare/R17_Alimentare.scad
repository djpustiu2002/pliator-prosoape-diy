// R17 MO. Reference: Girbau FT-M1211A, 4M05675/4M05632.
// Coordinates in mm; +Y feeds B1, X700 is the textile centre.
use <SKF_FYTB20_TF.scad>
take = 0;
drive_t = 0;
mode = "all";
$fn = 54;

function r17_angle() = atan2(38.5,355);
function r17_top_z() = 929;
function rf_take_range() = 10;
function rf_span() = 1400;
function rf_barrel_length(i) = i==3?1295:1370;
function rf_barrel_left(i) = (rf_span()-rf_barrel_length(i))/2;
function rf_motor_end(i) = i==2?-89:-56;
function rf_non_drive_end() = rf_span()+56;
function rf_strip_width() = 95;
function rf_strip_pitch() = 111;
function r17_front_xs() = [for (i=[0:9]) (rf_span()-9*rf_strip_pitch()-rf_strip_width())/2+rf_strip_pitch()*i];
function r17_axes(take=0) =
    let(base=929-27*cos(r17_angle()),a=r17_angle())
    [[-980+take*cos(a),base-38.5+take*sin(a)],[-625,base],[-808,789],[-900,849]];
function r17_mate_y() = -575;
function r17_mate_x_left() = [-103,-67];
function r17_mate_z() = [827,910];
function r17_mate_x() = concat(r17_mate_x_left(),[for(x=r17_mate_x_left()) rf_span()-x]);

function rf_lerp(a,b,k) = a+(b-a)*k;
function rf_rot(v,a) = [v.x*cos(a)-v.y*sin(a),v.x*sin(a)+v.y*cos(a)];
function rf_cross(v) = [-v.y,v.x];
function rf_wrap(a) = ((a % 360)+360) % 360;
function rf_theta(v) = atan2(v.y,v.x);
function rf_arc(a,b,sgn) = sgn>0 ? -rf_wrap(a-b) : rf_wrap(b-a);
function rf_tangent(a,b,r,s) =
    let(d=b-a,l=norm(d),e=d/l,q=(r-s)/l,n=e*q+rf_cross(e)*sqrt(1-q*q))
    [a+n*r,b+n*s];
function rf_segments(ps,rs) =
    [for(i=[0:len(ps)-1]) let(j=(i+1)%len(ps)) rf_tangent(ps[i],ps[j],rs[i],rs[j])];
function rf_ring_points(ps,rs) = let(ts=rf_segments(ps,rs),n=len(ps))
    [for(i=[0:n-1]) let(a=rf_theta(ts[(i+n-1)%n][1]-ps[i]),b=rf_theta(ts[i][0]-ps[i]),
        arc=rf_arc(a,b,rs[i]))
     for(k=[0:48]) ps[i]+abs(rs[i])*[cos(a+arc*k/48),sin(a+arc*k/48)]];
function rf_ring_length(ps,rs) = let(ts=rf_segments(ps,rs),n=len(ps))
    sum_rf([for(i=[0:n-1])
        let(a=rf_theta(ts[(i+n-1)%n][1]-ps[i]),b=rf_theta(ts[i][0]-ps[i]))
        norm(ts[i][1]-ts[i][0])+abs(rs[i]*rf_arc(a,b,rs[i]))*PI/180]);
function sum_rf(v,i=0) = i>=len(v) ? 0 : v[i]+sum_rf(v,i+1);

module rf_box(a,b) { translate(a) cube(b-a); }
module rf_x(d,l,x,p) {
    translate([x,p.x,p.y]) rotate([0,90,0]) cylinder(d=d,h=l);
}
module rf_y(d,l,x,y,z) {
    translate([x,y,z]) rotate([-90,0,0]) cylinder(d=d,h=l);
}
module rf_z(d,l,x,y,z) {
    translate([x,y,z]) cylinder(d=d,h=l);
}
module rf_yz(x,thickness) {
    multmatrix([[0,0,1,x],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
        linear_extrude(height=thickness) children();
}
module rf_circle(p,d) { translate(p) circle(d=d); }
module rf_slot(p,d,dir=[1,0],travel=12) {
    hull() for(s=[-1,1]) rf_circle(p+s*dir*travel/2,d);
}
module rf_hex_x(d,x,p,h) { $fn=6; rf_x(d,h,x,p); }
module rf_hex_y(d,x,y,z,h) { $fn=6; rf_y(d,h,x,y,z); }

module r17_feeder_belts(take=0) {
    ps=r17_axes(take);
    centers=[ps[0],ps[1],ps[3],ps[2]];
    color("#375663") for(x=r17_front_xs()) rf_yz(x,rf_strip_width()) difference() {
        // 0.03 mm numerical clearance avoids treating chorded tangent contact as solid overlap.
        polygon(rf_ring_points(centers,[27.03,27.03,-25.53,27.03]));
        polygon(rf_ring_points(centers,[25.53,25.53,-27.03,25.53]));
    }
}
function rf_bearing_angles() = [22,0,0,45];
function rf_bearing_bolts(c,a) = [for(s=[-1,1]) c+rf_rot([s*skf_fytb20_pitch()/2,0],a)];
function rf_bearing_mount_x() = -15;
function rf_bearing_bolt_x() = -28;
function rf_bearing_bolt_length() = 30;
module rf_bearing_set(c,a) {
    translate([rf_bearing_mount_x(),c.x,c.y]) mirror([1,0,0]) skf_fytb20_unit(a);
    for(p=rf_bearing_bolts(c,a)) {
        color("#9cabb0") {
            rf_hex_x(19.6,-34.4,p,6.4);
            for(x=[-28,-10]) rf_disc(20,2,x,p,10.5);
            difference() {
                rf_hex_x(19.6,-8,p,8);
                rf_x(10.2,8.2,-8.1,p);
            }
        }
        color("#879ba2") rf_x(10,rf_bearing_bolt_length(),rf_bearing_bolt_x(),p);
    }
}
module rf_roll_bodies(take=0,zone=-1,component="all") {
    indices=zone<0?[0:3]:zone==0?[0]:[1:3];
    for(i=indices) let(c=r17_axes(take)[i]) {
        // Ø51×2 barrel and Ø47×8 end plates with positive shaft fit.
        if(component=="all" || component=="tubes") color(i==3?"#b9d1d8":"#7896a2") difference() {
            barrel=rf_barrel_length(i);
            offset=rf_barrel_left(i);
            rf_x(51,barrel,offset,c);
            rf_x(47,barrel-16,offset+8,c);
            rf_x(20,barrel+2,offset-1,c);
        }
        if(component=="all" || component=="shafts")
            color("#a2b8bf") rf_x(20,rf_non_drive_end()-rf_motor_end(i),rf_motor_end(i),c);
        if(component=="all" || component=="bearings") {
            rf_bearing_set(c,rf_bearing_angles()[i]);
            translate([rf_span(),0,0]) mirror([1,0,0]) rf_bearing_set(c,rf_bearing_angles()[i]);
        }
    }
}
function rf_cheek_outline()=[
    [-1050,828],[-1050,882],[-1010,886],[-977,885],[-966,886.5],
    [-953,890.3],[-925,893],[-912,891.7],[-890,894],[-808,904],
    [-714,915],[-601,926],[-569,925],[-569,884],[-575,883],[-575,734],[-647,734],
    [-856,734],[-1032,801]];
function rf_cross_datums()=[[-972,793.5],[-859,757],[-705,816],[-629,804]];
function rf_cross_angle(i)=i==0?-atan2(67,176):0;
function rf_cross_holes(i)=[for(y=[-18,18])
    rf_cross_datums()[i]+rf_rot([y,0],rf_cross_angle(i))];
function rf_bed_stations()=[-913,-809,-702];
function rf_bed_z(y)=892.45+(y+927)*38.5/355;
function rf_bed_holes(i)=i==0?[[-952,819],[-885,808]]:
    [[-829,894],[-789,894]];
function rf_transfer_holes()=[[-598,917],[-580,918]];
function rf_cross_interface_holes()=concat(
    [for(i=[0:3]) each rf_cross_holes(i)],
    [for(i=[0:1]) each rf_bed_holes(i)]);
function rf_motor_tabs()=[[-760,660],[-590,660],[-774,744],[-590,781]];
function rf_optical_frame_holes()=[[-715,895],[-693,895]];
function rf_encoder_frame_holes()=[[-648,851],[-602,851]];
function rf_cassette_holes()=[[-835,881],[-601,870],[-842,747],[-601,628]];
module rf_cheek_profile(motor_side=true) {
    ps=r17_axes();
    difference() {
        union() {
            polygon(rf_cheek_outline());
            if(motor_side)
                polygon([[-790,739],[-770,610],[-575,610],[-575,740]]);
        }
        for(i=[0:3]) {
            c=ps[i]; a=rf_bearing_angles()[i];
            if(i==0)
                rf_slot(c,30,[cos(r17_angle()),sin(r17_angle())],2*rf_take_range());
            else rf_circle(c,30);
            for(p=rf_bearing_bolts(c,a)) {
                if(i==0)
                    rf_slot(p,11,[cos(r17_angle()),sin(r17_angle())],2*rf_take_range());
                else rf_circle(p,11);
            }
        }
        for(p=concat(rf_cross_interface_holes(),rf_transfer_holes())) rf_circle(p,6.6);
        for(p=rf_optical_frame_holes()) rf_circle(p,6.6);
        if(!motor_side) for(p=rf_encoder_frame_holes()) rf_circle(p,6.6);
        if(motor_side) {
            rf_slot(rf_mot(),158);
            for(p=rf_motor_tabs()) rf_slot(p,9);
            for(p=rf_cassette_holes()) rf_circle(p,6.6);
        }
    }
}
module rf_cheek_plate(motor_side=true) {
    difference() {
        rf_yz(-15,5) rf_cheek_profile(motor_side);
        for(p=concat(rf_cross_interface_holes(),rf_optical_frame_holes(),rf_transfer_holes()))
            translate([-15.02,p.x,p.y]) rotate([0,90,0])
                cylinder(d1=12.30,d2=6.50,h=2.90);
    }
}
module rf_cheek_left(motor_side=true) {
    color("#506d7b") rf_cheek_plate(motor_side);
    color("#6c8691") rf_box([-40,-854,734],[-15,motor_side?-785:-596,739]);
    color("#6c8691") rf_box([-35,-1044,819],[-15,-1015,824]);
    // Receiving flanges in XZ, slope legs feed force in at two separated heights.
    color("#506d7b") for(z=[814,920]) hull() {
        rf_box([-102,z==920?-589:-607,z],[-11,z==920?-586:-598,z+6]);
        rf_box([-99,-585,z],[-13,-578,z+6]);
    }
}
module rf_mate_left() {
    color("#536e7b") difference() {
        rf_box([-114,-585,808],[-54,-575,927]);
        for(x=r17_mate_x_left(),z=r17_mate_z()) rf_y(9,12,x,-586,z);
    }
}
module rf_mate() {
    rf_mate_left();
    translate([rf_span(),0,0]) mirror([1,0,0]) rf_mate_left();
}
module rf_mate_bolts() {
    color("#aeb6ba") for(x=r17_mate_x(),z=r17_mate_z()) {
        rf_hex_y(14.8,x,-597,z,9);
        difference() {
            rf_y(18,3,x,-588,z);
            rf_y(8.4,5,x,-589,z);
        }
        rf_y(8,30,x,-588,z);
    }
}
module rf_cross_end2d(i) {
    p=rf_cross_datums()[i];
    difference() {
        translate(p) rotate(rf_cross_angle(i)) square([50,26],center=true);
        for(q=rf_cross_holes(i)) rf_circle(q,5);
    }
}
module rf_bed_end2d(i) {
    y=rf_bed_stations()[i]; z=rf_bed_z(y);
    difference() {
        hull() {
            for(q=rf_bed_holes(i)) rf_circle(q,14);
            translate([y-5,z-5]) square([10,4]);
        }
        for(q=rf_bed_holes(i)) rf_circle(q,5);
        if(i==0) {
            ps=r17_axes();
            a=r17_angle();
            rf_slot(rf_bearing_bolts(ps[0],rf_bearing_angles()[0])[1],
                    22.5,[cos(a),sin(a)],2*rf_take_range());
            rf_circle(ps[3],23);
            rf_circle(rf_bearing_bolts(ps[3],45)[0],22.5);
        }
    }
}
module rf_cross_caps() {
    color("#7894a0") for(i=[0:3]) {
        rf_yz(-10,8) rf_cross_end2d(i);
        rf_yz(rf_span()+2,8) rf_cross_end2d(i);
    }
    color("#7894a0") for(i=[0:1]) {
        rf_yz(-10,8) rf_bed_end2d(i);
        rf_yz(rf_span()+2,8) rf_bed_end2d(i);
    }
}
module rf_m6_in_flange(q) {
    // Bossard BN 2100 3808877. Countersink avoids the outer cassette.
    color("#aababe") {
        translate([-14.98,q.x,q.y]) rotate([0,90,0])
            cylinder(d1=12.16,d2=6,h=3.08);
        rf_x(6,1.90,-11.90,q);
        rf_x(4.85,8,-10,q);
        rf_x(6,3,-2,q);
    }
}
module rf_cross_fasteners(points=rf_cross_interface_holes()) {
    for(q=points) {
        rf_m6_in_flange(q);
        translate([rf_span(),0,0]) mirror([1,0,0]) rf_m6_in_flange(q);
    }
}
module rf_crossmembers() {
    for(i=[0:3]) let(p=rf_cross_datums()[i]) color("#698591")
        translate([0,p.x,p.y]) rotate([rf_cross_angle(i),0,0]) difference() {
            rf_box([-2,-12,-12],[rf_span()+2,12,12]);
            rf_box([-3,-10,-10],[rf_span()+3,10,10]);
        }
    rf_cross_caps();
    for(y=rf_bed_stations()) color("#698a95") difference() {
        translate([-2,y,rf_bed_z(y)]) rotate([r17_angle(),0,0])
            rf_box([0,y==-702?-8:-5,-4],[rf_span()+4,y==-702?8:5,0]);
        if(y==-702)
            rf_z(6,16,rf_span()/2,-700,909);
    }
    rf_cross_fasteners();
}
module rf_structure() {
    rf_cheek_left();
    translate([rf_span(),0,0]) mirror([1,0,0]) rf_cheek_left(false);
    rf_mate();
    rf_mate_bolts();
    rf_crossmembers();
    // Low-friction longitudinal support strips under each working belt pass.
    color("#a0b7bc") for(x=r17_front_xs()) {
        translate([x+3,-927,892.45]) rotate([r17_angle(),0,0]) cube([rf_strip_width()-6,274,2.2]);
    }
}
function rf_mot(drive_t=0) = [-675+drive_t,710];
function rf_b14(c) = [for(a=[45:90:315]) c+[50*cos(a),50*sin(a)]];
module rf_disc(d,l,x,c,shaft) {
    difference() {
        rf_x(d,l,x,c);
        rf_x(shaft,l+2,x-1,c);
    }
}
module rf_motor_face_2d() {
    c=rf_mot();
    difference() {
        hull() {
            rf_circle(c,121);
            for(p=rf_motor_tabs()) rf_circle(p,24);
        }
        rf_circle(c,80);
        for(p=rf_b14(c)) rf_circle(p,6.6);
        for(p=rf_motor_tabs()) rf_circle(p,9);
    }
}
module rf_motor_plate(t=0) {
    translate([0,t,0]) rf_yz(-59,10) rf_motor_face_2d();
}
module rf_motor_spacers(t=0) {
    color("#637e8a") for(p=rf_motor_tabs())
        rf_disc(20,34,-49,p+[t,0],8.5);
}
module rf_motor_adapter(t=0) {
    color("#52707f") rf_motor_plate(t);
    rf_motor_spacers(t);
    color("#aababe") for(p=rf_motor_tabs()) {
        q=p+[t,0];
        rf_hex_x(14.8,-66,q,7);
        rf_x(8,55,-59,q);
        rf_hex_x(14.8,-10,q,6);
    }
}
module rf_drive(drive_t=0) {
    d=r17_axes()[2]; c=rf_mot(drive_t);
    rf_motor_adapter(drive_t);
    // BESEL 2SIEK 80-8B2, IM B14/2. Shell points into the machine as in Girbau.
    color("#2e596d") {
        difference() {
            rf_x(120,12,-49,c);
            for(p=rf_b14(c)) rf_x(5,13,-50,p);
        }
        rf_x(150,266,-37,c);
        rf_box([35,c.x-35,c.y-119],[106,c.x+35,c.y-48]);
    }
    color("#afbdc2") {
        rf_x(79.98,3,-52,c);
        rf_x(19,40,-89,c);
    }
    color("#88a6b0") {
        rf_disc(150,28,-86,d,20);
        rf_disc(50,28,-86,c,19);
    }
    color("#50616c") rf_yz(-84,24) difference() {
        polygon(rf_ring_points([d,c],[77.63,27.63]));
        polygon(rf_ring_points([d,c],[75.03,25.03]));
    }
}
module rf_drive_lid() {
    d=r17_axes()[2]; c=rf_mot();
    // Guard envelope only, until fastening and tool access are designed.
    color("#d66d35") rf_yz(-93,33) difference() {
        hull(){rf_circle(d,169);rf_slot(c,71);}
        hull(){rf_circle(d,165);rf_slot(c,67);}
    }
    color("#d66d35") rf_yz(-95,2)
        hull(){rf_circle(d,169);rf_slot(c,71);}
}
module rf_transfer_end2d() {
    difference() {
        hull() {
            for(p=rf_transfer_holes()) rf_circle(p,14);
            translate([-592,922]) square([4,5.3]);
        }
        for(p=rf_transfer_holes()) rf_circle(p,5);
        rf_circle(rf_bearing_bolts(r17_axes()[1],0)[1],22.5);
    }
}
module rf_transfer_mount() {
    color("#5f7c87") {
        rf_box([-2,-592,918],[rf_span()+2,-588,927.3]);
        for(x=[-10,rf_span()+2]) rf_yz(x,8) rf_transfer_end2d();
    }
    rf_cross_fasteners(rf_transfer_holes());
}
module rf_transfer() {
    // Fingers run in the 9 mm gaps; solid plate starts after the bearing face of the rear roll.
    color("#bdc8c8") {
        for(i=[0:8]) let(x=r17_front_xs()[i]+rf_strip_width())
            rf_box([x+3,-629,927.9],[x+rf_strip_pitch()-rf_strip_width()-3,-595,928.8]);
        rf_box([0,-595,927.3],[rf_span(),-571,928.8]);
    }
    rf_transfer_mount();
}
module rf_nose_guard() {
    // Lower guard; exposed top placed by operator. Distances require verification of complete machine.
    color("#e38142") rf_yz(3,rf_span()-6) difference() {
        polygon([[-1027,878],[-1020,878],[-1020,834],[-1004,809],[-937,810],[-937,805],[-1008,804],[-1027,830]]);
        for(y=[-1010,-960]) rf_circle([y,813],4.5);
    }
}
module rf_optical_end2d() {
    difference() {
        translate([-722,886]) square([42,122]);
        for(p=rf_optical_frame_holes()) rf_circle(p,5);
    }
}
module rf_optical_frame_plates() {
    for(x=[-10,rf_span()+2]) rf_yz(x,8) rf_optical_end2d();
}
module rf_optical_head_plates() {
    x=rf_span()/2;
    for(s=[0,1]) {
        z=s?960:915;
        color("#6f8998") difference() {
            rf_box([x+5.4,-721,s?z+6:z-23],[x+8.4,-681,s?z+33:z-6]);
            for(y=[-717.2,-691.8]) rf_x(3.4,5,x+4.4,[y,s?z+11:z-11]);
        }
    }
}
module rf_sensor_mount() {
    // Through-beam in the central gap. Interchangeable lower/upper plate mounts, 2×M3 P25.4.
    x=rf_span()/2;
    for(s=[0,1]) {
        z=s?960:915;
        yz=[-700,z];
        color("#274350") difference() {
            rf_box([x-5.4,-720,s?z:z-20],[x+5.4,-689,s?z+20:z]);
            for(y=[-717.2,-691.8]) rf_x(2.5,12,x-6,[y,s?z+11:z-11]);
        }
        color("#c74b37") rf_z(5.5,1,x,yz.x,s?z-1:z);
    }
    rf_optical_head_plates();
    color("#6f8998") {
        rf_box([-2,-690,889],[rf_span()+2,-681,892]);
        rf_box([-2,-690,993],[rf_span()+2,-681,1008]);
        rf_optical_frame_plates();
    }
    rf_cross_fasteners(rf_optical_frame_holes());
}
function rf_enc_bolts(c)=[for(a=[0:120:240]) c+[15*cos(a),15*sin(a)]];
function rf_enc_shift() = 12;
module rf_encoder_plate() {
    x=rf_span(); c=r17_axes()[1];
    rf_yz(x+70+rf_enc_shift(),4) difference() {
        hull() {
            rf_circle(c,44);
            for(p=rf_encoder_frame_holes()) rf_circle(p,15);
        }
        rf_circle(c,20.2);
        for(p=rf_enc_bolts(c)) rf_circle(p,3.4);
    }
}
module rf_encoder() {
    c=r17_axes()[1]; x=rf_span()+rf_enc_shift();
    color("#6d8996") {
        rf_encoder_plate();
        rf_encoder_stands();
    }
    color("#264350") difference() {
        rf_x(40,39,x+74,c);
        for(p=rf_enc_bolts(c)) rf_x(2.5,8,x+73,p);
    }
    color("#9caeb3") {
        rf_x(6,9,x+44,c);
        rf_x(6,15,x+59,c);
        rf_disc(15,22,x+45,c,6.05);
    }
}
module rf_encoder_stands() {
    for(p=rf_encoder_frame_holes()) rf_disc(14,55+rf_enc_shift(),rf_span()+15,p,6.6);
}
module r17_feeder(take=0,mode="all",drive_t=0) {
    assert(abs(take)<=rf_take_range());
    assert(abs(drive_t)<=6);
    if(mode=="all" || mode=="belts") r17_feeder_belts(take);
    if(mode=="all" || mode=="rolls") rf_roll_bodies(take);
    if(mode=="rolls-A") rf_roll_bodies(take,0);
    if(mode=="rolls-BCD") rf_roll_bodies(take,1);
    if(mode=="roll-tubes") rf_roll_bodies(take,-1,"tubes");
    if(mode=="roll-bearings") rf_roll_bodies(take,-1,"bearings");
    if(mode=="all" || mode=="structure") rf_structure();
    if(mode=="mate" || mode=="mount") rf_mate();
    if(mode=="all" || mode=="drive") rf_drive(drive_t);
    if(mode=="all" || mode=="transfer") rf_transfer();
    if(mode=="all" || mode=="sensors") {rf_sensor_mount();rf_encoder();}
    if(mode=="guards") rf_nose_guard();
    if(mode=="guard-envelope") rf_drive_lid();
    if(mode=="cheek2d") rf_cheek_profile();
    if(mode=="cheek-return2d") rf_cheek_profile(false);
    if(mode=="cheek-left") rf_cheek_plate();
    if(mode=="cheek-right") translate([rf_span(),0,0]) mirror([1,0,0]) rf_cheek_plate(false);
    if(mode=="cross-caps") rf_cross_caps();
    if(mode=="crossmembers") rf_crossmembers();
    if(mode=="cross-fasteners") rf_cross_fasteners(
        concat(rf_cross_interface_holes(),rf_optical_frame_holes(),rf_transfer_holes()));
    if(mode=="cross-front2d") translate(-rf_cross_datums()[0]) rf_cross_end2d(0);
    if(mode=="cross-rear2d") translate(-rf_cross_datums()[1]) rf_cross_end2d(1);
    if(mode=="bed-front2d") rf_bed_end2d(0);
    if(mode=="bed-back2d") rf_bed_end2d(1);
    if(mode=="optic-end2d") rf_optical_end2d();
    if(mode=="transfer-end2d") rf_transfer_end2d();
    if(mode=="transfer-mount") rf_transfer_mount();
    if(mode=="motor-plate") rf_motor_plate(drive_t);
    if(mode=="motor-spacers") rf_motor_spacers(drive_t);
    if(mode=="encoder-plate") rf_encoder_plate();
    if(mode=="encoder-stands") rf_encoder_stands();
    if(mode=="optical-frame") rf_optical_frame_plates();
    if(mode=="optical-head-plates") rf_optical_head_plates();
    if(mode=="flange2d") difference() {
        translate([-114,808]) square([60,119]);
        for(x=r17_mate_x_left(),z=r17_mate_z()) rf_circle([x,z],9);
    }
    if(mode=="motor2d") rf_motor_face_2d();
}
r17_feeder(take,mode,drive_t);
