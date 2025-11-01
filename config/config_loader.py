"""Configuration file loader for JSON and YAML formats."""

import json
from pathlib import Path
from typing import Tuple

import yaml

from .engine_config import EngineConfig
from .ecu_config import ECUConfig
from .vehicle_config import VehicleConfig
from .environment_config import EnvironmentConfig


def load_config_from_file(filepath: str) -> Tuple[EngineConfig, ECUConfig, VehicleConfig, EnvironmentConfig]:
    """
    Load complete configuration from JSON or YAML file.
    
    Args:
        filepath: Path to configuration file
        
    Returns:
        Tuple of (engine_config, ecu_config, vehicle_config, environment_config)
    """
    path = Path(filepath)
    
    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {filepath}")
    
    # Load file based on extension
    if path.suffix.lower() in [".yaml", ".yml"]:
        with open(path, 'r') as f:
            data = yaml.safe_load(f)
    elif path.suffix.lower() == ".json":
        with open(path, 'r') as f:
            data = json.load(f)
    else:
        raise ValueError(f"Unsupported file format: {path.suffix}. Use .json, .yaml, or .yml")
    
    # Parse configuration sections
    engine_config = EngineConfig.from_dict(data["engine"])
    ecu_config = ECUConfig.from_dict(data["ecu"])
    vehicle_config = VehicleConfig.from_dict(data["vehicle"])
    environment_config = EnvironmentConfig.from_dict(data["environment"])
    
    return engine_config, ecu_config, vehicle_config, environment_config

