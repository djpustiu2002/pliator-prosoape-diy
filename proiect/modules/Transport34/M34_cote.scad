include <R31_Date_traseu34.scad>
// Datum Y/Z of the first fixed roller from Jensen Fig. 5 tracing.
m34_axis = [trasee[0][1][0].x,trasee[0][1][0].y];
m34_wall = [for (y=[-45,45],z=[-33,33]) m34_axis+[y,z]];
m34_gear = [for (a=[45:90:315]) m34_axis+37.5*[cos(a),sin(a)]];
