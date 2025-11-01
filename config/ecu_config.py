"""ECU control parameters configuration."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class LookupTable2D:
    """2D lookup table for RPM and load-based maps."""
    
    rpm_points: List[float]
    load_points: List[float] 
    values: List[List[float]]  # [rpm_idx][load_idx]
    
    def lookup(self, rpm: float, load: float) -> float:
        """
        Bilinear interpolation for 2D lookup.
        
        Args:
            rpm: Engine RPM
            load: Load factor (0-1)
            
        Returns:
            Interpolated value
        """
        # Clamp inputs to valid range
        rpm = max(self.rpm_points[0], min(rpm, self.rpm_points[-1]))
        load = max(self.load_points[0], min(load, self.load_points[-1]))
        
        # Find surrounding indices
        rpm_idx = self._find_index(rpm, self.rpm_points)
        load_idx = self._find_index(load, self.load_points)
        
        # Get corner values
        z11 = self.values[rpm_idx][load_idx]
        z12 = self.values[rpm_idx][load_idx + 1]
        z21 = self.values[rpm_idx + 1][load_idx]
        z22 = self.values[rpm_idx + 1][load_idx + 1]
        
        # Interpolate in load direction
        x1 = self.rpm_points[rpm_idx]
        x2 = self.rpm_points[rpm_idx + 1]
        y1 = self.load_points[load_idx]
        y2 = self.load_points[load_idx + 1]
        
        # Bilinear interpolation
        if x2 == x1 or y2 == y1:
            return z11
            
        z_interp = (
            z11 * (x2 - rpm) * (y2 - load) +
            z21 * (rpm - x1) * (y2 - load) +
            z12 * (x2 - rpm) * (load - y1) +
            z22 * (rpm - x1) * (load - y1)
        ) / ((x2 - x1) * (y2 - y1))
        
        return z_interp
    
    def _find_index(self, value: float, array: List[float]) -> int:
        """Find index for interpolation."""
        for i in range(len(array) - 1):
            if array[i] <= value <= array[i + 1]:
                return i
        return 0 if value < array[0] else len(array) - 2


@dataclass
class FuelConfig:
    """Fuel control parameters."""
    
    injector_flow_rate_ccmin: float
    fuel_pressure_bar: float
    fuel_octane_rating: float
    afr_target_map: Optional[LookupTable2D] = None
    
    @classmethod
    def from_dict(cls, data: dict) -> "FuelConfig":
        """Create from dictionary."""
        afr_map = None
        if "afr_target_map" in data:
            afr_map = LookupTable2D(
                rpm_points=data["afr_target_map"]["rpm_points"],
                load_points=data["afr_target_map"]["load_points"],
                values=data["afr_target_map"]["values"]
            )
        
        return cls(
            injector_flow_rate_ccmin=data["injector_flow_rate_ccmin"],
            fuel_pressure_bar=data["fuel_pressure_bar"],
            fuel_octane_rating=data["fuel_octane_rating"],
            afr_target_map=afr_map
        )


@dataclass
class IgnitionConfig:
    """Ignition control parameters."""
    
    ignition_advance_map: Optional[LookupTable2D] = None
    knock_retard_map: Optional[LookupTable2D] = None
    knock_threshold: float = 0.85
    idle_timing_deg: float = 10
    cranking_timing_deg: float = 5
    
    @classmethod
    def from_dict(cls, data: dict) -> "IgnitionConfig":
        """Create from dictionary."""
        timing_map = None
        if "ignition_advance_map" in data:
            timing_map = LookupTable2D(
                rpm_points=data["ignition_advance_map"]["rpm_points"],
                load_points=data["ignition_advance_map"]["load_points"],
                values=data["ignition_advance_map"]["values"]
            )
        
        knock_map = None
        if "knock_retard_map" in data:
            knock_map = LookupTable2D(
                rpm_points=data["knock_retard_map"]["rpm_points"],
                load_points=data["knock_retard_map"]["load_points"],
                values=data["knock_retard_map"]["values"]
            )
        
        return cls(
            ignition_advance_map=timing_map,
            knock_retard_map=knock_map,
            knock_threshold=data.get("knock_threshold", 0.85),
            idle_timing_deg=data.get("idle_timing_deg", 10),
            cranking_timing_deg=data.get("cranking_timing_deg", 5)
        )


@dataclass
class BoostConfig:
    """Boost control parameters."""
    
    boost_target_psi: float
    wastegate_base_duty_percent: float
    turbo_spool_rate_1s: float
    intercooler_efficiency_percent: float
    wastegate_creep_offset: float
    turbo_efficiency_map: Optional[LookupTable2D] = None
    
    @classmethod
    def from_dict(cls, data: dict) -> "BoostConfig":
        """Create from dictionary."""
        eff_map = None
        if "turbo_efficiency_map" in data and data["turbo_efficiency_map"]["pressure_ratios"][0] > 0:
            eff_map = LookupTable2D(
                rpm_points=data["turbo_efficiency_map"]["pressure_ratios"],
                load_points=data["turbo_efficiency_map"]["flow_rates_g_s"],
                values=data["turbo_efficiency_map"]["efficiency_values"]
            )
        
        return cls(
            boost_target_psi=data["boost_target_psi"],
            wastegate_base_duty_percent=data["wastegate_base_duty_percent"],
            turbo_spool_rate_1s=data["turbo_spool_rate_1s"],
            intercooler_efficiency_percent=data["intercooler_efficiency_percent"],
            wastegate_creep_offset=data.get("wastegate_creep_offset", 0),
            turbo_efficiency_map=eff_map
        )


@dataclass
class SystemConfig:
    """ECU system control parameters."""
    
    ecu_voltage_v: float
    closed_loop_mode: bool
    pid_gains: Dict[str, float] = field(default_factory=lambda: {"kp": 0.8, "ki": 0.05, "kd": 0.1})
    sampling_rate_hz: float = 100
    
    @classmethod
    def from_dict(cls, data: dict) -> "SystemConfig":
        """Create from dictionary."""
        return cls(
            ecu_voltage_v=data.get("ecu_voltage_v", 14.0),
            closed_loop_mode=data.get("closed_loop_mode", True),
            pid_gains=data.get("pid_gains", {"kp": 0.8, "ki": 0.05, "kd": 0.1}),
            sampling_rate_hz=data.get("sampling_rate_hz", 100)
        )


@dataclass
class ECUConfig:
    """Complete ECU configuration."""
    
    fuel: FuelConfig
    ignition: IgnitionConfig
    boost: BoostConfig
    system: SystemConfig
    
    @classmethod
    def from_dict(cls, data: dict) -> "ECUConfig":
        """Create ECU configuration from dictionary."""
        return cls(
            fuel=FuelConfig.from_dict(data["fuel"]),
            ignition=IgnitionConfig.from_dict(data["ignition"]),
            boost=BoostConfig.from_dict(data["boost"]),
            system=SystemConfig.from_dict(data["system"])
        )

