"""Static performance analysis at discrete RPM points."""

from dataclasses import dataclass
from typing import List, Dict

from config import EngineConfig, ECUConfig, VehicleConfig, EnvironmentConfig
from engine import ThermodynamicsCalculator, MechanicalCalculator, FrictionModel, AirflowCalculator
from ecu import FuelController, IgnitionController, BoostController
from vehicle import DrivetrainCalculator, AerodynamicsCalculator, AccelerationCalculator, TopSpeedCalculator


@dataclass
class StaticResult:
    """Results from static analysis at a single RPM point."""
    
    rpm: float
    throttle_position: float
    volumetric_efficiency: float
    air_mass_flow_gs: float
    boost_psi: float
    manifold_pressure_kpa: float
    target_afr: float
    actual_afr: float
    ignition_timing_deg: float
    knock_level: float
    intake_temp_c: float
    
    # Mechanical outputs
    imep_bar: float
    indicated_torque_nm: float
    friction_loss_percent: float
    brake_torque_nm: float
    power_kw: float
    power_hp: float
    
    # Vehicle outputs (for given gear)
    gear: int
    wheel_torque_nm: float
    vehicle_speed_kmh: float
    acceleration_ms2: float
    
    # Efficiency
    bsfc_g_per_kwh: float
    thermal_efficiency: float


class StaticAnalyzer:
    """Analyze engine performance at discrete RPM points."""
    
    def __init__(
        self,
        engine_config: EngineConfig,
        ecu_config: ECUConfig,
        vehicle_config: VehicleConfig,
        environment_config: EnvironmentConfig
    ):
        """
        Initialize static analyzer.
        
        Args:
            engine_config: Engine mechanical parameters
            ecu_config: ECU control parameters
            vehicle_config: Vehicle parameters
            environment_config: Environmental conditions
        """
        # Configuration
        self.engine_config = engine_config
        self.ecu_config = ecu_config
        self.vehicle_config = vehicle_config
        self.env_config = environment_config
        
        # Calculators
        self.thermo = ThermodynamicsCalculator(engine_config, environment_config)
        self.mech = MechanicalCalculator(engine_config)
        self.friction = FrictionModel(engine_config)
        self.airflow = AirflowCalculator(engine_config, environment_config)
        
        # Controllers
        self.fuel_ctrl = FuelController(ecu_config)
        self.ignition_ctrl = IgnitionController(ecu_config)
        self.boost_ctrl = BoostController(ecu_config)
        
        # Vehicle
        self.drivetrain = DrivetrainCalculator(vehicle_config)
        self.aero = AerodynamicsCalculator(vehicle_config)
        self.accel = AccelerationCalculator(vehicle_config, self.drivetrain, self.aero)
        self.top_speed_calc = TopSpeedCalculator(vehicle_config, self.drivetrain, self.aero)
    
    def analyze_rpm_point(
        self,
        rpm: float,
        throttle_position: float = 1.0,
        gear: int = 1
    ) -> StaticResult:
        """
        Analyze engine performance at a single RPM.
        
        Args:
            rpm: Engine RPM
            throttle_position: Throttle position (0-1)
            gear: Current gear
            
        Returns:
            Static analysis results
        """
        # Boost control
        boost_psi = self.boost_ctrl.get_target_boost() * throttle_position
        boost_kpa = self.airflow.convert_psi_to_kpa(boost_psi)
        manifold_pressure = self.env_config.barometric_pressure_kpa + boost_kpa
        
        # Thermodynamics
        ve = self.thermo.calculate_volumetric_efficiency(rpm, throttle_position, boost_kpa)
        air_flow = self.thermo.calculate_actual_airflow(rpm, throttle_position, boost_kpa)
        
        # Intake temperature
        intake_density = self.thermo.calculate_intake_charge_density(
            boost_kpa,
            self.ecu_config.boost.intercooler_efficiency_percent / 100.0
        )
        intake_temp_c = self.env_config.ambient_temperature_c + boost_kpa * 0.5
        
        # ECU control
        load = throttle_position
        target_afr = self.fuel_ctrl.get_target_afr(rpm, load)
        ignition_timing = self.ignition_ctrl.get_final_timing(rpm, load, knock_level=0.0)
        
        # Knock estimation
        knock_level = self.ignition_ctrl.calculate_knock_risk(
            rpm, load, intake_temp_c, 90.0, self.ecu_config.fuel.fuel_octane_rating
        )
        
        # Apply knock retard
        if knock_level > self.ignition_ctrl.config.knock_threshold:
            ignition_timing = self.ignition_ctrl.get_final_timing(rpm, load, knock_level)
        
        # Fuel flow
        fuel_flow = self.thermo.calculate_fuel_flow(air_flow, target_afr)
        
        # IMEP estimation
        imep = self.mech.estimate_imep_from_conditions(
            rpm, target_afr, ve, intake_density, ignition_timing
        )
        
        # Mechanical outputs
        indicated_torque = self.mech.calculate_indicated_torque(imep)
        friction_loss = self.friction.calculate_friction_loss_percent(rpm, load)
        brake_torque = self.mech.calculate_brake_torque(indicated_torque, friction_loss)
        power_kw = self.mech.calculate_power_kw(brake_torque, rpm)
        power_hp = self.mech.calculate_power_hp(brake_torque, rpm)
        
        # BSFC
        bsfc = self.mech.calculate_bsfc(fuel_flow, power_kw)
        thermal_eff = self.mech.calculate_thermal_efficiency(power_kw, fuel_flow)
        
        # Vehicle dynamics
        wheel_torque = self.drivetrain.calculate_wheel_torque(brake_torque, gear)
        speed_kmh = self.drivetrain.calculate_vehicle_speed_kmh(rpm, gear)
        speed_ms = speed_kmh / 3.6
        acceleration = self.accel.calculate_acceleration(brake_torque, gear, speed_ms)
        
        return StaticResult(
            rpm=rpm,
            throttle_position=throttle_position,
            volumetric_efficiency=ve,
            air_mass_flow_gs=air_flow,
            boost_psi=boost_psi,
            manifold_pressure_kpa=manifold_pressure,
            target_afr=target_afr,
            actual_afr=target_afr,  # Static mode assumes perfect control
            ignition_timing_deg=ignition_timing,
            knock_level=knock_level,
            intake_temp_c=intake_temp_c,
            imep_bar=imep,
            indicated_torque_nm=indicated_torque,
            friction_loss_percent=friction_loss,
            brake_torque_nm=brake_torque,
            power_kw=power_kw,
            power_hp=power_hp,
            gear=gear,
            wheel_torque_nm=wheel_torque,
            vehicle_speed_kmh=speed_kmh,
            acceleration_ms2=acceleration,
            bsfc_g_per_kwh=bsfc,
            thermal_efficiency=thermal_eff
        )
    
    def sweep_rpm_range(
        self,
        min_rpm: float = 1000,
        max_rpm: float = 7000,
        rpm_step: float = 100,
        throttle_position: float = 1.0,
        gear: int = 1
    ) -> List[StaticResult]:
        """
        Sweep RPM range and analyze performance.
        
        Args:
            min_rpm: Starting RPM
            max_rpm: Ending RPM
            rpm_step: RPM increment
            throttle_position: Throttle position (0-1)
            gear: Current gear
            
        Returns:
            List of static results
        """
        results = []
        
        rpm = min_rpm
        while rpm <= max_rpm:
            result = self.analyze_rpm_point(rpm, throttle_position, gear)
            results.append(result)
            rpm += rpm_step
        
        return results
    
    def find_peak_power(self, results: List[StaticResult]) -> StaticResult:
        """Find RPM point with peak power."""
        return max(results, key=lambda r: r.power_kw)
    
    def find_peak_torque(self, results: List[StaticResult]) -> StaticResult:
        """Find RPM point with peak torque."""
        return max(results, key=lambda r: r.brake_torque_nm)
    
    def get_performance_summary(self, results: List[StaticResult]) -> Dict:
        """
        Generate performance summary statistics.
        
        Args:
            results: List of static analysis results
            
        Returns:
            Dictionary of performance metrics
        """
        peak_torque = self.find_peak_torque(results)
        peak_power = self.find_peak_power(results)
        
        # Calculate top speed
        power_curve = [r.power_kw for r in results]
        rpm_curve = [r.rpm for r in results]
        top_gear = len(self.vehicle_config.gear_ratios)
        
        try:
            top_speed = self.top_speed_calc.calculate_top_speed(
                power_curve, rpm_curve, top_gear
            )
        except:
            top_speed = 0.0
        
        return {
            "peak_torque_nm": peak_torque.brake_torque_nm,
            "peak_torque_rpm": peak_torque.rpm,
            "peak_power_kw": peak_power.power_kw,
            "peak_power_hp": peak_power.power_hp,
            "peak_power_rpm": peak_power.rpm,
            "redline_rpm": max(r.rpm for r in results),
            "top_speed_kmh": top_speed,
            "displacement_cc": self.engine_config.displacement_cc,
            "displacement_l": self.engine_config.displacement_l,
            "compression_ratio": self.engine_config.compression_ratio,
        }

