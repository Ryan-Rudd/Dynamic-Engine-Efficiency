"""Boost pressure control logic."""

from dataclasses import dataclass

from config.ecu_config import ECUConfig, BoostConfig
from ecu.lookup_tables import LookupTableInterpolator


@dataclass
class TurboState:
    """State tracking for turbocharger."""
    
    current_boost_psi: float = 0.0
    target_boost_psi: float = 0.0
    wastegate_duty: float = 0.0
    turbo_speed: float = 0.0  # RPM
    
    def reset(self):
        """Reset turbo state."""
        self.current_boost_psi = 0.0
        self.target_boost_psi = 0.0
        self.wastegate_duty = 0.0
        self.turbo_speed = 0.0


class BoostController:
    """Control turbo boost pressure and wastegate."""
    
    def __init__(self, ecu_config: ECUConfig):
        """
        Initialize boost controller.
        
        Args:
            ecu_config: ECU configuration
        """
        self.config = ecu_config.boost
        self.state = TurboState()
        
        # Initialize turbo efficiency map
        self.efficiency_interpolator = None
        if self.config.turbo_efficiency_map:
            self.efficiency_interpolator = LookupTableInterpolator(self.config.turbo_efficiency_map)
    
    def get_target_boost(self) -> float:
        """Get target boost pressure."""
        return self.config.boost_target_psi
    
    def get_wastegate_base_duty(self) -> float:
        """Get base wastegate duty cycle."""
        return self.config.wastegate_base_duty_percent
    
    def calculate_wastegate_duty(self, target_boost_psi: float, actual_boost_psi: float) -> float:
        """
        Calculate wastegate duty cycle for target boost.
        
        Args:
            target_boost_psi: Target boost pressure
            actual_boost_psi: Current boost pressure
            
        Returns:
            Wastegate duty cycle (0-100%)
        """
        # Simple proportional control
        error = target_boost_psi - actual_boost_psi
        
        # Base duty cycle
        duty = self.config.wastegate_base_duty_percent
        
        # Adjust for error (inverted: more duty = less boost)
        if error > 3:
            duty -= 20
        elif error > 1:
            duty -= 10
        elif error < -3:
            duty += 20
        elif error < -1:
            duty += 10
        
        # Add wastegate creep compensation
        duty += self.config.wastegate_creep_offset
        
        return max(0, min(100, duty))
    
    def calculate_boost_response(
        self,
        time_s: float,
        throttle_position: float,
        rpm: float,
        dt: float = 0.01
    ) -> float:
        """
        Calculate boost pressure response with spool rate.
        Simulates transient turbo response.
        
        Args:
            time_s: Current simulation time
            throttle_position: Throttle position (0-1)
            rpm: Engine RPM
            dt: Time step in seconds
            
        Returns:
            Current boost pressure in PSI
        """
        # Only generate boost if throttle is open
        if throttle_position < 0.05:
            # Decay boost when off throttle
            self.state.current_boost_psi *= 0.95
            return self.state.current_boost_psi
        
        # Determine target boost based on load
        target_boost = self.config.boost_target_psi * throttle_position
        
        # Turbo spool rate (PSI per second)
        spool_rate = self.config.turbo_spool_rate_1s
        
        # RPM effect on spool rate
        rpm_factor = 1.0
        if rpm < 2000:
            rpm_factor = 0.3
        elif rpm < 3000:
            rpm_factor = 0.7
        elif rpm > 6000:
            rpm_factor = 0.9
        
        # Adjust spool rate
        effective_spool_rate = spool_rate * rpm_factor
        
        # Calculate boost increment
        boost_error = target_boost - self.state.current_boost_psi
        max_increment = effective_spool_rate * dt
        
        if abs(boost_error) > 0.1:
            # Spool up or down
            if boost_error > 0:
                # Spooling up
                increment = min(boost_error, max_increment)
            else:
                # Spooling down
                increment = max(boost_error, -max_increment)
            
            self.state.current_boost_psi += increment
        else:
            # Reached target
            self.state.current_boost_psi = target_boost
        
        return self.state.current_boost_psi
    
    def get_turbo_efficiency(
        self,
        pressure_ratio: float,
        flow_rate_gs: float
    ) -> float:
        """
        Get turbo compressor efficiency.
        
        Args:
            pressure_ratio: Compression pressure ratio
            flow_rate_gs: Air mass flow in g/s
            
        Returns:
            Compressor efficiency (0-1)
        """
        if not self.efficiency_interpolator:
            return 0.70  # Default efficiency
        
        # Clamp to valid ranges
        pr_min = self.efficiency_interpolator.get_min_rpm()
        pr_max = self.efficiency_interpolator.get_max_rpm()
        flow_min = self.efficiency_interpolator.get_min_load()
        flow_max = self.efficiency_interpolator.get_max_load()
        
        pressure_ratio_clamped = max(pr_min, min(pr_max, pressure_ratio))
        flow_clamped = max(flow_min, min(flow_max, flow_rate_gs))
        
        return self.efficiency_interpolator.lookup(pressure_ratio_clamped, flow_clamped)
    
    def reset(self):
        """Reset turbo state."""
        self.state.reset()

