"""Formatted console output for simulation results."""

from typing import List, Dict
from tabulate import tabulate

from simulation.static_analyzer import StaticResult
from simulation.dynamic_simulator import DynamicState


class ConsoleOutput:
    """Generate formatted console output."""
    
    def print_static_results(
        self,
        results: List[StaticResult],
        summary: Dict = None
    ):
        """
        Print static analysis results to console.
        
        Args:
            results: List of static results
            summary: Optional performance summary
        """
        # Print summary if provided
        if summary:
            print("\n" + "="*80)
            print("PERFORMANCE SUMMARY")
            print("="*80)
            print(f"\nDisplacement: {summary.get('displacement_l', 0):.2f} L ({summary.get('displacement_cc', 0):.0f} cc)")
            print(f"Compression Ratio: {summary.get('compression_ratio', 0):.1f}")
            print(f"\nPeak Torque: {summary.get('peak_torque_nm', 0):.1f} Nm @ {summary.get('peak_torque_rpm', 0):.0f} RPM")
            print(f"Peak Power: {summary.get('peak_power_kw', 0):.1f} kW ({summary.get('peak_power_hp', 0):.1f} HP) @ {summary.get('peak_power_rpm', 0):.0f} RPM")
            print(f"Top Speed: {summary.get('top_speed_kmh', 0):.1f} km/h")
            print("="*80 + "\n")
        
        # Print data table
        table_data = []
        for r in results[::5]:  # Sample every 5th point
            table_data.append([
                f"{r.rpm:.0f}",
                f"{r.brake_torque_nm:.1f}",
                f"{r.power_kw:.1f}",
                f"{r.target_afr:.2f}",
                f"{r.ignition_timing_deg:.1f}",
                f"{r.boost_psi:.1f}",
                f"{r.volumetric_efficiency:.3f}",
            ])
        
        headers = ["RPM", "Torque (Nm)", "Power (kW)", "AFR", "Timing (deg)", "Boost (PSI)", "VE"]
        print(tabulate(table_data, headers=headers, tablefmt="grid"))
        print(f"\nTotal data points: {len(results)}")
    
    def print_dynamic_results(
        self,
        history: List[DynamicState],
        metrics: Dict = None
    ):
        """
        Print dynamic simulation results to console.
        
        Args:
            history: List of dynamic states
            metrics: Optional performance metrics
        """
        # Print metrics if provided
        if metrics:
            print("\n" + "="*80)
            print("SIMULATION RESULTS")
            print("="*80)
            print(f"\nDuration: {metrics.get('duration_s', 0):.2f} seconds")
            print(f"Max Power: {metrics.get('max_power_kw', 0):.1f} kW")
            print(f"Max Torque: {metrics.get('max_torque_nm', 0):.1f} Nm")
            print(f"Max Speed: {metrics.get('max_speed_kmh', 0):.1f} km/h")
            print(f"Max Boost: {metrics.get('max_boost_psi', 0):.1f} PSI")
            print(f"Final Speed: {metrics.get('final_speed_kmh', 0):.1f} km/h")
            print("="*80 + "\n")
        
        # Print time series sample
        table_data = []
        for s in history[::100]:  # Sample every 100th point
            table_data.append([
                f"{s.time_s:.2f}",
                f"{s.rpm:.0f}",
                f"{s.vehicle_speed_kmh:.1f}",
                f"{s.power_kw:.1f}",
                f"{s.boost_psi:.1f}",
                f"{s.gear}",
            ])
        
        headers = ["Time (s)", "RPM", "Speed (km/h)", "Power (kW)", "Boost (PSI)", "Gear"]
        print(tabulate(table_data, headers=headers, tablefmt="grid"))
        print(f"\nTotal time points: {len(history)}")

