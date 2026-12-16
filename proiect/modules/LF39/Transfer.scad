// LF39-B. Local Y coordinates use the LF deck datum. Load on the left nose
// is carried by two slotted shoes, over the side rail. No fixing above the textile.
function lip_at(z)=let(a=deck_angle())[-26*cos(a)+(z-datum_a_z())*sin(a),26*sin(a)+(z-datum_a_z())*cos(a)];
function head_x()=lf_knife_ready(W);
function pad_shift()=head_x()-(700-1000/6+4-36);
function head_top(right)=lf_knife_z()+2.5+(right?layer:0);
function head_T(y,right)=let(a=min(1,max(0,(y-local_y(-507))/(local_y(-267)-local_y(-507)))))
    33.4+(head_top(right)+0.25-33.4)*a*a*(3-2*a);
function shoe_Y()=[106,199];
module noses() {
    on_deck(){
        // Upstream lip ends 1 mm before the format nose, below it the inlet drum is bare.
        color("#8aadb9") mirror_pair() extrude_yz(108,416) polygon([
           lip_at(928.8),[0,33.6],[local_y(-508),33.6],
           [local_y(-508),32.25],[0,32.25],lip_at(927.45)]);
        nose(false);
        translate([1400,0,0]) mirror([1,0,0]) nose(true);
    }
}
module nose(right){
    tip=head_x();
    p=[for(i=[0:48]) let(y=local_y(-507+5*i)) [y,head_T(y,right)]];
    color("#e19b52") intersection(){
        extrude_yz(tip-377,377)
          polygon(concat(p,[for(i=[48:-1:0]) p[i]-[0,1.5]]));
        // No leading lip projecting over a moving central lane
        profile_xy(27,52) polygon([[tip-378,local_y(-508)],[min(tip,522),local_y(-508)],
              [tip+1,local_y(-393)],[tip+1,local_y(-266)],[tip-378,local_y(-266)]]);
    }
    for(y=shoe_Y()){
        // M6 thread envelope and guide saddle, held from below
        color("#547989") translate([pad_shift(),0,0]){
            difference(){
                box([246,y-10,-49],[361,y+10,-37]);
                for(x=[256,354])bore_z(x,y,-50,6,14);
            }
            for(x=[275,319]) extrude_yz(x,8)
                polygon(concat([[y-10,-37],[y+10,-37]],
                   [for(i=[10:-1:-10]) [y+i,head_T(y+i,right)-1.5]]));
        }
    }
}
module saddles() {
    on_deck() mirror_pair() for(y=shoe_Y()){
        color("#557783") difference(){
            box([240,y-14,-55],[447,y+14,-49]);
            for(x=[256,354]) hull() for(d=[-1,87])bore_z(x+d,y,-56,8.3,8);
        }
        // Support on the inboard edge of the two longitudinal rails
        color("#557783") {
            box([233,y-14,-55],[240,y+14,-49]);
            box([447,y-14,-55],[454,y+14,-49]);
        }
        color("#afbdc4")for(x=[256,354])translate([x+pad_shift(),y,-55.15]){
            cylinder(d=5.94,h=16);
            difference(){cylinder(d=8,h=6.15);translate([0,0,-0.1])cylinder(d=6.1,h=6.35);}
            difference(){
               translate([0,0,-6]) cylinder(d=10,h=6);
               translate([0,0,-6.1]) cylinder(d=5/cos(30),h=3.1,$fn=6);
            }
        }
    }
}

// Opposed threads on one shaft. Plain journals and nuts are layout envelopes only.
module nose_adjust(){
    on_deck(){
        color("#c7b995") bore_x(222,150,-42,16,956);
        color("#899aa9") mirror_pair(){
            bore_x(199,150,-42,8,23);
            tube_yz(215,7,[150,-42],22,8);
            difference(){
                box([215,137,-55],[222,163,-29]);
                bore_x(214,150,-42,22,9);
            }
            translate([pad_shift(),0,0]){
                difference(){
                    box([280,136,-54],[312,164,-30]);
                    bore_x(279,150,-42,16.1,34);
                }
                box([280,116,-48],[312,136,-38]);
            }
        }
    }
}
