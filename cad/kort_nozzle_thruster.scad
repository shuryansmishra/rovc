// ==============================================================================
// DTU ROVC 2026 — 60mm Kort Nozzle Thruster Duct & 2212 BLDC Motor Mount
// Parametric OpenSCAD Model for High-Efficiency Underwater Propulsion
// ==============================================================================

$fn = 80;

// Dimensions in millimeters
inner_dia = 62.0;       // Clearance for 60mm propeller (1mm tip clearance)
duct_length = 45.0;     // Optimal chord length for bollard pull thrust
wall_thickness = 3.5;   // Ruggedized impact shell thickness
motor_mount_dia = 28.0; // 2212 brushless motor stator can
bolt_pitch_1 = 16.0;    // M3 hole pitch A (mm)
bolt_pitch_2 = 19.0;    // M3 hole pitch B (mm)
m3_hole = 3.2;          // Clearance for M3 stainless fasteners
shaft_clearance = 7.0;  // Center shaft/circlip clearance
strut_count = 3;        // 3 Aerodynamic stator struts (120 deg apart)
bracket_width = 24.0;   // Frame attachment tab width

// Kort Nozzle Duct Hydrofoil profile
module kort_duct() {
    rotate_extrude() {
        translate([inner_dia / 2, 0, 0]) {
            hull() {
                // Inlet rounded lip (reduces entry vortex separation)
                translate([0, duct_length * 0.75]) circle(r = wall_thickness / 2);
                // Throat minimum diameter
                translate([0, duct_length * 0.5]) square([wall_thickness * 1.4, duct_length * 0.4], center = true);
                // Diffuser outlet
                translate([wall_thickness * 0.5, 0]) circle(r = wall_thickness * 0.4);
            }
        }
    }
}

// Center motor hub with cooling slots & bolt patterns
module motor_hub() {
    difference() {
        cylinder(d = motor_mount_dia + 6, h = 10, center = true);
        
        // Center shaft hole
        cylinder(d = shaft_clearance, h = 15, center = true);
        
        // 16mm bolt circle
        for (a = [0, 180]) {
            rotate([0, 0, a])
                translate([bolt_pitch_1 / 2, 0, 0])
                    cylinder(d = m3_hole, h = 15, center = true);
        }
        
        // 19mm bolt circle
        for (a = [90, 270]) {
            rotate([0, 0, a])
                translate([bolt_pitch_2 / 2, 0, 0])
                    cylinder(d = m3_hole, h = 15, center = true);
        }
        
        // Water-cooling & wire relief channels
        for (a = [45, 135, 225, 315]) {
            rotate([0, 0, a])
                translate([motor_mount_dia / 2, 0, 0])
                    cube([4, 6, 15], center = true);
        }
    }
}

// Hydrodynamic stator struts connecting hub to outer duct
module stator_struts() {
    for (i = [0 : strut_count - 1]) {
        rotate([0, 0, i * (360 / strut_count)]) {
            translate([(inner_dia / 4) + (motor_mount_dia / 4), 0, 0])
                cube([inner_dia / 2 - motor_mount_dia / 2 + 1, 3.0, 10], center = true);
        }
    }
}

// Outer mounting bracket to attach to 45-degree frame arm
module frame_mount_tab() {
    translate([inner_dia / 2 + wall_thickness, 0, duct_length * 0.4]) {
        difference() {
            cube([12, bracket_width, 16], center = true);
            // M4 frame mounting through-holes
            translate([0, 6, 0]) rotate([0, 90, 0]) cylinder(d = 4.2, h = 20, center = true);
            translate([0, -6, 0]) rotate([0, 90, 0]) cylinder(d = 4.2, h = 20, center = true);
        }
    }
}

// Complete Assembly
module thruster_assembly() {
    kort_duct();
    translate([0, 0, duct_length * 0.4]) {
        motor_hub();
        stator_struts();
    }
    frame_mount_tab();
}

thruster_assembly();

