use <R17_Alimentare.scad>

component="all";
opening=0;
$fn=54;

function cd_front()=-918;
function cd_back()=-570;
function cd_low()=615;
function cd_top()=900;
function cd_axis()=[-122,0,903];
function cd_hinge_y()=[-872,-615];
function cd_latch_y()=-600;
function cd_latch_z()=640;

module cd_door_2d() {
    difference() {
        translate([cd_front()+2,cd_low()+2])
            square([cd_back()-cd_front()-4,cd_top()-cd_low()-4]);
        for(y=cd_hinge_y(),s=[-10,10]) rf_circle([y+s,889],5.5);
        rf_circle([cd_latch_y(),cd_latch_z()],5.5);
    }
}

module cd_anchors() {
    color("#698995") rf_yz(-24,9) for(i=[0:3]) let(p=rf_cassette_holes()[i]) {
        difference() {
            hull() {
                rf_circle(p,18);
                q=i==0?[p.x,cd_top()-2]:
                  i==1?[cd_back()-2,p.y]:
                  i==2?[cd_front()+2,p.y]:[p.x,cd_low()+2];
                rf_circle(q,5);
            }
            rf_circle(p,6.6);
        }
    }
}

module cd_panels() {
    color("#698995") {
        for(z=[cd_low(),cd_top()-2])
            translate([0,0,z]) linear_extrude(2) cd_cover_panel_2d(z==cd_top()-2);
        for(y=[cd_front(),cd_back()-2])
            rf_box([-116,y,cd_low()+2],[-18,y+2,cd_top()-2]);
        // Box lip with a captive-nut position for the tool-operated door fastener.
        difference() {
            rf_box([-116,cd_latch_y()-9,cd_latch_z()-9],[-111,cd_latch_y()+9,cd_latch_z()+9]);
            rf_x(4.2,7,-117,[cd_latch_y(),cd_latch_z()]);
        }
        rf_box([-116,cd_latch_y()+9,cd_latch_z()-9],[-111,cd_back(),cd_latch_z()+9]);
    }
}
module cd_cover_panel_2d(top=true) {
    difference() {
        translate([-116,cd_front()]) square([98,cd_back()-cd_front()]);
        if(top) for(y=cd_hinge_y(),s=[-10,10]) rf_circle([-108,y+s],5.5);
    }
}

module cd_hinge_fixed() {
    color("#9eaeb0") for(y=cd_hinge_y()) {
        difference() {
            rf_box([-117.2,y-20,900],[-100,y+20,903]);
            for(s=[-10,10]) rf_z(5.5,5,-108,y+s,899);
        }
        for(a=[-20,8]) {
            difference() {
                rf_y(9,12,-122,y+a,903);
                rf_y(5.6,14,-122,y+a-1,903);
            }
            rf_box([-119,y+a,902],[-117.2,y+a+12,904]);
        }
        rf_y(5,42,-122,y-21,903);
    }
}

module cd_hinge_door() {
    color("#9eaeb0") for(y=cd_hinge_y()) {
        difference() {
            rf_box([-122,y-20,882],[-119,y+20,903]);
            for(s=[-10,10]) rf_x(5.5,5,-123,[y+s,889]);
            rf_y(10,42,-122,y-21,903);
        }
        difference() {
            rf_y(9,15,-122,y-7.5,903);
            rf_y(5.6,17,-122,y-8.5,903);
        }
        rf_box([-123,y-7.5,897],[-120,y+7.5,900]);
    }
}

module cd_door(angle=0) {
    p=cd_axis();
    translate(p) rotate([0,angle,0]) translate(-p) {
        color("#bbd0d5") rf_yz(-119,2) cd_door_2d();
        cd_hinge_door();
    }
}

module r17_drive_cassette(angle=0) {
    cd_panels();
    cd_anchors();
    cd_hinge_fixed();
    cd_door(angle);
}

if(component=="door2d") cd_door_2d();
else if(component=="top2d") cd_cover_panel_2d();
else if(component=="bottom2d") cd_cover_panel_2d(false);
else if(component=="end2d") square([98,cd_top()-cd_low()-4]);
else if(component=="panels") cd_panels();
else if(component=="anchors") cd_anchors();
else if(component=="door") cd_door(opening);
else if(component=="hinges") cd_hinge_fixed();
else r17_drive_cassette(opening);
