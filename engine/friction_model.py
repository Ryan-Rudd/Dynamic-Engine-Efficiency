"""Engine friction loss modeling."""

import numpy as np

from config.engine_config import EngineConfig


class FrictionModel:
    """Model engine friction losses as a function of RPM and load."""
    
    def __init__(self, engine_config: EngineConfig):
        """
        Initialize friction model.
        
        Args:
            engine_config: Engine mechanical parameters
        """
        self.engine_config = engine_config
        
        # Create friction loss map from engine characteristics
        self._initialize_friction_curves()
    
    def _initialize_friction_curves(self):
        """Initialize friction loss curves based on engine parameters."""
        # Friction losses typically increase with RPM^1.5-2.0
        # Small, high-RPM engines have higher friction
        
        # Displacement factor (smaller engines typically higher friction %)
        displacement_l = self.engine_config.displacement_l
        displacement_factor = 0.8 + (2.0 / displacement_l) * 0.4
        
        # Bore/stroke ratio (oversquare engines have higher friction)
        bore_stroke = self.engine_config.bore_stroke_ratio
        bore_factor = 0.9 + (bore_stroke - 1.0) * 0.2
        
        # Piston mass factor
        piston_mass_kg = self.engine_config.piston_mass_g / 1000.0
        piston_factor = 0.85 + (piston_mass_kg / 0.25) * 0.15
        
        # Base friction multiplier
        self.base_friction_factor = displacement_factor * bore_factor * piston_factor
    
    def calculate_friction_loss_percent(self, rpm: float, load: float = 1.0) -> float:
        """
        Calculate friction loss percentage.
        
        Friction increases with RPM and decreases slightly with load.
        Typical values: 5-12% for modern engines at peak power.
        
        Args:
            rpm: Engine speed
            load: Load factor (0-1)
            
        Returns:
            Friction loss as percentage of indicated torque
        """
        # Base friction at 2000 RPM
        base_loss = 8.0
        
        # RPM scaling (friction ~ RPM^1.7)
        rpm_scaling = (rpm / 2000.0) ** 1.7
        
        # Load effect (higher load = marginally lower friction %)
        load_factor = 1.0 - load * 0.05
        
        # Apply engine-specific factors
        friction_loss = base_loss * self.base_friction_factor * rpm_scaling * load_factor
        
        # Clamp to reasonable range
        return max(3.0, min(18.0, friction_loss))
    
    def calculate_friction_torque_nm(self, rpm: float, load: float = 1.0) -> float:
        """
        Calculate friction torque loss.
        
        Args:
            rpm: Engine speed
            load: Load factor (0-1)
            
        Returns:
            Friction torque in Nm
        """
        # Friction torque increases with RPM^2 approximately
        base_friction = 15.0
        
        # RPM scaling
        rpm_scaling = (rpm / 2000.0) ** 2.0
        
        # Displacement effect (friction torque ~ displacement^1.2)
        displacement_l = self.engine_config.displacement_l
        displacement_factor = (displacement_l / 2.0) ** 1.2
        
        friction_torque = base_friction * self.base_friction_factor * rpm_scaling * displacement_factor * load
        
        return friction_torque

