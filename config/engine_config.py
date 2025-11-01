"""Engine architecture parameters configuration."""

from dataclasses import dataclass


@dataclass
class EngineConfig:
    """Configuration for engine mechanical architecture."""
    
    # Core dimensions
    cylinder_count: int
    bore_mm: float  # cylinder diameter
    stroke_mm: float  # piston travel distance
    
    # Performance characteristics
    compression_ratio: float  # BDC to TDC volume ratio
    valve_count_per_cylinder: int
    cam_lift_mm: float
    cam_duration_deg: float
    cam_phasing_deg: float  # VVT offset
    
    # System volumes
    intake_manifold_volume_l: float
    exhaust_primary_length_mm: float
    exhaust_primary_diameter_mm: float
    
    # Mass and inertia
    crankshaft_inertia_kgm2: float
    piston_mass_g: float
    connecting_rod_ratio: float  # rod length / stroke
    
    # Cooling
    cooling_efficiency_percent: float
    
    @property
    def displacement_cc(self) -> float:
        """Calculate total displacement in cubic centimeters."""
        bore_cm = self.bore_mm / 10
        stroke_cm = self.stroke_mm / 10
        cylinder_volume_cc = 3.14159 * (bore_cm / 2)**2 * stroke_cm
        return cylinder_volume_cc * self.cylinder_count
    
    @property
    def displacement_l(self) -> float:
        """Calculate total displacement in liters."""
        return self.displacement_cc / 1000
    
    @property
    def bore_stroke_ratio(self) -> float:
        """Calculate bore to stroke ratio."""
        return self.bore_mm / self.stroke_mm
    
    def to_dict(self) -> dict:
        """Convert configuration to dictionary."""
        return {
            "cylinder_count": self.cylinder_count,
            "bore_mm": self.bore_mm,
            "stroke_mm": self.stroke_mm,
            "compression_ratio": self.compression_ratio,
            "valve_count_per_cylinder": self.valve_count_per_cylinder,
            "cam_lift_mm": self.cam_lift_mm,
            "cam_duration_deg": self.cam_duration_deg,
            "cam_phasing_deg": self.cam_phasing_deg,
            "intake_manifold_volume_l": self.intake_manifold_volume_l,
            "exhaust_primary_length_mm": self.exhaust_primary_length_mm,
            "exhaust_primary_diameter_mm": self.exhaust_primary_diameter_mm,
            "crankshaft_inertia_kgm2": self.crankshaft_inertia_kgm2,
            "piston_mass_g": self.piston_mass_g,
            "connecting_rod_ratio": self.connecting_rod_ratio,
            "cooling_efficiency_percent": self.cooling_efficiency_percent,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "EngineConfig":
        """Create configuration from dictionary."""
        return cls(
            cylinder_count=data["cylinder_count"],
            bore_mm=data["bore_mm"],
            stroke_mm=data["stroke_mm"],
            compression_ratio=data["compression_ratio"],
            valve_count_per_cylinder=data["valve_count_per_cylinder"],
            cam_lift_mm=data["cam_lift_mm"],
            cam_duration_deg=data["cam_duration_deg"],
            cam_phasing_deg=data["cam_phasing_deg"],
            intake_manifold_volume_l=data["intake_manifold_volume_l"],
            exhaust_primary_length_mm=data["exhaust_primary_length_mm"],
            exhaust_primary_diameter_mm=data["exhaust_primary_diameter_mm"],
            crankshaft_inertia_kgm2=data["crankshaft_inertia_kgm2"],
            piston_mass_g=data["piston_mass_g"],
            connecting_rod_ratio=data["connecting_rod_ratio"],
            cooling_efficiency_percent=data["cooling_efficiency_percent"],
        )

