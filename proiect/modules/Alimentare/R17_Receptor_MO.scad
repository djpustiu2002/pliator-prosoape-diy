// Stage 1. Structural mating receiver for the detachable R17 feeder.
// X is transverse, Y is travel. Nominal mounting face is Y=-575. Dimensions in mm.
component="all";
$fn=48;

function r17_mo_face()=-575;
function r17_mo_span()=1400;
function r17_mo_bolts()=[for (x=[-103,-67],z=[827,910]) [x,z]];
function r17_receiver_foot()=[for (x=[-101,-69],y=[-534,-492]) [x,y]];
function r17_receiver_rib_points()=[
    [-562,758],[-475,758],[-475,775],[-532,923],[-562,923]
];

module r17_wall_x(d,points) {
    multmatrix([[0,0,1,0],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
      linear_extrude(height=d) polygon(points);
}
module r17_receiver_front_2d(d=9) {
    difference() {
        polygon([[-115,795],[-55,795],[-55,920],[-62,932],[-108,932],[-115,920]]);
        for(p=r17_mo_bolts()) translate(p) circle(d=d);
    }
}
module r17_receiver_foot_2d() {
    difference() {
        polygon([[-115,-562],[-55,-562],[-55,-475],[-115,-475]]);
        for(p=r17_receiver_foot()) translate(p) circle(d=11);
    }
}
module r17_receiver_seat_2d() {
    difference() {
        translate([-125,-550]) square([80,75]);
        for(p=r17_receiver_foot()) translate(p) circle(d=8.5);
    }
}
module r17_receiver_ribs() {
    for(x=[-115,-60]) translate([x,0,0]) r17_wall_x(5,r17_receiver_rib_points());
}
module r17_receiver_left_xyz() {
    // Extrusion direction for the YZ assembly is +Y into the machine.
    color("#537487") multmatrix([[1,0,0,0],[0,0,1,-575],[0,1,0,0],[0,0,0,1]])
        linear_extrude(height=5) r17_receiver_front_2d();
    color("#79939e") multmatrix([[1,0,0,0],[0,0,1,-570],[0,1,0,0],[0,0,0,1]])
        linear_extrude(height=8) r17_receiver_front_2d(6.8);
    color("#526d7d") r17_receiver_ribs();
    color("#526d7d") translate([0,0,750]) linear_extrude(height=8) r17_receiver_foot_2d();
}
module r17_front_receivers() {
    r17_receiver_left_xyz();
    translate([r17_mo_span(),0,0]) mirror([1,0,0]) r17_receiver_left_xyz();
}
module r17_seats() {
    color("#739393") for(s=[0,1])
        translate([s*r17_mo_span(),0,738]) mirror([s,0,0])
            linear_extrude(height=12) r17_receiver_seat_2d();
}

if(component=="PL-R01") translate([85,-795]) r17_receiver_front_2d();
else if(component=="PL-R02") translate([85,-795]) r17_receiver_front_2d(6.8);
else if(component=="PL-R03") translate([85,520]) r17_receiver_foot_2d();
else if(component=="PL-R04") translate([562,-758]) polygon(r17_receiver_rib_points());
else if(component=="PL-R05") translate([85,520]) r17_receiver_seat_2d();
else if(component=="seats") r17_seats();
else r17_front_receivers();
