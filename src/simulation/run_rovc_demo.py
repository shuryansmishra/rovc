"""Run one deterministic demo of scripted gate guidance and learned maze navigation."""

import json
import os
import random
import sys
import time

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from autonomy.mission_fsm import MissionState, ROVMissionFSM
from autonomy.rl_collision_avoidance import RandomArena, RLCollisionAvoidance
from simulation.gate_mission_sim import GateMissionSimulation


def thin_path(xs, ys, count=70):
    if not xs:
        return []
    indices = np.linspace(0, len(xs) - 1, min(count, len(xs)), dtype=int)
    return [[round(float(xs[i]), 4), round(float(ys[i]), 4)] for i in indices]


def run_demo():
    # Stage 1: existing scripted gate guidance, with sensor noise disabled so
    # the replay is repeatable. This is a centerline check, not contact physics.
    gate = GateMissionSimulation()
    gate_passed, gate_history = gate.run_single_pass(
        initial_lateral_err=0.32,
        initial_heading_deg=12.0,
        noise_sigma=0.0,
    )

    # Stage 2: load the bundled Q-table and pass range data through the actual
    # maze branch of the mission FSM. The small 2-D training arena is the plant.
    policy_path = os.path.join(ROOT, "src", "autonomy", "rl_collision_policy.json")
    policy = RLCollisionAvoidance.load(policy_path)
    arena = RandomArena(random.Random(3))
    mission = ROVMissionFSM()
    mission_trace = [mission.state]

    def mission_tick(sensors, vision=None, operator=None):
        command = mission.update(sensors, vision or {}, operator)
        if not mission_trace or mission_trace[-1] != command["state"]:
            mission_trace.append(command["state"])
        return command

    # Drive the complete illustrative FSM sequence with synthetic sensor and
    # operator events. The 2-second probe interval is advanced in simulation.
    mission_tick({"voltage": 48.0, "leak": False})
    mission_tick({"voltage": 48.0, "leak": False, "depth": 1.2})
    mission_tick({"voltage": 48.0, "leak": False, "depth": 1.2, "pos_x": 9.2})
    mission_tick({"voltage": 48.0, "leak": False}, {"balloon_detected": True, "dist_m": 2.5})
    mission_tick({"voltage": 48.0, "leak": False}, {"balloon_detected": True, "dist_m": 0.30})
    mission_tick({"voltage": 48.0, "leak": False}, {}, {"confirm_touch": True})
    mission.state_start_time = time.time() - 2.1
    mission_tick({"voltage": 48.0, "leak": False})
    yaw = 0.0
    bearing, ranges = arena.observe()
    maze_path = [arena.position.copy()]
    shielded_steps = 0
    maze_shielded = []
    maze_actions = []
    collision = False
    reached = False
    for _ in range(180):
        command = mission.update(
            {
                "obstacle_ranges_m": ranges,
                "goal_bearing_rad": bearing,
                "yaw_rad": yaw,
                "max_speed_m_s": 0.25,
            },
            {},
        )
        shielded_steps += int(command["collision_shield_active"])
        maze_shielded.append(bool(command["collision_shield_active"]))
        maze_actions.append(int(command["navigation_action"]))
        (bearing, ranges), _, done, reached = arena.step(command["navigation_action"])
        maze_path.append(arena.position.copy())
        yaw += command["yaw_rate"] * 0.5
        if done:
            collision = not reached
            break
    if reached:
        mission_tick(
            {"voltage": 48.0, "leak": False, "maze_exit_reached": True,
             "obstacle_ranges_m": ranges, "goal_bearing_rad": bearing, "yaw_rad": yaw},
        )

    output = {
        "kind": "ROVC deterministic demo; not hardware validation",
        "mission_states": mission_trace,
        "learned_policy_states": len(policy.q_table),
        "gate": {
            "passed_centerline_check": bool(gate_passed),
            "error_at_gate_m": round(float(gate_history["error_at_gate"]), 5),
            "simulation_samples": len(gate_history["x"]),
            "path": thin_path(gate_history["x"], gate_history["y"]),
            "gate_x_m": gate.gate_x,
            "aperture_width_m": gate.gate_width,
            "vehicle_width_m": gate.vehicle_width,
        },
        "maze": {
            "reached_goal": bool(reached),
            "collision": bool(collision),
            "steps": len(maze_path) - 1,
            "shielded_steps": shielded_steps,
            "shielded_by_step": maze_shielded,
            "actions": maze_actions,
            "start": [round(float(v), 4) for v in arena.start],
            "goal": [round(float(v), 4) for v in arena.goal],
            "obstacles": [
                {"center": [round(float(v), 4) for v in center], "radius": round(float(radius), 4)}
                for center, radius in arena.obstacles
            ],
            "path": [[round(float(v), 4) for v in p] for p in maze_path],
            "arena_bounds_m": [-4.8, 4.8, -3.3, 3.3],
        },
    }
    return output


if __name__ == "__main__":
    demo = run_demo()
    output_path = os.path.join(ROOT, "output", "rov-demo-data.json")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(demo, f, separators=(",", ":"))
    print(json.dumps({
        "output": output_path,
        "gate_centerline_pass": demo["gate"]["passed_centerline_check"],
        "gate_error_m": demo["gate"]["error_at_gate_m"],
        "maze_goal_reached": demo["maze"]["reached_goal"],
        "maze_collision": demo["maze"]["collision"],
        "maze_steps": demo["maze"]["steps"],
        "shielded_steps": demo["maze"]["shielded_steps"],
    }, indent=2))
