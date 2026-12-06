# Open-Source Robotics & Autonomous Underwater Vehicle (AUV/ROV) Stack on M1 Mac

This guide provides a complete open-source and free toolchain for developing autonomous underwater robots, multirotors, and ROS 2 systems on **Apple Silicon (M1/M2/M3/M4 macOS)**.

---

## 1. Quick Architecture Overview

```
                      ┌──────────────────────────────────────────────┐
                      │             macOS (Apple Silicon M1)          │
                      ├──────────────────────────────────────────────┤
                      │  • Python Virtualenv (.venv)                 │
                      │    - NumPy, SciPy, Matplotlib                │
                      │    - PyBullet / MuJoCo (Native Physics)      │
                      │    - OpenCV (Underwater Color Recovery)       │
                      │    - Simple-PID & FilterPy (EKF Autonomy)    │
                      │    - PyMAVLink (ArduSub/PX4 Telemetry)       │
                      │  • Free Native CAD: FreeCAD, OpenSCAD, Blender│
                      │  • Ground Station: QGroundControl (Free/OSS) │
                      └──────────────────────┬───────────────────────┘
                                             │
                       Containerized Linux (ARM64 Docker / OrbStack)
                      ┌──────────────────────▼───────────────────────┐
                      │  • ROS 2 Humble / Jazzy                      │
                      │  • Gazebo Physics Simulation                 │
                      │  • RViz2 3D Robot Visualizer                 │
                      │  • noVNC Web Desktop (Access via Safari)     │
                      └──────────────────────────────────────────────┘
```

---

## 2. Essential Free & Open-Source Mac Apps

To install these, run Homebrew in Terminal:

```bash
# 1. Install Homebrew (if not already installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 2. Install Container Engine (OrbStack is fast & battery-friendly on M1, or Docker Desktop)
brew install --cask orbstack   # or: brew install --cask docker

# 3. Install Underwater Autopilot Ground Control Station
brew install --cask qgroundcontrol

# 4. Install 3D CAD & Mechanical Design Software
brew install --cask openscad
brew install --cask freecad
brew install --cask blender
```

---

## 3. ROS 2 Desktop & Gazebo with Web GUI (Zero-Config)

Native ROS 2 on macOS requires complex conda builds. The most stable industry standard on Apple Silicon is running Ubuntu ARM64 with ROS 2 and Gazebo inside a container with **noVNC** (web-based GUI).

### Starting the ROS 2 Environment:
```bash
cd docker
docker compose up -d
```

### Accessing RViz2 & Gazebo:
1. Open your browser on macOS and navigate to:
   **`http://localhost:6080`**
2. You will see an Ubuntu desktop directly in your browser.
3. Open a terminal inside the browser and launch ROS 2 tools:
   ```bash
   ros2 run rviz2 rviz2
   ```

---

## 4. Native Autonomous Underwater Tech in this Project (`rovc1`)

This workspace includes modular Python packages tailored for underwater robotics:

* **Depth Control (`src/autonomy/pid_depth_control.py`)**:
  Simulates or runs a closed-loop PID heave controller for depth hold and station keeping.
  ```bash
  .venv/bin/python src/autonomy/pid_depth_control.py
  ```

* **Underwater Vision (`src/vision/underwater_enhancement.py`)**:
  Performs white-balancing and CLAHE luminance enhancement to cut through murky/greenish water and restore red spectrum attenuation.
  ```bash
  .venv/bin/python src/vision/underwater_enhancement.py
  ```

* **Autopilot Telemetry (`src/telemetry/ardusub_telemetry.py`)**:
  Connects to ArduSub / PX4 SITL over MAVLink (UDP port 14550) to arm thrusters and send RC movement overrides.

---

## 5. Built-in Agent Skills

Your workspace is equipped with 4 custom AI engineering skills:
* **`robot-skeleton-kinematics`**: Generates and validates URDF/SDF kinematic models and inertia tensors.
* **`drone-rov-engineering`**: Calculates thrust, power budgets, buoyancy, and battery endurance.
* **`3d-cad-modeling`**: Generates parametric 3D CAD parts (OpenSCAD & CadQuery).
* **`physics-simulation`**: Runs PyBullet and MuJoCo physics simulations.

