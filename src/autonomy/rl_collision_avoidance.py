"""Tabular Q-learning local navigation with a deterministic collision shield.

The policy consumes a relative goal bearing and eight obstacle ranges expressed
in the world frame. It emits a short-horizon travel direction. The final safety
shield rejects directions whose corresponding range ray is inside the stopping
margin. This is a research/demo controller, not a certified underwater safety
system.
"""

from __future__ import annotations

import json
import math
import os
import random
from dataclasses import dataclass

import numpy as np


N_SECTORS = 8
N_ACTIONS = 9  # eight travel directions plus hold
MAX_RANGE_M = 3.0
RANGE_BINS_M = (0.85, 1.8)
ACTION_ANGLES = tuple(i * 2.0 * math.pi / N_SECTORS for i in range(N_SECTORS))
HOLD_ACTION = 8


def _wrap_pi(angle: float) -> float:
    return (angle + math.pi) % (2.0 * math.pi) - math.pi


def _state_key(goal_bearing_rad: float, ranges_m) -> str:
    """Compact state: goal direction (8 bins) and eight 3-level range bins."""
    bearing_bin = int(((goal_bearing_rad % (2.0 * math.pi)) / (2.0 * math.pi)) * N_SECTORS) % N_SECTORS
    ranges = np.asarray(ranges_m, dtype=float).reshape(-1)
    if ranges.size != N_SECTORS:
        raise ValueError(f"expected {N_SECTORS} obstacle ranges, got {ranges.size}")
    bins = [int(r < RANGE_BINS_M[0]) + int(r < RANGE_BINS_M[1]) for r in ranges]
    return str(bearing_bin) + "".join(map(str, bins))


@dataclass
class NavigationCommand:
    surge: float
    sway: float
    yaw_rate: float
    action: int
    shielded: bool


class RLCollisionAvoidance:
    """Q-learning policy and safety-filtered body-frame command adapter."""

    def __init__(self, q_table=None, speed_m_s=0.25, safety_distance_m=0.65):
        self.q_table = q_table if q_table is not None else {}
        self.speed_m_s = float(speed_m_s)
        self.safety_distance_m = float(safety_distance_m)

    @staticmethod
    def safe_actions(ranges_m, safety_distance_m=0.65):
        ranges = np.asarray(ranges_m, dtype=float).reshape(-1)
        if ranges.size != N_SECTORS:
            raise ValueError(f"expected {N_SECTORS} obstacle ranges, got {ranges.size}")
        # Include adjacent beams: this accounts for the finite width of the ROV.
        return [i for i in range(N_SECTORS)
                if ranges[i] >= safety_distance_m
                and ranges[(i - 1) % N_SECTORS] >= safety_distance_m * 0.72
                and ranges[(i + 1) % N_SECTORS] >= safety_distance_m * 0.72]

    def choose_action(self, goal_bearing_rad, ranges_m):
        if not self.q_table:
            return HOLD_ACTION, True
        key = _state_key(goal_bearing_rad, ranges_m)
        values = self.q_table.get(key, [0.0] * N_ACTIONS)
        safe = self.safe_actions(ranges_m, self.safety_distance_m)
        if not safe:
            return HOLD_ACTION, True
        # Learned values rank safe actions only. A low-clearance policy choice
        # can therefore never override the proximity shield.
        # A progress term discourages oscillation; learned Q-values still rank
        # the safe alternatives when they offer a useful detour around hazards.
        action = max(safe, key=lambda a: values[a] + 4.0 * math.cos(_wrap_pi(ACTION_ANGLES[a] - goal_bearing_rad)))
        raw_best = int(np.argmax(values[:N_SECTORS]))
        return action, raw_best not in safe

    def command(self, goal_bearing_rad, yaw_rad, ranges_m, max_speed_m_s=None):
        action, shielded = self.choose_action(goal_bearing_rad, ranges_m)
        if action == HOLD_ACTION:
            return NavigationCommand(0.0, 0.0, 0.0, action, True)
        world_angle = ACTION_ANGLES[action]
        body_angle = _wrap_pi(world_angle - yaw_rad)
        speed = self.speed_m_s if max_speed_m_s is None else min(self.speed_m_s, max(0.0, max_speed_m_s))
        # Turn toward the goal while translating in the learned safe direction.
        yaw_error = _wrap_pi(goal_bearing_rad - yaw_rad)
        yaw_rate = float(np.clip(1.2 * yaw_error, -0.5, 0.5))
        return NavigationCommand(speed * math.cos(body_angle), speed * math.sin(body_angle), yaw_rate, action, shielded)

    def save(self, path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"format": 1, "q_table": self.q_table,
                       "speed_m_s": self.speed_m_s,
                       "safety_distance_m": self.safety_distance_m}, f, separators=(",", ":"))

    @classmethod
    def load(cls, path):
        with open(path, encoding="utf-8") as f:
            model = json.load(f)
        if model.get("format") != 1:
            raise ValueError("unsupported RL policy format")
        return cls(model["q_table"], model.get("speed_m_s", 0.25), model.get("safety_distance_m", 0.65))


class RandomArena:
    """Small 2-D training arena with circular obstacles and eight range rays."""

    def __init__(self, rng, obstacle_count=7):
        self.rng = rng
        self.obstacle_count = obstacle_count
        self.radius = 0.22
        self.obstacles = []
        self.reset()

    def reset(self):
        self.start = np.array([-4.0, self.rng.uniform(-2.5, 2.5)])
        self.goal = np.array([4.0, self.rng.uniform(-2.5, 2.5)])
        self.position = self.start.copy()
        self.obstacles = []
        for _ in range(self.obstacle_count):
            for _attempt in range(100):
                center = np.array([self.rng.uniform(-2.8, 2.8), self.rng.uniform(-3.0, 3.0)])
                radius = self.rng.uniform(0.25, 0.65)
                if np.linalg.norm(center - self.start) > 1.0 and np.linalg.norm(center - self.goal) > 1.0:
                    self.obstacles.append((center, radius))
                    break
        return self.observe()

    def observe(self):
        vector = self.goal - self.position
        bearing = math.atan2(vector[1], vector[0])
        ranges = np.full(N_SECTORS, MAX_RANGE_M)
        for sector in range(N_SECTORS):
            angle = sector * 2.0 * math.pi / N_SECTORS
            direction = np.array([math.cos(angle), math.sin(angle)])
            # Ray-circle intersections.
            for center, radius in self.obstacles:
                rel = center - self.position
                along = float(np.dot(rel, direction))
                perp2 = float(np.dot(rel, rel) - along * along)
                if along > 0 and perp2 <= (radius + self.radius) ** 2:
                    hit = along - math.sqrt(max(0.0, (radius + self.radius) ** 2 - perp2))
                    ranges[sector] = min(ranges[sector], max(0.0, hit))
            # Arena boundary at +/- 5m, +/- 3.5m.
            for axis, limit in ((0, 4.8), (1, 3.3)):
                if abs(direction[axis]) > 1e-9:
                    t = ((limit if direction[axis] > 0 else -limit) - self.position[axis]) / direction[axis]
                    if t > 0:
                        ranges[sector] = min(ranges[sector], t)
        return bearing, ranges

    def step(self, action):
        old_dist = float(np.linalg.norm(self.goal - self.position))
        if action != HOLD_ACTION:
            direction = np.array([math.cos(ACTION_ANGLES[action]), math.sin(ACTION_ANGLES[action])])
            self.position += 0.28 * direction
        collision = bool(np.any(np.abs(self.position) > [4.8, 3.3]))
        for center, radius in self.obstacles:
            if np.linalg.norm(self.position - center) <= radius + self.radius:
                collision = True
                break
        new_dist = float(np.linalg.norm(self.goal - self.position))
        reached = new_dist <= 0.35
        reward = 2.0 * (old_dist - new_dist) - 0.03
        if action == HOLD_ACTION:
            reward -= 0.15
        if collision:
            reward -= 20.0
        if reached:
            reward += 25.0
        return self.observe(), reward, collision or reached, reached


def train_policy(episodes=1800, seed=17, alpha=0.18, gamma=0.94, epsilon=0.30):
    """Train a compact Q-table over randomized obstacle layouts."""
    rng = random.Random(seed)
    env = RandomArena(rng)
    policy = RLCollisionAvoidance()
    for episode in range(episodes):
        bearing, ranges = env.reset()
        explore = max(0.04, epsilon * (1.0 - episode / max(episodes, 1)))
        for _ in range(180):
            key = _state_key(bearing, ranges)
            q = policy.q_table.setdefault(key, [0.0] * N_ACTIONS)
            safe = policy.safe_actions(ranges, policy.safety_distance_m)
            choices = safe if safe else [HOLD_ACTION]
            action = rng.choice(choices) if rng.random() < explore else max(choices, key=lambda a: q[a])
            (next_bearing, next_ranges), reward, done, reached = env.step(action)
            next_key = _state_key(next_bearing, next_ranges)
            next_q = policy.q_table.setdefault(next_key, [0.0] * N_ACTIONS)
            next_safe = policy.safe_actions(next_ranges, policy.safety_distance_m) or [HOLD_ACTION]
            target = reward + (0.0 if done else gamma * max(next_q[a] for a in next_safe))
            q[action] += alpha * (target - q[action])
            bearing, ranges = next_bearing, next_ranges
            if done:
                break
    return policy


def _main():
    output = os.path.join(os.path.dirname(__file__), "rl_collision_policy.json")
    policy = train_policy()
    policy.save(output)
    print(f"Saved {len(policy.q_table)} learned states to {output}")
    print("Controller output is a low-speed local command; use range sensors and validate in simulation before vehicle use.")


if __name__ == "__main__":
    _main()
