"""
Dynamic Engine Efficiency - Modular Engine Simulation Environment

A comprehensive Python package for simulating internal combustion engine performance,
ECU control logic, and vehicle dynamics.
"""

__version__ = "1.0.0"
__author__ = "Engine Simulation Team"

# Import configuration from parent config module
import sys
from pathlib import Path

# Add parent directory to path if not already there
parent_dir = Path(__file__).parent.parent
if str(parent_dir) not in sys.path:
    sys.path.insert(0, str(parent_dir))

from config import EngineConfig, ECUConfig, VehicleConfig, EnvironmentConfig
from simulation import EngineSimulator

__all__ = [
    "EngineConfig",
    "ECUConfig", 
    "VehicleConfig",
    "EnvironmentConfig",
    "EngineSimulator",
]

