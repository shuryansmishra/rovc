"""
Reduced-order six-state ROV motion model inspired by marine craft dynamics.
Includes diagonal rigid/added mass, linear and quadratic drag, hydrostatic
restoring moments, and a simplified tether disturbance; it is not a full Fossen model.
"""

import numpy as np

class ROV6DoFSimulator:
    def __init__(self, dt=0.02):
        self.dt = dt  # 50 Hz simulation step
        
        # Vehicle mass and geometry properties (14 kg dry mass)
        self.m = 14.0
        self.g = 9.80665
        self.W = self.m * self.g        # Weight (N)
        self.B = self.W                 # Neutral buoyancy (N)
        self.BG = 0.040                 # Metacentric height (m): Z_B - Z_G
        
        # Inertia tensor (kg * m^2)
        self.Ixx = 0.18
        self.Iyy = 0.22
        self.Izz = 0.45
        
        # Rigid-body Mass Matrix M_RB
        self.M_rb = np.diag([self.m, self.m, self.m, self.Ixx, self.Iyy, self.Izz])
        
        # Hydrodynamic Added Mass Matrix M_A (Prolate Spheroid Lamb/Fossen method)
        self.M_a = np.diag([1.80, 2.50, 2.80, 0.06, 0.08, 0.15])
        self.M = self.M_rb + self.M_a
        self.M_inv = np.linalg.inv(self.M)
        
        # Damping Coefficients: Linear and Quadratic
        self.D_lin = np.diag([12.0, 18.0, 22.0, 1.2, 1.8, 1.5])
        self.D_quad = np.diag([25.0, 45.0, 55.0, 2.5, 3.5, 3.0])
        
        # State vectors:
        # eta = [x, y, z, roll, pitch, yaw] in World frame (m, rad)
        # nu  = [u, v, w, p, q, r] in Body frame (m/s, rad/s)
        self.eta = np.zeros(6)
        self.nu = np.zeros(6)
        
        # Tether drag disturbance model (50 m tether, off-axis angle theta)
        self.tether_drag_base = 2.0 # N nominal

    def restoring_forces(self, eta):
        """
        Hydrostatic restoring forces and moments g(eta).
        Buoyancy B acts at [0, 0, BG], Weight W acts at [0, 0, 0].
        """
        phi = eta[3]    # Roll
        theta = eta[4]  # Pitch
        
        # In a neutrally buoyant vehicle (W = B), net heave force is 0
        g_force = np.zeros(6)
        # Pitch restoring moment
        g_force[4] = self.W * self.BG * np.sin(theta)
        # Roll restoring moment
        g_force[3] = self.W * self.BG * np.sin(phi) * np.cos(theta)
        return g_force

    def damping_forces(self, nu):
        """D(nu) * nu: combined linear + nonlinear skin friction & form drag."""
        return self.D_lin @ nu + (self.D_quad * np.abs(nu)) @ nu

    def jacobian(self, eta):
        """Transformation matrix J(eta) from Body velocities to World rates."""
        phi = eta[3]
        theta = eta[4]
        psi = eta[5] # Yaw
        
        # Rotation matrix R_b_w for linear velocities
        c_p, s_p = np.cos(phi), np.sin(phi)
        c_t, s_t = np.cos(theta), np.sin(theta)
        c_ps, s_ps = np.cos(psi), np.sin(psi)
        
        R = np.array([
            [c_ps*c_t, c_ps*s_t*s_p - s_ps*c_p, c_ps*s_t*c_p + s_ps*s_p],
            [s_ps*c_t, s_ps*s_t*s_p + c_ps*c_p, s_ps*s_t*c_p - c_ps*s_p],
            [-s_t,     c_t*s_p,                 c_t*c_p]
        ])
        
        # Transformation T_b_w for angular velocities
        t_t = np.tan(theta) if np.abs(c_t) > 1e-4 else 0.0
        T = np.array([
            [1.0, s_p*t_t, c_p*t_t],
            [0.0, c_p,     -s_p],
            [0.0, s_p/c_t, c_p/c_t]
        ])
        
        J = np.zeros((6, 6))
        J[:3, :3] = R
        J[3:, 3:] = T
        return J

    def step(self, tau_cmd, water_current_world=None):
        """
        Advances one time step with a semi-implicit Euler approximation.

        This reduced-order model omits the full Coriolis/centripetal terms and
        should not be described as a complete Fossen 6-DoF validation model.
        """
        if water_current_world is None:
            water_current_world = np.zeros(3)

        J = self.jacobian(self.eta)
        R_w_b = J[:3, :3].T
        v_current_body = R_w_b @ water_current_world
        
        # Relative velocity for hydrodynamic damping
        nu_rel = self.nu.copy()
        nu_rel[:3] -= v_current_body

        # Total forces in Body frame
        d_force = self.damping_forces(nu_rel)
        g_force = self.restoring_forces(self.eta)
        
        # Tether drag disturbance opposing forward motion
        tether_drag = np.zeros(6)
        tether_drag[0] = -self.tether_drag_base * np.sign(self.nu[0]) if np.abs(self.nu[0]) > 0.05 else 0.0

        # Acceleration: nu_dot = M^-1 * (tau - d_force - g_force + tether_drag)
        net_tau = tau_cmd - d_force - g_force + tether_drag
        nu_dot = self.M_inv @ net_tau

        # Euler / semi-implicit integration
        self.nu += nu_dot * self.dt
        self.eta += (J @ self.nu) * self.dt
        
        return self.eta.copy(), self.nu.copy()

    def reset(self, init_pos=None):
        self.eta = np.zeros(6) if init_pos is None else np.array(init_pos, dtype=float)
        self.nu = np.zeros(6)

if __name__ == "__main__":
    sim = ROV6DoFSimulator(dt=0.02)
    print("Testing 6-DoF ROV Step Response (Surge Thrust = 20 N for 5 seconds)...")
    
    # Apply forward thrust 20 N
    tau = np.array([20.0, 0.0, 0.0, 0.0, 0.0, 0.0])
    for step in range(250): # 5.0 seconds
        eta, nu = sim.step(tau)
        if step % 50 == 0:
            print(f"t={step*0.02:4.1f}s | Pos X: {eta[0]:5.2f}m | Vel u: {nu[0]:5.2f}m/s | Pitch: {np.degrees(eta[4]):4.2f}°")
    
    print(f"Final Terminal Speed at 20 N: {nu[0]:.2f} m/s")

