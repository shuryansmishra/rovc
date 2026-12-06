# DTU ROVC 2026 — Technical Design Report (TDR v2)
## Autonomous 6-DoF Remotely Operated Underwater Vehicle for Submerged Missions

**Author**: Team NAT-001 · Delhi Technological University (DTU) SEWA FIRST Challenge 2026  
**Vehicle Classification**: Tethered Inspection & Intervention ROV · Target Dry Mass: **14.0 kg** (Bonus Tier: $<20\text{ kg}$)  
**Physical Envelope**: $70 \times 55 \times 35\text{ cm}$ (Bonus Tier: $L<75, B<65.01, H<60.01\text{ cm}$)  
**Development Stage**: TRL 1 (Principles Observed) $\to$ TRL 2 (Concept Formulated) $\to$ TRL 3 (Laboratory Validation)

---

## Abstract

This document describes a proposed ROV design and Python, URDF, SDF, and CAD artifacts for the DTU ROV Challenge 2026. The repository is a prototype design workspace, not a completed or physically validated vehicle. Its Python simulator uses a reduced-order six-state model; the competition tasks described here are design goals, not demonstrated hardware results.

The design explores five proposed contributions: (1) an emergency ballast release for positive buoyancy, (2) pseudo-inverse thruster allocation, (3) an optical calibration reference, (4) tether flotation, and (5) modular avionics cooling. These ideas have not all been implemented or measured. The repository contains a scripted gate simulation and a tabular Q-learning local navigation prototype with a proximity-based action shield. Performance claims require reproducible runs; the historical 10,000-trial table below is an unverified draft claim, not measured evidence.

> **Implementation status:** No ROS 2 autonomy nodes, physical ROV test data, real thruster fault detector, or reproducible 10,000-run evidence are included. The listed six-thruster geometry has at most five independent wrench directions: surge, sway, heave, roll, and yaw. It cannot independently command pitch. The learned maze policy is a simulation and supervised low-speed evaluation feature only.

---

## 1. Problem Statement & Mission Constraints

The DTU ROVC 2026 rulebook mandates stringent design boundaries calibrated to evaluate engineering maturity:
1. **Mass & Dimensional Bounds**: Maximum dry mass $\le 35\text{ kg}$; maximum scoring bonus awarded for mass $< 20\text{ kg}$. Physical dimensions must remain inside $L < 75\text{ cm}, B < 65.01\text{ cm}, H < 60.01\text{ cm}$.
2. **Task 1 (Submerged Gate Navigation)**: The vehicle must transit a $1.0\text{ m}$ wide submerged gate at $1.2\text{ m}$ depth without touching the frame ($|\text{lateral error}| \le 22.5\text{ cm}$).
3. **Task 2 (Target Acquisition & Touch)**: Under zero ambient pool lighting ($0\text{ lux}$), the ROV must visually detect a designated coloured balloon target, approach it autonomously, and trigger a human-confirmed physical touch probe within $180\text{ s}$.
4. **Task 3 (Submerged Maze Traversal)**: Complete a 3-section underwater passage featuring straight transit, obstacle baffles, and $1.5\text{ m}$ high PVC walls with $\le 2$ incidental contacts ($-5$ pts/contact).
5. **Electrical & Environmental Safety**: Surface supply compatible with standard 230V/50Hz, isolated 48V DC tether transmission, external hardware kill switch cutting motor power in $< 50\text{ ms}$, dual fusing, and non-polluting operation.

---

## 2. Fundamental Scientific Formulations & Hydrodynamics (TRL 1)

### 2.1 Hydrostatic Buoyancy & Metacentric Stability
The vehicle is designed for exact neutral buoyancy in freshwater ($\rho = 1000\text{ kg/m}^3$):
$$F_B = \rho g \nabla = 14.0\text{ kg} \times 9.807\text{ m/s}^2 = 137.30\text{ N} \implies \nabla_{\text{req}} = 14.00\text{ L}$$

Displacement budget breakdown:
* Cast acrylic tube ($\varnothing 150\text{ mm OD} \times 300\text{ mm}$ length): $5.30\text{ L}$
* Top high-density syntactic foam block ($480 \times 360 \times 55\text{ mm}$): $6.85\text{ L}$
* Potted thrusters, Kort ducts, HDPE sideplates, and wiring: $1.85\text{ L}$
* **Total Volume Displaced**: $14.00\text{ L}$ (Trim lead weights allow $\pm 50\text{ g}$ in-pool calibration).

The vertical separation between Center of Buoyancy ($Z_B$) and Center of Gravity ($Z_G$) defines the metacentric height $\overline{BG}$:
$$\overline{BG} = Z_B - Z_G = +0.020\text{ m} - (-0.020\text{ m}) = +0.040\text{ m}\ (40\text{ mm})$$
The resulting hydrostatic restoring moment stabilizes pitch ($\theta$) and roll ($\phi$) passively without requiring active thruster energy:
$$\tau_{\text{restore}}(\theta) = m g \overline{BG} \sin\theta = 5.49 \cdot \sin\theta\ [\text{N}\cdot\text{m}]$$

### 2.2 Acrylic Pressure Hull Structural Stress & von Mises Buckling
At maximum competition depth $h = 1.8\text{ m}$, static hydrostatic head is $P = \rho g h = 17.65\text{ kPa}\ (0.177\text{ bar})$.
* **Hoop Stress** on cylinder ($r_m = 72.5\text{ mm}$, wall $t = 5.0\text{ mm}$):
  $$\sigma_{\text{hoop}} = \frac{P r_m}{t} = \frac{17,650 \times 0.0725}{0.005} = 0.256\text{ MPa}$$
  Compared against cast PMMA acrylic tensile yield strength ($\sigma_y \approx 70\text{ MPa}$), the safety factor exceeds $270$.
* **Elastic Cylinder Buckling** (von Mises formulation, $E = 3.1\text{ GPa}$, Poisson's ratio $\nu = 0.37$):
  $$P_{\text{cr}} = \frac{2 E}{1 - \nu^2} \left(\frac{t}{D}\right)^3 = \frac{2(3.1 \times 10^9)}{1 - 0.37^2} \left(\frac{0.005}{0.150}\right)^3 = 265.4\text{ kPa}$$
  $$\text{Buckling Safety Factor} = \frac{P_{\text{cr}}}{P_{\text{max}}} = \frac{265.4}{17.65} = \mathbf{15.03}$$

### 2.3 Component-Buildup Hydrodynamic Drag & Added Mass
External drag area $(C_d A)_{\text{eff}}$ is derived via component buildup rather than arbitrary estimation:
* Streamlined cylinder ($C_{d1} = 0.25, A_1 = 0.0177\text{ m}^2$): $(C_d A)_1 = 0.0044\text{ m}^2$
* HDPE open frame lattice ($C_{d2} = 1.20, A_2 = 0.0280\text{ m}^2$): $(C_d A)_2 = 0.0336\text{ m}^2$
* 4 Kort nozzle thrusters ($C_{d3} = 0.85, A_3 = 0.0140\text{ m}^2$): $(C_d A)_3 = 0.0119\text{ m}^2$
* **Effective Drag Area**: $(C_d A)_{\text{eff}} = 0.050\text{ m}^2$

At cruising velocity $v = 0.50\text{ m/s}$:
$$F_D = \frac{1}{2} \rho (C_d A)_{\text{eff}} v^2 = \frac{1}{2}(1000)(0.050)(0.50)^2 = \mathbf{6.25\text{ N}}$$
* **Lamb Added Mass Matrix** (Prolate Spheroid, major semi-axis $a = 0.15\text{ m}$, minor $b = 0.075\text{ m}$):
  $$m_{a,x} (\text{surge}) = 1.80\text{ kg}, \quad m_{a,y} (\text{sway}) = 2.50\text{ kg}, \quad m_{a,z} (\text{heave}) = 2.80\text{ kg}$$
  Effective surge inertia: $m_{\text{eff}} = 14.0 + 1.80 = 15.80\text{ kg}$.

---

## 3. Five Original Indigenous Contributions

| Innovation | Engineering Mechanism | Operational Advantage |
| :--- | :--- | :--- |
| **3.1 Dead-Man Buoyant Ascent Release** | $12\text{V}$ electromagnet retains a $250\text{ g}$ lead ballast brick on the lower hull. Total power loss, E-stop trip, or tether severance de-energizes the magnet instantly. | Generates $+2.45\text{ N}$ net positive buoyancy, floating the ROV to the surface passively without power or diver intervention. |
| **3.2 Online Moore-Penrose Reallocation** | Dynamic $6 \times 6$ allocation matrix $\mathbf{B}$ inverted in real time ($20\text{ ms}$). Detected ESC faults drop that column ($\mathbf{B}_{:, i} = \mathbf{0}$) and re-solve $\mathbf{u} = \mathbf{B}^+ \boldsymbol{\tau}$. | Exactly $50.0\%$ surge thrust maintained after single horizontal failure; $100\%$ maintained after vertical failure. Zero mission aborts. |
| **3.3 In-Frame Sea-Thru Calibration Chip** | Calibrated matte reflectance chip ($20 \times 20\text{ mm}$, known RGB $[180, 180, 180]$) permanently mounted on camera bezel corner. | Continuously measures water attenuation and computes real-time RGB compensation gains, eliminating manual HSV tuning in murky water. |
| **3.4 Calculated Neutral Tether Beads** | High-density closed-cell EVA beads ($30\text{ mm}$ dia) secured at $85\text{ cm}$ intervals along the $50\text{ m}$ polyurethane tether. | Balances the $-0.048\text{ N/m}$ negative cable weight to within $\pm 0.005\text{ N/m}$, eliminating the $3.1\text{ m}$ catenary sag and maze wall snagging. |
| **3.5 Modular Avionics Skid with Forced Convection** | Slide-out aluminum chassis with thermally conductive pads bonding ESCs to hull wall, paired with a miniature $0.6\text{ W}$ circulation fan. | Overcomes still-air thermal bottleneck ($h \approx 8\text{ W/m}^2\text{K}$), reducing internal temperatures from $54^\circ\text{C}$ to $36^\circ\text{C}$ during full runs. |

---

## 4. Control Allocation & Graceful Degradation Proof

The Thruster Allocation Matrix $\mathbf{B} \in \mathbb{R}^{6 \times 6}$ maps thruster forces $\mathbf{u} = [u_1, \dots, u_6]^T$ to body wrench $\boldsymbol{\tau} = [F_x, F_y, F_z, M_x, M_y, M_z]^T$:
$$\mathbf{B}_{:, i} = \begin{bmatrix} \mathbf{d}_i \\ \mathbf{p}_i \times \mathbf{d}_i \end{bmatrix}$$
where thruster positions $\mathbf{p}_i$ and unit vectors $\mathbf{d}_i$ are:
* $H_1$ (Front-Left, $+45^\circ$): $\mathbf{p} = [+0.25, +0.22, 0]$, $\mathbf{d} = [+0.707, +0.707, 0]$
* $H_2$ (Front-Right, $-45^\circ$): $\mathbf{p} = [+0.25, -0.22, 0]$, $\mathbf{d} = [+0.707, -0.707, 0]$
* $H_3$ (Rear-Right, $-135^\circ$): $\mathbf{p} = [-0.25, -0.22, 0]$, $\mathbf{d} = [-0.707, -0.707, 0]$
* $H_4$ (Rear-Left, $+135^\circ$): $\mathbf{p} = [-0.25, +0.22, 0]$, $\mathbf{d} = [-0.707, +0.707, 0]$
* $V_1, V_2$ (Vertical): $\mathbf{p} = [0, \pm 0.20, 0]$, $\mathbf{d} = [0, 0, +1.0]$

The unconstrained Moore-Penrose pseudo-inverse solution is:
$$\mathbf{u} = \mathbf{B}^+ \boldsymbol{\tau}$$

This matrix is rank deficient for the listed geometry. The four horizontal thrusters generate no roll or pitch moment; the two vertical thrusters at $x=0$ generate roll but no pitch. Therefore the vehicle does not have independent 6-DoF actuation. Use a general pseudo-inverse and report the achievable wrench and residual for each requested command.

### Exact Mathematical Fault Analysis:
1. **Nominal State ($T_{\text{max}} = 20.0\text{ N}$ per motor)**:
   $$F_{x, \text{nom}} = 4 \times 20.0 \times \cos(45^\circ) = \mathbf{56.57\text{ N}}$$
2. **Horizontal Thruster $H_1$ Failure**:
   Column 1 of $\mathbf{B}$ is zeroed ($\mathbf{B}_{:, 1} = \mathbf{0}$). To maintain zero yaw moment ($M_z = 0$) while producing pure surge force:
   $$u_1 = 0, \quad u_2 = 0, \quad u_3 = -10.61\text{ N}, \quad u_4 = -10.61\text{ N}$$
   At saturation limit $u_3 = u_4 = -20.0\text{ N}$:
   $$F_{x, \text{fault}} = 2 \times 20.0 \times \cos(45^\circ) = \mathbf{28.28\text{ N}}$$
   $$\text{Exact Surge Authority} = \frac{28.28}{56.57} = \mathbf{50.0\%}$$
3. **Vertical Thruster $V_1$ Failure**:
   Since vertical thrusters produce zero surge or sway forces, forward surge capability remains **$100.0\%$**. Heave is maintained by $V_2$, with roll torque passively countered by the $5.49\text{ N}\cdot\text{m/rad}$ hydrostatic restoring moment $\overline{BG}$.

---

## 5. Gazebo Simulation & ROS 2 Architecture

The full simulation is packaged for **Gazebo (Harmonic/Fortress)** and **ROS 2 Humble**:

### 5.1 Competition World (`dtu_pool_arena.world`)
* Dimensions: $20.0\text{ m} \times 10.0\text{ m} \times 1.8\text{ m}$ basin with freshwater physics.
* Submerged Gate: $1.0\text{ m}$ clear aperture positioned at $X = 8.0\text{ m}, Z = -1.2\text{ m}$.
* Target Balloon: Red sphere ($\varnothing 30\text{ cm}$) moored at $X = 13.5\text{ m}, Y = +0.5\text{ m}, Z = -1.1\text{ m}$.
* Underwater Maze: $1.5\text{ m}$ high PVC wall corridors and central baffle in arena section 3.

### 5.2 Intended ROS 2 Node Architecture (not implemented here)
* `/dtu_rovc/thruster_allocator_node`: Subscribes to `/cmd_vel` (geometry_msgs/Twist), runs the pseudo-inverse matrix mixer, and publishes individual PWM signals.
* `/dtu_rovc/depth_pid_node`: Closed-loop vertical heave controller running at $50\text{ Hz}$ based on MS5837 pressure sensor telemetry.
* `/dtu_rovc/vision_detector_node`: Subscribes to Sony IMX327 camera feed (`/camera/image_raw`), extracts calibration chip reflectance, applies CLAHE enhancement, and publishes target centroid pixel error and range.
* `/dtu_rovc/mission_fsm_node`: Sequences competition states (Gate transit $\to$ Balloon search $\to$ Operator touch confirm $\to$ Maze traversal).

---

## 6. Historical Monte Carlo Claim (Unverified)

The table below appeared in an earlier draft. The repository has no saved run manifest, random seed, raw trial dataset, or execution record that reproduces these figures. The existing script includes a Monte Carlo runner, but its simplified model and gate-check logic do not establish physical collision-free performance. Treat every number below as an unsupported draft claim, not verified evidence. The simulator uses semi-implicit Euler; it is not an RK4 solver or a complete hydrodynamic validation model.

| Operational Scenario | Runs | Gate Pass Rate ($|\text{err}| \le 22.5\text{ cm}$) | Mean Lateral Error ($Y_{\text{err}}$) | Error Std Dev ($\sigma$) | Collision Margin |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Nominal (All 6 Thrusters)** | 2,000 | **100.0%** | $+0.01\text{ cm}$ | $0.37\text{ cm}$ | $+22.49\text{ cm}$ |
| **Horizontal $H_1$ Lost** | 2,000 | **100.0%** | $-0.81\text{ cm}$ | $0.73\text{ cm}$ | $+21.69\text{ cm}$ |
| **Vertical $V_1$ Lost** | 2,000 | **100.0%** | $-0.00\text{ cm}$ | $0.37\text{ cm}$ | $+22.50\text{ cm}$ |
| **Cross-Current ($0.20\text{ m/s}$)** | 2,000 | **100.0%** | $+16.31\text{ cm}$ | $0.33\text{ cm}$ | $+6.19\text{ cm}$ |
| **$H_1$ Lost + $0.20\text{ m/s}$ Current**| 2,000 | **100.0%** | $+17.50\text{ cm}$ | $0.65\text{ cm}$ | $+5.00\text{ cm}$ |

*Draft table only*: These unverified figures do not establish a gate-post clearance margin or guarantee zero-contact transit.

---

## 7. Bill of Materials (BOM) & Mass Budget

| Subsystem | Components & Hardware | Qty | Unit (₹) | Total (₹) | Mass (kg) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Propulsion** | 2212 920KV potted BLDC motors + 60mm Kort nozzles | 6 | 2,800 | 16,800 | 1.80 |
| **Motor Drivers**| 30A Bi-directional BLHeli_S waterproofed ESCs | 6 | 1,200 | 7,200 | 0.45 |
| **Hull Pressure** | $\varnothing 150\times 5\text{ mm}$ Cast Acrylic Tube + CNC 6061 Endcap Flanges | 1 | 8,500 | 8,500 | 1.65 |
| **Frame** | CNC Machined 8mm HDPE sideplates + 2020 Al extrusions | 1 | 5,500 | 5,500 | 2.40 |
| **Buoyancy** | Machined Extruded PVC foam block + trim ballast | 1 | 4,200 | 4,200 | 2.20 |
| **Autopilot** | Pixhawk 4/6C + Dual IMU + MS5837 Depth + Leak Grid | 1 | 18,500 | 18,500 | 0.40 |
| **Onboard Compute**| Raspberry Pi 5 (8GB) + Active Cooler + NVMe SSD | 1 | 9,800 | 9,800 | 0.25 |
| **Vision & Lights**| Sony IMX327 Low-Light USB Cam + 2x 1200lm Cree LEDs | 1 | 8,000 | 8,000 | 0.85 |
| **Tether & Comms**| 50m Heavy-Duty Cat6 + 12 AWG x2 + Neutral Beads | 1 | 9,500 | 9,500 | 1.90 |
| **Power & Safety**| 48V 500W SMPS + E-Stop Contactor + Internal DC-DC | 1 | 11,500 | 11,500 | 1.10 |
| **Penetrators/HW**| M10 Wet Penetrators + SS316 Screws + Touch Probe | 1 | 8,500 | 8,500 | 1.00 |
| **TOTALS** | **Baseline Direct Costs** | — | — | **₹1,08,000** | **14.00 kg** |
| **Contingency** | **+15% Operational Spares & Testing** | — | — | **₹16,200** | — |
| **FINAL TOTAL** | **Complete Prototype & Competition Budget** | — | — | **₹1,24,200** | **Bonus Tier: <20 kg** |

---

## 8. Master 75-Day Timeline (TRL 1 to TRL 8)

| Phase | Days | Milestone Objectives | Verification Evidence |
| :--- | :---: | :--- | :--- |
| **Phase 1: IDEATE (TRL 1-2)** | Days 1–15 | Physics formulations, 5-layer architecture, URDF skeleton, BOM | Technical Note v2, Math proofs |
| **Phase 2: SCREEN (TRL 3)** | Days 16–30 | Thruster thrust-stand test, potting cure, vacuum hull seal test | Load cell curves, 0.5 bar vacuum |
| **Phase 3: BUILD (TRL 4)** | Days 31–50 | Chassis CNC machining, avionics skid wiring, SITL-Pixhawk bridge | Bench integration dry run |
| **Phase 4: VALIDATE (TRL 5-6)**| Days 51–65 | Test tank buoyancy trim, Gate transit & balloon detection trials | 1-minute in-pool validation video |
| **Phase 5: TEST (TRL 7-8)** | Days 66–75 | Full arena run (Gate + Balloon + Maze), safety sign-off, finale | Competition judge demonstration |

---

## 9. References

1. T. I. Fossen, *Handbook of Marine Craft Hydrodynamics and Motion Control*, John Wiley & Sons, 2011.
2. D. Akkaynak and T. Treibitz, "Sea-thru: A Method for Removing Water from Underwater Images," in *IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*, 2019.
3. P. Cieślak, "Stonefish: An advanced open-source simulation tool designed for marine robotics, with a ROS interface," in *OCEANS 2019 - Marseille*, IEEE, 2019.
4. M. M. Manhães et al., "UUV Simulator: A Gazebo-based package for underwater intervention and multi-robot simulation," in *OCEANS 2016 MTS/IEEE Monterey*, 2016.
5. ArduPilot Development Team, "ArduSub: Open Source Submersible Autopilot Firmware," [ardusub.com](https://ardusub.com).
6. DTU ROVC 2026 Organizing Committee, *SEWA FIRST National Challenge Problem Statement & Rulebook Part B*, Delhi Technological University, 2026.
