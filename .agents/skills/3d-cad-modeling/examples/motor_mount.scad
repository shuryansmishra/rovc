// Parametric Brushless Motor Mount & Arm Clamp
// Suitable for 2204 - 2212 drone/ROV thruster motors

$fn = 60;

arm_width = 24;
arm_thickness = 4;
arm_length = 60;
motor_center_hole = 6;      // Motor shaft/c-clip clearance (mm)
mount_pattern = 19;         // Bolt circle diameter or square pitch (mm)
mount_hole_dia = 3.2;       // M3 screw clearance
wire_pass_hole = 8;         // Wire passthrough hole

module motor_plate() {
    difference() {
        hull() {
            cylinder(d = arm_width, h = arm_thickness, center = true);
            translate([arm_length / 2, 0, 0])
                cube([arm_length, arm_width, arm_thickness], center = true);
        }
        
        // Center shaft clearance
        cylinder(d = motor_center_hole, h = arm_thickness + 2, center = true);
        
        // Motor screw mounting pattern (4-hole cross)
        for (a = [0, 90, 180, 270]) {
            rotate([0, 0, a])
                translate([mount_pattern / 2, 0, 0])
                    cylinder(d = mount_hole_dia, h = arm_thickness + 2, center = true);
        }
        
        // Wire passthrough
        translate([arm_length / 3, 0, 0])
            cylinder(d = wire_pass_hole, h = arm_thickness + 2, center = true);
            
        // Frame attachment holes
        translate([arm_length - 8, 0, 0])
            cylinder(d = mount_hole_dia, h = arm_thickness + 2, center = true);
    }
}

motor_plate();

