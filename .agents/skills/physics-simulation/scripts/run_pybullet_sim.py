#!/usr/bin/env python3
"""
PyBullet Simulation Runner
Loads a robot URDF, applies gravity/forces, and runs stepping loop with telemetry output.
"""

import sys
import time

try:
    import pybullet as p
    import pybullet_data
except ImportError:
    p = None

def run_simulation(urdf_path, headless=True, duration_sec=5.0):
    if p is None:
        print("PyBullet not installed. Install with `pip install pybullet`.")
        return

    mode = p.DIRECT if headless else p.GUI
    physics_client = p.connect(mode)
    p.setAdditionalSearchPath(pybullet_data.getDataPath())
    p.setGravity(0, 0, -9.81)

    plane_id = p.loadURDF("plane.urdf")
    print(f"Loading robot URDF: {urdf_path}")
    
    start_pos = [0, 0, 0.5]
    start_orientation = p.getQuaternionFromEuler([0, 0, 0])
    robot_id = p.loadURDF(urdf_path, start_pos, start_orientation)

    num_joints = p.getNumJoints(robot_id)
    print(f"Robot loaded (ID: {robot_id}) with {num_joints} joints.")

    dt = 1.0 / 240.0
    p.setTimeStep(dt)

    total_steps = int(duration_sec / dt)
    print(f"Running simulation for {duration_sec}s ({total_steps} steps)...")

    for step in range(total_steps):
        # Example upward thrust force applied at base link to test levitation/hover
        p.applyExternalForce(robot_id, -1, [0, 0, 45.0], [0, 0, 0], p.LINK_FRAME)
        p.stepSimulation()

        if step % 240 == 0:
            pos, orn = p.getBasePositionAndOrientation(robot_id)
            vel, ang_vel = p.getBaseVelocity(robot_id)
            print(f"t={step*dt:4.1f}s | Pos: [{pos[0]:.2f}, {pos[1]:.2f}, {pos[2]:.2f}] | Z-Vel: {vel[2]:.2f} m/s")

        if not headless:
            time.sleep(dt)

    p.disconnect()
    print("Simulation completed.")

if __name__ == "__main__":
    urdf = sys.argv[1] if len(sys.argv) > 1 else "../robot-skeleton-kinematics/examples/rov_skeleton.urdf"
    run_simulation(urdf, headless=True)

