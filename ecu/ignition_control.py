"""Ignition timing control logic."""

from config.ecu_config import ECUConfig
from ecu.lookup_tables import LookupTableInterpolator


class IgnitionController:
    """Control ignition timing and knock management."""
    
    def __init__(self, ecu_config: ECUConfig):
        """
        Initialize ignition controller.
        
        Args:
            ecu_config: ECU configuration
        """
        self.config = ecu_config.ignition
        
        # Initialize lookup tables
        self.timing_interpolator = None
        if self.config.ignition_advance_map:
            self.timing_interpolator = LookupTableInterpolator(self.config.ignition_advance_map)
        
        self.knock_interpolator = None
        if self.config.knock_retard_map:
            self.knock_interpolator = LookupTableInterpolator(self.config.knock_retard_map)
    
    def get_base_timing(self, rpm: float, load: float) -> float:
        """
        Get base ignition advance from map.
        
        Args:
            rpm: Engine RPM
            load: Load factor (0-1)
            
        Returns:
            Ignition advance in degrees BTDC
        """
        if self.timing_interpolator:
            return self.timing_interpolator.lookup(rpm, load)
        else:
            # Default timing map approximation
            if rpm < 1000:
                return 8.0
            elif rpm < 3000:
                return 10.0 + (rpm - 1000) / 2000 * 10.0
            elif rpm < 6000:
                return 20.0 + (rpm - 3000) / 3000 * 15.0
            else:
                return 35.0
    
    def get_knock_retard(self, rpm: float, load: float, knock_level: float) -> float:
        """
        Calculate knock retard based on detected knock.
        
        Args:
            rpm: Engine RPM
            load: Load factor (0-1)
            knock_level: Knock intensity (0-1)
            
        Returns:
            Knock retard in degrees
        """
        if knock_level < self.config.knock_threshold:
            return 0.0
        
        # Maximum retard from map
        max_retard = 0.0
        if self.knock_interpolator:
            max_retard = self.knock_interpolator.lookup(rpm, load)
        
        # Scale by knock level
        knock_factor = (knock_level - self.config.knock_threshold) / (1.0 - self.config.knock_threshold)
        retard = max_retard * knock_factor
        
        return retard
    
    def get_final_timing(
        self,
        rpm: float,
        load: float,
        knock_level: float = 0.0
    ) -> float:
        """
        Get final ignition timing after all corrections.
        
        Args:
            rpm: Engine RPM
            load: Load factor (0-1)
            knock_level: Knock intensity (0-1)
            
        Returns:
            Final ignition advance in degrees BTDC
        """
        # Get base timing
        base_timing = self.get_base_timing(rpm, load)
        
        # Apply knock retard
        knock_retard = self.get_knock_retard(rpm, load, knock_level)
        
        # Calculate final timing
        final_timing = base_timing - knock_retard
        
        return max(0.0, final_timing)  # Ensure non-negative
    
    def get_idle_timing(self) -> float:
        """Get ignition timing for idle operation."""
        return self.config.idle_timing_deg
    
    def get_cranking_timing(self) -> float:
        """Get ignition timing for cranking (startup)."""
        return self.config.cranking_timing_deg
    
    def calculate_knock_risk(
        self,
        rpm: float,
        load: float,
        intake_temp_c: float,
        coolant_temp_c: float,
        octane_rating: float
    ) -> float:
        """
        Estimate knock risk based on operating conditions.
        
        Args:
            rpm: Engine RPM
            load: Load factor (0-1)
            intake_temp_c: Intake air temperature in Celsius
            coolant_temp_c: Coolant temperature in Celsius
            octane_rating: Fuel octane rating
            
        Returns:
            Knock risk (0-1)
        """
        # Base risk from load (higher load = higher risk)
        base_risk = load ** 1.5
        
        # Intake temperature effect (hotter = higher risk)
        temp_factor = 1.0 + max(0, (intake_temp_c - 40) / 50) * 0.5
        
        # Octane effect (higher octane = lower risk)
        octane_factor = 1.0 - (octane_rating - 87) / 100 * 0.3
        octane_factor = max(0.5, octane_factor)
        
        # Coolant temperature effect
        coolant_factor = 1.0 + max(0, (coolant_temp_c - 90) / 30) * 0.2
        
        knock_risk = base_risk * temp_factor * octane_factor * coolant_factor
        
        return min(1.0, knock_risk)

