---
name: drone-rov-engineering
description: >-
  Use this skill when designing, configuring, or controlling drones, UAVs, or underwater ROVs, including propulsion/thrust calculations, motor & ESC selection, flight controller setup (PX4, ArduPilot), and MAVLink communication.
---

# Drone & ROV Engineering Skill

This skill provides engineering procedures, formulas, and code templates for designing multirotor drones (UAVs) and underwater Remotely Operated Vehicles (ROVs).

## Core Engineering Principles

### 1. Aerial Multirotor Drones
* **Thrust-to-Weight Ratio (TWR)**:
  * Acrobatic / Racing: $\ge 4:1$
  * General Aerial Survey / Photography: $2:1$ to $2.5:1$
  * Hover Throttle Target: $\approx 50\%$ throttle
* **Total Thrust Needed**:
  $$\text{Thrust}_{\text{motor}} = \frac{M_{\text{total}} \times g \times \text{TWR}}{N_{\text{motors}}}$$
* **Flight Time Estimation**:
  $$\text{Flight Time (min)} = \frac{\text{Battery Capacity (Ah)} \times 60 \times 0.80}{\text{Total Hover Current (A)}}$$

### 2. Underwater ROVs
* **Neutral Buoyancy**: Vehicle weight $W = \rho_{\text{water}} \times V_{\text{displaced}} \times g$.
* **Stability Condition**: Center of Buoyancy ($B$) must be strictly **above** Center of Gravity ($G$) ($Z_B > Z_G$) to ensure self-righting stability.
* **Thruster Configurations**: Vectored 6-thruster or 8-thruster layouts allow decoupled 6-DoF control (surge, sway, heave, roll, pitch, yaw).

## Communication & Autopilot Protocols

* **Protocols**: MAVLink v2 over serial/UDP.
* **Firmwares**:
  * **PX4 Autopilot**: Modern modular architecture with microRTPS / ROS 2 bridge.
  * **ArduPilot / ArduSub**: Mature underwater vehicle and multirotor firmware.
* **Ground Control Stations**: QGroundControl (QGC), Mission Planner.

## Helper Utilities

* **Thrust & Power Calculator**: [`scripts/thrust_calc.py`](./scripts/thrust_calc.py)
* **MAVLink Python Controller**: [`examples/mavlink_telemetry.py`](./examples/mavlink_telemetry.py)

