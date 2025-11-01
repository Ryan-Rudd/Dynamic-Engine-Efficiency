"""Vehicle dynamics and drivetrain configuration."""

from dataclasses import dataclass
from typing import List


@dataclass
class VehicleConfig:
    """Configuration for vehicle and drivetrain parameters."""
    
    # Drivetrain
    gear_ratios: List[float]  # ratios for each gear
    final_drive_ratio: float
    drivetrain_loss_percent: float
    
    # Wheel and tire
    tire_radius_m: float
    
    # Mass
    vehicle_mass_kg: float
    
    # Aerodynamics
    drag_coefficient: float  # Cd
    frontal_area_m2: float
    downforce_coefficient: float
    
    # Rolling resistance
    rolling_resistance_coefficient: float  # Crr
    
    # Weight distribution
    weight_distribution_front_percent: float
    
    @property
    def total_gear_count(self) -> int:
        """Get number of forward gears."""
        return len(self.gear_ratios)
    
    @property
    def drivetrain_efficiency(self) -> float:
        """Calculate drivetrain efficiency (1 - loss)."""
        return 1.0 - (self.drivetrain_loss_percent / 100.0)
    
    @property
    def front_weight_kg(self) -> float:
        """Calculate front axle weight."""
        return self.vehicle_mass_kg * (self.weight_distribution_front_percent / 100.0)
    
    @property
    def rear_weight_kg(self) -> float:
        """Calculate rear axle weight."""
        return self.vehicle_mass_kg - self.front_weight_kg
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "gear_ratios": self.gear_ratios,
            "final_drive_ratio": self.final_drive_ratio,
            "drivetrain_loss_percent": self.drivetrain_loss_percent,
            "tire_radius_m": self.tire_radius_m,
            "vehicle_mass_kg": self.vehicle_mass_kg,
            "drag_coefficient": self.drag_coefficient,
            "frontal_area_m2": self.frontal_area_m2,
            "downforce_coefficient": self.downforce_coefficient,
            "rolling_resistance_coefficient": self.rolling_resistance_coefficient,
            "weight_distribution_front_percent": self.weight_distribution_front_percent,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "VehicleConfig":
        """Create from dictionary."""
        return cls(
            gear_ratios=data["gear_ratios"],
            final_drive_ratio=data["final_drive_ratio"],
            drivetrain_loss_percent=data["drivetrain_loss_percent"],
            tire_radius_m=data["tire_radius_m"],
            vehicle_mass_kg=data["vehicle_mass_kg"],
            drag_coefficient=data["drag_coefficient"],
            frontal_area_m2=data["frontal_area_m2"],
            downforce_coefficient=data["downforce_coefficient"],
            rolling_resistance_coefficient=data["rolling_resistance_coefficient"],
            weight_distribution_front_percent=data["weight_distribution_front_percent"],
        )

