// R35 • două rampe. Reazeme duble pe placa de 10, ax in consola scurta.
function ramp_end()=[local_y(-375),37];
module ramp_seat() {
    difference() {
        hull() {
            for(s=[-1,1]) translate([s*35.5,0]) circle(d=22);
            translate([-20,-95]) square([35,1]);
        }
        disk([0,0],30);
        for(s=[-1,1]) disk([s*35.5,0],9);
    }
}
module ramp_pair(what) {
    mirror_pair() let(q=ramp_end()) {
        if(what=="all" || what=="ramp-bearings") {
            kfl004(q,334,0,-1);
            kfl004(q,344);
            for(s=[-1,1]) let(h=q+[s*35.5,0]) color("#b9c9cc") {
                bore_x(324.4,h.x,h.y,8,40);
                for(u=[324.4,352]) tube_yz(u,1.6,h,16,8.5);
                extrude_yz(319.1,5.3) translate(h) circle(d=15,$fn=6);
                extrude_yz(353.6,6.5) difference(){
                    translate(h) circle(d=15,$fn=6); disk(h,8.2);
                }
            }
        }
        if(what=="all" || what=="ramp-tubes") {
            color("#a4b9bf") tube_yz(380,116,q,64,59);
            for(x=[380,488]) color("#98afb4") tube_yz(x,8,q,59,20.04);
        }
        if(what=="all") color("#6f939c") bore_x(303,q.x,q.y,20,193);
        if(what=="all" || what=="ramp-belts")
            color("#238e8e") extrude_yz(390,100) difference(){
                hull(){disk([0,0],60.8); disk(q,66.8);}
                hull(){disk([0,0],58.06); disk(q,64.06);}
            }
    }
}

// Tangent runout cap. 2 mm normal thickness, end welded flush at first fold line.
function cap_run()=local_y(-286)-local_y(-352);
function cap_angle()=atan2(93.5-64.75,cap_run());
function cap_length()=norm([cap_run(),93.5-64.75]);
module ramp_cap() {
    color("#b9c9cc") on_deck() mirror_pair()
        extrude_yz(376,124) polygon([
        [local_y(-352),64.75-2/cos(cap_angle())],[local_y(-286),93.5-2/cos(cap_angle())],
        [local_y(-286),93.5],[local_y(-352),64.75]]);
}

// Outer shoulder sheet, flush welded to LF05 and LF18. Theoretical sharp bend lines.
// In the deck frame the bottom of LF05 is z=28.851, top z=30.201 at Y=-559.
function nose_pts()=[[local_y(-558.75),30.201],[local_y(-545),34.0],[local_y(-527),29]];
function lip22_angle()=let(p=nose_pts()) atan((p[1].y-p[0].y)/13.75)+atan((p[1].y-p[2].y)/18);
function lip22_bd()=2*4.05*tan(lip22_angle()/2)-(2.7+.42*1.35)*lip22_angle()*PI/180;
function lip22_length()=let(p=nose_pts()) norm(p[1]-p[0])+norm(p[2]-p[1])-lip22_bd();
module lip22() {
    a=nose_pts();
    color("#b9c9cc") on_deck() mirror_pair()
        extrude_yz(108,268) polygon(concat(a,[for(i=[2:-1:0]) a[i]-[0,1.35]]));
}
