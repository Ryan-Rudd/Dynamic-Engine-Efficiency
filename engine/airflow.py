"""Airflow and boost pressure calculations."""

from config.engine_config import EngineConfig
from config.environment_config import EnvironmentConfig


class AirflowCalculator:
    """Calculate airflow and forced induction effects."""
    
    ATMOSPHERIC_PRESSURE_KPA = 101.325
    PSI_TO_KPA = 6.89476
    KPA_TO_PSI = 1.0 / 6.89476
    
    def __init__(self, engine_config: EngineConfig, environment_config: EnvironmentConfig):
        """
        Initialize airflow calculator.
        
        Args:
            engine_config: Engine mechanical parameters
            environment_config: Environmental conditions
        """
        self.engine_config = engine_config
        self.env_config = environment_config
    
    def convert_psi_to_kpa(self, psi: float) -> float:
        """Convert psi to kPa."""
        return psi * self.PSI_TO_KPA
    
    def convert_kpa_to_psi(self, kpa: float) -> float:
        """Convert kPa to psi."""
        return kpa * self.KPA_TO_PSI
    
    def calculate_boost_pressure_kpa(self, manifold_pressure_kpa: float) -> float:
        """
        Calculate boost pressure above atmospheric.
        Formula from README Section 6.
        
        Formula: Boost Pressure = MAP - Ambient Pressure
        
        Args:
            manifold_pressure_kpa: Manifold absolute pressure in kPa
            
        Returns:
            Boost pressure in kPa
        """
        ambient_pressure = self.env_config.barometric_pressure_kpa
        return manifold_pressure_kpa - ambient_pressure
    
    def calculate_boost_psi(self, manifold_pressure_kpa: float) -> float:
        """Calculate boost pressure in PSI."""
        boost_kpa = self.calculate_boost_pressure_kpa(manifold_pressure_kpa)
        return self.convert_kpa_to_psi(boost_kpa)
    
    def calculate_manifold_pressure(
        self,
        target_boost_psi: float
    ) -> float:
        """
        Calculate manifold absolute pressure from target boost.
        
        Args:
            target_boost_psi: Desired boost pressure in PSI
            
        Returns:
            Manifold absolute pressure in kPa
        """
        target_boost_kpa = self.convert_psi_to_kpa(target_boost_psi)
        manifold_pressure = self.env_config.barometric_pressure_kpa + target_boost_kpa
        return manifold_pressure
    
    def calculate_pressure_ratio(self, boost_psi: float) -> float:
        """
        Calculate compressor pressure ratio.
        
        Args:
            boost_psi: Boost pressure in PSI
            
        Returns:
            Pressure ratio (dimensionless)
        """
        boost_kpa = self.convert_psi_to_kpa(boost_psi)
        ambient_kpa = self.env_config.barometric_pressure_kpa
        return (ambient_kpa + boost_kpa) / ambient_kpa
    
    def estimate_wastegate_duty(
        self,
        target_boost_psi: float,
        actual_boost_psi: float,
        base_duty: float
    ) -> float:
        """
        Estimate wastegate duty cycle for boost control.
        
        Args:
            target_boost_psi: Target boost pressure
            actual_boost_psi: Current boost pressure
            base_duty: Base wastegate duty cycle
            
        Returns:
            Wastegate duty cycle (0-100%)
        """
        error = target_boost_psi - actual_boost_psi
        
        # Simple PID-like control
        if error > 5:
            duty = max(0, base_duty - 20)
        elif error > 2:
            duty = base_duty - 10
        elif error > 0:
            duty = base_duty - 5
        elif error > -2:
            duty = base_duty
        else:
            duty = min(100, base_duty + 10)
        
        return max(0, min(100, duty))
    
    def calculate_turbo_compressor_power(
        self,
        air_flow_gs: float,
        pressure_ratio: float,
        compressor_efficiency: float = 0.70
    ) -> float:
        """
        Calculate power required to drive turbo compressor.
        
        Args:
            air_flow_gs: Air mass flow rate in g/s
            pressure_ratio: Compressor pressure ratio
            compressor_efficiency: Compressor efficiency (0-1)
            
        Returns:
            Compressor power in kW
        """
        if pressure_ratio <= 1.0:
            return 0.0
        
        # Specific heat ratio for air
        gamma = 1.4
        
        # Air mass flow in kg/s
        air_flow_kgs = air_flow_gs / 1000.0
        
        # Specific heat at constant pressure for air (J/kg·K)
        cp = 1005
        
        # Inlet temperature in Kelvin
        t_inlet = self.env_config.ambient_temperature_k
        
        # Isentropic temperature rise
        t_outlet_ideal = t_inlet * (pressure_ratio ** ((gamma - 1) / gamma))
        
        # Actual temperature rise accounting for efficiency
        t_outlet = t_inlet + (t_outlet_ideal - t_inlet) / compressor_efficiency
        
        # Power required
        power_watts = air_flow_kgs * cp * (t_outlet - t_inlet)
        
        return power_watts / 1000.0  # Convert to kW

