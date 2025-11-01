"""Dynamic time-based simulation with transient effects."""

from dataclasses import dataclass
from typing import List, Dict, Callable
from enum import Enum

from config import EngineConfig, ECUConfig, VehicleConfig, EnvironmentConfig
from simulation.static_analyzer import StaticAnalyzer, StaticResult


class SimulationMode(Enum):
    """Simulation scenarios."""
    
    FULL_THROTTLE_PULL = "full_throttle_pull"
    LAUNCH_CONTROL = "launch_control"
    GEAR_CHANGE = "gear_change"


@dataclass
class DynamicState:
    """State tracking for dynamic simulation."""
    
    time_s: float = 0.0
    rpm: float = 1000.0
    throttle_position: float = 0.0
    gear: int = 1
    vehicle_speed_ms: float = 0.0
    vehicle_speed_kmh: float = 0.0
    boost_psi: float = 0.0
    manifold_pressure_kpa: float = 0.0
    intake_temp_c: float = 0.0
    coolant_temp_c: float = 90.0
    afr: float = 14.7
    knock_level: float = 0.0
    ignition_timing_deg: float = 10.0
    
    # Performance
    torque_nm: float = 0.0
    power_kw: float = 0.0
    acceleration_ms2: float = 0.0


class DynamicSimulator:
    """Dynamic time-based engine simulation with transient effects."""
    
    def __init__(
        self,
        static_analyzer: StaticAnalyzer
    ):
        """
        Initialize dynamic simulator.
        
        Args:
            static_analyzer: Static analyzer for lookup calculations
        """
        self.static = static_analyzer
        self.state = DynamicState()
        self.dt = 0.01  # 10ms default timestep
        
        # Initialize engine state
        self.state.intake_temp_c = self.static.env_config.ambient_temperature_c
        self.state.manifold_pressure_kpa = self.static.env_config.barometric_pressure_kpa
    
    def simulate_scenario(
        self,
        mode: SimulationMode,
        duration_s: float = 30.0,
        throttle_fn: Callable[[float], float] = None
    ) -> List[DynamicState]:
        """
        Simulate a driving scenario.
        
        Args:
            mode: Simulation mode/scenario
            duration_s: Simulation duration in seconds
            throttle_fn: Function returning throttle position for given time
            
        Returns:
            List of state snapshots
        """
        # Initialize based on mode
        if mode == SimulationMode.LAUNCH_CONTROL:
            self.state.gear = 1
            self.state.throttle_position = 1.0
            self.state.rpm = self.static.ecu_config.ignition.idle_timing_deg * 100
        elif mode == SimulationMode.FULL_THROTTLE_PULL:
            self.state.gear = 1
            self.state.throttle_position = 1.0
            self.state.rpm = 1000.0
        else:
            self.state.gear = 1
            self.state.rpm = 1000.0
        
        # Simulation loop
        history = []
        steps = int(duration_s / self.dt)
        
        for i in range(steps):
            # Update throttle if function provided
            if throttle_fn:
                self.state.throttle_position = throttle_fn(self.state.time_s)
            
            # Advance one timestep
            self._advance_timestep(mode)
            
            # Record state
            history.append(DynamicState(**self.state.__dict__))
        
        return history
    
    def _advance_timestep(self, mode: SimulationMode):
        """Advance simulation by one timestep."""
        # Get static performance at current RPM
        try:
            static_result = self.static.analyze_rpm_point(
                self.state.rpm,
                self.state.throttle_position,
                self.state.gear
            )
        except:
            static_result = None
        
        if static_result:
            # Boost response (transient)
            self.state.boost_psi = self.static.boost_ctrl.calculate_boost_response(
                self.state.time_s,
                self.state.throttle_position,
                self.state.rpm,
                self.dt
            )
            
            self.state.manifold_pressure_kpa = (
                self.static.env_config.barometric_pressure_kpa +
                self.static.airflow.convert_psi_to_kpa(self.state.boost_psi)
            )
            
            # Thermal effects
            self.state.intake_temp_c = static_result.intake_temp_c
            
            # Update knock
            self.state.knock_level = static_result.knock_level
            
            # Set outputs
            self.state.torque_nm = static_result.brake_torque_nm
            self.state.power_kw = static_result.power_kw
            self.state.acceleration_ms2 = static_result.acceleration_ms2
            self.state.afr = static_result.target_afr
            self.state.ignition_timing_deg = static_result.ignition_timing_deg
        
        # Update vehicle speed from acceleration
        if static_result:
            self.state.vehicle_speed_ms += self.state.acceleration_ms2 * self.dt
            self.state.vehicle_speed_ms = max(0, self.state.vehicle_speed_ms)
            self.state.vehicle_speed_kmh = self.state.vehicle_speed_ms * 3.6
        
        # Update RPM based on vehicle speed
        self.state.rpm = self.static.drivetrain.get_rpm_at_speed(
            self.state.vehicle_speed_ms,
            self.state.gear
        )
        
        # Automatic upshifts
        if mode in [SimulationMode.FULL_THROTTLE_PULL, SimulationMode.LAUNCH_CONTROL]:
            redline = 7000
            if self.state.rpm > redline and self.state.gear < len(self.static.vehicle_config.gear_ratios):
                self.state.gear += 1
                # RPM drops after shift (approximate)
                self.state.rpm *= 0.65
        
        # Advance time
        self.state.time_s += self.dt
    
    def simulate_launch_control(
        self,
        hold_rpm: float = 3500,
        duration_s: float = 5.0
    ) -> List[DynamicState]:
        """
        Simulate launch control scenario.
        
        Args:
            hold_rpm: RPM to hold during launch
            duration_s: Simulation duration
            
        Returns:
            List of state snapshots
        """
        self.state.rpm = hold_rpm
        self.state.gear = 1
        self.state.throttle_position = 1.0
        self.state.vehicle_speed_ms = 0.0
        
        history = []
        steps = int(duration_s / self.dt)
        
        for i in range(steps):
            # Hold RPM during clutch engagement
            if i < steps * 0.1:  # First 10% of time
                self.state.rpm = hold_rpm
            else:
                # Release and accelerate
                self._advance_timestep(SimulationMode.LAUNCH_CONTROL)
            
            history.append(DynamicState(**self.state.__dict__))
        
        return history
    
    def get_performance_metrics(self, history: List[DynamicState]) -> Dict:
        """
        Extract performance metrics from simulation history.
        
        Args:
            history: List of state snapshots
            
        Returns:
            Dictionary of performance metrics
        """
        if not history:
            return {}
        
        # Find peaks
        max_power = max(s.power_kw for s in history)
        max_torque = max(s.torque_nm for s in history)
        max_speed_kmh = max(s.vehicle_speed_kmh for s in history)
        max_acceleration = max(s.acceleration_ms2 for s in history)
        max_boost = max(s.boost_psi for s in history)
        
        # Find times
        duration = history[-1].time_s
        
        return {
            "duration_s": duration,
            "max_power_kw": max_power,
            "max_torque_nm": max_torque,
            "max_speed_kmh": max_speed_kmh,
            "max_acceleration_ms2": max_acceleration,
            "max_boost_psi": max_boost,
            "final_speed_kmh": history[-1].vehicle_speed_kmh,
        }

