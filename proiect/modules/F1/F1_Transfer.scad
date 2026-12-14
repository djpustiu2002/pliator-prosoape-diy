// Removable stationary transfer lips, section Y/Z in millimetres.
// B follows its cassette. A and B have no common linkage.
part = "transfer";
B = -12;

function tf_mounts(side) = side==0 ? [[2722,912],[2750,917]] : [[2925,907],[2953,908]];
tf_span=462;
// The bend references are the outside theoretical corners; R3, K0.42.
function tf_outer_a() = [[2807,927.3],[2820,926.35],[2820,915.65]];
// B reverse approach starts at the right tip. The top rises gently toward
// the rounded outlet. A bevel under the tip keeps clearance to the belt arc.
function tf_outer_b() = [[2856,903],[2856,914.4],[2868,913.4]];
function tf_outer(side) = side==0 ? tf_outer_a() : tf_outer_b();
function tf_bend(a,b,c) = acos(((b-a)*(c-b))/(norm(b-a)*norm(c-b)));
function tf_bd(a) = 2*5*tan(a/2)-(3+0.42*2)*a*PI/180;
function tf_blank(side) = let(p=tf_outer(side))
    norm(p[1]-p[0])+norm(p[2]-p[1])-tf_bd(tf_bend(p[0],p[1],p[2]));
function tf_right(v) = [v.y,-v.x]/norm(v);
function tf_round(a,b,c,depth) = let(direction=(b-a)/norm(b-a), angle=tf_bend(a,b,c),
        right=tf_right(b-a), centre=b-5*tan(angle/2)*direction+5*right,
        start=atan2(-right.y,-right.x))
    [for(i=[0:24]) centre+(5-depth)*[cos(start-angle*i/24),sin(start-angle*i/24)]];
function tf_skin(p,depth) = concat([p[0]+depth*tf_right(p[1]-p[0])],
    [for(i=[1:len(p)-2]) each tf_round(p[i-1],p[i],p[i+1],depth)],
    [p[len(p)-1]+depth*tf_right(p[len(p)-1]-p[len(p)-2])]);
// Tip lands retain 0.6 mm of thickness. Polish both corners after the
// longitudinal 2.5 mm underside bevel, including across the end brackets.
function tf_bevel_a(p,skin) = let(u=(p[1]-p[0])/norm(p[1]-p[0]))
    concat([p[0]+0.6*tf_right(u), skin[0]+2.5*u],
           [for(i=[1:len(skin)-1]) skin[i]]);
function tf_bevel_b(p,skin) = let(u=(p[2]-p[1])/norm(p[2]-p[1]))
    concat([for(i=[0:len(skin)-2]) skin[i]],
           [skin[len(skin)-1]-2.5*u,p[2]+0.6*tf_right(u)]);
function tf_section(side) = let(p=tf_outer(side),full=tf_skin(p,2),
                               inner=side==1 ? tf_bevel_b(p,full) : tf_bevel_a(p,full))
    concat(tf_skin(tf_outer(side),0),[for(i=[len(inner)-1:-1:0]) inner[i]]);

module tf_yz(x, thickness) {
    multmatrix([[0,0,1,x],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
        linear_extrude(thickness) children();
}

module tf_lip(side) {
    polygon(tf_section(side));
}

module tf_bracket(side, hole=5) {
    difference() {
        hull() {
            for(q=tf_mounts(side)) translate(q) circle(d=16,$fn=48);
            tf_lip(side);
        }
        for(q=tf_mounts(side)) translate(q) circle(d=hole,$fn=48);
    }
}

module tf_spacers(side) {
    for(q=tf_mounts(side))
        tf_yz(435,26) translate(q) difference() {
            circle(d=12,$fn=48);
            circle(d=6.6,$fn=48);
        }
}

module tf_fasteners(side) {
    for(q=tf_mounts(side)) {
        // M6x40 bearing directly on the outer face, 6 mm engagement, 2 mm recess.
        tf_yz(427,40) translate(q) circle(d=6,$fn=48);
        difference() {
            tf_yz(421,6) translate(q) circle(d=10,$fn=48);
            tf_yz(420.95,3) translate(q) circle(d=5/cos(30),$fn=6);
        }
    }
}

module tf_sidewall(side, fasteners) {
    color("#546d79") tf_yz(461,8) tf_bracket(side,6.08);
    color("#899ba5") tf_spacers(side);
    if(fasteners) color("#adb8bd") tf_fasteners(side);
}

module tf_assembly(shift=0, fasteners=true) {
    for(side=[0,1]) translate([0,side*shift,0]) {
        color(side==0 ? "#9db9c2" : "#b2c5bd") tf_yz(700-tf_span/2,tf_span) tf_lip(side);
        tf_sidewall(side,fasteners);
        translate([1400,0,0]) mirror([1,0,0]) tf_sidewall(side,fasteners);
    }
}

if(part=="transfer") tf_assembly(B);
if(part=="dx-A") tf_bracket(0);
if(part=="dx-B") tf_bracket(1);
if(part=="dx-lip-A") square([tf_span,tf_blank(0)]);
if(part=="dx-lip-B") square([tf_span,tf_blank(1)]);
if(part=="sect-A") tf_lip(0);
if(part=="sect-B") tf_lip(1);
