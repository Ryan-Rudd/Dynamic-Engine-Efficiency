"""Mechanical calculations for torque, power, and engine output."""

from config.engine_config import EngineConfig


class MechanicalCalculator:
    """Calculate mechanical outputs: torque and power."""
    
    def __init__(self, engine_config: EngineConfig):
        """
        Initialize mechanical calculator.
        
        Args:
            engine_config: Engine mechanical parameters
        """
        self.engine_config = engine_config
    
    def calculate_imep_from_torque(self, brake_torque_nm: float) -> float:
        """
        Calculate Indicated Mean Effective Pressure from brake torque.
        Inverse of the formula in README Section 6.
        
        Formula: IMEP = (Torque * 4π) / (Displacement * Cylinders)
        
        Args:
            brake_torque_nm: Brake torque in Nm
            
        Returns:
            IMEP in bar
        """
        displacement_m3 = self.engine_config.displacement_cc / 1e6
        imep_pa = (brake_torque_nm * 4 * 3.14159) / (displacement_m3 * self.engine_config.cylinder_count)
        return imep_pa / 1e5  # Convert Pa to bar
    
    def calculate_indicated_torque(self, imep_bar: float) -> float:
        """
        Calculate indicated torque from IMEP.
        Formula from README Section 6.
        
        Formula: Indicated Torque = (IMEP × Displacement × Cylinders) / (4π)
        
        Args:
            imep_bar: Indicated Mean Effective Pressure in bar
            
        Returns:
            Indicated torque in Nm
        """
        imep_pa = imep_bar * 1e5  # Convert bar to Pa
        displacement_m3 = self.engine_config.displacement_cc / 1e6
        indicated_torque = (imep_pa * displacement_m3 * self.engine_config.cylinder_count) / (4 * 3.14159)
        return indicated_torque
    
    def calculate_brake_torque(
        self,
        indicated_torque_nm: float,
        friction_loss_percent: float
    ) -> float:
        """
        Calculate brake torque from indicated torque accounting for friction.
        Formula from README Section 6.
        
        Formula: Brake Torque = Indicated Torque × (1 - Friction Loss)
        
        Args:
            indicated_torque_nm: Indicated torque in Nm
            friction_loss_percent: Friction losses as percentage (0-100)
            
        Returns:
            Brake torque in Nm
        """
        friction_factor = 1.0 - (friction_loss_percent / 100.0)
        return indicated_torque_nm * friction_factor
    
    def calculate_power_kw(self, torque_nm: float, rpm: float) -> float:
        """
        Calculate power from torque and RPM.
        Formula from README Section 6.
        
        Formula: Power = Torque × RPM × (2π / 60)
        
        Args:
            torque_nm: Torque in Nm
            rpm: Engine speed in RPM
            
        Returns:
            Power in kW
        """
        omega = 2 * 3.14159 * rpm / 60.0  # Angular velocity in rad/s
        power_watts = torque_nm * omega
        return power_watts / 1000.0  # Convert to kW
    
    def calculate_power_hp(self, torque_nm: float, rpm: float) -> float:
        """
        Calculate power in horsepower.
        
        Args:
            torque_nm: Torque in Nm
            rpm: Engine speed in RPM
            
        Returns:
            Power in HP
        """
        power_kw = self.calculate_power_kw(torque_nm, rpm)
        return power_kw / 0.7457  # kW to HP conversion
    
    def calculate_bsfc(
        self,
        fuel_flow_g_per_sec: float,
        power_kw: float
    ) -> float:
        """
        Calculate Brake Specific Fuel Consumption.
        Formula from README Section 6.
        
        Formula: BSFC = Fuel Flow / Power
        
        Args:
            fuel_flow_g_per_sec: Fuel mass flow rate in g/s
            power_kw: Power output in kW
            
        Returns:
            BSFC in g/kWh (grams per kilowatt-hour)
        """
        if power_kw <= 0:
            return 0.0
        
        # Convert power to kW-hours per hour
        power_kwh_per_hour = power_kw
        
        # Fuel flow in g/hour
        fuel_flow_g_per_hour = fuel_flow_g_per_sec * 3600
        
        bsfc = fuel_flow_g_per_hour / power_kwh_per_hour
        return bsfc
    
    def calculate_thermal_efficiency(
        self,
        power_kw: float,
        fuel_flow_g_per_sec: float,
        fuel_energy_mj_per_kg: float = 44.0
    ) -> float:
        """
        Calculate thermal efficiency.
        
        Args:
            power_kw: Power output in kW
            fuel_flow_g_per_sec: Fuel mass flow in g/s
            fuel_energy_mj_per_kg: Fuel energy density (MJ/kg), default for gasoline
            
        Returns:
            Thermal efficiency (0-1)
        """
        if fuel_flow_g_per_sec <= 0:
            return 0.0
        
        # Energy input rate
        fuel_energy_kw = (fuel_flow_g_per_sec / 1000.0) * fuel_energy_mj_per_kg * 1000
        
        if fuel_energy_kw <= 0:
            return 0.0
        
        # Efficiency
        efficiency = power_kw / fuel_energy_kw
        return max(0.0, min(1.0, efficiency))  # Clamp 0-100%
    
    def estimate_imep_from_conditions(
        self,
        rpm: float,
        afr: float,
        volumetric_efficiency: float,
        intake_density_kg_per_m3: float,
        spark_advance_deg: float
    ) -> float:
        """
        Estimate IMEP from operating conditions.
        Simplified thermodynamic model.
        
        Args:
            rpm: Engine speed
            afr: Air-fuel ratio
            volumetric_efficiency: Volumetric efficiency
            intake_density_kg_per_m3: Intake charge density
            spark_advance_deg: Ignition timing in degrees BTDC
            
        Returns:
            Estimated IMEP in bar
        """
        # Base IMEP from compression ratio
        compression_factor = 1.0 + (self.engine_config.compression_ratio - 8.0) * 0.05
        
        # AFR effect (stochiometric around 14.7)
        afr_ratio = 14.7 / afr
        afr_factor = 0.85 + afr_ratio * 0.15  # Rich mixtures burn better
        
        # VE effect
        ve_factor = 0.7 + volumetric_efficiency * 0.3
        
        # Density effect (forced induction increases cylinder pressure)
        density_factor = 0.9 + (intake_density_kg_per_m3 / 1.2) * 0.1
        
        # Spark advance effect (optimal around 20-35 degrees)
        optimal_timing = 25.0
        timing_factor = 1.0 - abs(spark_advance_deg - optimal_timing) / 60.0 * 0.2
        timing_factor = max(0.8, timing_factor)
        
        # RPM effect (slightly lower efficiency at very high RPM)
        rpm_factor = 1.0 - max(0, (rpm - 6000) / 8000) * 0.1
        
        # Base IMEP (typical values 8-12 bar for NA, 15-25 bar for boosted)
        base_imep = 10.0
        
        imep = base_imep * compression_factor * afr_factor * ve_factor * density_factor * timing_factor * rpm_factor
        
        return imep

