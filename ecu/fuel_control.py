"""Fuel injection control logic."""

from config.ecu_config import FuelConfig, ECUConfig
from ecu.lookup_tables import LookupTableInterpolator


class FuelController:
    """Control fuel injection timing and quantity."""
    
    STOICHIOMETRIC_AFR = 14.7
    
    def __init__(self, ecu_config: ECUConfig):
        """
        Initialize fuel controller.
        
        Args:
            ecu_config: ECU configuration
        """
        self.config = ecu_config.fuel
        
        # Initialize AFR lookup table if available
        self.afr_interpolator = None
        if self.config.afr_target_map:
            self.afr_interpolator = LookupTableInterpolator(self.config.afr_target_map)
    
    def get_target_afr(self, rpm: float, load: float) -> float:
        """
        Get target air-fuel ratio from map.
        
        Args:
            rpm: Engine RPM
            load: Load factor (0-1)
            
        Returns:
            Target AFR
        """
        if self.afr_interpolator:
            return self.afr_interpolator.lookup(rpm, load)
        else:
            # Default AFR values
            if load < 0.3:
                return 14.7  # Stoichiometric at low load
            elif load < 0.7:
                return 14.0  # Slightly rich at mid load
            else:
                return 13.2  # Rich at high load
    
    def get_lambda(self, afr: float) -> float:
        """
        Calculate lambda (normalized AFR).
        Formula from README Section 2.
        
        Lambda = AFR / Stoichiometric AFR
        
        Args:
            afr: Air-fuel ratio
            
        Returns:
            Lambda (1.0 = stoich)
        """
        return afr / self.STOICHIOMETRIC_AFR
    
    def calculate_injector_pulse_width(
        self,
        air_mass_flow_gs: float,
        afr: float,
        rpm: float
    ) -> float:
        """
        Calculate injector pulse width.
        
        Args:
            air_mass_flow_gs: Air mass flow in g/s
            afr: Air-fuel ratio
            rpm: Engine RPM
            
        Returns:
            Injector pulse width in milliseconds
        """
        # Fuel mass flow
        fuel_mass_flow_gs = air_mass_flow_gs / afr
        
        # Convert to cc/min
        # Gasoline density ~0.737 g/cc
        gasoline_density_g_per_cc = 0.737
        fuel_flow_ccmin = (fuel_mass_flow_gs / gasoline_density_g_per_cc) * 60
        
        # Calculate pulse width
        if self.config.injector_flow_rate_ccmin <= 0:
            return 0.0
        
        # Duty cycle
        duty_cycle = fuel_flow_ccmin / self.config.injector_flow_rate_ccmin
        
        # Pulse width in ms (assuming 4-stroke: 2 revolutions per intake stroke)
        time_per_intake_stroke_ms = (120000 / rpm) if rpm > 0 else 0
        pulse_width_ms = duty_cycle * time_per_intake_stroke_ms
        
        return pulse_width_ms
    
    def check_fuel_cut(self, rpm: float, throttle_position: float, fuel_cut_rpm: float = 8000) -> bool:
        """
        Check if fuel cut is active.
        
        Args:
            rpm: Engine RPM
            throttle_position: Throttle position (0-1)
            fuel_cut_rpm: RPM limit for fuel cut
            
        Returns:
            True if fuel cut is active
        """
        if rpm >= fuel_cut_rpm and throttle_position < 0.1:
            return True
        return False
    
    def apply_closed_loop_correction(
        self,
        target_afr: float,
        measured_afr: float,
        correction_factor: float = 1.0
    ) -> float:
        """
        Apply closed-loop AFR correction.
        
        Args:
            target_afr: Target AFR
            measured_afr: Measured AFR from O2 sensor
            correction_factor: Lambda correction factor from ECU
            
        Returns:
            Corrected AFR
        """
        lambda_error = (target_afr / self.STOICHIOMETRIC_AFR) - (measured_afr / self.STOICHIOMETRIC_AFR)
        corrected_lambda = (target_afr / self.STOICHIOMETRIC_AFR) + (lambda_error * correction_factor)
        
        return corrected_lambda * self.STOICHIOMETRIC_AFR

