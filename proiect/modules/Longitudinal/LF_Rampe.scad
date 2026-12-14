// R36. Continuous powered shoulder, on-deck Y/Z. Negative radius = backbend.
function ramp_axes(t=0)=[[0,0],[local_y(-340),111.5],[local_y(1878)+t,111.5],[local_y(-320),78.3]];
function ramp_radius(h)=[29+h,15+h,15+h,-15-(1.4-h)];
function ramp_contour(t,h)=let(c=ramp_axes(t),r=ramp_radius(h),
    p=[for(i=[0:3]) tangent_pair(c[i],c[(i+1)%4],r[i],r[(i+1)%4])])
    [for(i=[0:3]) let(a=p[(i+3)%4][1]-c[i],b=p[i][0]-c[i],
        u=atan2(a.y,a.x),v=atan2(b.y,b.x),s=i==3?wrap360(v-u):-wrap360(u-v))
        for(k=[0:54]) c[i]+abs(r[i])*[cos(u+s*k/54),sin(u+s*k/54)]];

// Fixed shoulder pin, clamped to LF19 or LF24. Hole diameters in assembly show
// nominal threaded envelopes. Manufacturing blank contains the smaller tap drills.
module ramp_pin(q) {
    color("#6f939c") difference(){
        union(){
            bore_x(358.5,q.x,q.y,15,147.7);
            bore_x(368,q.x,q.y,22,2);
            bore_x(370,q.x,q.y,17.5,12);
        }
        bore_x(357.5,q.x,q.y,8,22);
        bore_x(488.2,q.x,q.y,6,19);
    }
    color("#bbcece") {
        tube_yz(354,4,q,25,8.4);
        difference(){
            tube_yz(506.2,4,q,17.5,6.6);
            translate([506.75,q.x,q.y]) rotate([0,90,0]) cylinder(d1=6.6,d2=13.7,h=3.55);
        }
    }
    color("#798c98"){
        bore_x(354,q.x,q.y,8,20);
        difference(){
            bore_x(346,q.x,q.y,13,8);
            extrude_yz(345.9,4.1) translate(q) circle(d=6/cos(30),$fn=6);
        }
        bore_x(494,q.x,q.y,6,12.45);
        difference(){
            translate([506.45,q.x,q.y]) rotate([0,90,0]) cylinder(d1=6,d2=13.1,h=3.55);
            extrude_yz(507.8,2.4) translate(q) circle(d=4/cos(30),$fn=6);
        }
    }
}
module ramp_seat(rear=false) {
    c=ramp_axes();
    difference(){
        hull(){
            if(rear) {
                translate(c[2]) slot_y([0,0],26,6);
                translate([local_y(1965),-55]) square([30,1]);
            } else {
                for(i=[1,3]) disk(c[i],26);
                translate([local_y(-395),-58]) square([35,1]);
            }
        }
        if(rear) slot_y(c[2],15.1,6);
        else for(i=[1,3]) disk(c[i],15.1);
    }
}
module ramp_pair(what,t=0) {
    $fn=64;
    mirror_pair() {
        for(i=[1:3]) let(q=ramp_axes(t)[i]) {
            if(what=="all" || what=="ramp-bearings") {
                for(x=[382,501]) color("#879eac") tube_yz(x,5,q,24,15);
            }
            if(what=="all" || what=="ramp-tubes") {
                color("#a4b9bf") difference(){
                    tube_yz(380,128,q,30,22);
                    for(x=[379,501]) bore_x(x,q.x,q.y,24,8);
                }
            }
        if(what=="all") ramp_pin(q);
        }
        if(what=="all" || what=="ramp-belts")
            color("#238e8e") extrude_yz(402,100) difference(){
                polygon(ramp_contour(t,1.4));
                polygon(ramp_contour(t,0));
            }
    }
}

// LF-20 closes the downstream notch in LF-18. Top continues the slope of LF-18.
function cap_start()=local_y(1902);
function cap_run()=lf_wing_exit()-cap_start();
function cap_angle()=lf_wing_fold_angle(lf_wing_exit()-lf_wing_bend_b());
function cap_length()=cap_run()/cos(cap_angle());
module ramp_cap() {
    color("#b9c9cc") on_deck() mirror_pair()
        extrude_yz(344,156) polygon([
        [cap_start(),wing_bottom(cap_start())+3-2/cos(cap_angle())],[lf_wing_exit(),29-2/cos(cap_angle())],
        [lf_wing_exit(),29],[cap_start(),wing_bottom(cap_start())+3]]);
}

// Outer shoulder sheet, flush welded to LF05 and LF18. Theoretical sharp bend lines.
// Rotate LF-05 shoulder edges (global Y=-561) into local coordinates.
function lf05_end(z) = let(a=deck_angle(),dy=-561-datum_a_y(),dz=z-datum_a_z())
    [dy*cos(a)+dz*sin(a),dz*cos(a)-dy*sin(a)];
function nose_pts()=[lf05_end(928.8),[0,36.75],[lf_wing_entry(),29]];
function lip22_angle()=let(p=nose_pts()) atan2(p[1].y-p[0].y,-p[0].x)+atan2(p[1].y-p[2].y,p[2].x);
function lip22_bd()=2*4.05*tan(lip22_angle()/2)-(2.7+.42*1.35)*lip22_angle()*PI/180;
function lip22_length()=let(p=nose_pts()) norm(p[1]-p[0])+norm(p[2]-p[1])-lip22_bd();
module lip22() {
    a=nose_pts();
    color("#b9c9cc") on_deck() mirror_pair()
        extrude_yz(108,236) polygon(concat(a,[a[2]-[0,1.35],a[1]-[0,1.35],lf05_end(927.45)]));
}


module ramp_slide() {square([142,lf_wing_bend_b()-lf_wing_bend_a()-80]);}
