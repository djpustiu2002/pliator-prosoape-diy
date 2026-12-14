// HIWIN MGN15R and MGN15H, catalogue GW-12-1-EN-2501-K, pp. 135/137.
// u = rail travel, v = transverse width, n = height above the rail seat.
// The mounting interfaces and envelopes are dimensioned from the catalogue.
// The rail race and the block channel are simplified external sections.

function mgn15_rail_length()=150;
function mgn15_block_length()=58.8;
function mgn15_pitch()=40;
function mgn15_rail_holes()=[-60,-20,20,60];

module mgn15_rail_profile() {
    polygon([
        [-7.2,0],[7.2,0],[7.5,0.3],[7.5,4.2],[6.8,5.1],
        [7.5,6.0],[7.5,9.7],[7.2,10],[-7.2,10],[-7.5,9.7],
        [-7.5,6.0],[-6.8,5.1],[-7.5,4.2],[-7.5,0.3]
    ]);
}

module mgn15_rail() {
    length=mgn15_rail_length();
    color("#87939c") difference() {
        translate([-length/2,0,0])
            multmatrix([[0,0,1,0],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
                linear_extrude(length) mgn15_rail_profile();
        for(u=mgn15_rail_holes()) translate([u,0,0]) {
            translate([0,0,-0.1]) cylinder(d=3.5,h=10.2,$fn=32);
            translate([0,0,5.5]) cylinder(d=6,h=4.6,$fn=48);
        }
    }
}

module mgn15_block_blank(length,start) {
    translate([start,-16,4]) cube([length,32,12]);
}

module mgn15_block(s) {
    length=mgn15_block_length();
    body=43.4;
    seal=(length-body)/2;
    translate([s,0,0]) {
        difference() {
            union() {
                color("#a4afb2") mgn15_block_blank(body,-body/2);
                color("#343c41") {
                    mgn15_block_blank(seal,-length/2);
                    mgn15_block_blank(seal,body/2);
                }
            }
            // Clearance channel for the rail, below the mounting platform.
            translate([-length/2-0.1,-7.55,3.9])
                cube([length+0.2,15.1,6.2]);
            for(u=[-12.5,12.5],v=[-12.5,12.5])
                translate([u,v,12]) cylinder(d=2.5,h=4.1,$fn=32);
        }
    }
}

module mgn15_fixings(s) {
    // M3x10 rail screws seat at n=5.5 after the counterbore.
    // M3x8 block screws cross the 5-mm moving plate and engage 3 mm.
    color("#46545e") {
        for(u=mgn15_rail_holes()) translate([u,0,0]) {
            translate([0,0,-4.5]) cylinder(d=2.45,h=10,$fn=24);
            translate([0,0,5.5]) cylinder(d=5.5,h=3,$fn=32);
        }
        for(u=[-12.5,12.5],v=[-12.5,12.5]) translate([s+u,v,0]) {
            translate([0,0,13]) cylinder(d=2.45,h=8,$fn=24);
            translate([0,0,21]) cylinder(d=5.5,h=3,$fn=32);
        }
    }
}

module mgn15_pair_on_side(point, angle, block_offset) {
    translate([440,point.x,point.y])
        multmatrix([[0,0,1,0],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
            rotate([0,0,angle]) {
                mgn15_rail();
                mgn15_block(block_offset);
                mgn15_fixings(block_offset);
            }
}
