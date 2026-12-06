---
name: physics-simulation
description: >-
  Use this skill when setting up, running, or debugging physics and robotics simulations using PyBullet, MuJoCo, Gazebo, or Webots, including collision meshes, actuators, sensors, and simulation stepping.
---

# Physics & Robotics Simulation Skill

This skill guides configuring, running, and analyzing rigid-body physics simulations for multirotors, underwater ROVs, and robotic mechanisms.

## Supported Simulation Engines

| Engine | Best For | Typical Format | Performance |
| :--- | :--- | :--- | :--- |
| **PyBullet** | Fast Python prototyping, RL, kinematics & sensor emulation | URDF, SDF, OBJ | CPU Realtime+ |
| **MuJoCo** | Advanced contact dynamics, robotic manipulation, underwater hydrodynamics | MJCF (XML), URDF | High speed & accuracy |
| **Gazebo (GZ)** | Full ROS 2 integration, multi-robot systems, sensor pipelines | SDF, URDF | Realtime 3D GUI |
| **Webots** | Educational robotics, built-in sensor suites, easy GUI | PROTO, URDF | Realtime 3D GUI |

## Standard Simulation Loop Architecture

1. **Initialization**: Connect physics server (GUI or DIRECT headless mode).
2. **Environment Setup**: Load ground plane, water body, obstacles, and gravity vector ($\mathbf{g} = [0, 0, -9.81]$).
3. **Model Loading**: Load robot URDF/MJCF and set initial pose $[x, y, z, q_x, q_y, q_z, q_w]$.
4. **Dynamics Step**:
   * Calculate control inputs (thruster forces, motor torques, buoyancy, hydrodynamic damping).
   * Apply forces via `applyExternalForce` or motor controllers.
   * Step physics engine with fixed $\Delta t$ (e.g. $1/240\text{ s}$ or $1/100\text{ s}$).
5. **Telemetry & Sensor Query**: Read IMU linear acceleration, angular velocity, ray-test collision sensors.

## Helper Utilities & Examples

* **PyBullet Quad/ROV Simulation Template**: [`scripts/run_pybullet_sim.py`](./scripts/run_pybullet_sim.py)
* **MuJoCo MJCF Model**: [`examples/quad_mujoco.xml`](./examples/quad_mujoco.xml)

