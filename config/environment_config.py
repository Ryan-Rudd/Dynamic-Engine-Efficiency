"""Environmental condition configuration."""

from dataclasses import dataclass


@dataclass
class EnvironmentConfig:
    """Configuration for environmental conditions."""
    
    ambient_temperature_c: float  # air temperature
    barometric_pressure_kpa: float  # atmospheric pressure
    humidity_percent: float
    fuel_temperature_c: float
    
    @property
    def ambient_temperature_k(self) -> float:
        """Convert Celsius to Kelvin."""
        return self.ambient_temperature_c + 273.15
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "ambient_temperature_c": self.ambient_temperature_c,
            "barometric_pressure_kpa": self.barometric_pressure_kpa,
            "humidity_percent": self.humidity_percent,
            "fuel_temperature_c": self.fuel_temperature_c,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "EnvironmentConfig":
        """Create from dictionary."""
        return cls(
            ambient_temperature_c=data["ambient_temperature_c"],
            barometric_pressure_kpa=data["barometric_pressure_kpa"],
            humidity_percent=data["humidity_percent"],
            fuel_temperature_c=data["fuel_temperature_c"],
        )

