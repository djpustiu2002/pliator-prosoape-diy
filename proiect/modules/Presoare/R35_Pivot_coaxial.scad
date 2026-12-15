// Prototype. Actual R34 interfaces in mm, closed and open local motions.
use <Presoare.scad>
use <F2_Axial.scad>
use <../Catalog/KFL.scad>
include <R35_Traseu.scad>
part="all";
k=0;
h=0;
B=0;
drop32=0;
spring37=false;
adjust37=0;
include <R37_Arc.scad>
$fn=64;

rear=[[2759.268,557.792],[3518.276,521.231]][k];
nose=[[2593.70375,496.435],[3030.25319,521.420]][k];
cap=k==0?66:70;
arm_face=465;
arm_t=6;
offset_y=k==0?0:B;
arm_delta=nose-rear;
function position(h)=rear+[-sqrt(norm(arm_delta)^2-(arm_delta.y+h)^2),arm_delta.y+h];
function angle(h)=let(a=atan2(position(h).y-rear.y,position(h).x-rear.x)-atan2(arm_delta.y,arm_delta.x))
    a>180?a-360:a;
function bolts(q,pitch,phase)=[for(s=[-1,1]) q+s*pitch/2*[cos(phase),sin(phase)]];
function fixed_axes()=k==0?[[2251.444,646.440],[2503.152,585.930],rear]:[[3248.021,639.491],rear];
function rear_phase()=k==0?65:0;
function fixed_phase(j)=j==len(fixed_axes())-1?rear_phase():k==0 && j==1?90:0;
function stop_phase()=k==0?-55:-90;
function stop_point()=stop_pocket(0);
function stop_pocket(a)=rear+42*[cos(stop_phase()+a),sin(stop_phase()+a)];
function takeup_ends()=[for(height=[0,cap]) let(c=axis(2,height)) [c.x,c.y]];
function takeup_phase()=k==0?0:90;
function rear_tie()=[3508,670];
function segment(height)=min(floor(height/2),len(presser_axes[k])-2);
function axis(j,height)=let(s=segment(height),f=height/2-s)
    (1-f)*presser_axes[k][s][j]+f*presser_axes[k][s+1][j];
function belt_outline(j)=let(s=segment(h),f=h/2-s)
    [for(i=[0:len(presser_travel[k][s][j])-1])
        (1-f)*presser_travel[k][s][j][i]+f*presser_travel[k][s+1][j][i]];

assert(k==0 || k==1);
assert(h>=0 && h<=cap);

module rounded_ear(q,diameter,pitch,phase){
    hull(){
        disk(q,diameter);
        for(p=bolts(q,pitch,phase)) disk(p,16);
    }
}

module wall(){
    difference(){
        offset(r=6) offset(r=-6) hull(){
            for(j=[0:len(fixed_axes())-1]){
                q=fixed_axes()[j];
                rounded_ear(q,66,71,fixed_phase(j));
            }
            for(j=[0,1]){
                for(q=carrier_holes(k,j)) disk(q,32);
                for(q=tie_holes(beam(k,j))) disk(q,24);
            }
            for(q=takeup_ends()) rounded_ear(q,64,71,takeup_phase());
            for(height=[0,cap]) disk(position(height),43);
            disk(stop_point(),25);
            if(k==1) for(q=tie_holes(rear_tie())) disk(q,24);
        }
        for(j=[0:len(fixed_axes())-1]){
            q=fixed_axes()[j];
            disk(q,30);
            for(p=bolts(q,71,fixed_phase(j))) disk(p,8.6);
        }
        hull() for(height=[0:2:cap]) disk(position(height),30);
        hull() for(q=takeup_ends()) disk(q,29.5);
        for(s=[0,1]) hull() for(q=takeup_ends()) disk(bolts(q,71,takeup_phase())[s],12.3);
        for(j=[0,1]){
            for(q=carrier_holes(k,j)) disk(q,9);
            for(q=tie_holes(beam(k,j))) disk(q,6.6);
        }
        if(k==1){
            for(q=guide32_fixings()) disk(q,6.6);
            for(q=tie_holes(rear_tie())) disk(q,6.6);
        }
        disk(stop_point(),5);
        if(spring37) disk(upper37(),14);
    }
}

module arm_profile(){
    difference(){
        union(){
            rounded_ear(rear,59,71,0);
            rounded_ear(nose,66,71,0);
            points=k==0?[rear,nose]:[rear,rear+[-38,-89],nose+[42,-55],nose];
            for(i=[0:len(points)-2]) hull(){
                disk(points[i],22);
                disk(points[i+1],22);
            }
            hull(){
                disk(rear,59);
                disk(stop_point(),22);
            }
        }
        disk(rear,30);
        disk(nose,30);
        if(spring37) disk(lower37(),14);
        for(q=concat(bolts(rear,71,0),bolts(nose,71,0))) disk(q,8.6);
        hull() for(a=[0:1:ceil(-angle(cap))]) disk(stop_pocket(a),8.6);
    }
}
module rotate_arm(){
    translate([0,rear.x,rear.y]) rotate([angle(h),0,0]) translate([0,-rear.x,-rear.y]) children();
}

module oval_head(face,q,sign){
    translate([face+.04*sign,q.x,q.y]) rotate([0,90*sign,0])
        cylinder(h=4,d1=16.3,d2=8);
}
module oval_head_cut(face,q,sign){
    translate([face-.05*sign,q.x,q.y]) rotate([0,90*sign,0])
        cylinder(h=4.22,d1=16.7,d2=8.5);
}
module flange_bolted(q,face,phase=0,sign=1,wall=5,sliding=false){
    kfl004(q,face,phase,sign);
    for(p=bolts(q,71,phase)){
        color("#82939a"){
            if(sliding){
                // Bolt clamps the steel sleeve. POM-C sleeve and faces guide the moving mount.
                ring(10,8.18,454.8,7.4,p);
                ring(18,8.5,453.2,1.6,p);
                cyl(13,447.9,5.3,p);
                cyl(7.85,453.2,30,p);
                color("#ebd195"){
                    ring(12,10.1,456,5,p);
                    for(x=[455,461]) ring(19,10.1,x,1,p);
                }
            } else {
                oval_head(face-wall*sign,p,sign);
                cyl(7.85,sign>0?face-wall+4.04:face+wall-25,20.96,p);
            }
            ring(16,8.5,sign>0?face+8:face-9.6,1.6,p);
            section(sign>0?face+9.6:face-16.1,6.5)
                translate(p) difference(){ circle(d=15,$fn=6); circle(d=7.95); }
        }
    }
}
module moving_mechanics(){
    rotate_arm(){
        color("#51636b") difference(){
            section(arm_face,arm_t) arm_profile();
            for(p=concat(bolts(rear,71,0),bolts(nose,71,0)))
                oval_head_cut(arm_face,p,1);
        }
        flange_bolted(rear,arm_face+arm_t,wall=arm_t);
        flange_bolted(nose,arm_face+arm_t,wall=arm_t);
        color("#849ba2") cyl(19.98,455,presser_journal_end()-455,nose);
    }
}

module outer_flange(){
    flange_bolted(rear,456,rear_phase(),-1);
    color("#849ba2") cyl(19.98,431,presser_journal_end()-431,rear);
}
module cheek(){
    color("#6f8792") difference(){
        section(456,5) wall();
        for(j=[0:len(fixed_axes())-1]){
            q=fixed_axes()[j];
            for(p=bolts(q,71,fixed_phase(j)))
                if(j==len(fixed_axes())-1) oval_head_cut(461,p,-1);
                else oval_head_cut(456,p,1);
        }
    }
    color("#879498"){
        // M6x16 into the cheek with a replaceable polymer stop on a steel core.
        cyl(4.9,455.4,5.6,stop_point());
        cyl(5.9,461,10.4,stop_point());
        ring(7,6.06,461,10.4,stop_point());
        color("#ebd195") ring(8.35,7.05,461.1,10.2,stop_point());
        cyl(10,471.4,6,stop_point());
    }
}

module drums(){
    color("#8d9ba4"){
        ring(k==0?55:58,k==0?51:54,presser_drum_x(),presser_drum_length(),rear);
        ring(k==0?55:58,k==0?51:54,presser_drum_x(),presser_drum_length(),position(h));
        pair(){
            ring(k==0?51:54,20,presser_drum_x(),8,rear);
            ring(k==0?51:54,20.04,presser_drum_x(),8,position(h));
        }
    }
}
module other_drums(){
    nose_index=k==0?4:0;
    for(j=[0:len(presser_axes[k][0])-1]) if(j!=3 && j!=nose_index){
        c=axis(j,h);
        q=[c.x,c.y];
        d=2*abs(c.z);
        face=j==2?462.2:461;
        color("#929fa3") ring(d,d-4,presser_drum_x(),presser_drum_length(),q);
        for(i=[0,1])
            translate([i*1400,0,0]) scale([1-2*i,1,1]){
                color("#789398") ring(d-4,20,presser_drum_x(),8,q);
                flange_bolted(q,face,j==2?takeup_phase():k==0 && j==1?90:0,sliding=j==2);
                color("#789398") cyl(19.98,455,presser_journal_end()-455,q);
            }
    }
}
module belts(){
    color("#25465d") for(x=presser_belt_x()) section(x,presser_belt_width())
        difference(){ polygon(belt_outline(1)); polygon(belt_outline(2)); }
}
module crosspiece(q){
    color("#496063") difference(){
        block(467,q,30,30,466);
        block(466,q,26,26,468);
    }
    pair(){
        color("#496063") section(461,6) translate(q) tie_plate();
        color("#95abb0") for(p=tie_holes(q)){
            cyl(10,450,6,p);
            cyl(5.9,456,5,p);
            cyl(4.95,461,6,p);
        }
    }
}
if(part=="dx-wall") wall();
if(part=="dx-arm") arm_profile();
translate([0,0,k==1?-drop32:0]){
if(part=="all" || part=="obraz") translate([0,offset_y,0]){
    pair() cheek();
    for(j=[0,1]) crosspiece(beam(k,j));
    if(k==1) crosspiece(rear_tie());
}
if(part=="all" || part=="lagar-zad") translate([0,offset_y,0]) pair() outer_flange();
if(part=="all" || part=="brat") translate([0,offset_y,0]) pair() moving_mechanics();
if(part=="all" || part=="tamburi") translate([0,offset_y,0]) {
    drums(); other_drums();
}
if(part=="all" || part=="benzi") translate([0,offset_y,0]) belts();
if(spring37 && (part=="all" || part=="arc")) translate([0,offset_y,0]) pair() spring_unit37();
}
