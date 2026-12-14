// Frame interfaces for the consolidated machine, global project mm.
include <../F1/F1_Racord_B.scad>
include <../Transport34/R31_Racord_34.scad>
part="all";
$fn=48;

module pair(){ children(); translate([1400,0,0]) mirror([1,0,0]) children(); }
module bx(x,y,z,a,b,c){translate([x,y,z]) cube([a,b,c]);}
module cylz(x,y,z,d,t){translate([x,y,z]) cylinder(d=d,h=t);}
module cylx(x,y,z,d,t){translate([x,y,z]) rotate([0,90,0]) cylinder(d=d,h=t);}
module yz(x,t){
    multmatrix([[0,0,1,x],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
      linear_extrude(t) children();
}
module rhsz(x,y,z,a,b,h,t){
    difference(){ bx(x,y,z,a,b,h); bx(x+t,y+t,z-1,a-2*t,b-2*t,h+2); }
}
module rhsx(x,y,z,a,b,h,t){
    difference(){ bx(x,y,z,a,b,h); bx(x-1,y+t,z+t,a+2,b-2*t,h-2*t); }
}
function rise()=(922.898-898.6)/(2472.64+559);
function tar_plane(y)=767.398+(y+458.942)*rise();

module clamp_profile(){
    difference(){
        square([116,68]);
        for(x=[15,101],y=[16,52]) translate([x,y]) circle(d=9);
    }
}
module base_profile(){
    difference(){
        square([100,76]);
        for(x=[10,90],y=[10,66]) translate([x,y]) circle(d=13);
    }
}
module a_pad(length,offset){
    difference(){
        square([37,length]);
        translate([18.5,offset]) circle(d=9);
    }
}
module b_pad(){
    difference(){
        square([66,46]);
        for(x=[9,59]) translate([x,23]) circle(d=9);
    }
}
module lf_trestle(){
    tilt=atan(rise());
    pair() for(y=[-458.942,2311.058]){
        color("#496269") translate([36,y-38,0]) linear_extrude(8) base_profile();
        z=tar_plane(y)-8*cos(tilt);
        color("#496269") rhsz(61,y-22,8,50,44,z-8-22*rise(),3);
        color("#98afb0") yz(61,50)
            polygon([[y-22,z-22*rise()],[y+22,z-22*rise()],[y+22,z+22*rise()]]);
        color("#607c82") translate([28,y,tar_plane(y)-.015]) rotate([tilt,0,0])
            translate([0,-34,-8]) linear_extrude(8) clamp_profile();
        color("#8d9ba4") for(x=[43,129],dy=[-18,18]){
            translate([x,y,tar_plane(y)]) rotate([tilt,0,0]) translate([0,dy,-12])
                cylinder(d=8,h=22);
        }
    }
}
module feeder_support(){
    color("#496269") pair() difference(){
        rhsx(-125,-550,698,186,114,40,3);
        for(x=[-101,-69],y=[-534,-492]) cylz(x,y,697,11,42);
    }
}
module support_f1(){
    pair(){
        // A support holes in the cassette interface rail at Z628.
        for(q=[[2510,2467],[2590,2608],[2730,2730],[2800,2800]]){
            color("#496269") rhsz(368,q.y-9,105,19,18,515,3);
            color("#64848a") difference(){
                bx(356,min(q.x,q.y)-13,620,37,abs(q.x-q.y)+26,8);
                cylz(374.5,q.x,619,9,10);
            }
        }
        // B rails are fixed at Z654; the cassette above is movable along Y.
        rear=f1_b_frame_pad_y[len(f1_b_frame_pad_y)-1];
        color("#496269") difference(){
            bx(365,t34_cap_cadru_y,65,52,rear+45-t34_cap_cadru_y,40);
            bx(368,t34_cap_cadru_y-1,68,46,rear+47-t34_cap_cadru_y,34);
        }
        color("#496269") translate([341,rear-22,0]) linear_extrude(8) base_profile();
        color("#496269") rhsz(369,rear-12,8,42,42,57,3);
        for(y=f1_b_frame_pad_y){
            color("#496269") rhsz(369,y-16,105,35,32,541,3);
            color("#64848a") difference(){
                bx(361,y-23,646,66,46,8);
                for(x=[370,420]) cylz(x,y,645,9,10);
            }
        }
        color("#496269") rhsx(111,2295,65,254,32,40,3);
    }
}
if(part=="all" || part=="lf") lf_trestle();
if(part=="all" || part=="feed") feeder_support();
if(part=="all" || part=="f1") support_f1();
if(part=="dx-clamp") clamp_profile();
if(part=="dx-base") base_profile();
if(part=="dx-a1") a_pad(69,56);
if(part=="dx-a2") a_pad(44,13);
if(part=="dx-a3") a_pad(26,13);
if(part=="dx-b") b_pad();
