"""
Moore-Penrose Pseudo-Inverse Thruster Control Allocation
Builds the configured thruster allocation matrix and solves a bounded least-squares
command. Fault indices can be supplied by the caller; no fault detector is included.
"""

import numpy as np

class ThrusterAllocation:
    def __init__(self, max_thrust_per_motor=20.0):
        self.max_thrust = max_thrust_per_motor
        
        # Thruster positions [x, y, z] relative to Center of Mass (m)
        self.positions = np.array([
            [+0.25, +0.22,  0.00],  # H1: Front-Left  (45 deg)
            [+0.25, -0.22,  0.00],  # H2: Front-Right (-45 deg)
            [-0.25, -0.22,  0.00],  # H3: Rear-Right  (-135 deg)
            [-0.25, +0.22,  0.00],  # H4: Rear-Left   (135 deg)
            [ 0.00, +0.20,  0.00],  # V1: Mid-Left    (Heave/Roll)
            [ 0.00, -0.20,  0.00],  # V2: Mid-Right   (Heave/Roll)
        ])
        
        # Unit thrust force direction vectors [dx, dy, dz]
        s45 = np.sin(np.pi / 4.0)
        self.directions = np.array([
            [+s45, +s45,  0.0],  # H1
            [+s45, -s45,  0.0],  # H2
            [-s45, -s45,  0.0],  # H3
            [-s45, +s45,  0.0],  # H4
            [ 0.0,  0.0, +1.0],  # V1
            [ 0.0,  0.0, +1.0],  # V2
        ])
        
        self._tam_cache = {}
        self.B_nominal = self.build_tam()
        self.nominal_surge_capacity = self.compute_max_surge(failed_indices=[])

    def build_tam(self, failed_indices=None):
        """
        Builds the 6x6 Thruster Allocation Matrix B:
        Row 0: Fx (Surge)
        Row 1: Fy (Sway)
        Row 2: Fz (Heave)
        Row 3: Mx (Roll moment)
        Row 4: My (Pitch moment)
        Row 5: Mz (Yaw moment)
        """
        if failed_indices is None:
            failed_indices = []

        B = np.zeros((6, 6))
        for i in range(6):
            if i in failed_indices:
                continue
            f = self.directions[i]
            p = self.positions[i]
            m = np.cross(p, f)
            B[:3, i] = f
            B[3:, i] = m
        return B

    def allocate(self, desired_wrench, failed_indices=None):
        """
        Maps a six-component requested wrench to thruster forces. The configured
        geometry is rank deficient, so some wrench components are not achievable.
        u = B^+ * tau (Moore-Penrose pseudo-inverse)
        """
        if failed_indices is None:
            failed_indices = []
            
        key = tuple(sorted(failed_indices))
        if key not in self._tam_cache:
            B_active = self.build_tam(failed_indices)
            self._tam_cache[key] = (B_active, np.linalg.pinv(B_active))
        B_active, B_pinv = self._tam_cache[key]
        u = B_pinv @ desired_wrench
        
        # Zero out failed thrusters explicitly
        for idx in failed_indices:
            u[idx] = 0.0

        # Saturation check: if any thruster exceeds max_thrust, scale proportionally
        max_requested = np.max(np.abs(u))
        scaling = 1.0
        if max_requested > self.max_thrust:
            scaling = self.max_thrust / max_requested
            u = u * scaling

        achieved_wrench = B_active @ u
        return u, achieved_wrench, scaling

    def compute_max_surge(self, failed_indices=None):
        """Calculates maximum achievable forward surge thrust under thruster failure conditions."""
        tau_unit_surge = np.array([1.0, 0.0, 0.0, 0.0, 0.0, 0.0])
        u_unit, _, _ = self.allocate(tau_unit_surge, failed_indices)
        max_abs = np.max(np.abs(u_unit))
        if max_abs < 1e-6:
            return 0.0
        max_surge = self.max_thrust / max_abs
        return max_surge

    def evaluate_capability_ratio(self, failed_indices=None):
        """Returns vehicle forward capability ratio relative to nominal 100% capacity."""
        surge = self.compute_max_surge(failed_indices)
        return surge / self.nominal_surge_capacity

if __name__ == "__main__":
    allocator = ThrusterAllocation(max_thrust_per_motor=20.0)
    print("==================================================")
    print("   MOORE-PENROSE PSEUDO-INVERSE CONTROL ALLOCATION")
    print("==================================================")
    print(f"Nominal 6-Thruster Max Surge Thrust: {allocator.nominal_surge_capacity:.2f} N (100.0%)")

    # Evaluate all single thruster failures
    for i in range(6):
        name = f"Horizontal H{i+1}" if i < 4 else f"Vertical V{i-3}"
        cap = allocator.compute_max_surge(failed_indices=[i])
        ratio = allocator.evaluate_capability_ratio(failed_indices=[i]) * 100.0
        print(f"Failure of {name:<14}: Surge = {cap:5.2f} N | Capability = {ratio:5.1f}%")

    # Test allocation for forward cruise at 15 N with zero yaw
    target_wrench = np.array([15.0, 0.0, 0.0, 0.0, 0.0, 0.0])
    u_nom, _, _ = allocator.allocate(target_wrench)
    u_fault, _, _ = allocator.allocate(target_wrench, failed_indices=[0]) # H1 lost

    print("\n--- Cruise Thrust Allocation (tau_x = 15.0 N) ---")
    print("Nominal Thrusters (N):", np.round(u_nom, 2))
    print("H1 Failed Thrusters (N):", np.round(u_fault, 2))

