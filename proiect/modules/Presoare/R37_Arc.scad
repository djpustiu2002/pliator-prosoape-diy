// Prototype R37, mm. Adjust in mm from nominal. No cut release.
function lower37()=k==0 ? rear+((rear.x-2696)/(rear.x-nose.x))*arm_delta :
    let(a=rear+[-38,-89],d=nose+[42,-55]-a) a+((3320-a.x)/d.x)*d;
function upper37()=lower37()+[0,130];
function turned37(q)=let(v=q-rear,a=angle(h))
    rear+[v.x*cos(a)-v.y*sin(a),v.x*sin(a)+v.y*cos(a)];
module trunnion37(q,top,tilt){
    seat=top?456:465;
    t=top?5:6;
    // Two flanged polymer bushes. Functional diameter envelopes, no thread forms.
    color("#e7bd7f"){
        ring(13.98,10.12,seat,t,q);
        for(x=[seat-1,seat+t]) ring(18,10.12,x,1,q);
    }
    color("#547789") {
        // Stepped journal integral with swivel, removable M6 keeper at the back.
        ring(9.98,6.1,seat-1.1,t+2.2,q);
        cyl(15,seat-3.1,2,q);
        ring(13,6.1,seat+t+1.1,477-seat-t-1.1,q);
        cyl(6,seat-1.1,12,q);
        translate([487,q.x,q.y]) rotate([tilt,0,0]) difference(){
            translate([-10,-10,-11]) cube([20,20,22]);
            translate([0,0,top?-12:0]) cylinder(d=top?12:8.1,h=25);
        }
    }
}
module spring_unit37(){
    lo=turned37(lower37());
    hi=upper37();
    v=hi-lo;
    l=norm(v);
    tilt=atan2(-v.x,v.y);
    bottom=28+adjust37;
    length=l-11-bottom;
    assert(adjust37>=0 && adjust37<=8 && length>33);
    trunnion37(hi,true,tilt);
    trunnion37(lo,false,tilt);
    translate([487,lo.x,lo.y]) rotate([tilt,0,0]){
        color("#476374") cylinder(h=150,d=8);
        color("#e7bd7f") translate([0,0,l-11]) difference(){
            cylinder(h=22,d=11.96);
            translate([0,0,-1]) cylinder(h=24,d=8.5);
        }
        color("#768f9a") for(z=[bottom-15,bottom-8.5,bottom-2])
            translate([0,0,z]) difference(){
                if(z==bottom-2) cylinder(h=2,d=21);
                else cylinder(h=6.5,d=15.01,$fn=6);
                translate([0,0,-1]) cylinder(h=10,d=8.1);
            }
        // Swept volume of a pair of ground end turns + 20 active. OD17.5, ID14.5.
        color("#e28b37") translate([0,0,bottom]) difference(){
            cylinder(h=length,d=17.5);
            translate([0,0,-1]) cylinder(h=length+2,d=14.5);
        }
    }
}
