---
name: robot-skeleton-kinematics
description: >-
  Use this skill when designing robotic skeletons, kinematic chains, URDF/SDF robot descriptions, joint hierarchies, degrees of freedom (DoF), and forward/inverse kinematics.
---

# Robot Skeleton & Kinematics Skill

This skill provides standard patterns for generating robot kinematic skeletons, joint hierarchies, and simulation models (URDF/SDF) for drones, ROVs, arms, and mobile platforms.

## Core Concepts

1. **Links**: Rigid bodies possessing mass, inertial properties ($I_{xx}, I_{yy}, I_{zz}$), visual mesh, and collision geometries.
2. **Joints**: Connections between parent and child links.
   * `revolute`: Rotational with upper/lower limits.
   * `continuous`: Continuous rotation without limits (wheels, drone propellers, thrusters).
   * `prismatic`: Sliding/linear along an axis.
   * `fixed`: Rigid attachment (sensors, camera mounts, antenna).
   * `floating`: 6-DoF base motion (unconstrained body in air/water).
3. **Inertia Tensor Calculation**:
   * Solid Box ($m, w, d, h$):
     $I_{xx} = \frac{1}{12} m (d^2 + h^2)$, $I_{yy} = \frac{1}{12} m (w^2 + h^2)$, $I_{zz} = \frac{1}{12} m (w^2 + d^2)$
   * Solid Cylinder ($m, r, h$ along Z):
     $I_{xx} = I_{yy} = \frac{1}{12} m (3r^2 + h^2)$, $I_{zz} = \frac{1}{2} m r^2$

## Robot Skeleton Definition Workflow

1. Define base frame `base_link` (centered at Center of Mass or geometric center).
2. Attach visual and simplified collision primitives (box/cylinder/sphere) to avoid slow mesh-mesh collision computation.
3. Define actuators (propellers, thrusters, steering joints) with correct rotational axes.
4. Validate kinematic tree using `scripts/urdf_validator.py`.

## URDF Example: Multi-Rotor / ROV Skeleton

See [`examples/rov_skeleton.urdf`](./examples/rov_skeleton.urdf) for a complete template including:
* Central chassis link with mass and inertia.
* 4 thruster/rotor joints configured as `continuous`.
* Forward-facing sensor/camera payload attached via `fixed` joint.

