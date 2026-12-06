#!/usr/bin/env python3
"""
DTU ROVC 2026 — Master FreeCAD Assembly Builder
Constructs the complete 3D vehicle assembly (Hull, Sideplates, 6 Thrusters,
Buoyancy Float, Camera, Ballast, and Metacentric Axis) and saves it as
both .FCStd (native FreeCAD project) and .step (universal CAD exchange).
"""

import os
import sys

import FreeCAD
import Part

CAD_DIR = os.path.dirname(os.path.abspath(__file__)) if '__file__' in locals() else os.getcwd() + "/cad"
FCSTD_OUT = os.path.join(CAD_DIR, "DTU_ROVC_2026_Full_Assembly.FCStd")
STEP_OUT = os.path.join(CAD_DIR, "DTU_ROVC_2026_Full_Assembly.step")

def set_visual_props(obj, color, transparency=0):
    if hasattr(obj, "ViewObject") and obj.ViewObject is not None:
        obj.ViewObject.ShapeColor = color
        if transparency > 0:
            obj.ViewObject.Transparency = transparency

def create_assembly():
    print("==================================================")
    print("   BUILDING COMPLETE FREECAD 3D ROV ASSEMBLY      ")
    print("==================================================")

    doc = FreeCAD.newDocument("DTU_ROVC_2026_Assembly")

    # 1. Cast Acrylic Pressure Hull (OD 150mm x 300mm length, 5mm wall)
    hull_outer = Part.makeCylinder(75.0, 300.0, FreeCAD.Vector(-150, 0, 0), FreeCAD.Vector(1, 0, 0))
    hull_inner = Part.makeCylinder(70.0, 290.0, FreeCAD.Vector(-145, 0, 0), FreeCAD.Vector(1, 0, 0))
    hull_shape = hull_outer.cut(hull_inner)
    obj_hull = doc.addObject("Part::Feature", "Acrylic_Pressure_Hull")
    obj_hull.Shape = hull_shape
    set_visual_props(obj_hull, (0.1, 0.7, 0.9), transparency=65)

    # 2. Dual O-Ring Sealing Endcaps (Front & Rear, Aluminum 6061)
    for is_front, x_pos, name in [(True, 150, "Front_Endcap_Flange"), (False, -150 - 12, "Rear_Endcap_Flange")]:
        cap_lip = Part.makeCylinder(79.0, 12.0, FreeCAD.Vector(x_pos, 0, 0), FreeCAD.Vector(1, 0, 0))
        plug_x = x_pos - 25.0 if is_front else x_pos + 12.0
        cap_plug = Part.makeCylinder(69.8, 25.0, FreeCAD.Vector(plug_x, 0, 0), FreeCAD.Vector(1, 0, 0))
        cap_solid = cap_lip.fuse(cap_plug)
        obj_cap = doc.addObject("Part::Feature", name)
        obj_cap.Shape = cap_solid
        set_visual_props(obj_cap, (0.75, 0.78, 0.82))

    # 3. Top Syntactic Foam Buoyancy Float (High Center of Buoyancy)
    foam_box = Part.makeBox(480.0, 360.0, 55.0, FreeCAD.Vector(-240, -180, 110))
    obj_foam = doc.addObject("Part::Feature", "Top_Syntactic_Buoyancy_Float")
    obj_foam.Shape = foam_box
    set_visual_props(obj_foam, (0.95, 0.85, 0.05))

    # 4. 8mm HDPE Structural Frame Sideplates (Left & Right)
    for y_offset, name in [(240.0, "HDPE_Sideplate_Port"), (-248.0, "HDPE_Sideplate_Starboard")]:
        plate = Part.makeBox(500.0, 8.0, 240.0, FreeCAD.Vector(-250, y_offset, -120))
        cradle_cyl = Part.makeCylinder(76.0, 20.0, FreeCAD.Vector(0, y_offset - 5, 0), FreeCAD.Vector(0, 1, 0))
        plate_cut = plate.cut(cradle_cyl)
        obj_plate = doc.addObject("Part::Feature", name)
        obj_plate.Shape = plate_cut
        set_visual_props(obj_plate, (0.15, 0.18, 0.22))

    # 5. Four 45-Degree Vectored Horizontal Thrusters (H1, H2, H3, H4)
    h_configs = [
        ("Thruster_H1_Front_Left",  +250, +220, 0, +45.0),
        ("Thruster_H2_Front_Right", +250, -220, 0, -45.0),
        ("Thruster_H3_Rear_Right",  -250, -220, 0, -135.0),
        ("Thruster_H4_Rear_Left",   -250, +220, 0, +135.0),
    ]

    for name, tx, ty, tz, yaw_deg in h_configs:
        outer_d = Part.makeCylinder(34.5, 45.0, FreeCAD.Vector(-22.5, 0, 0), FreeCAD.Vector(1, 0, 0))
        inner_d = Part.makeCylinder(31.0, 50.0, FreeCAD.Vector(-25.0, 0, 0), FreeCAD.Vector(1, 0, 0))
        duct = outer_d.cut(inner_d)
        hub = Part.makeCylinder(14.0, 35.0, FreeCAD.Vector(-17.5, 0, 0), FreeCAD.Vector(1, 0, 0))
        thruster_solid = duct.fuse(hub)
        thruster_solid.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), yaw_deg)
        thruster_solid.translate(FreeCAD.Vector(tx, ty, tz))
        obj_t = doc.addObject("Part::Feature", name)
        obj_t.Shape = thruster_solid
        set_visual_props(obj_t, (0.08, 0.25, 0.45))

    # 6. Two Decoupled Vertical Thrusters (V1 Mid-Left, V2 Mid-Right)
    for name, tx, ty, tz in [("Thruster_V1_Vertical_Left", 0, +200, 0), ("Thruster_V2_Vertical_Right", 0, -200, 0)]:
        outer_v = Part.makeCylinder(34.5, 45.0, FreeCAD.Vector(0, 0, -22.5), FreeCAD.Vector(0, 0, 1))
        inner_v = Part.makeCylinder(31.0, 50.0, FreeCAD.Vector(0, 0, -25.0), FreeCAD.Vector(0, 0, 1))
        duct_v = outer_v.cut(inner_v)
        hub_v = Part.makeCylinder(14.0, 35.0, FreeCAD.Vector(0, 0, -17.5), FreeCAD.Vector(0, 0, 1))
        v_solid = duct_v.fuse(hub_v)
        v_solid.translate(FreeCAD.Vector(tx, ty, tz))
        obj_v = doc.addObject("Part::Feature", name)
        obj_v.Shape = v_solid
        set_visual_props(obj_v, (0.08, 0.25, 0.45))

    # 7. Front Camera Dome (Sony IMX327 Ultra-Low Light)
    cam_dome = Part.makeSphere(38.0, FreeCAD.Vector(160.0, 0, 15.0))
    obj_cam = doc.addObject("Part::Feature", "Camera_Optical_Dome")
    obj_cam.Shape = cam_dome
    set_visual_props(obj_cam, (0.2, 0.8, 1.0), transparency=40)

    # 8. Dual Cree 1200lm LED Illuminators
    for y_led, name in [(100.0, "LED_Pod_Left"), (-100.0, "LED_Pod_Right")]:
        led = Part.makeCylinder(16.0, 25.0, FreeCAD.Vector(145.0, y_led, 40.0), FreeCAD.Vector(1, 0, 0))
        obj_led = doc.addObject("Part::Feature", name)
        obj_led.Shape = led
        set_visual_props(obj_led, (1.0, 1.0, 1.0))

    # 9. Bottom Drop Ballast Weight (250g Lead Ballast with Electromagnet)
    ballast = Part.makeBox(120.0, 50.0, 25.0, FreeCAD.Vector(-60.0, -25.0, -135.0))
    obj_b = doc.addObject("Part::Feature", "Emergency_Drop_Ballast_250g")
    obj_b.Shape = ballast
    set_visual_props(obj_b, (0.85, 0.2, 0.2))

    # 10. Metacentric Stability Axis Indicator (BG = 40mm)
    b_marker = Part.makeSphere(12.0, FreeCAD.Vector(0, 0, +20.0))
    g_marker = Part.makeSphere(12.0, FreeCAD.Vector(0, 0, -20.0))
    bg_rod = Part.makeCylinder(4.0, 40.0, FreeCAD.Vector(0, 0, -20.0), FreeCAD.Vector(0, 0, 1))
    
    obj_b_m = doc.addObject("Part::Feature", "Center_of_Buoyancy_B")
    obj_b_m.Shape = b_marker
    set_visual_props(obj_b_m, (1.0, 0.8, 0.0))
    
    obj_g_m = doc.addObject("Part::Feature", "Center_of_Gravity_G")
    obj_g_m.Shape = g_marker
    set_visual_props(obj_g_m, (1.0, 0.0, 0.0))

    obj_rod = doc.addObject("Part::Feature", "Metacentric_Lever_Arm_40mm")
    obj_rod.Shape = bg_rod
    set_visual_props(obj_rod, (0.2, 0.9, 0.3))

    doc.recompute()
    
    # Save Native FreeCAD Document (.FCStd)
    doc.saveAs(FCSTD_OUT)
    print(f"  [SUCCESS] Native FreeCAD Document saved to: {FCSTD_OUT}")

    # Export universal STEP assembly (.step)
    all_shapes = [obj.Shape for obj in doc.Objects if hasattr(obj, 'Shape')]
    Part.export(all_shapes, STEP_OUT)
    print(f"  [SUCCESS] STEP Universal CAD Assembly saved to: {STEP_OUT}")

create_assembly()
