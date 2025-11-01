"""Thermodynamic calculations for air density, volumetric efficiency, and cylinder pressure."""

from config.environment_config import EnvironmentConfig
from config.engine_config import EngineConfig


class ThermodynamicsCalculator:
    """Calculate thermodynamic properties and cylinder conditions."""
    
    # Constants
    R_AIR = 287.05  # J/(kg·K) - specific gas constant for dry air
    ATMOSPHERIC_PRESSURE_KPA = 101.325
    STOICHIOMETRIC_AFR = 14.7  # for gasoline
    
    def __init__(self, engine_config: EngineConfig, environment_config: EnvironmentConfig):
        """
        Initialize thermodynamics calculator.
        
        Args:
            engine_config: Engine mechanical parameters
            environment_config: Environmental conditions
        """
        self.engine_config = engine_config
        self.env_config = environment_config
    
    def calculate_air_density(self, temperature_c: float, pressure_kpa: float) -> float:
        """
        Calculate air density using ideal gas law.
        
        Formula: ρ = P / (R * T)
        
        Args:
            temperature_c: Temperature in Celsius
            pressure_kpa: Pressure in kPa
            
        Returns:
            Air density in kg/m³
        """
        temperature_k = temperature_c + 273.15
        density = (pressure_kpa * 1000) / (self.R_AIR * temperature_k)
        return density
    
    def calculate_volumetric_efficiency(
        self,
        rpm: float,
        throttle_position: float = 1.0,
        boost_pressure_kpa: float = 0.0
    ) -> float:
        """
        Calculate volumetric efficiency based on RPM and load.
        
        Simplified model: VE varies with RPM, compression ratio, and valve train.
        Higher VE at mid-RPM due to intake/exhaust tuning.
        
        Args:
            rpm: Engine speed
            throttle_position: Throttle position (0-1)
            boost_pressure_kpa: Boost pressure above atmospheric
            
        Returns:
            Volumetric efficiency (0-1.0+ for boosted)
        """
        # Base VE from compression ratio and valve train
        base_ve = 0.75 + (self.engine_config.compression_ratio - 8.0) * 0.02
        
        # Valve train contribution (higher lift/duration = higher VE)
        valve_factor = (
            self.engine_config.valve_count_per_cylinder / 4.0 *
            (self.engine_config.cam_lift_mm / 10.0) *
            (self.engine_config.cam_duration_deg / 240.0)
        )
        base_ve *= (0.9 + valve_factor * 0.2)
        
        # RPM-based VE curve (peaks around 3500-5000 RPM typically)
        peak_rpm = 4000 + self.engine_config.cam_duration_deg * 5
        
        if rpm < 1000:
            # Idle/low RPM losses
            rpm_factor = 0.6 + (rpm / 1000) * 0.2
        elif rpm < peak_rpm:
            # Increasing VE with RPM
            rpm_factor = 0.8 + (rpm - 1000) / (peak_rpm - 1000) * 0.2
        else:
            # Choking at high RPM
            rpm_factor = 1.0 - ((rpm - peak_rpm) / 5000) * 0.3
            rpm_factor = max(0.7, rpm_factor)
        
        # Throttle position effect
        throttle_factor = 0.7 + throttle_position * 0.3
        
        # Boost pressure adds to VE (forced induction can exceed 100% VE)
        boost_factor = 1.0 + (boost_pressure_kpa / 100.0) * 0.5
        
        volumetric_efficiency = base_ve * rpm_factor * throttle_factor * boost_factor
        return volumetric_efficiency
    
    def calculate_theoretical_airflow(self, rpm: float) -> float:
        """
        Calculate theoretical air mass flow rate.
        
        Formula: M_dot = VE * ρ * V_displacement * RPM / (2 * 60)
        
        Args:
            rpm: Engine speed
            
        Returns:
            Theoretical air mass flow rate in g/s
        """
        # Air density at ambient conditions
        air_density = self.calculate_air_density(
            self.env_config.ambient_temperature_c,
            self.env_config.barometric_pressure_kpa
        )
        
        # Displacement volume in cubic meters
        displacement_m3 = self.engine_config.displacement_cc / 1e6
        
        # Theoretical mass flow: 4-stroke engine: 1 intake stroke per 2 crankshaft rotations
        theoretical_mass_flow = air_density * displacement_m3 * rpm / 120.0
        
        return theoretical_mass_flow * 1000  # Convert to g/s
    
    def calculate_actual_airflow(
        self,
        rpm: float,
        throttle_position: float = 1.0,
        boost_pressure_kpa: float = 0.0
    ) -> float:
        """
        Calculate actual air mass flow rate based on volumetric efficiency.
        
        Args:
            rpm: Engine speed
            throttle_position: Throttle position (0-1)
            boost_pressure_kpa: Boost pressure above atmospheric
            
        Returns:
            Actual air mass flow rate in g/s
        """
        ve = self.calculate_volumetric_efficiency(rpm, throttle_position, boost_pressure_kpa)
        theoretical_flow = self.calculate_theoretical_airflow(rpm)
        return theoretical_flow * ve
    
    def calculate_intake_charge_density(
        self,
        boost_pressure_kpa: float,
        intercooler_efficiency: float = 0.0
    ) -> float:
        """
        Calculate intake charge density after compression and intercooling.
        
        Args:
            boost_pressure_kpa: Boost pressure above atmospheric
            intercooler_efficiency: Intercooler efficiency (0-1)
            
        Returns:
            Intake charge density in kg/m³
        """
        # Intake manifold pressure
        manifold_pressure = self.env_config.barometric_pressure_kpa + boost_pressure_kpa
        
        # Temperature after compressor (adiabatic compression)
        ambient_k = self.env_config.ambient_temperature_k
        pressure_ratio = manifold_pressure / self.env_config.barometric_pressure_kpa
        gamma = 1.4  # specific heat ratio for air
        
        compressor_temp = ambient_k * (pressure_ratio ** ((gamma - 1) / gamma))
        
        # Temperature after intercooler
        intercooler_temp_drop = (compressor_temp - ambient_k) * intercooler_efficiency
        final_temp_k = compressor_temp - intercooler_temp_drop
        
        # Density after compression
        final_temp_c = final_temp_k - 273.15
        density = self.calculate_air_density(final_temp_c, manifold_pressure)
        
        return density
    
    def calculate_fuel_flow(
        self,
        air_mass_flow_gs: float,
        afr: float
    ) -> float:
        """
        Calculate fuel mass flow rate for given air flow and AFR.
        
        Args:
            air_mass_flow_gs: Air mass flow in g/s
            afr: Air-fuel ratio
            
        Returns:
            Fuel mass flow rate in g/s
        """
        return air_mass_flow_gs / afr
    
    def calculate_bmep(
        self,
        brake_torque_nm: float
    ) -> float:
        """
        Calculate Brake Mean Effective Pressure from torque.
        
        Formula: BMEP = (Torque * 4π) / (Displacement * Cylinders)
        
        Args:
            brake_torque_nm: Brake torque in Nm
            
        Returns:
            BMEP in bar
        """
        displacement_m3 = self.engine_config.displacement_cc / 1e6
        bmep = (brake_torque_nm * 4 * 3.14159) / (displacement_m3 * self.engine_config.cylinder_count)
        return bmep / 1e5  # Convert Pa to bar

