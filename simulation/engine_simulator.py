"""Main engine simulation coordinator."""

from config import EngineConfig, ECUConfig, VehicleConfig, EnvironmentConfig
from simulation.static_analyzer import StaticAnalyzer
from simulation.dynamic_simulator import DynamicSimulator
from config.config_loader import load_config_from_file


class EngineSimulator:
    """Main simulation coordinator combining all modules."""
    
    def __init__(
        self,
        engine_config: EngineConfig = None,
        ecu_config: ECUConfig = None,
        vehicle_config: VehicleConfig = None,
        environment_config: EnvironmentConfig = None
    ):
        """
        Initialize engine simulator.
        
        Can be initialized with configs or loaded from file.
        
        Args:
            engine_config: Engine parameters
            ecu_config: ECU parameters
            vehicle_config: Vehicle parameters
            environment_config: Environmental conditions
        """
        self.engine_config = engine_config
        self.ecu_config = ecu_config
        self.vehicle_config = vehicle_config
        self.env_config = environment_config
        
        # Create analyzers
        if all([engine_config, ecu_config, vehicle_config, environment_config]):
            self.static_analyzer = StaticAnalyzer(
                engine_config, ecu_config, vehicle_config, environment_config
            )
            self.dynamic_simulator = DynamicSimulator(self.static_analyzer)
    
    @classmethod
    def from_config_file(cls, filepath: str) -> "EngineSimulator":
        """
        Create simulator from configuration file.
        
        Args:
            filepath: Path to JSON or YAML config file
            
        Returns:
            Initialized simulator
        """
        engine_config, ecu_config, vehicle_config, env_config = load_config_from_file(filepath)
        return cls(engine_config, ecu_config, vehicle_config, env_config)
    
    def run_static_analysis(
        self,
        min_rpm: float = 1000,
        max_rpm: float = 7000,
        rpm_step: float = 100,
        throttle_position: float = 1.0,
        gear: int = 1
    ):
        """
        Run static performance analysis.
        
        Args:
            min_rpm: Starting RPM
            max_rpm: Ending RPM
            rpm_step: RPM increment
            throttle_position: Throttle position (0-1)
            gear: Current gear
            
        Returns:
            List of StaticResult objects and performance summary
        """
        results = self.static_analyzer.sweep_rpm_range(
            min_rpm, max_rpm, rpm_step, throttle_position, gear
        )
        summary = self.static_analyzer.get_performance_summary(results)
        return results, summary
    
    def run_dynamic_simulation(
        self,
        mode: str = "full_throttle_pull",
        duration_s: float = 30.0
    ):
        """
        Run dynamic simulation.
        
        Args:
            mode: Simulation mode ("full_throttle_pull", "launch_control", etc.)
            duration_s: Duration in seconds
            
        Returns:
            List of DynamicState objects and performance metrics
        """
        from simulation.dynamic_simulator import SimulationMode
        
        mode_enum = SimulationMode[mode.upper()]
        
        if mode_enum == SimulationMode.LAUNCH_CONTROL:
            history = self.dynamic_simulator.simulate_launch_control(duration_s=duration_s)
        else:
            history = self.dynamic_simulator.simulate_scenario(mode_enum, duration_s)
        
        metrics = self.dynamic_simulator.get_performance_metrics(history)
        return history, metrics

