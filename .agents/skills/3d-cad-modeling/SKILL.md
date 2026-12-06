---
name: 3d-cad-modeling
description: >-
  Use this skill when designing 3D CAD models, generating parametric mechanical parts (OpenSCAD, CadQuery, FreeCAD), exporting STL/STEP meshes, or structuring 3D enclosures and robot/drone frames.
---

# 3D CAD Modeling & Parametric Design Skill

This skill guides the design, parametric modeling, and programmatic generation of 3D CAD parts for robotics, drones, and ROVs.

## Supported CAD Workflows

1. **OpenSCAD**: Best for fast CSG (Constructive Solid Geometry), parametric parts, brackets, and direct 3D-printable STL generation.
2. **CadQuery / Build123d**: Modern Python-based parametric CAD for STEP/BREP exchange, chamfers, fillets, and complex assemblies.
3. **FreeCAD / Blender**: Mesh cleanup, URDF visual/collision geometry generation, and export to STL, OBJ, or DAE.

## Design Rules for Robotics & Drones

* **Tolerances**:
  * FDM 3D printing press-fit: `+0.15mm` to `+0.25mm` clearance.
  * Fastener clearance holes (e.g., M3): `3.2mm` diameter (through-hole), `2.8mm` (direct tap/heat-set insert).
* **Weight vs. Rigidity**:
  * Use ribbed structures, honeycombs, or hollow box sections for drone arms and ROV bulkheads.
  * Motor mounts require heat dissipation and vibration isolation considerations.
* **Coordinate Conventions**:
  * Drones & Robotics: Forward = $+X$, Left = $+Y$, Up = $+Z$ (REP-103 standard) or standard aviation ($+X$ forward, $+Y$ right, $+Z$ down).

## Quickstart: Parametric Motor Mount (OpenSCAD)

See [`examples/motor_mount.scad`](./examples/motor_mount.scad) for a parameterized 22xx brushless motor mount with bolt circle patterns (16x19mm or 12x12mm).

To render to STL via CLI:
```bash
openscad -o motor_mount.stl examples/motor_mount.scad
```

## Quickstart: Python CadQuery Generation

```python
import cadquery as cq

# Parametric drone arm plate
arm = (
    cq.Workplane("XY")
    .box(150, 24, 4)
    .faces(">Z")
    .workplane()
    .hole(3.2)  # center mount
    .faces(">Z")
    .workplane()
    .pushPoints([(60, 0), (-60, 0)])
    .circle(8)
    .extrude(10)
)
cq.exporters.export(arm, "drone_arm.step")
cq.exporters.export(arm, "drone_arm.stl")
```

