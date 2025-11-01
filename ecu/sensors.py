"""Sensor simulation for ECU inputs."""

import numpy as np

from config.ecu_config import ECUConfig
from config.engine_config import EngineConfig


class SensorSimulator:
    """Simulate sensor outputs for ECU feedback."""
    
    def __init__(self, engine_config: EngineConfig, ecu_config: ECUConfig):
        """
        Initialize sensor simulator.
        
        Args:
            engine_config: Engine configuration
            ecu_config: ECU configuration
        """
        self.engine_config = engine_config
        self.ecu_config = ecu_config
        
        # Sensor noise characteristics
        self.maf_noise_sigma = 0.02  # 2% noise
        self.map_noise_sigma = 0.01  # 1% noise
        self.tps_noise_sigma = 0.005  # 0.5% noise
        self.o2_noise_sigma = 0.05  # 5% noise
        self.iat_noise_sigma = 1.0  # 1°C noise
        self.knock_noise_sigma = 0.05  # 5% noise
    
    def read_maf(self, actual_airflow_gs: float, add_noise: bool = False) -> float:
        """
        Read MAF sensor output.
        
        Args:
            actual_airflow_gs: Actual air mass flow in g/s
            add_noise: Whether to add sensor noise
            
        Returns:
            MAF reading in g/s
        """
        if add_noise:
            noise = np.random.normal(0, actual_airflow_gs * self.maf_noise_sigma)
            return max(0, actual_airflow_gs + noise)
        return actual_airflow_gs
    
    def read_map(self, manifold_pressure_kpa: float, add_noise: bool = False) -> float:
        """
        Read MAP sensor output.
        
        Args:
            manifold_pressure_kpa: Manifold pressure in kPa
            add_noise: Whether to add sensor noise
            
        Returns:
            MAP reading in kPa
        """
        if add_noise:
            noise = np.random.normal(0, manifold_pressure_kpa * self.map_noise_sigma)
            return max(0, manifold_pressure_kpa + noise)
        return manifold_pressure_kpa
    
    def read_tps(self, throttle_position: float, add_noise: bool = False) -> float:
        """
        Read throttle position sensor output.
        
        Args:
            throttle_position: Throttle position (0-1)
            add_noise: Whether to add sensor noise
            
        Returns:
            TPS reading (0-1)
        """
        if add_noise:
            noise = np.random.normal(0, self.tps_noise_sigma)
            return np.clip(throttle_position + noise, 0, 1)
        return throttle_position
    
    def read_o2_voltage(self, afr: float, add_noise: bool = False) -> float:
        """
        Read oxygen sensor voltage.
        
        Typical sensor: 0.1V = lean (AFR > 14.7), 0.9V = rich (AFR < 14.7)
        
        Args:
            afr: Air-fuel ratio
            add_noise: Whether to add sensor noise
            
        Returns:
            O2 sensor voltage (0-1V)
        """
        stoichiometric = 14.7
        
        if afr > stoichiometric:
            # Lean: low voltage
            voltage = 0.1 + (stoichiometric / afr) * 0.3
        else:
            # Rich: high voltage
            voltage = 0.4 + ((stoichiometric - afr) / stoichiometric) * 0.5
        
        voltage = np.clip(voltage, 0, 1.0)
        
        if add_noise:
            noise = np.random.normal(0, self.o2_noise_sigma)
            voltage = np.clip(voltage + noise, 0, 1.0)
        
        return voltage
    
    def read_iat(self, intake_temp_c: float, add_noise: bool = False) -> float:
        """
        Read intake air temperature sensor.
        
        Args:
            intake_temp_c: Intake temperature in Celsius
            add_noise: Whether to add sensor noise
            
        Returns:
            IAT reading in Celsius
        """
        if add_noise:
            noise = np.random.normal(0, self.iat_noise_sigma)
            return intake_temp_c + noise
        return intake_temp_c
    
    def read_ect(self, coolant_temp_c: float, add_noise: bool = False) -> float:
        """
        Read engine coolant temperature sensor.
        
        Args:
            coolant_temp_c: Coolant temperature in Celsius
            add_noise: Whether to add sensor noise
            
        Returns:
            ECT reading in Celsius
        """
        if add_noise:
            noise = np.random.normal(0, 1.5)  # Slightly more noise than IAT
            return max(-40, min(150, coolant_temp_c + noise))
        return coolant_temp_c
    
    def read_knock(self, knock_level: float, add_noise: bool = False) -> float:
        """
        Read knock sensor output.
        
        Args:
            knock_level: Actual knock intensity (0-1)
            add_noise: Whether to add sensor noise
            
        Returns:
            Knock sensor reading (0-1)
        """
        if add_noise:
            noise = np.random.normal(0, knock_level * self.knock_noise_sigma)
            return np.clip(max(0, knock_level + noise), 0, 1)
        return knock_level

