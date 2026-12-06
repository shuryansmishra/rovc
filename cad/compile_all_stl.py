#!/usr/bin/env python3
"""
Automated OpenSCAD STL Mesh Compiler
Renders all .scad CAD files in cad/ to production .stl 3D meshes for 3D printing & simulation.
"""

import os
import subprocess
import trimesh

CAD_DIR = os.path.dirname(os.path.abspath(__file__))
OPENSCAD_BIN = "/opt/homebrew/bin/openscad"

SCAD_FILES = [
    "kort_nozzle_thruster.scad",
    "endcap_flange.scad",
    "chassis_sideplate.scad"
]

def compile_cad():
    print("==================================================")
    print("   COMPILING OPENSCAD MODELS TO 3D STL MESHES    ")
    print("==================================================")
    
    for filename in SCAD_FILES:
        scad_path = os.path.join(CAD_DIR, filename)
        stl_name = filename.replace(".scad", ".stl")
        stl_path = os.path.join(CAD_DIR, stl_name)
        
        print(f"Rendering: {filename} -> {stl_name}...")
        cmd = [OPENSCAD_BIN, "-o", stl_path, scad_path]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0 and os.path.exists(stl_path):
            file_size_kb = os.path.getsize(stl_path) / 1024.0
            # Inspect mesh properties with trimesh
            mesh = trimesh.load(stl_path)
            vol_cm3 = mesh.volume / 1000.0 if mesh.is_watertight else 0.0
            print(f"  [SUCCESS] Size: {file_size_kb:.1f} KB | Faces: {len(mesh.faces):,d} | Watertight: {mesh.is_watertight} | Vol: {vol_cm3:.1f} cm³")
        else:
            print(f"  [FAILED] Error: {result.stderr}")

if __name__ == "__main__":
    compile_cad()

