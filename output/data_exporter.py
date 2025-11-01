"""Data export to CSV and JSON formats."""

import json
import csv
from typing import List
from pathlib import Path

import pandas as pd

from simulation.static_analyzer import StaticResult
from simulation.dynamic_simulator import DynamicState


class DataExporter:
    """Export simulation results to various formats."""
    
    def export_static_results_to_csv(
        self,
        results: List[StaticResult],
        filepath: str
    ):
        """
        Export static analysis results to CSV.
        
        Args:
            results: List of static results
            filepath: Output file path
        """
        # Convert to list of dictionaries
        data = []
        for r in results:
            data.append({
                "rpm": r.rpm,
                "throttle_position": r.throttle_position,
                "volumetric_efficiency": r.volumetric_efficiency,
                "air_mass_flow_gs": r.air_mass_flow_gs,
                "boost_psi": r.boost_psi,
                "manifold_pressure_kpa": r.manifold_pressure_kpa,
                "target_afr": r.target_afr,
                "actual_afr": r.actual_afr,
                "ignition_timing_deg": r.ignition_timing_deg,
                "knock_level": r.knock_level,
                "intake_temp_c": r.intake_temp_c,
                "imep_bar": r.imep_bar,
                "indicated_torque_nm": r.indicated_torque_nm,
                "friction_loss_percent": r.friction_loss_percent,
                "brake_torque_nm": r.brake_torque_nm,
                "power_kw": r.power_kw,
                "power_hp": r.power_hp,
                "gear": r.gear,
                "wheel_torque_nm": r.wheel_torque_nm,
                "vehicle_speed_kmh": r.vehicle_speed_kmh,
                "acceleration_ms2": r.acceleration_ms2,
                "bsfc_g_per_kwh": r.bsfc_g_per_kwh,
                "thermal_efficiency": r.thermal_efficiency,
            })
        
        # Create DataFrame and export
        df = pd.DataFrame(data)
        df.to_csv(filepath, index=False)
    
    def export_static_results_to_json(
        self,
        results: List[StaticResult],
        filepath: str,
        pretty: bool = True
    ):
        """
        Export static analysis results to JSON.
        
        Args:
            results: List of static results
            filepath: Output file path
            pretty: Whether to format JSON
        """
        # Convert to list of dictionaries
        data = []
        for r in results:
            data.append({
                "rpm": r.rpm,
                "throttle_position": r.throttle_position,
                "volumetric_efficiency": r.volumetric_efficiency,
                "air_mass_flow_gs": r.air_mass_flow_gs,
                "boost_psi": r.boost_psi,
                "manifold_pressure_kpa": r.manifold_pressure_kpa,
                "target_afr": r.target_afr,
                "actual_afr": r.actual_afr,
                "ignition_timing_deg": r.ignition_timing_deg,
                "knock_level": r.knock_level,
                "intake_temp_c": r.intake_temp_c,
                "imep_bar": r.imep_bar,
                "indicated_torque_nm": r.indicated_torque_nm,
                "friction_loss_percent": r.friction_loss_percent,
                "brake_torque_nm": r.brake_torque_nm,
                "power_kw": r.power_kw,
                "power_hp": r.power_hp,
                "gear": r.gear,
                "wheel_torque_nm": r.wheel_torque_nm,
                "vehicle_speed_kmh": r.vehicle_speed_kmh,
                "acceleration_ms2": r.acceleration_ms2,
                "bsfc_g_per_kwh": r.bsfc_g_per_kwh,
                "thermal_efficiency": r.thermal_efficiency,
            })
        
        # Write JSON
        with open(filepath, 'w') as f:
            if pretty:
                json.dump(data, f, indent=2)
            else:
                json.dump(data, f)
    
    def export_dynamic_results_to_csv(
        self,
        history: List[DynamicState],
        filepath: str
    ):
        """
        Export dynamic simulation history to CSV.
        
        Args:
            history: List of dynamic states
            filepath: Output file path
        """
        # Convert to list of dictionaries
        data = []
        for s in history:
            data.append({
                "time_s": s.time_s,
                "rpm": s.rpm,
                "throttle_position": s.throttle_position,
                "gear": s.gear,
                "vehicle_speed_ms": s.vehicle_speed_ms,
                "vehicle_speed_kmh": s.vehicle_speed_kmh,
                "boost_psi": s.boost_psi,
                "manifold_pressure_kpa": s.manifold_pressure_kpa,
                "intake_temp_c": s.intake_temp_c,
                "coolant_temp_c": s.coolant_temp_c,
                "afr": s.afr,
                "knock_level": s.knock_level,
                "ignition_timing_deg": s.ignition_timing_deg,
                "torque_nm": s.torque_nm,
                "power_kw": s.power_kw,
                "acceleration_ms2": s.acceleration_ms2,
            })
        
        # Create DataFrame and export
        df = pd.DataFrame(data)
        df.to_csv(filepath, index=False)
    
    def export_summary_to_json(
        self,
        summary: dict,
        filepath: str,
        pretty: bool = True
    ):
        """
        Export performance summary to JSON.
        
        Args:
            summary: Performance summary dictionary
            filepath: Output file path
            pretty: Whether to format JSON
        """
        with open(filepath, 'w') as f:
            if pretty:
                json.dump(summary, f, indent=2)
            else:
                json.dump(summary, f)

