// R38 | 25 mm belt, 1.4 thick, two shared drums and two R20 bends, no lateral idler.
function rev(p)=[for(i=[len(p)-1:-1:0]) p[i]];
function nodes(t)=[[0,0],[lf_wing_bend_a(),59],[lf_wing_bend_b(),59],[deck_length()+t,0]];
function side_belt(t,h)=let(c=nodes(t),r=[29+h,20+h,20+h,29+h],
    p=[for(i=[0:3]) tangent_pair(c[i],c[(i+1)%4],r[i],r[(i+1)%4])])
    [for(i=[0:3]) let(a=p[(i+3)%4][1]-c[i],b=p[i][0]-c[i],
        u=atan2(a.y,a.x),v=atan2(b.y,b.x),n=i==1||i==2?32:108,
        sweep=wrap360(u-v))
        for(k=[0:n]) c[i]+r[i]*[cos(u-sweep*k/n),sin(u-sweep*k/n)]];
module ramp_pair(what,t) {
    if(what=="all"||what=="belts")
        mirror_pair() color("#1c988b") extrude_yz(475+shift_x(),25) difference() {
            polygon(side_belt(t,1.4));
            polygon(side_belt(t,0));
        }
}
function wing_points()=[[lf_wing_entry(),29],[lf_wing_bend_a(),59],[lf_wing_bend_b(),59],[lf_wing_exit(),29]];
function wing_in()=let(p=wing_points()) tangent_pair(p[0],p[1],0,20);
function wing_out()=let(p=wing_points()) tangent_pair(p[2],p[3],20,0);
function alpha1()=let(p=wing_in(),u=p[1]-p[0]) atan2(u.y,u.x);
function alpha2()=let(p=wing_out(),u=p[1]-p[0]) atan2(-u.y,u.x);
function normal(a)=[-sin(a),cos(a)];
function skin(r)=let(p=wing_points())
    concat([p[0]+(r-20)*normal(alpha1())],
    [for (i=[0:32]) p[1]+r*normal(alpha1()*(1-i/32))],
    [for (i=[0:32]) p[2]+r*normal(-alpha2()*i/32)],
    [p[3]+(r-20)*normal(-alpha2())]);
function blank_to_a()=norm(wing_in()[1]-wing_in()[0])+(17+.42*3)*alpha1()*PI/180;
function blank_length()=blank_to_a()+lf_wing_bend_b()-lf_wing_bend_a()+(17+.42*3)*alpha2()*PI/180+norm(wing_out()[1]-wing_out()[0]);
function wing_bottom(y)=y<lf_wing_bend_a()-10?29+tan(alpha1())*(y-lf_wing_entry())-3/cos(alpha1()):
    y>lf_wing_bend_b()+10?29+tan(alpha2())*(lf_wing_exit()-y)-3/cos(alpha2()):76;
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
