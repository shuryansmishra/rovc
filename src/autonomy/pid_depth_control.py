"""
PID Autonomous Depth Controller for Underwater ROV/AUV
Maintains target depth by reading pressure/depth sensor and outputting vertical thruster effort.
"""

import time
from simple_pid import PID

class AUVDepthController:
    def __init__(self, target_depth_m=2.0, kp=150.0, ki=10.0, kd=40.0):
        """
        :param target_depth_m: Desired target depth in meters (positive down)
        :param kp, ki, kd: PID gains tuned for underwater heave dynamics
        """
        self.target_depth = target_depth_m
        
        # PWM control: 1500 is neutral, 1100 full reverse (descend), 1900 full forward (ascend)
        # Or in heave convention: positive effort moves down, negative effort moves up
        self.pid = PID(kp, ki, kd, setpoint=self.target_depth)
        self.pid.output_limits = (-400, 400) # Offset relative to neutral PWM (1500)
        self.pid.sample_time = 0.05 # 20 Hz update rate

    def update(self, current_depth_m):
        """
        Computes the vertical thruster PWM command.
        """
        effort = self.pid(current_depth_m)
        pwm_cmd = int(1500 + effort)
        return pwm_cmd, effort

if __name__ == "__main__":
    controller = AUVDepthController(target_depth_m=5.0)
    simulated_depth = 0.5 # Start near surface
    dt = 0.1

    print("--- Simulating Autonomous Depth Hold Loop ---")
    print("Target Depth: 5.0 meters")
    
    for step in range(25):
        pwm, effort = controller.update(simulated_depth)
        error = controller.target_depth - simulated_depth
        
        # Simple simulated hydrodynamics response
        simulated_depth += (effort / 500.0) * dt
        print(f"Step {step:02d}: Depth = {simulated_depth:5.2f}m | Error = {error:5.2f}m | Vertical Thruster PWM = {pwm}")
        time.sleep(0.05)

