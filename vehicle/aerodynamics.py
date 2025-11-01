"""Aerodynamic force calculations."""

from config.vehicle_config import VehicleConfig


class AerodynamicsCalculator:
    """Calculate aerodynamic drag and downforce."""
    
    AIR_DENSITY_SEA_LEVEL = 1.225  # kg/m³ at 15°C
    
    def __init__(self, vehicle_config: VehicleConfig):
        """
        Initialize aerodynamics calculator.
        
        Args:
            vehicle_config: Vehicle configuration
        """
        self.config = vehicle_config
    
    def calculate_drag_force(
        self,
        speed_ms: float,
        air_density_kg_per_m3: float = None
    ) -> float:
        """
        Calculate aerodynamic drag force.
        Formula from README Section 6.
        
        Formula: Drag Force = 0.5 × ρ × Cd × A × v²
        
        Args:
            speed_ms: Vehicle speed in m/s
            air_density_kg_per_m3: Air density (uses sea level if None)
            
        Returns:
            Drag force in N
        """
        if air_density_kg_per_m3 is None:
            air_density_kg_per_m3 = self.AIR_DENSITY_SEA_LEVEL
        
        drag_force = (
            0.5 *
            air_density_kg_per_m3 *
            self.config.drag_coefficient *
            self.config.frontal_area_m2 *
            speed_ms ** 2
        )
        
        return drag_force
    
    def calculate_drag_power(
        self,
        speed_ms: float,
        air_density_kg_per_m3: float = None
    ) -> float:
        """
        Calculate aerodynamic drag power.
        
        Args:
            speed_ms: Vehicle speed in m/s
            air_density_kg_per_m3: Air density (uses sea level if None)
            
        Returns:
            Drag power in kW
        """
        drag_force = self.calculate_drag_force(speed_ms, air_density_kg_per_m3)
        drag_power = drag_force * speed_ms
        return drag_power / 1000.0  # Convert to kW
    
    def calculate_downforce(
        self,
        speed_ms: float,
        air_density_kg_per_m3: float = None
    ) -> float:
        """
        Calculate aerodynamic downforce.
        
        Args:
            speed_ms: Vehicle speed in m/s
            air_density_kg_per_m3: Air density (uses sea level if None)
            
        Returns:
            Downforce in N
        """
        if air_density_kg_per_m3 is None:
            air_density_kg_per_m3 = self.AIR_DENSITY_SEA_LEVEL
        
        downforce = (
            0.5 *
            air_density_kg_per_m3 *
            self.config.downforce_coefficient *
            self.config.frontal_area_m2 *
            speed_ms ** 2
        )
        
        return downforce
    
    def calculate_total_aero_load(
        self,
        speed_ms: float,
        air_density_kg_per_m3: float = None
    ) -> float:
        """
        Calculate total aerodynamic loading (drag + downforce effect).
        
        Args:
            speed_ms: Vehicle speed in m/s
            air_density_kg_per_m3: Air density (uses sea level if None)
            
        Returns:
            Effective load in N
        """
        drag = self.calculate_drag_force(speed_ms, air_density_kg_per_m3)
        downforce = self.calculate_downforce(speed_ms, air_density_kg_per_m3)
        
        # Effective load (downforce increases grip but doesn't directly oppose motion)
        # For acceleration calculations, primarily consider drag
        return drag

