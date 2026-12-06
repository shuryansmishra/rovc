# DTU ROVC project workspace

This folder contains a proposed student ROV design, Python prototypes, CAD exports, and presentation/research material. It is **not a complete ROS 2 robot package** and the vehicle has not been physically validated based on the evidence stored here. Read [the class guide and engineering audit](docs/CLASS_GUIDE_AND_PROJECT_AUDIT.md) before using claims from older PDFs, slide decks, or scripts.

## Current working software

- Thruster force allocation: `src/control/thruster_allocation.py`
- Reduced-order ROV dynamics: `src/simulation/rov_6dof_sim.py`
- Scripted gate mission and legacy Monte Carlo runner: `src/simulation/gate_mission_sim.py`
- Mission state machine: `src/autonomy/mission_fsm.py`
- **New** tabular Q-learning local navigation and proximity shield: `src/autonomy/rl_collision_avoidance.py`
- **New** generated Q-table: `src/autonomy/rl_collision_policy.json`

The learned maze controller expects eight obstacle ranges in metres in the world frame, starting at +X and increasing counterclockwise, plus a world-frame goal bearing and vehicle yaw in radians. In `ROVMissionFSM`, provide sensor keys `obstacle_ranges_m`, `goal_bearing_rad`, and optionally `yaw_rad` and `max_speed_m_s`. The returned maze fields `surge_velocity_m_s` and `sway_velocity_m_s` are velocity setpoints; an adapter to a real autopilot/controller is still required. If the policy file, ranges, or goal bearing are unavailable, it commands zero maze velocity.

## Train or refresh the policy

From this directory:

```bash
python3 src/autonomy/rl_collision_avoidance.py
```

This trains Q-learning in randomized 2-D circle-obstacle arenas and overwrites the JSON table beside the script. It does not train the full 6-DoF vehicle model, learn from real sensor data, or provide a certified collision guarantee. Review the guide before testing on hardware.

## Run the deterministic demo

```bash
PYTHONPATH=src .venv/bin/python src/simulation/run_rovc_demo.py
```

This runs one gate-guidance pass and one learned maze episode through the mission FSM, then writes `output/rov-demo-data.json`. Open `output/rov-demo.html` in Codex to play the replay. The gate stage checks lateral alignment; the maze stage uses the simplified 2-D training arena.

## Project layout

| Path | Contents |
| --- | --- |
| `.agents/skills/` | Project-provided ROV, physics simulation, CAD, and kinematics instructions |
| `src/autonomy/` | Mission state machine, depth PID, learned local navigation |
| `src/control/` | Thruster allocation |
| `src/simulation/` | Python dynamics and gate scenario |
| `src/vision/` | Underwater image enhancement and calibration prototypes |
| `src/telemetry/` | MAVLink/ArduSub connection prototype |
| `urdf/`, `simulation/gazebo/` | Robot and pool model drafts |
| `cad/` | OpenSCAD sources and exported CAD assets |
| `docs/` | Technical paper and teaching/audit guide |
| `output/`, root generators | Previously generated imagery, PDFs, and presentations; some claims are stale |

Dependencies are listed in `requirements.txt`. The ROS 2 Docker environment is a separate Linux desktop setup; autonomy nodes and a built ROS package are not included yet.
