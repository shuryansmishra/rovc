#!/usr/bin/env python3
"""
Drone & ROV Thrust & Power Budget Calculator
Calculates required thrust per motor, recommended ESC amperage, and estimated hover endurance.
"""

import sys

def calculate_propulsion(total_mass_kg, num_motors=4, twr=2.2, battery_mah=5000, cell_count=4):
    g = 9.80665
    weight_n = total_mass_kg * g
    total_thrust_n = weight_n * twr
    thrust_per_motor_n = total_thrust_n / num_motors
    thrust_per_motor_g = (thrust_per_motor_n / g) * 1000.0

    nominal_cell_v = 3.7
    battery_v = cell_count * nominal_cell_v
    battery_wh = (battery_mah / 1000.0) * battery_v

    # Typical multirotor hover efficiency: ~7.5 g/W
    hover_thrust_total_g = total_mass_kg * 1000.0
    hover_power_w = hover_thrust_total_g / 7.5
    hover_current_a = hover_power_w / battery_v

    # Max power at full throttle
    max_power_w = (total_thrust_n / g * 1000.0) / 4.0  # ~4 g/W at full load
    max_current_per_motor_a = (max_power_w / battery_v) / num_motors

    # Safe usable battery capacity: 80% (preserves LiPo health)
    flight_time_minutes = ((battery_mah / 1000.0) * 0.80 / hover_current_a) * 60.0

    print("========================================")
    print("      DRONE / ROV PROPULSION SIZING     ")
    print("========================================")
    print(f"Total AUW (Mass):           {total_mass_kg:.2f} kg ({weight_n:.1f} N)")
    print(f"Target TWR:                 {twr:.1f}:1")
    print(f"Number of Motors:           {num_motors}")
    print(f"Max Required Total Thrust:  {total_thrust_n:.1f} N ({total_thrust_n/g*1000:.0f} g)")
    print(f"Required Thrust per Motor:  {thrust_per_motor_g:.0f} g ({thrust_per_motor_n:.2f} N)")
    print("----------------------------------------")
    print(f"Battery:                    {battery_mah} mAh, {cell_count}S ({battery_v:.1f} V, {battery_wh:.1f} Wh)")
    print(f"Estimated Hover Power:      {hover_power_w:.1f} W ({hover_current_a:.2f} A total)")
    print(f"Estimated Hover Time:       {flight_time_minutes:.1f} minutes")
    print(f"Peak Current per Motor:     {max_current_per_motor_a:.1f} A")
    print(f"Recommended ESC Rating:     {max_current_per_motor_a * 1.3:.0f} A+ (with 30% safety margin)")
    print("========================================")

if __name__ == "__main__":
    mass = float(sys.argv[1]) if len(sys.argv) > 1 else 1.8
    calculate_propulsion(total_mass_kg=mass)

