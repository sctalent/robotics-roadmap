// All dimensions in mm; origin is at the centre of the base.
pitch = 30;
width = 44;
depth = 20;
thickness = 3;
hole_d = 3.4;
difference() {
    translate([-width/2,-depth/2,0]) cube([width,depth,thickness]);
    for (x = [-pitch/2,pitch/2])
        translate([x,0,-1]) cylinder(h=thickness+2,d=hole_d,$fn=48);
}
