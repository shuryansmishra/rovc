// ==============================================================================
// DTU ROVC 2026 — Acrylic Pressure Hull Endcap Flange with Dual O-Ring Seal
// Fits 150mm OD x 5mm Wall Cast Acrylic Cylinder (140mm ID)
// Includes 6 Thruster Cable Penetrators, Tether Gland, and Vacuum Port
// ==============================================================================

$fn = 100;

hull_id = 140.0;         // Inner diameter of acrylic tube
hull_od = 150.0;         // Outer diameter of acrylic tube
flange_lip_dia = 158.0;  // Outer retaining lip diameter
insert_depth = 28.0;     // Plug depth into tube
lip_thickness = 10.0;    // Structural outer plate thickness
oring_groove_w = 4.2;    // O-ring groove width for 3.5mm cross-section Buna-N
oring_groove_d = 2.8;    // O-ring groove depth (gives ~20% radial squeeze)
m10_penetrator_dia = 10.2; // M10 thread clearance for wet penetrators
vacuum_port_dia = 6.5;   // 1/4" NPT / push-to-connect vacuum valve

module endcap() {
    difference() {
        union() {
            // Outer retaining lip (rests against end of acrylic tube)
            cylinder(d = flange_lip_dia, h = lip_thickness);
            
            // Cylindrical plug that inserts into the acrylic tube
            translate([0, 0, lip_thickness])
                cylinder(d = hull_id - 0.2, h = insert_depth);
        }
        
        // --- Dual O-Ring Grooves on the plug outer surface ---
        // Groove 1 (Primary water seal)
        translate([0, 0, lip_thickness + 8.0])
            difference() {
                cylinder(d = hull_id + 5, h = oring_groove_w);
                cylinder(d = hull_id - 2 * oring_groove_d, h = oring_groove_w);
            }
            
        // Groove 2 (Secondary redundant safety seal)
        translate([0, 0, lip_thickness + 18.0])
            difference() {
                cylinder(d = hull_id + 5, h = oring_groove_w);
                cylinder(d = hull_id - 2 * oring_groove_d, h = oring_groove_w);
            }

        // --- Penetrator Pass-through Holes ---
        // Central 50m Tether penetrator
        cylinder(d = m10_penetrator_dia, h = lip_thickness + insert_depth + 2);
        
        // 6 Thruster Cable Penetrators (Circular pitch circle 90mm)
        for (i = [0 : 5]) {
            rotate([0, 0, i * 60])
                translate([45, 0, -1])
                    cylinder(d = m10_penetrator_dia, h = lip_thickness + insert_depth + 4);
        }
        
        // Vacuum Check / Pre-dive Test Port
        translate([0, 30, -1])
            cylinder(d = vacuum_port_dia, h = lip_thickness + insert_depth + 4);

        // Internal weight reduction pocket (leaves structural ribs)
        translate([0, 0, lip_thickness + 12])
            cylinder(d = hull_id - 25, h = insert_depth);
    }
}

endcap();

