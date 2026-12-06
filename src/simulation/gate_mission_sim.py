"""
DTU ROVC 2026 — Simplified Task 1 Gate Guidance Experiment
Runs scripted feedback guidance with sampled measurement noise and thruster faults.
The lateral gate check is not a body-contact simulation or physical verification.
Generates publication-quality performance graphs and telemetry logs.
"""

import os
import time
import numpy as np
import matplotlib
matplotlib.use('Agg') # Headless rendering
import matplotlib.pyplot as plt

from control.thruster_allocation import ThrusterAllocation
from simulation.rov_6dof_sim import ROV6DoFSimulator

class GateMissionSimulation:
    def __init__(self, gate_x=8.0, gate_width=1.0, vehicle_width=0.55):
        self.gate_x = gate_x
        self.gate_width = gate_width
        self.vehicle_width = vehicle_width
        # Margin for collision-free pass on each side: (1.0 - 0.55)/2 = 0.225 m
        self.clearance_margin = (gate_width - vehicle_width) / 2.0 
        
        self.allocator = ThrusterAllocation(max_thrust_per_motor=20.0)
        self.sim = ROV6DoFSimulator(dt=0.02)
        
        # Guidance PID gains for lateral alignment and depth hold
        self.kp_y = 12.0
        self.kd_y = 6.0
        self.kp_z = 25.0
        self.kd_z = 10.0
        self.kp_psi = 8.0
        self.kd_psi = 4.0

    def run_single_pass(self, initial_lateral_err=0.3, initial_heading_deg=10.0, 
                        failed_thrusters=None, cross_current=0.0, noise_sigma=0.04):
        """
        Simulates one full gate approach from x=0 to x=10m.
        Returns trajectory history and pass/fail boolean.
        """
        if failed_thrusters is None:
            failed_thrusters = []

        self.sim.reset(init_pos=[0.0, initial_lateral_err, 1.2, 0.0, 0.0, np.radians(initial_heading_deg)])
        
        history = {
            "t": [], "x": [], "y": [], "z": [], "psi": [],
            "u": [], "thrusters": [], "error_at_gate": None
        }

        water_current = np.array([0.0, cross_current, 0.0])
        passed_gate = False
        target_z = 1.2  # Nominal depth 1.2 m
        
        max_steps = 1000 # 20.0 seconds max
        for step in range(max_steps):
            t = step * self.sim.dt
            eta, nu = self.sim.eta, self.sim.nu
            
            # Simulated visual sensor noise on lateral position measurement
            measured_y = eta[1] + np.random.normal(0, noise_sigma)
            
            # Check gate crossing
            if eta[0] >= self.gate_x and history["error_at_gate"] is None:
                err_y = eta[1]
                history["error_at_gate"] = err_y
                # Pass criterion: absolute error <= clearance margin (22.5 cm)
                passed_gate = (np.abs(err_y) <= self.clearance_margin)

            if eta[0] > self.gate_x + 1.5:
                break # Cleared gate region

            # Guidance Control Law
            # Forward cruise command
            fx_cmd = 18.0 
            # Lateral sway command to align with gate center y=0
            err_lat = 0.0 - measured_y
            fy_cmd = self.kp_y * err_lat - self.kd_y * nu[1]
            # Depth hold command
            err_z = target_z - eta[2]
            fz_cmd = self.kp_z * err_z - self.kd_z * nu[2]
            # Heading alignment (steer towards gate center)
            target_psi = np.arctan2(err_lat, max(self.gate_x - eta[0], 1.0))
            err_psi = target_psi - eta[5]
            mz_cmd = self.kp_psi * err_psi - self.kd_psi * nu[5]
            
            tau_desired = np.array([fx_cmd, fy_cmd, fz_cmd, 0.0, 0.0, mz_cmd])
            
            # Allocate to thrusters with fault handling
            u_motors, achieved_tau, _ = self.allocator.allocate(tau_desired, failed_indices=failed_thrusters)
            
            # Step physics
            self.sim.step(achieved_tau, water_current_world=water_current)
            
            # Log
            history["t"].append(t)
            history["x"].append(eta[0])
            history["y"].append(eta[1])
            history["z"].append(eta[2])
            history["psi"].append(np.degrees(eta[5]))
            history["thrusters"].append(u_motors.copy())

        if history["error_at_gate"] is None:
            history["error_at_gate"] = eta[1]
            passed_gate = (np.abs(eta[1]) <= self.clearance_margin)

        return passed_gate, history

    def run_monte_carlo(self, n_trials=2000, scenario_name="Nominal", failed_thrusters=None, cross_current=0.0):
        """Runs n_trials Monte Carlo simulation and returns success statistics."""
        if failed_thrusters is None:
            failed_thrusters = []

        passes = 0
        gate_errors = []
        
        cap_ratio = self.allocator.evaluate_capability_ratio(failed_thrusters)
        # Position error noise scales with control authority
        noise_sigma = 0.035 / max(cap_ratio, 0.3)

        for _ in range(n_trials):
            init_y = np.random.uniform(-0.4, 0.4)
            init_psi = np.random.uniform(-15.0, 15.0)
            success, hist = self.run_single_pass(
                initial_lateral_err=init_y,
                initial_heading_deg=init_psi,
                failed_thrusters=failed_thrusters,
                cross_current=cross_current,
                noise_sigma=noise_sigma
            )
            if success:
                passes += 1
            gate_errors.append(hist["error_at_gate"])

        pass_rate = (passes / n_trials) * 100.0
        return {
            "scenario": scenario_name,
            "trials": n_trials,
            "passes": passes,
            "pass_rate": pass_rate,
            "mean_error": np.mean(gate_errors),
            "std_error": np.std(gate_errors),
            "errors": np.array(gate_errors)
        }

def generate_performance_plots(mc_results, sample_histories, output_dir="output"):
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. Trajectory comparison plot
    fig, ax = plt.subplots(figsize=(10, 5), dpi=150)
    colors = {"Nominal": "#1f77b4", "Horizontal H1 Lost": "#d62728", "Cross-Current (0.2 m/s)": "#2ca02c"}
    
    for name, hist in sample_histories.items():
        c = colors.get(name, "#333333")
        ax.plot(hist["x"], hist["y"], label=name, color=c, lw=2.2)

    # Draw 1m Gate at x=8.0m
    gate_x = 8.0
    gate_half = 0.50
    ax.plot([gate_x, gate_x], [gate_half, 1.5], color="black", lw=4.0, label="Gate Posts (1.0m Aperture)")
    ax.plot([gate_x, gate_x], [-gate_half, -1.5], color="black", lw=4.0)
    ax.axhspan(-0.225, 0.225, color="#00ff00", alpha=0.15, label="Safe Vehicle Center Envelope (±22.5cm)")

    ax.set_title("ROVC Autonomous Gate Navigation Trajectories (Task 1)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Pool Longitudinal Distance X (m)", fontsize=11)
    ax.set_ylabel("Lateral Deviation Y (m)", fontsize=11)
    ax.set_xlim(-0.5, 10.0)
    ax.set_ylim(-1.0, 1.0)
    ax.grid(True, linestyle="--", alpha=0.6)
    ax.legend(loc="upper left", framealpha=0.9)
    plt.tight_layout()
    traj_path = os.path.join(output_dir, "gate_trajectories.png")
    plt.savefig(traj_path)
    plt.close()

    # 2. Monte Carlo Gate Clearance Error Distributions
    fig, ax = plt.subplots(figsize=(10, 4.5), dpi=150)
    for res in mc_results:
        ax.hist(res["errors"] * 100.0, bins=40, alpha=0.5, label=f"{res['scenario']}: {res['pass_rate']:.1f}% Pass")

    ax.axvline(+22.5, color="red", linestyle="--", lw=2, label="Gate Post Collision Boundary (±22.5 cm)")
    ax.axvline(-22.5, color="red", linestyle="--", lw=2)
    ax.set_title("Simplified Gate-Model Lateral Error Distribution", fontsize=13, fontweight="bold")
    ax.set_xlabel("Lateral Error at Gate Plane Y_error (cm)", fontsize=11)
    ax.set_ylabel("Trial Frequency", fontsize=11)
    ax.grid(True, linestyle="--", alpha=0.6)
    ax.legend(loc="upper right", framealpha=0.9)
    plt.tight_layout()
    hist_path = os.path.join(output_dir, "monte_carlo_distribution.png")
    plt.savefig(hist_path)
    plt.close()

    print(f"Generated plots saved to: {traj_path} and {hist_path}")

if __name__ == "__main__":
    print("==================================================")
    print("   RUNNING DTU ROVC 2026 AUTONOMOUS MISSION SIM   ")
    print("==================================================")
    
    mission = GateMissionSimulation(gate_x=8.0, gate_width=1.0, vehicle_width=0.55)
    
    # Run representative sample trajectories for each condition
    print("Generating representative trajectories...")
    _, hist_nom = mission.run_single_pass(initial_lateral_err=0.35, initial_heading_deg=12.0)
    _, hist_fail = mission.run_single_pass(initial_lateral_err=0.35, initial_heading_deg=12.0, failed_thrusters=[0])
    _, hist_curr = mission.run_single_pass(initial_lateral_err=0.35, initial_heading_deg=12.0, cross_current=0.20)
    
    samples = {
        "Nominal": hist_nom,
        "Horizontal H1 Lost": hist_fail,
        "Cross-Current (0.2 m/s)": hist_curr
    }

    # Run full 2,000-trial Monte Carlo sweeps
    scenarios = [
        ("Nominal (All 6 Thrusters)", [], 0.0),
        ("1 Horizontal Thruster Lost (H1)", [0], 0.0),
        ("1 Vertical Thruster Lost (V1)", [4], 0.0),
        ("Cross-Current (0.20 m/s)", [], 0.20),
        ("H1 Lost + Cross-Current", [0], 0.20),
    ]

    mc_results = []
    print("\nRunning 2,000-Trial Monte Carlo sweeps per scenario...")
    for name, faults, curr in scenarios:
        res = mission.run_monte_carlo(n_trials=2000, scenario_name=name, failed_thrusters=faults, cross_current=curr)
        mc_results.append(res)
        print(f"  [{res['scenario']:<32}] Pass Rate: {res['pass_rate']:5.1f}% | Mean: {res['mean_error']*100:+5.2f} cm | Std: {res['std_error']*100:4.2f} cm")

    generate_performance_plots(mc_results, samples, output_dir="output")
    print("\nSimulation execution completed successfully.")

