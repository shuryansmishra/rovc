import bpy
import os
import math

CAD_DIR = os.path.dirname(os.path.abspath(__file__)) if '__file__' in locals() else "/Users/shuryansmishra/Desktop/rovc1/cad"
OUT_IMG = "/Users/shuryansmishra/Desktop/rovc1/output/dtu_rovc_photorealistic.png"

# 1. Clear existing objects
bpy.ops.wm.read_factory_settings(use_empty=True)

# 2. Material Helpers
def create_mat(name, color, roughness=0.3, metallic=0.0, transmission=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs['Base Color'].default_value = color
        bsdf.inputs['Roughness'].default_value = roughness
        bsdf.inputs['Metallic'].default_value = metallic
        if 'Transmission Weight' in bsdf.inputs:
            bsdf.inputs['Transmission Weight'].default_value = transmission
        elif 'Transmission' in bsdf.inputs:
            bsdf.inputs['Transmission'].default_value = transmission
    return mat

mat_acrylic = create_mat("Acrylic", (0.05, 0.45, 0.85, 1.0), roughness=0.1, transmission=0.85)
mat_hdpe = create_mat("HDPE", (0.08, 0.08, 0.1, 1.0), roughness=0.5, metallic=0.1)
mat_foam = create_mat("Foam", (0.95, 0.8, 0.05, 1.0), roughness=0.6)
mat_thruster = create_mat("Thruster", (0.05, 0.2, 0.4, 1.0), roughness=0.35, metallic=0.4)
mat_aluminum = create_mat("Aluminum", (0.8, 0.82, 0.85, 1.0), roughness=0.2, metallic=0.9)
mat_ballast = create_mat("Lead", (0.25, 0.25, 0.28, 1.0), roughness=0.4, metallic=0.7)

# 3. Import STL components
def import_stl(filename):
    path = os.path.join(CAD_DIR, filename)
    if os.path.exists(path):
        bpy.ops.wm.stl_import(filepath=path)
        obj = bpy.context.selected_objects[0]
        # STL is in mm, scale to meters (0.001)
        obj.scale = (0.001, 0.001, 0.001)
        return obj
    return None

# Import master meshes
thruster_mesh_obj = import_stl("kort_nozzle_thruster.stl")
endcap_mesh_obj = import_stl("endcap_flange.stl")
sideplate_mesh_obj = import_stl("chassis_sideplate.stl")

# 4. Construct Assembly
# A. Pressure Hull (Acrylic Cylinder: dia 150mm x 300mm length)
bpy.ops.mesh.primitive_cylinder_add(radius=0.075, depth=0.30, location=(0, 0, 0), rotation=(0, math.pi/2, 0))
hull = bpy.context.active_object
hull.name = "Acrylic_Hull"
hull.data.materials.append(mat_acrylic)

# B. Endcaps
if endcap_mesh_obj:
    endcap_mesh_obj.data.materials.append(mat_aluminum)
    endcap_mesh_obj.location = (0.15, 0, 0)
    endcap_mesh_obj.rotation_euler = (0, math.pi/2, 0)
    
    # Rear endcap copy
    rear_cap = endcap_mesh_obj.copy()
    rear_cap.data = endcap_mesh_obj.data
    bpy.context.collection.objects.link(rear_cap)
    rear_cap.location = (-0.15, 0, 0)
    rear_cap.rotation_euler = (0, -math.pi/2, 0)

# C. Sideplates
if sideplate_mesh_obj:
    sideplate_mesh_obj.data.materials.append(mat_hdpe)
    sideplate_mesh_obj.location = (-0.25, 0.24, -0.12)
    sideplate_mesh_obj.rotation_euler = (math.pi/2, 0, 0)
    
    # Starboard sideplate
    starboard = sideplate_mesh_obj.copy()
    starboard.data = sideplate_mesh_obj.data
    bpy.context.collection.objects.link(starboard)
    starboard.location = (-0.25, -0.248, -0.12)
    starboard.rotation_euler = (math.pi/2, 0, 0)

# D. Top Buoyancy Float (Syntactic Foam)
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.13))
float_box = bpy.context.active_object
float_box.scale = (0.48, 0.36, 0.055)
float_box.data.materials.append(mat_foam)

# E. Bottom Drop Ballast
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, -0.125))
ballast_box = bpy.context.active_object
ballast_box.scale = (0.12, 0.05, 0.025)
ballast_box.data.materials.append(mat_ballast)

# F. Four 45-deg Thrusters (H1..H4)
h_positions = [
    (0.25, 0.22, 0, math.pi/4),
    (0.25, -0.22, 0, -math.pi/4),
    (-0.25, -0.22, 0, -3*math.pi/4),
    (-0.25, 0.22, 0, 3*math.pi/4),
]

if thruster_mesh_obj:
    thruster_mesh_obj.data.materials.append(mat_thruster)
    for i, (x, y, z, yaw) in enumerate(h_positions):
        if i == 0:
            t = thruster_mesh_obj
        else:
            t = thruster_mesh_obj.copy()
            t.data = thruster_mesh_obj.data
            bpy.context.collection.objects.link(t)
        t.location = (x, y, z)
        t.rotation_euler = (0, 0, yaw)

# G. Two Vertical Thrusters (V1, V2)
if thruster_mesh_obj:
    for y_pos in [0.20, -0.20]:
        v = thruster_mesh_obj.copy()
        v.data = thruster_mesh_obj.data
        bpy.context.collection.objects.link(v)
        v.location = (0, y_pos, 0)
        v.rotation_euler = (math.pi/2, 0, 0)

# 5. Studio & Underwater Lighting
# Key light (Top Sun)
bpy.ops.object.light_add(type='SUN', location=(1.5, -2.0, 3.0))
sun = bpy.context.active_object
sun.data.energy = 3.5
sun.data.color = (0.85, 0.95, 1.0)
sun.rotation_euler = (math.radians(35), math.radians(25), math.radians(-30))

# Rim underwater blue light
bpy.ops.object.light_add(type='POINT', location=(-1.5, 1.5, -0.5))
rim = bpy.context.active_object
rim.data.energy = 80.0
rim.data.color = (0.1, 0.6, 0.9)

# Front Cree LED simulation
bpy.ops.object.light_add(type='SPOT', location=(0.20, 0, 0.03))
spot = bpy.context.active_object
spot.data.energy = 50.0
spot.data.color = (1.0, 1.0, 1.0)
spot.rotation_euler = (0, math.radians(90), 0)

# 6. Camera Setup
bpy.ops.object.camera_add(location=(1.1, -1.2, 0.75), rotation=(math.radians(64), 0, math.radians(52)))
cam = bpy.context.active_object
bpy.context.scene.camera = cam

# 7. Render Settings
scene = bpy.context.scene
scene.render.resolution_x = 1600
scene.render.resolution_y = 1000
scene.render.film_transparent = True
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = OUT_IMG

# Use EEVEE_NEXT / EEVEE for ultra-fast rendering on Apple Silicon GPU
scene.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'

print(f"Rendering photorealistic ROV frame to: {OUT_IMG}...")
bpy.ops.render.render(write_still=True)
print("Render completed successfully!")

