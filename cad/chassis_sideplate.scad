// ==============================================================================
// DTU ROVC 2026 — 8mm HDPE Structural Frame Sideplate
// Fits within 70 x 55 x 35 cm vehicle envelope
// Provides mounting for 45-deg vectored thrusters, acrylic hull, and ballast
// ==============================================================================

$fn = 60;

plate_length = 500.0;   // Length along surge X axis (mm)
plate_height = 240.0;   // Height along heave Z axis (mm)
thickness = 8.0;        // 8mm High-Density Polyethylene (HDPE)
hull_dia = 152.0;       // Center acrylic hull cutout diameter

module sideplate() {
    difference() {
        // Main structural contour (chamfered corners to reduce pool snag)
        hull() {
            translate([40, 20, 0]) cylinder(r = 20, h = thickness);
            translate([plate_length - 40, 20, 0]) cylinder(r = 20, h = thickness);
            translate([plate_length - 60, plate_height - 20, 0]) cylinder(r = 20, h = thickness);
            translate([60, plate_height - 20, 0]) cylinder(r = 20, h = thickness);
        }
        
        // Central Acrylic Hull Cradle Cutout
        translate([plate_length / 2, plate_height / 2, -1])
            cylinder(d = hull_dia, h = thickness + 2);
            
        // Hull retaining strap slots
        translate([plate_length / 2 - 85, plate_height / 2 - 5, -1])
            cube([10, 10, thickness + 2]);
        translate([plate_length / 2 + 75, plate_height / 2 - 5, -1])
            cube([10, 10, thickness + 2]);

        // Front 45-degree horizontal thruster mount slot (H1/H2)
        translate([70, plate_height / 2, -1])
            rotate([0, 0, 45])
                cube([30, 6, thickness + 2], center = true);

        // Rear 135-degree horizontal thruster mount slot (H3/H4)
        translate([plate_length - 70, plate_height / 2, -1])
            rotate([0, 0, -45])
                cube([30, 6, thickness + 2], center = true);

        // Vertical thruster mount slot (V1/V2)
        translate([plate_length / 2, plate_height - 35, -1])
            cube([6, 30, thickness + 2], center = true);

        // Top Buoyancy Foam mounting holes (M5)
        for (x = [100, 200, 300, 400]) {
            translate([x, plate_height - 15, -1])
                cylinder(d = 5.2, h = thickness + 2);
        }

        // Bottom Ballast bar & Electromagnet Drop latch holes (M5)
        for (x = [120, plate_length / 2, plate_length - 120]) {
            translate([x, 15, -1])
                cylinder(d = 5.2, h = thickness + 2);
        }

        // Weight-reduction & hydro-flow lightening cutouts
        translate([110, 70, -1]) cylinder(r = 22, h = thickness + 2);
        translate([plate_length - 110, 70, -1]) cylinder(r = 22, h = thickness + 2);
        translate([130, plate_height - 65, -1]) cylinder(r = 18, h = thickness + 2);
        translate([plate_length - 130, plate_height - 65, -1]) cylinder(r = 18, h = thickness + 2);
    }
}

sideplate();

