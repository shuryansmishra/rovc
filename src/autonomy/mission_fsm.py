"""
DTU ROVC 2026 — Master Autonomous Mission Finite State Machine (FSM)
Orchestrates Task 1 (Gate), Task 2 (Balloon Search & Touch), Task 3 (Maze Walk),
and fail-safe dead-man ballast drop logic according to competition rules.
"""

import time
import os
import numpy as np

try:
    from .rl_collision_avoidance import RLCollisionAvoidance
except ImportError:  # Direct execution from this folder
    from rl_collision_avoidance import RLCollisionAvoidance

class MissionState:
    PRECHECK = "PRECHECK"
    TASK1_GATE_APPROACH = "TASK1_GATE_APPROACH"
    TASK1_GATE_TRANSIT = "TASK1_GATE_TRANSIT"
    TASK2_BALLOON_SEARCH = "TASK2_BALLOON_SEARCH"
    TASK2_BALLOON_APPROACH = "TASK2_BALLOON_APPROACH"
    TASK2_OPERATOR_CONFIRM = "TASK2_OPERATOR_CONFIRM"
    TASK2_TOUCH_EXECUTE = "TASK2_TOUCH_EXECUTE"
    TASK3_MAZE_TRAVERSAL = "TASK3_MAZE_TRAVERSAL"
    MISSION_COMPLETE = "MISSION_COMPLETE"
    EMERGENCY_SURFACE = "EMERGENCY_SURFACE"

class ROVMissionFSM:
    def __init__(self):
        self.state = MissionState.PRECHECK
        self.depth_setpoint = 1.2 # Target depth (m)
        self.target_color = "red"
        
        # Vehicle safety & health flags
        self.leak_detected = False
        self.bus_voltage = 48.0 # Volts
        self.tether_connected = True
        self.kill_switch_active = False
        self.electromagnet_ballast_energized = True # Holding 250g drop ballast
        
        # Telemetry timers
        self.state_start_time = time.time()
        self.task_log = []
        policy_path = os.path.join(os.path.dirname(__file__), "rl_collision_policy.json")
        self.maze_policy = RLCollisionAvoidance.load(policy_path) if os.path.exists(policy_path) else RLCollisionAvoidance()
        self._maze_command = None

    def log_event(self, msg):
        elapsed = time.time() - self.state_start_time
        entry = f"[{time.strftime('%H:%M:%S')}] (State: {self.state}) {msg}"
        self.task_log.append(entry)
        print(entry)

    def transition_to(self, new_state):
        self.log_event(f"Transitioning: {self.state} -> {new_state}")
        self.state = new_state
        self.state_start_time = time.time()

    def update(self, sensors, vision_data, operator_input=None):
        """
        Executes one FSM cycle (20 Hz).
        :param sensors: dict with keys: 'depth', 'voltage', 'leak', 'roll', 'pitch'
        :param vision_data: dict with keys: 'balloon_detected', 'err_x', 'err_y', 'dist_m'
        :param operator_input: dict with keys: 'confirm_touch', 'abort'
        """
        if operator_input is None:
            operator_input = {}

        # 1. Global Safety & Failsafe Check
        if sensors.get("leak", False) or sensors.get("voltage", 48.0) < 40.0 or operator_input.get("abort", False):
            if self.state != MissionState.EMERGENCY_SURFACE:
                self.trigger_emergency_surface("CRITICAL: Leak or Power Loss Detected!")
            return self.get_command()

        # 2. State Logic
        if self.state == MissionState.PRECHECK:
            if sensors.get("voltage", 48.0) >= 44.0 and not sensors.get("leak", False):
                self.log_event("Pre-check PASSED. Arming thrusters...")
                self.transition_to(MissionState.TASK1_GATE_APPROACH)

        elif self.state == MissionState.TASK1_GATE_APPROACH:
            # Submerge to 1.2m and align with gate
            current_depth = sensors.get("depth", 0.0)
            if abs(current_depth - self.depth_setpoint) < 0.10:
                self.log_event("Target depth acquired. Commencing gate transit...")
                self.transition_to(MissionState.TASK1_GATE_TRANSIT)

        elif self.state == MissionState.TASK1_GATE_TRANSIT:
            # Check if gate has been cleared (e.g. forward distance > 9.0m)
            gate_cleared = sensors.get("pos_x", 0.0) >= 9.0
            if gate_cleared:
                self.log_event("Task 1 gate transit marked complete by the position sensor.")
                self.transition_to(MissionState.TASK2_BALLOON_SEARCH)

        elif self.state == MissionState.TASK2_BALLOON_SEARCH:
            # Unlit pool search: LEDs active, slow yaw scan
            if vision_data.get("balloon_detected", False):
                self.log_event(f"Target {self.target_color} balloon acquired! Range: {vision_data.get('dist_m', 0.0):.2f}m")
                self.transition_to(MissionState.TASK2_BALLOON_APPROACH)

        elif self.state == MissionState.TASK2_BALLOON_APPROACH:
            # Visual servoing towards balloon
            dist = vision_data.get("dist_m", 5.0)
            if dist <= 0.35: # Close proximity
                self.log_event("Proximity reached (35 cm). Holding station for OPERATOR CONFIRM...")
                self.transition_to(MissionState.TASK2_OPERATOR_CONFIRM)

        elif self.state == MissionState.TASK2_OPERATOR_CONFIRM:
            # Competition Human-in-the-Loop rule: Wait for operator button
            if operator_input.get("confirm_touch", False):
                self.log_event("Operator confirmed touch! Advancing touch probe...")
                self.transition_to(MissionState.TASK2_TOUCH_EXECUTE)

        elif self.state == MissionState.TASK2_TOUCH_EXECUTE:
            # 2-second touch forward stroke
            if time.time() - self.state_start_time > 2.0:
                self.log_event("Task 2 (Balloon Touch) SUCCESSFUL! Retracting probe...")
                self.transition_to(MissionState.TASK3_MAZE_TRAVERSAL)

        elif self.state == MissionState.TASK3_MAZE_TRAVERSAL:
            # Traverses straight passage and 1.5m maze walls
            # Range data are eight world-frame sectors, counterclockwise from +X.
            # Without valid range data the controller commands a safe stop.
            ranges = sensors.get("obstacle_ranges_m")
            if ranges is not None and sensors.get("goal_bearing_rad") is not None:
                self._maze_command = self.maze_policy.command(
                    goal_bearing_rad=float(sensors["goal_bearing_rad"]),
                    yaw_rad=float(sensors.get("yaw_rad", 0.0)),
                    ranges_m=ranges,
                    max_speed_m_s=float(sensors.get("max_speed_m_s", 0.25)),
                )
            else:
                self._maze_command = None
            maze_completed = sensors.get("maze_exit_reached", False)
            if maze_completed:
                self.log_event("Task 3 (The Maze Walk) COMPLETED! Surfacing vehicle...")
                self.transition_to(MissionState.MISSION_COMPLETE)

        elif self.state == MissionState.MISSION_COMPLETE:
            # Hold at surface
            self.depth_setpoint = 0.0

        return self.get_command()

    def trigger_emergency_surface(self, reason):
        """Innovation 3.1: De-energizes electromagnet to drop 250g lead ballast for passive ascent."""
        self.electromagnet_ballast_energized = False
        self.state = MissionState.EMERGENCY_SURFACE
        self.log_event(f"{reason} -> DROPPING BALLAST WEIGHT! Initiating passive buoyant ascent.")

    def get_command(self):
        """Outputs current setpoints for low-level PID controller and thruster mixer."""
        cmd = {
            "state": self.state,
            "target_depth": self.depth_setpoint,
            "ballast_magnet_active": self.electromagnet_ballast_energized,
            "forward_throttle": 0.0,
            "lateral_throttle": 0.0,
            "yaw_rate": 0.0,
            "surge_velocity_m_s": 0.0,
            "sway_velocity_m_s": 0.0,
            "navigation_action": None,
            "collision_shield_active": False,
            "leds_on": self.state in [MissionState.TASK2_BALLOON_SEARCH, MissionState.TASK2_BALLOON_APPROACH, MissionState.TASK2_OPERATOR_CONFIRM]
        }
        
        if self.state == MissionState.TASK1_GATE_TRANSIT:
            cmd["forward_throttle"] = 18.0
        elif self.state == MissionState.TASK2_BALLOON_SEARCH:
            cmd["yaw_rate"] = 0.3 # Slow 17 deg/s scanning
        elif self.state == MissionState.TASK2_BALLOON_APPROACH:
            cmd["forward_throttle"] = 10.0
        elif self.state == MissionState.TASK2_TOUCH_EXECUTE:
            cmd["forward_throttle"] = 6.0
        elif self.state == MissionState.TASK3_MAZE_TRAVERSAL and self._maze_command is not None:
            cmd["surge_velocity_m_s"] = self._maze_command.surge
            cmd["sway_velocity_m_s"] = self._maze_command.sway
            cmd["yaw_rate"] = self._maze_command.yaw_rate
            cmd["navigation_action"] = self._maze_command.action
            cmd["collision_shield_active"] = self._maze_command.shielded
            
        return cmd

if __name__ == "__main__":
    fsm = ROVMissionFSM()
    print("Testing Autonomous Mission FSM Lifecycle...")
    
    # 1. Step through normal mission flow
    sim_sensors = {"depth": 0.0, "voltage": 48.0, "leak": False, "pos_x": 0.0}
    sim_vision = {"balloon_detected": False}
    
    # Precheck -> Gate Approach
    fsm.update(sim_sensors, sim_vision)
    
    # Gate Approach -> Depth 1.2m reached -> Transit
    sim_sensors["depth"] = 1.20
    fsm.update(sim_sensors, sim_vision)
    
    # Clear Gate
    sim_sensors["pos_x"] = 9.2
    fsm.update(sim_sensors, sim_vision)
    
    # Balloon Acquired in Unlit Pool
    sim_vision = {"balloon_detected": True, "dist_m": 2.5}
    fsm.update(sim_sensors, sim_vision)
    
    # Proximity 30cm reached
    sim_vision["dist_m"] = 0.30
    fsm.update(sim_sensors, sim_vision)
    
    # Operator confirms
    fsm.update(sim_sensors, sim_vision, operator_input={"confirm_touch": True})
    
    # Test Emergency Ballast Drop Failsafe
    print("\n--- Testing Emergency Ballast Drop Failsafe ---")
    sim_sensors["leak"] = True
    cmd = fsm.update(sim_sensors, sim_vision)
    print(f"Ballast Electromagnet Active: {cmd['ballast_magnet_active']} (False = Ballast dropped for safety)")

