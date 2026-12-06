#!/usr/bin/env python3
"""
MAVLink Telemetry & Heartbeat Example (pymavlink)
Connects to PX4, ArduPilot, or ArduSub SITL/vehicle over UDP/Serial.
"""

# pip install pymavlink
try:
    from pymavlink import mavutil
except ImportError:
    mavutil = None

def run_telemetry_listener(connection_string="udpin:0.0.0.0:14550"):
    if mavutil is None:
        print("Note: pymavlink is not installed. Install with `pip install pymavlink`.")
        return

    print(f"Connecting to MAVLink endpoint: {connection_string}...")
    master = mavutil.mavlink_connection(connection_string)

    print("Waiting for vehicle heartbeat...")
    master.wait_heartbeat()
    print(f"Heartbeat received from System {master.target_system}, Component {master.target_component}")

    # Listen to ATTITUDE and GLOBAL_POSITION_INT messages
    print("Listening to telemetry (Ctrl+C to stop)...")
    while True:
        msg = master.recv_match(type=['ATTITUDE', 'GLOBAL_POSITION_INT', 'VFR_HUD'], blocking=True)
        if not msg:
            continue
        msg_type = msg.get_type()
        if msg_type == 'ATTITUDE':
            print(f"[ATTITUDE] Roll: {msg.roll:.2f} rad, Pitch: {msg.pitch:.2f} rad, Yaw: {msg.yaw:.2f} rad")
        elif msg_type == 'VFR_HUD':
            print(f"[HUD] Airspeed: {msg.airspeed:.1f} m/s, Groundspeed: {msg.groundspeed:.1f} m/s, Alt: {msg.alt:.1f} m, Throttle: {msg.throttle}%")

if __name__ == "__main__":
    run_telemetry_listener()

