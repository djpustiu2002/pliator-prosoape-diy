// R26 width-station concept, global project axes, millimeters.
// Optical enclosure envelope follows APG LL-FH Rev B. Do not copy its internal parts.
part = "all";
$fn = 40;
portal_y = -840;
laser_y = -760;
laser_z = 2350;
portal_z = 2468;
mount_z = 2460;
foot_height = 10;

module rect3(x, y, z, w, l, h) {
    translate([x, y, z]) cube([w, l, h]);
}

module rhsz(x, y, z, width, height, wall=3) {
    difference() {
        rect3(x, y, z, width, width, height);
        rect3(x+wall, y+wall, z-1, width-2*wall, width-2*wall, height+2);
    }
}

module rhsx(x, y, z, width, length, wall=3) {
    difference() {
        rect3(x, y, z, length, width, width);
        rect3(x-1, y+wall, z+wall, length+2, width-2*wall, width-2*wall);
    }
}

module foot_profile() {
    difference() {
        square([130, 320]);
        for (x=[20,110], y=[25,295]) translate([x,y]) circle(d=13);
    }
}

module gusset_profile() {
    polygon([[0,0],[122,0],[0,185]]);
}

module mount_profile() {
    difference() {
        square([218, 418]);
        for (dx=[-82.55,82.55], dy=[-184.15,184.15])
            translate([109+dx,209+dy]) circle(d=9.5);
    }
}

module frame() {
    color("#43717d") rhsx(-240, portal_y-30, portal_z, 60, 1880);
    for (x=[-240,1580]) {
        color("#43717d") rhsz(x,portal_y-30,foot_height,60,portal_z-foot_height);
        color("#77a3a6") translate([x-35,portal_y-160,0])
            linear_extrude(foot_height) foot_profile();
        color("#77a3a6") for (side=[-1,1])
            translate([x+27,portal_y+side*30,foot_height])
                multmatrix([[0,0,1,0],[side,0,0,0],[0,1,0,0],[0,0,0,1]])
                    linear_extrude(6) gusset_profile();
    }
    color("#77a3a6") translate([591,portal_y-209,mount_z])
        linear_extrude(portal_z-mount_z) mount_profile();
}

module commercial_housing() {
    // Purchased housing shown with actual mounting pitch and conservative overall envelope.
    color("#5f6674") rect3(630.15,portal_y-196.85,mount_z-110.3,139.7,393.7,108.3);
    color("#a4b9c9") for (dy=[-184.15,184.15])
        translate([700,portal_y+dy,mount_z-2]) linear_extrude(2) difference() {
           translate([-95.25,-12.7]) square([190.5, 25.4]);
           for (dx=[-82.55,82.55]) translate([dx,0]) circle(d=9);
        }
    // PG36 gland, placed conservatively on the operator-facing end.
    color("#343d41") translate([700,portal_y-196.85,mount_z-45])
        rotate([90,0,0]) cylinder(d=64,h=34);
}

module optical_volume() {
    // Approximate laser sheet for visual study only. Check the actual projected plane by calibration.
    color([0.89,0.12,0.14,0.26]) hull() {
        rect3(698,laser_y-0.4,laser_z,4,0.8,0.5);
        rect3(-65,laser_y-0.4,912,1530,0.8,0.5);
    }
}

module optical_clearance() {
    // Conservative envelope from any viewpoint in the case to the usable ROI.
    // End the check 5.6 mm above the nominal fabric reference plane.
    hull() {
        rect3(630.15,portal_y-196.85,laser_z,139.7,393.7,1);
        rect3(150,laser_y-0.5,920,1100,1,1);
    }
}

if (part=="all" || part=="frame") frame();
if (part=="all" || part=="sensor") commercial_housing();
if (part=="beam" || part=="review") optical_volume();
if (part=="optical-clearance") optical_clearance();
if (part=="review") { frame(); commercial_housing(); }
if (part=="dxf-foot") foot_profile();
if (part=="dxf-gusset") gusset_profile();
if (part=="dxf-mount") mount_profile();
