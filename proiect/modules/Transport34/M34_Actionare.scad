// NMRV040 input layout and ROTEX 24 assembly. Coordinates in mm.
include <M34_cote.scad>
part="all";
$fn=64;

module across(x,t) {
    multmatrix([[0,0,1,x],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
        linear_extrude(height=t) children();
}
module rod(x,l,q,d) { across(x,l) translate(q) circle(d=d); }
module disk(q,d) { translate(q) circle(d=d); }
module hole_ring(x,l,q,od,id) {
    across(x,l) difference() { disk(q,od); disk(q,id); }
}
module box(x,y,z,a,b,c) { translate([x,y,z]) cube([a,b,c]); }
module rod_y(x,y,z,d,t) { translate([x,y,z]) rotate([-90,0,0]) cylinder(d=d,h=t); }
module side_holes(y,z,d,t) {
    for (x=[350,412]) rod_y(x,y,m34_axis.y+z,d,t);
}
module gear_plate() {
    difference() {
        translate(m34_axis-[49,46]) square([101,92]);
        disk(m34_axis,62);
        for(q=m34_gear) disk(q,6.6);
    }
}
module wall_plate() {
    difference() {
        translate(m34_axis-[54,54]) square([108,108]);
        // A continuous rim surrounds the exterior-fitted ASAHI KFL005.
        hull() for(y=[-27.5,27.5],z=[-45,45]) disk(m34_axis+[y,z],8);
        for(q=m34_wall) disk(q,9);
    }
}
module console() {
    color("#809096") across(318,10) gear_plate();
    color("#809096") across(434,10) wall_plate();
    color("#617e83") for (j=[-1,1])
        difference() {
            yy=m34_axis.x+j*46-3;
            box(328,yy,m34_axis.y-26,106,6,52);
            for(z=[-20,20]) side_holes(yy-.05,z,4.2,6.1);
        }
    color("#9da4aa") for(q=m34_wall) {
        // R36 M8x25. X434..444 bracket + 444..449 cheek + washer + nut.
        // Nominal thread envelope only. Clear the side rib with a socket head.
        difference() {
            rod(426,8,q,13);
            across(425.9,4.1) translate(q) circle(d=6/cos(30),$fn=6);
        }
        rod(434,25,q,8);
        hole_ring(449,1.6,q,16,8.4);
        across(450.6,6.8) difference() {
            translate(q) circle(d=13/cos(30),$fn=6);
            disk(q,8);
        }
    }
}
module gearbox() {
    // Envelope from Motovario 040 drawing. The output face and fastener centres
    // are datums. Vendor detail for fins, terminals and motor fan is omitted.
    color("#4c7f91") difference() {
        box(240,m34_axis.x-50,m34_axis.y-50,78,101,100);
        rod(239,80,m34_axis,18.05);
        for(q=m34_gear) rod(309.9,8.2,q,5.1);
    }
    color("#4c7f91") translate([279,m34_axis.x-50,m34_axis.y+27])
        rotate([90,0,0]) cylinder(d=105,h=20);
    color("#678690") translate([279,m34_axis.x-70,m34_axis.y+27])
        rotate([90,0,0]) cylinder(d=121,h=144);
    color("#829da6") box(247,m34_axis.x-188,m34_axis.y+87.5,64,70,23);
    color("#a4b1b8") for(q=m34_gear) {
        rod(310,8,q,5);
        rod(318,10,q,6);
        across(328,4) translate(q) circle(d=9.8,$fn=6);
    }
}
module connection() {
    color("#929da7") rod(241,121,m34_axis,18);
    color("#8a9ba8") hole_ring(334,30,m34_axis,55,18);
    color("#8c788b") hole_ring(364,18,m34_axis,55,28);
    color("#8a9ba8") hole_ring(382,30,m34_axis,55,25);
}
module guard() {
    color("#849ba5") for(s=[-1,1]) {
        z=m34_axis.y+(s==1?42:-44);
        box(333,m34_axis.x-52,z,89,104,2);
        for(j=[-1,1]) difference() {
            yy=m34_axis.x+(j==1?50:-52);
            zz=m34_axis.y+(s==1?0.25:-42);
            box(333,yy,zz,89,2,41.75);
            side_holes(yy-.05,s*20,5.5,2.1);
        }
    }
}
if(part=="all" || part=="console") console();
if(part=="all" || part=="motor") gearbox();
if(part=="all" || part=="coupling") connection();
if(part=="all" || part=="guard") guard();
if(part=="dxf-gear") translate(-m34_axis+[49,46]) gear_plate();
if(part=="dxf-wall") translate(-m34_axis+[54,54]) wall_plate();
if(part=="dxf-web") difference() {
    square([106,52]);
    for(x=[22,84],z=[6,46]) disk([x,z],4.2);
}
if(part=="dxf-guard-flat") square([89,104]);
if(part=="dxf-guard-side") difference() {
    square([89,41.75]);
    for(x=[17,79]) disk([x,19.75],5.5);
}
