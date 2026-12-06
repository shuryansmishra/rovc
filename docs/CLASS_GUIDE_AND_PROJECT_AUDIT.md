# ROV project: class guide, from first principles to the current implementation

## 1. What the project is

This project is a design workspace for a tethered remotely operated underwater vehicle (ROV). It combines mechanical design, actuator geometry, underwater dynamics, computer vision, mission logic, and simulation ideas. A tethered ROV differs from an autonomous underwater vehicle (AUV): the ROV usually receives power and commands through a cable, while an AUV carries its own energy and plans without a continuous human link.

The repository contains design documents, CAD, a URDF robot description, an SDF pool/model draft, Python controllers and simulations, and a MAVLink connection prototype. It does not contain a built robot, sensor logs, a complete ROS 2 package, or evidence of in-water trials. Treat dimensions, masses, performance percentages, cost, safety claims, and the competition task description as design assumptions until verified against the official rules and hardware.

## 2. The robot vocabulary

### 2.1 Coordinate frames and degrees of freedom

The model uses body axes approximately as follows: +X forward, +Y left, +Z up in the URDF convention. A vehicle can move in six ways:

| Degree of freedom | Meaning | Common short name |
| --- | --- | --- |
| Translation along X | Forward/backward | Surge |
| Translation along Y | Left/right | Sway |
| Translation along Z | Up/down | Heave |
| Rotation about X | Roll | Roll |
| Rotation about Y | Nose up/down | Pitch |
| Rotation about Z | Turn left/right | Yaw |

“Six-state model” and “six independently controllable degrees of freedom” are different claims. A simulator can store six pose coordinates even when the motor layout cannot command all six motions independently.

### 2.2 Forces and moments

A thruster produces a force vector. If its position from the robot’s center is **p** and its unit force direction is **d**, a force magnitude *u* produces force **d u** and moment **p × d u**. Put the force and moment contributions for every thruster into columns of a matrix **B**. Then:

`wrench = B × thruster_forces`

A wrench is the six-element vector `[Fx, Fy, Fz, Mx, My, Mz]`. To choose thruster forces for a desired wrench, the code computes a Moore–Penrose pseudoinverse solution `u = pinv(B) × wrench`. When a requested motion cannot be made by the geometry, the achieved wrench differs from the request; controllers should inspect that residual and motor saturation.

### 2.3 Buoyancy and stability

Water pushes upward with buoyancy `Fb = water_density × gravity × displaced_volume`. Vehicle weight is `W = mass × gravity`. Equal values give neutral buoyancy in the simplified static picture. If the center of buoyancy is above the center of gravity, a tilted vehicle tends to rotate upright, subject to the real shape and mass distribution. The paper’s numeric values are design calculations, not measurements of an assembled ROV.

### 2.4 Drag and added mass

Water resists motion. A useful first approximation has a term proportional to velocity and a term proportional to velocity squared. An underwater body also accelerates some nearby water; this is called added mass. The Python model includes diagonal added mass and linear/quadratic damping, but omits several coupled hydrodynamic terms. This makes it useful for learning controller structure, not for certifying performance.

## 3. Repository map and what is actually implemented

| Area | Files | Current status |
| --- | --- | --- |
| Thruster mixing | `src/control/thruster_allocation.py` | Builds the 6×6 geometry matrix, computes a pseudoinverse and proportionally scales over-limit motor forces. It does not contain a hardware fault detector. |
| ROV motion model | `src/simulation/rov_6dof_sim.py` | Reduced-order model with pose, velocity, added mass, damping, buoyancy restoring moments, and a simple tether drag term. Integrates using semi-implicit Euler, not RK4. |
| Gate mission | `src/simulation/gate_mission_sim.py` | Scripted PID guidance and a Monte Carlo runner. It checks lateral error at a plane; it is not a full contact simulation. |
| Mission FSM | `src/autonomy/mission_fsm.py` | Sequences states and emits setpoints. Sensor I/O, ROS message transport, thruster arming, and physical ballast actuation are not implemented here. |
| Depth control | `src/autonomy/pid_depth_control.py` | PID example/prototype; requires sign, units, saturation, timing, and sensor checks before hardware use. |
| Learned local movement | `src/autonomy/rl_collision_avoidance.py` | New tabular Q-learning policy for 2-D randomized circle arenas with a deterministic range-based action filter. |
| Learned model | `src/autonomy/rl_collision_policy.json` | Generated Q-table with 6,391 observed states from the default training run. Training seed is 17. It is a small policy table, not a neural network. |
| MAVLink | `src/telemetry/ardusub_telemetry.py` | Connection/arm/mode/RC override prototype. Heartbeat wait can block indefinitely; no full health/failsafe lifecycle is implemented. |
| Vision | `src/vision/` | Image enhancement and calibration experiments; no end-to-end target detector/localizer is connected to the mission FSM. |
| Robot model | `urdf/dtu_rovc2026.urdf` | CAD-like kinematic/inertial description draft. It is not automatically a working Gazebo underwater model. |
| Gazebo | `simulation/gazebo/` | World and robot drafts, plus a standalone HTML visualization. The SDF model has a hull/camera but no six simulated thruster actuators. Some pool-wall elements are malformed SDF link contents. |
| CAD and artwork | `cad/`, `output/`, root generators | Mechanical sources/exports and presentation/research graphics. Generated documents can contain older contradictory numbers. |

The four project skills in `.agents/skills/` cover ROV engineering, simulation, CAD, and robot kinematics. They were reviewed and are sufficient for this code/documentation work; no extra skill package was needed.

## 4. New reinforcement-learning movement controller

### 4.1 What reinforcement learning means

In reinforcement learning (RL), an agent repeatedly:

1. observes a state,
2. chooses an action,
3. receives a reward or penalty,
4. updates its action values to improve future choices.

Q-learning estimates `Q(state, action)`, the expected long-term reward of taking an action in a state. The update is:

`Q <- Q + alpha × (reward + gamma × max_future_Q - Q)`

`alpha` controls how quickly the estimate changes. `gamma` controls the value of future reward. During training, epsilon-greedy exploration sometimes tries a random safe action; exploration gradually decreases.

### 4.2 Observation and actions

The policy state is compact and discrete:

- The goal bearing is put into one of eight angular sectors.
- Eight range rays are each classified as near, medium, or far.
- Together these form a sparse state key; only states encountered during training need entries in the Q-table.

The nine actions are eight compass directions plus hold. The learned policy chooses a direction in the world frame. A small goal-progress term helps break oscillations between safe choices. A command adapter converts the direction to body-frame surge and sway velocity setpoints using the vehicle yaw, and requests a bounded yaw rate toward the world-frame goal bearing.

### 4.3 Training environment and reward

Training takes place in a lightweight 2-D kinematic arena. Each episode randomizes start/goal positions and circular obstacles. The agent receives reward for reducing distance to the goal, a larger reward for reaching the goal, and penalties for collisions, waiting, and extra steps. The default trainer uses 1,800 episodes and a fixed seed so the bundled table can be reproduced with the same Python/Numpy behavior.

This is not training in the 6-state hydrodynamics simulator. It does not model currents, sonar failure, vehicle inertia, thrust lag, 3-D obstacles, depth, tether forces, camera errors, or a real vehicle. The policy is a local navigation prototype, not a complete mission planner.

### 4.4 Collision shield

RL output alone is not treated as a safety guarantee. Before emitting a movement action, the controller checks the obstacle range in the chosen sector and both neighboring sectors. Directions inside the configured clearance are removed from the allowed action set. The learner can rank only the remaining directions. If no direction is clear, it issues a hold command. This is a simple proximity shield; it depends on current, correctly aligned range measurements and can stop in a dead end.

### 4.5 Connecting it to the mission

`ROVMissionFSM` loads `src/autonomy/rl_collision_policy.json` when available. If the file is absent or empty, the policy holds position. While in maze traversal, call `update()` with:

```python
sensors = {
    "obstacle_ranges_m": [3.0, 3.0, 1.2, 0.7, 0.9, 2.0, 3.0, 3.0],
    "goal_bearing_rad": 0.4,
    "yaw_rad": 0.1,
    "max_speed_m_s": 0.20,
}
```

`obstacle_ranges_m` must contain exactly eight values in metres, world-frame sectors starting at +X and increasing counterclockwise. `goal_bearing_rad` is also world-frame, with zero along +X. The mission response includes `surge_velocity_m_s`, `sway_velocity_m_s`, `yaw_rate`, `navigation_action`, and `collision_shield_active`. The surrounding autopilot integration must turn those velocity setpoints into bounded thruster commands. If range data or goal bearing is absent, maze velocity remains zero.

To retrain and replace the bundled table, run from the project root:

```bash
python3 src/autonomy/rl_collision_avoidance.py
```

For a deterministic end-to-end example that runs the gate controller and then feeds maze sensor data through the mission FSM and learned policy, run:

```bash
PYTHONPATH=src .venv/bin/python src/simulation/run_rovc_demo.py
```

The command writes replay data to `output/rov-demo-data.json`. The adjacent replay view shows the gate pass and maze episode; it is a single illustrative run, not a success-rate benchmark.

## 5. Problems found and changes made

| Problem | Why it matters | Resolution/status |
| --- | --- | --- |
| No RL or obstacle avoidance existed | Existing maze state had no movement policy or range-based collision behavior. | Added Q-learning, randomized training arenas, a range-based safe-action filter, a JSON policy, and FSM integration. |
| Simulator claimed RK4 but used semi-implicit Euler | Solver claims affect how results should be interpreted. | Corrected the docstring and documented the model limitations. |
| Report described proposed work and old simulation figures as validated evidence | It could mislead a class or judge. | Technical paper now labels the historic Monte Carlo table as unverified and the ROS nodes as intended architecture. Do not cite its percentages as results. |
| “6-DoF” actuation did not match the thruster geometry | Horizontal thrusters at z=0 cannot create roll/pitch; the two vertical thrusters at x=0 cannot create pitch. | Paper now explains the rank limitation. A revised thruster layout or explicit decision to omit pitch control is needed. |
| Mission throttle units were unsuitable for RL velocity outputs | Mixing metres per second and throttle/force could command an unsafe scale. | RL fields are separate explicit velocity setpoints. A verified low-level adapter is still required. |
| Missing range data could otherwise permit an unobserved move | The controller cannot assess unseen obstacles. | Maze policy commands zero velocity without its required range and goal observations. |
| Old PDFs, slide decks, and generators contain conflicting claims/cost/margins | Outputs were generated at different times and do not agree with the technical paper. | Corrected the principal PDF/presentation source text and added a README link to this audit. Existing prebuilt PDFs and PPTX files have not been regenerated and remain stale. |

## 6. Additional engineering issues still open

1. **No ROS package or nodes:** `package.xml`, `CMakeLists.txt`, ROS launch files, and the claimed autonomy nodes are absent. The Docker image creates an environment but does not compile or launch the project.
2. **SDF model incomplete:** Six thruster joints/plugins are not present in the SDF; the pool model has link content that does not follow the SDF visual/collision structure. Verify and repair it in the target Gazebo version.
3. **Coordinate convention mismatch:** The paper/world uses negative Z for underwater positions while the Python gate sim treats the depth target as positive Z. Choose a convention and convert at sensor/controller boundaries.
4. **Thruster authority and pitch:** Compute the rank and singular values of the actual allocation matrix, test all mission wrenches, include thrust signs/limits, and redesign the layout if pitch control is required.
5. **Collision geometry:** The Python gate simulation does not resolve vehicle-body contact with gate posts. Add vehicle footprint geometry and swept collision checks before reporting collision avoidance.
6. **RL coverage:** Test unseen layouts, narrow passages, all-blocked states, sensor dropout, noise, delay, and currents; compare against a non-learning baseline. Track collision count and goal rate, not just average reward.
7. **Hardware safety:** Add bounded command validation, stale-sensor timeout, leak/current/voltage checks, emergency stop, arm/disarm lifecycle, and an independently wired kill switch. Software ballast-drop logic does not prove a mechanical ballast release works.
8. **Reproducibility:** Store seeds, exact software versions, scenario definitions, raw episode/trial results, and model version beside any future performance report.
9. **Mass/geometry/material checks:** Reconcile CAD/URDF masses, buoyancy volume, pressure-hull safety factors, tether characteristics, and the bill of materials with purchased parts and measurements.
10. **Vision and depth:** Calibrate the actual camera/range pipeline and depth sensor; document units, sign, latency, uncertainty, and failure response.

## 7. Suggested class presentation flow

1. Explain the mission and the difference between ROV and AUV.
2. Draw the body coordinate frame and six possible motions.
3. Show how one thruster creates force and torque using `p × d`.
4. Build the allocation matrix and explain the pseudoinverse and rank limitation.
5. Explain buoyancy, drag, and why underwater simulation is approximate.
6. Introduce feedback control (the existing PID) versus learning by reward (new Q-learning).
7. Show the RL state, action set, reward, and safety shield.
8. Explain the code path from range observations through the mission FSM to velocity setpoints.
9. Separate what currently runs from what is only proposed.
10. Close with a validation plan and open engineering work rather than unsupported success percentages.

## 8. Short glossary

- **ROV:** Remotely operated underwater vehicle, commonly tethered.
- **AUV:** Autonomous underwater vehicle, usually untethered while operating.
- **Thruster:** Motor/propeller unit producing underwater force.
- **Wrench:** Combined force and moment command.
- **Allocation matrix:** Map from individual thruster force to vehicle wrench.
- **Pseudoinverse:** A least-squares way to find actuator commands when the system is redundant or rank deficient.
- **PID:** Feedback controller using present error, accumulated error, and rate of error change.
- **FSM:** Finite-state machine; a readable sequence of mission modes and transitions.
- **RL / Q-learning:** Learning action values by interacting with an environment and receiving rewards.
- **Safety shield:** A separate rule that filters unsafe learned actions before they become commands.
- **Range ray:** Distance measurement along a direction, often from sonar or lidar (lidar needs underwater suitability).
- **Domain randomization:** Changing environment parameters during training to expose a learner to varied cases.
- **Monte Carlo:** Repeating a simulation over sampled conditions. A count alone does not prove correctness; code, seeds, assumptions, and raw results matter.

## 9. References and learning starting points

- Fossen, *Handbook of Marine Craft Hydrodynamics and Motion Control* (vehicle frames and marine dynamics; cited by the project paper).
- Sutton and Barto, *Reinforcement Learning: An Introduction* (agent, reward, value functions, Q-learning).
- Read the local skills in `.agents/skills/physics-simulation/`, `robot-skeleton-kinematics/`, and `drone-rov-engineering/` for project-specific working conventions.
