// R39-C | loaded former envelope. Flat nominal stack height h. Free downstream ends.
function portal_lift()=60;
function former_bottom(y)=let(u=max(0,min(1,(y-local_y(-358))/(local_y(-100)-local_y(-358))))) 30.4+layer+5*(1-u*u*(3-2*u));
function former_rails_y() = [local_y(-437),local_y(-367)];
function former_belt_y() = local_y(-402);
function former_belt_radius() = 100/(2*PI);

module former_foot_profile() {
    difference() {
        square([52,104]);
        for(x=[13,39],y=[9,95]) disk([x,y],9);
    }
}
module former_moving_profile() {
    difference() {
        square([96,142]);
        for(x=[28,68],y=[9.5,62.5,79.5,132.5]) disk([x,y],6.6);
    }
}
module former_gusset_profile() {
    r=former_belt_radius();
    difference() {
        polygon([[-36,-portal_lift()],[36,-portal_lift()],[36,0],[51,24],[-51,24],[-36,0]]);
        for(j=[-1,1]) translate([j*r-7,5]) square([14,18]);
    }
}
module former_motor_profile() {
    difference() {
        square([80,80]);
        disk([40,40],38.5);
        for(x=[16.43,63.57],y=[16.43,63.57]) disk([x,y],5.5);
        for(x=[8,72],y=[8,72]) disk([x,y],6.6);
    }
}
module former_bearing_profile() {
    difference() {
        square([54,54]);
        disk([27,27],28);
        for(x=[7,47],y=[7,47]) disk([x,y],5.5);
    }
}
module former_motor_saddle_profile() {
    difference() {
        square([80,80]);
        disk([40,40],28);
        for(x=[20,60],y=[20,60]) disk([x,y],5.5);
        for(x=[8,72],y=[8,72]) disk([x,y],6.6);
    }
}
module former_idler_profile() {
    difference() {
        square([68,46]);
        hull() for(x=[29,41]) disk([x,23],8.5);
        for(x=[8,60],y=[8,38]) disk([x,y],5.5);
    }
}
module former_crosshead() {
    yc=former_belt_y();
    color("#496773") mirror_pair() {
        translate([60,yc-52,0]) profile_xy(-59-portal_lift(),6) former_foot_profile();
        difference() {
            box([66,yc-22,-53-portal_lift()],[106,yc+22,142]);
            box([69,yc-19,-54-portal_lift()],[103,yc+19,143]);
        }
    }
    color("#496773") difference() {
        rhs_x(66,yc-50,142,1268,100,60,4);
        bore_z(475,yc,141,30,62);
        for(x=[455,495],y=[yc-20,yc+20]) bore_z(x,y,141,4.2,62);
        for(y=former_rails_y(),x=[519:60:879]) bore_z(x,y,141,4.2,6);
        for(x=[898,950],y=[yc-15,yc+15]) bore_z(x,y,141,4.2,6);
    }
    color("#547789") for(y=former_rails_y()) difference() {
        box([505,y-10,124.5],[909,y+10,142]);
        for(x=[519:60:879]) bore_z(x,y,124,9.5,10);
        for(x=[519:60:879]) bore_z(x,y,124,6,19);
    }
}
module former_bearings_and_motor() {
    yc=former_belt_y();
    r=former_belt_radius();
    color("#6a8a90") translate([448,yc-27,0]) profile_xy(134,8) former_bearing_profile();
    color("#6a8a90") translate([435,yc-40,0]) profile_xy(202,8) former_motor_saddle_profile();
    color("#879eac") for(z=[134,202]) {
        color("#879eac") translate([475,yc,z]) linear_extrude(8)
            difference() {circle(d=28);circle(d=12);}
    }
    color("#879eac") bore_z(475,yc,85,12,136);
    color("#78959b") for(dx=[-32,32],dy=[-32,32]) translate([475+dx,yc+dy,0])
        profile_xy(210,24) difference() {circle(d=10);circle(d=6.2);}
    color("#6a8a90") translate([435,yc-40,0]) profile_xy(234,6) former_motor_profile();
    color("#657b83") difference() {
        box([446.5,yc-28.5,240],[503.5,yc+28.5,297]);
        for(dx=[-23.57,23.57],dy=[-23.57,23.57]) bore_z(475+dx,yc+dy,239,5,21);
    }
    color("#879eac") bore_z(475,yc,223,8,17);
    color("#879eac") difference() {
        bore_z(475,yc,211,20,23);
        bore_z(475,yc,210.9,12.05,11.1);
        bore_z(475,yc,222,8.05,12.1);
    }
    color("#6a8a90") translate([890,yc-23,0]) profile_xy(134,8) former_idler_profile();
    color("#879eac") bore_z(925,yc,85,8,49);
    color("#6a8a90") for(x=[475,925])
        translate([x,yc,0]) profile_xy(87,17)
            difference() {circle(r=r-0.8);circle(d=x==475?12:8);}
    color("#89a0a5") for(x=[475,925],z=[86,104])
        translate([x,yc,0]) profile_xy(z,1)
            difference() {circle(d=35);circle(d=x==475?12:8);}
    color("#333d43") profile_xy(88,15) difference() {
        hull() for(x=[475,925]) disk([x,yc],2*r+2.6);
        hull() for(x=[475,925]) disk([x,yc],2*r-1.6);
    }
}
module former_block() {
    difference() {
        union() {
            box([-38.75,-19,0],[38.75,19,24]);
            box([-38.75,-31.5,0],[38.75,31.5,8]);
        }
        box([-39,-10.03,12.5],[39,10.03,25]);
        for(x=[-20,20],y=[-26.5,26.5]) bore_z(x,y,-1,5,10);
    }
}
module former_flat() {
    difference() {
        square([40,local_y(1798)-local_y(-467)]);
        for(y=[local_y(-427),local_y(-375)]) disk([20,y-local_y(-467)],6.6);
    }
}
module former_tube(x) {
    start=local_y(-467);
    finish=local_y(1798);
    pts=concat([start], [for(i=[0:43]) local_y(-358+i*6)], [finish]);
    color("#333d4e") difference() {
        extrude_yz(x,40) polygon(concat([for(y=pts)[y,former_bottom(y)]],
            [for(i=[len(pts)-1:-1:0]) [pts[i],former_bottom(pts[i])+4]]));
        for(y=[local_y(-427),local_y(-375)]) {
            bore_z(x+20,y,former_bottom(y)-1,6.6,6);
            translate([x+20,y,former_bottom(y)-.02]) cylinder(d1=11.94,d2=6.6,h=2.67);
        }
    }
    // 3.5 mm steel and 0.5 mm facing envelope, flush fixings. Seat, hole strength and surface finish are provisional.
    color("#a5bdc6") for(y=[local_y(-427),local_y(-375)]) {
        translate([x+20,y,former_bottom(y)+.10]) cylinder(d1=11.5,d2=6,h=2.75);
        bore_z(x+20,y,former_bottom(y)+2.85,6,13.25);
    }
}
module former_holder(x,branch) {
    xc=x+20;
    yc=former_belt_y();
    yclamp=[local_y(-427),local_y(-375)];
    color("#698895") for(y=former_rails_y()) translate([xc,y,112]) former_block();
    color("#78999a") difference() {
        translate([xc-48,yc-71,0]) profile_xy(105,7) former_moving_profile();
        for(dx=[-20,20],dy=[-61.5,-8.5,8.5,61.5])
            translate([xc+dx,yc+dy,104.99]) cylinder(d1=11.8,d2=6.6,h=2.6);
    }
    color("#78999a") for(side=[-1,1]) {
        xa=xc+(side<0?-27:21);
        extrude_yz(xa,6) translate([yc,81]) former_gusset_profile();
    }
    color("#78999a") translate([0,0,-portal_lift()]) difference() {
        extrude_yz(xc-27,54) polygon([
            [yc-36,former_bottom(yc-36)+4],[yc+36,former_bottom(yc+36)+4],
            [yc+36,81],[yc-36,81]]);
        for(y=yclamp) bore_z(xc,y,former_bottom(y)+3,6.1,17);
    }
    yb=yc+branch*former_belt_radius();
    color("#78999a") for(i=[-1,1]) {
        y=yb+i*4.1;
        difference() {
            box([xc-20,y-2.8,82],[xc+20,y+2.8,i<0?105:102.3]);
            for(dx=[-14,14]) bore_y(xc+dx,y-3,85,4.2,6);
        }
    }
    color("#879eac") for(dx=[-14,14]) bore_y(xc+dx,yb-7.5,85,4.1,15);
}
module template_proxy(w) {
    // Keep the historical export name. Includes both formers and their pinned frame interface.
    on_deck() translate([0,0,portal_lift()]) {
        former_crosshead();
        former_bearings_and_motor();
        x=lf_wing_innerfold(w);
        translate([0,0,-portal_lift()]) mirror_pair() former_tube(x);
        former_holder(x,-1);
        translate([1400,0,0]) mirror([1,0,0]) former_holder(x,1);
    }
}
