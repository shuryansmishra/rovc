"""
ArduSub / MAVLink Interface for Autonomous ROV/AUV
Enables arming, mode switching (MANUAL, STABILIZE, ALT_HOLD), and autonomous motion commands.
"""

import sys
import time

try:
    from pymavlink import mavutil
except ImportError:
    mavutil = None

class ArduSubController:
    def __init__(self, endpoint="udpin:0.0.0.0:14550"):
        if mavutil is None:
            raise ImportError("pymavlink is required. Install via `pip install pymavlink`.")
        self.endpoint = endpoint
        print(f"Connecting to vehicle at {self.endpoint}...")
        self.conn = mavutil.mavlink_connection(self.endpoint)
        self.conn.wait_heartbeat()
        print(f"Connected to System {self.conn.target_system}, Component {self.conn.target_component}")

    def arm(self, arm_status=True):
        """Arm or disarm thrusters."""
        cmd = 1 if arm_status else 0
        self.conn.mav.command_long_send(
            self.conn.target_system,
            self.conn.target_component,
            mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
            0,
            cmd, 0, 0, 0, 0, 0, 0
        )
        print(f"Vehicle {'ARMED' if arm_status else 'DISARMED'}")

    def set_mode(self, mode_name="ALT_HOLD"):
        """Change flight mode: MANUAL, STABILIZE, ALT_HOLD, AUTO, GUIDED."""
        if mode_name not in self.conn.mode_mapping():
            print(f"Unknown mode: {mode_name}")
            return
        mode_id = self.conn.mode_mapping()[mode_name]
        self.conn.set_mode(mode_id)
        print(f"Mode set to {mode_name}")

    def send_rc_override(self, pitch=1500, roll=1500, throttle=1500, yaw=1500, forward=1500, lateral=1500):
        """
        Sends RC channel overrides:
        Channel 1: Pitch (1100 - 1900, 1500 center)
        Channel 2: Roll
        Channel 3: Throttle / Heave
        Channel 4: Yaw
        Channel 5: Forward / Surge
        Channel 6: Lateral / Sway
        """
        rc_channels = [pitch, roll, throttle, yaw, forward, lateral, 65535, 65535]
        self.conn.mav.rc_channels_override_send(
            self.conn.target_system,
            self.conn.target_component,
            *rc_channels
        )

if __name__ == "__main__":
    print("ArduSub Telemetry & Control Bridge ready.")

