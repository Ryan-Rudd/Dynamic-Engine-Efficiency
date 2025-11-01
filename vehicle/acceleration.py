"""Acceleration and longitudinal dynamics calculations."""

from config.vehicle_config import VehicleConfig
from vehicle.drivetrain import DrivetrainCalculator
from vehicle.aerodynamics import AerodynamicsCalculator


class AccelerationCalculator:
    """Calculate vehicle acceleration and dynamics."""
    
    GRAVITY = 9.81  # m/s²
    
    def __init__(
        self,
        vehicle_config: VehicleConfig,
        drivetrain_calc: DrivetrainCalculator,
        aero_calc: AerodynamicsCalculator
    ):
        """
        Initialize acceleration calculator.
        
        Args:
            vehicle_config: Vehicle configuration
            drivetrain_calc: Drivetrain calculator
            aero_calc: Aerodynamics calculator
        """
        self.config = vehicle_config
        self.drivetrain = drivetrain_calc
        self.aero = aero_calc
    
    def calculate_acceleration(
        self,
        engine_torque_nm: float,
        gear: int,
        speed_ms: float,
        air_density_kg_per_m3: float = None
    ) -> float:
        """
        Calculate vehicle acceleration.
        Formula from README Section 6.
        
        Formula: a = (Wheel Torque / Tire Radius) / Mass - (Drag + Rolling) / Mass
        
        Args:
            engine_torque_nm: Engine torque in Nm
            gear: Current gear (1-based)
            speed_ms: Current vehicle speed in m/s
            air_density_kg_per_m3: Air density (uses sea level if None)
            
        Returns:
            Acceleration in m/s²
        """
        # Traction force at wheels
        traction_force = self.drivetrain.calculate_traction_force(engine_torque_nm, gear)
        
        # Opposing forces
        drag_force = self.aero.calculate_drag_force(speed_ms, air_density_kg_per_m3)
        rolling_force = self.drivetrain.calculate_rolling_resistance_force(speed_ms)
        
        # Net force
        net_force = traction_force - drag_force - rolling_force
        
        # Acceleration
        acceleration = net_force / self.config.vehicle_mass_kg
        
        return acceleration
    
    def calculate_0_to_speed_time(
        self,
        target_speed_ms: float,
        torque_curve: list,
        rpm_range: list,
        gear: int = 1,
        dt: float = 0.01
    ) -> float:
        """
        Simulate 0-to-speed acceleration time.
        
        Args:
            target_speed_ms: Target speed in m/s
            torque_curve: List of torque values at each RPM
            rpm_range: List of corresponding RPM values
            gear: Starting gear
            dt: Time step for simulation
            
        Returns:
            Time to reach target speed in seconds
        """
        import numpy as np
        
        # Simple interpolation function
        def get_torque_at_rpm(rpm):
            idx = np.searchsorted(rpm_range, rpm)
            if idx == 0:
                return torque_curve[0]
            elif idx >= len(torque_curve):
                return torque_curve[-1]
            else:
                # Linear interpolation
                t1 = torque_curve[idx - 1]
                t2 = torque_curve[idx]
                r1 = rpm_range[idx - 1]
                r2 = rpm_range[idx]
                return t1 + (t2 - t1) * (rpm - r1) / (r2 - r1)
        
        # Simulation
        speed = 0.0
        time = 0.0
        redline_rpm = 7000
        
        while speed < target_speed_ms and time < 60.0:  # Max 60 seconds
            rpm = self.drivetrain.get_rpm_at_speed(speed, gear)
            
            # Check for upshift
            if rpm > redline_rpm and gear < len(self.config.gear_ratios):
                gear += 1
                rpm = redline_rpm * 0.6  # Assume 60% RPM after shift
            
            # Get torque
            torque = get_torque_at_rpm(rpm)
            
            # Calculate acceleration
            accel = self.calculate_acceleration(torque, gear, speed)
            
            # Update
            speed += accel * dt
            time += dt
        
        return time
    
    def calculate_quarter_mile_time(
        self,
        torque_curve: list,
        rpm_range: list
    ) -> float:
        """
        Calculate quarter-mile (402m) time.
        
        Args:
            torque_curve: List of torque values
            rpm_range: List of corresponding RPM values
            
        Returns:
            Quarter-mile time in seconds
        """
        quarter_mile_m = 402.337
        time = self.calculate_0_to_speed_time(
            target_speed_ms=200.0,  # Beyond quarter-mile speed
            torque_curve=torque_curve,
            rpm_range=rpm_range,
            dt=0.01
        )
        return time

