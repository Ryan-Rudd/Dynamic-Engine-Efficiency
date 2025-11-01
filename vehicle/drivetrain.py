"""Drivetrain torque and speed calculations."""

from typing import List

from config.vehicle_config import VehicleConfig


class DrivetrainCalculator:
    """Calculate drivetrain effects on torque and speed."""
    
    GRAVITY = 9.81  # m/s²
    
    def __init__(self, vehicle_config: VehicleConfig):
        """
        Initialize drivetrain calculator.
        
        Args:
            vehicle_config: Vehicle configuration
        """
        self.config = vehicle_config
    
    def calculate_wheel_torque(
        self,
        engine_torque_nm: float,
        gear: int
    ) -> float:
        """
        Calculate wheel torque from engine torque.
        Formula from README Section 6.
        
        Formula: Wheel Torque = Engine Torque × Gear × Final Drive × (1 - Loss)
        
        Args:
            engine_torque_nm: Engine torque in Nm
            gear: Current gear (1-based)
            
        Returns:
            Wheel torque in Nm
        """
        if gear < 1 or gear > len(self.config.gear_ratios):
            return 0.0
        
        gear_ratio = self.config.gear_ratios[gear - 1]
        total_ratio = gear_ratio * self.config.final_drive_ratio
        
        wheel_torque = engine_torque_nm * total_ratio * self.config.drivetrain_efficiency
        
        return wheel_torque
    
    def calculate_wheel_speed(self, rpm: float, gear: int) -> float:
        """
        Calculate wheel speed in m/s.
        
        Args:
            rpm: Engine RPM
            gear: Current gear (1-based)
            
        Returns:
            Wheel speed in m/s
        """
        if gear < 1 or gear > len(self.config.gear_ratios):
            return 0.0
        
        gear_ratio = self.config.gear_ratios[gear - 1]
        total_ratio = gear_ratio * self.config.final_drive_ratio
        
        # Wheel angular velocity in rad/s
        wheel_angular_vel = 2 * 3.14159 * rpm / (60 * total_ratio)
        
        # Linear velocity
        wheel_speed_ms = wheel_angular_vel * self.config.tire_radius_m
        
        return wheel_speed_ms
    
    def calculate_vehicle_speed_kmh(self, rpm: float, gear: int) -> float:
        """
        Calculate vehicle speed.
        
        Args:
            rpm: Engine RPM
            gear: Current gear (1-based)
            
        Returns:
            Vehicle speed in km/h
        """
        speed_ms = self.calculate_wheel_speed(rpm, gear)
        return speed_ms * 3.6  # Convert m/s to km/h
    
    def get_rpm_at_speed(self, speed_ms: float, gear: int) -> float:
        """
        Calculate required RPM for given speed.
        
        Args:
            speed_ms: Vehicle speed in m/s
            gear: Current gear (1-based)
            
        Returns:
            Required RPM
        """
        if gear < 1 or gear > len(self.config.gear_ratios):
            return 0.0
        
        gear_ratio = self.config.gear_ratios[gear - 1]
        total_ratio = gear_ratio * self.config.final_drive_ratio
        
        # Wheel angular velocity
        wheel_angular_vel = speed_ms / self.config.tire_radius_m
        
        # Engine angular velocity
        engine_angular_vel = wheel_angular_vel * total_ratio
        
        # Convert to RPM
        rpm = engine_angular_vel * 60 / (2 * 3.14159)
        
        return rpm
    
    def calculate_rolling_resistance_force(self, speed_ms: float = 0.0) -> float:
        """
        Calculate rolling resistance force.
        Formula from README Section 6.
        
        Formula: Rolling Resistance = Crr × Mass × g
        
        Args:
            speed_ms: Vehicle speed in m/s (optional, for speed-dependent losses)
            
        Returns:
            Rolling resistance force in N
        """
        # Basic rolling resistance
        base_force = (
            self.config.rolling_resistance_coefficient *
            self.config.vehicle_mass_kg *
            self.GRAVITY
        )
        
        # Speed-dependent component (optional)
        speed_factor = 1.0 + (speed_ms / 30.0) * 0.1  # 10% increase at 30 m/s
        
        return base_force * speed_factor
    
    def calculate_traction_force(self, engine_torque_nm: float, gear: int) -> float:
        """
        Calculate available traction force at wheels.
        
        Args:
            engine_torque_nm: Engine torque in Nm
            gear: Current gear (1-based)
            
        Returns:
            Traction force in N
        """
        wheel_torque = self.calculate_wheel_torque(engine_torque_nm, gear)
        traction_force = wheel_torque / self.config.tire_radius_m
        return traction_force
    
    def get_optimal_shift_rpm(
        self,
        current_gear: int,
        redline_rpm: float = 7000
    ) -> List[float]:
        """
        Calculate optimal shift RPMs for each gear.
        Based on gear ratio spacing.
        
        Args:
            current_gear: Starting gear
            redline_rpm: Engine redline
            
        Returns:
            List of optimal shift RPMs for each gear
        """
        optimal_shifts = []
        
        for gear in range(current_gear, len(self.config.gear_ratios)):
            next_gear = gear + 1
            if next_gear > len(self.config.gear_ratios):
                optimal_shifts.append(redline_rpm)
                break
            
            # Shift where next gear produces same torque
            current_ratio = self.config.gear_ratios[gear]
            next_ratio = self.config.gear_ratios[next_gear]
            
            # RPM after shift
            shift_rpm = redline_rpm * (current_ratio / next_ratio)
            
            optimal_shifts.append(shift_rpm)
        
        return optimal_shifts

