// Local installation datum, mm. X runs along the oscillating shaft.
part = "all";
angle = 0;
anchor_offset = 0;
$fn = 72;

p = [0,200];
a = [80,469+anchor_offset];
q = p + 80*[cos(angle),sin(angle)];
u = (q-a)/norm(q-a);
v = [-u.y,u.x];

module yz(x,t) {
    multmatrix([[0,0,1,x],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
        linear_extrude(height=t) children();
}
module disk(q,d) { translate(q) circle(d=d); }
module rod(x,l,q,d) { yz(x,l) disk(q,d); }
module ring(x,l,q,od,id) {
    yz(x,l) difference() { disk(q,od); disk(q,id); }
}
module block(x,y,z,dx,dy,dz) { translate([x,y,z]) cube([dx,dy,dz]); }
module axial(s) {
    multmatrix([[1,0,0,0],[0,v.x,u.x,a.x],[0,v.y,u.y,a.y],[0,0,0,1]]) children();
}
module cheek_profile(theta=0) {
    end = p+80*[cos(theta),sin(theta)];
    difference() {
        hull() { disk(p,47); disk(end,30); }
        disk(p,25);
        disk(end,10.2);
    }
}
module wall_profile() {
    difference() {
        translate([-62,133]) square([194,386]);
        disk(p,32);
        for(o=[[-36,0],[36,0]]) disk(p+o,8.5);
        for(y=[53,107],z=[459,497])
            hull() for(dz=[-9,9]) disk([y,z+dz],8.5);
        for(y=[-53,122],z=[150,301,506]) disk([y,z],8.5);
    }
}
module rear_lug_profile() {
    difference() {
        hull() {
            disk([80,469],26);
            translate([61,486]) square([38,7]);
        }
        disk([80,469],12.2);
    }
}
module mount() {
    color("#58777c") yz(42,5) wall_profile();
    color("#58777c") for(y=[-53,122]) {
        difference() {
            block(47,y-7,133,30,14,386);
            for(z=[150,301,506]) rod(46,32,[y,z],8.5);
        }
    }
    color("#78929b") union() {
        translate([0,0,anchor_offset]) yz(-9,18) rear_lug_profile();
        block(-9,61,493+anchor_offset,41,38,11);
        difference() {
            block(32,44,447+anchor_offset,10,72,62);
            for(y=[53,107],z=[459,497]) rod(31,12,[y,z+anchor_offset],8.5);
        }
    }
    color("#a4aeb5") for(y=[53,107],z=[459,497])
        rod(31,25,[y,z+anchor_offset],8);
}
module crank() {
    color("#be8656") for(x=[-19,12])
        yz(x,7) cheek_profile(angle);
    color("#be8656") ring(-12,24,p,46,25);
    color("#b6afb0") for(x=[-12,5.5]) ring(x,6.5,q,14,10);
    color("#9b9ba9") rod(-23,46,q,10);
}
module moving_cylinder() {
    color("#5f91a2") axial()
        block(-22.5,-22.5,28,45,45,143);
    color("#6d8795") union() {
        axial() block(-22.5,-22.5,23,45,45,5);
        for(x=[-18.5,9.5]) difference() {
            yz(x,9) difference() {
                hull() { disk(a,24); disk(a+u*23,10); }
                disk(a,12.2);
            }
            axial() block(-23,-24,23,46,48,8);
        }
    }
    color("#aab5c2") rod(-23,46,a,12);
    color("#c1c9d0") axial() translate([0,0,171])
        cylinder(d=12,h=norm(q-a)-171-22);
    // F-M10X125U catalogue envelope, ball bore H9, span of inner ring 11.
    color("#bec3c9") ring(-5.5,11,q,20,10);
    color("#8f7d96") difference() {
        union() {
            rod(-8.5,17,q,26);
            axial() translate([0,0,norm(q-a)-43]) cylinder(d=14,h=32.8);
        }
        rod(-8.6,17.2,q,20);
        axial() translate([0,0,norm(q-a)-43.01]) cylinder(d=12.1,h=21.2);
    }
}

if(part=="all" || part=="wall") mount();
if(part=="all" || part=="shaft") {
    color("#a6abb6") rod(-30,108,p,25);
    color("#747f91") ring(48,15,p,52,25);
    color("#8d9496") difference() {
        yz(47,20) difference() {
            hull() { disk(p,65); for(j=[-36,36]) disk(p+[j,0],17); }
            disk(p,43);
            for(j=[-36,36]) disk(p+[j,0],8.5);
        }
        rod(47,16,p,52);
    }
    color("#a3abb0") for(j=[-36,36]) rod(39,30,p+[j,0],8);
}
if(part=="all" || part=="crank") crank();
if(part=="all" || part=="cylinder") moving_cylinder();
if(part=="dxf-wall") wall_profile();
if(part=="dxf-crank") translate(-p) cheek_profile(0);
if(part=="dxf-lug") translate([-80,-469]) rear_lug_profile();
