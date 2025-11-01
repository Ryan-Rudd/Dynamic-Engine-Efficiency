"""Top speed calculation."""

import numpy as np

from config.vehicle_config import VehicleConfig
from vehicle.drivetrain import DrivetrainCalculator
from vehicle.aerodynamics import AerodynamicsCalculator


class TopSpeedCalculator:
    """Calculate theoretical top speed."""
    
    def __init__(
        self,
        vehicle_config: VehicleConfig,
        drivetrain_calc: DrivetrainCalculator,
        aero_calc: AerodynamicsCalculator
    ):
        """
        Initialize top speed calculator.
        
        Args:
            vehicle_config: Vehicle configuration
            drivetrain_calc: Drivetrain calculator
            aero_calc: Aerodynamics calculator
        """
        self.config = vehicle_config
        self.drivetrain = drivetrain_calc
        self.aero = aero_calc
    
    def calculate_top_speed(
        self,
        power_curve_kw: list,
        rpm_range: list,
        gear: int,
        air_density_kg_per_m3: float = None
    ) -> float:
        """
        Calculate theoretical top speed.
        Formula from README Section 6.
        
        Formula: Power = Drag × Velocity (equilibrium)
        
        Args:
            power_curve_kw: List of power values
            rpm_range: List of corresponding RPM values
            gear: Top gear
            air_density_kg_per_m3: Air density
            
        Returns:
            Top speed in km/h
        """
        import numpy as np
        
        # Find max power
        max_power_kw = max(power_curve_kw)
        max_power_idx = power_curve_kw.index(max_power_kw)
        
        # Function to solve: power_available - power_drag = 0
        def power_balance(speed_ms):
            # Get power at current RPM
            rpm = self.drivetrain.get_rpm_at_speed(speed_ms, gear)
            idx = np.searchsorted(rpm_range, rpm)
            
            if idx == 0:
                power_avail = power_curve_kw[0]
            elif idx >= len(power_curve_kw):
                power_avail = power_curve_kw[-1]
            else:
                # Linear interpolation
                p1 = power_curve_kw[idx - 1]
                p2 = power_curve_kw[idx]
                r1 = rpm_range[idx - 1]
                r2 = rpm_range[idx]
                power_avail = p1 + (p2 - p1) * (rpm - r1) / (r2 - r1)
            
            # Power required
            power_required = self.aero.calculate_drag_power(speed_ms, air_density_kg_per_m3)
            rolling_power = self.drivetrain.calculate_rolling_resistance_force(speed_ms) * speed_ms / 1000.0
            
            return power_avail - power_required - rolling_power
        
        # Solve for equilibrium speed using simple iterative method
        # Start guess based on max power
        speed_guess_ms = (max_power_kw * 1000 / (0.5 * 1.225 * self.config.drag_coefficient * self.config.frontal_area_m2)) ** (1/3)
        
        # Simple Newton-like iteration to find equilibrium
        try:
            top_speed_ms = speed_guess_ms
            for _ in range(20):  # Max 20 iterations
                error = power_balance(top_speed_ms)
                if abs(error) < 0.1:  # Convergence threshold
                    break
                
                # Approximate derivative using finite difference
                h = 0.1
                error_plus = power_balance(top_speed_ms + h)
                derivative = (error_plus - error) / h
                
                if abs(derivative) > 1e-10:
                    top_speed_ms = top_speed_ms - error / derivative
                    top_speed_ms = max(0, top_speed_ms)  # Ensure non-negative
                else:
                    break
        except:
            # Fallback: use max power estimate
            top_speed_ms = speed_guess_ms
        
        # Convert to km/h
        return top_speed_ms * 3.6

