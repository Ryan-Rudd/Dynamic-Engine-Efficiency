#!/usr/bin/env python3
"""
Main CLI interface for engine simulation.

Usage:
    python main.py <config_file> [--mode static|dynamic] [--output-dir <dir>]
"""

import argparse
import sys
from pathlib import Path

from simulation import EngineSimulator
from output import Plotter, DataExporter, ConsoleOutput


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Engine Simulation Environment",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Static analysis
  python main.py config/examples/turbo_4cyl_engine.json --mode static
  
  # Dynamic simulation
  python main.py config/examples/turbo_4cyl_engine.json --mode dynamic
  
  # Custom RPM range
  python main.py config/examples/turbo_4cyl_engine.json --rpm-min 2000 --rpm-max 6000
        """
    )
    
    parser.add_argument(
        "config_file",
        type=str,
        help="Path to engine configuration file (JSON or YAML)"
    )
    
    parser.add_argument(
        "--mode",
        type=str,
        choices=["static", "dynamic"],
        default="static",
        help="Simulation mode (default: static)"
    )
    
    parser.add_argument(
        "--rpm-min",
        type=int,
        default=1000,
        help="Minimum RPM for static analysis (default: 1000)"
    )
    
    parser.add_argument(
        "--rpm-max",
        type=int,
        default=7000,
        help="Maximum RPM for static analysis (default: 7000)"
    )
    
    parser.add_argument(
        "--rpm-step",
        type=int,
        default=100,
        help="RPM step size for static analysis (default: 100)"
    )
    
    parser.add_argument(
        "--duration",
        type=float,
        default=30.0,
        help="Duration for dynamic simulation in seconds (default: 30)"
    )
    
    parser.add_argument(
        "--sim-mode",
        type=str,
        choices=["full_throttle_pull", "launch_control"],
        default="full_throttle_pull",
        help="Dynamic simulation mode (default: full_throttle_pull)"
    )
    
    parser.add_argument(
        "--output-dir",
        type=str,
        default="output",
        help="Output directory for results (default: output)"
    )
    
    parser.add_argument(
        "--no-plots",
        action="store_true",
        help="Skip generating plots"
    )
    
    parser.add_argument(
        "--no-export",
        action="store_true",
        help="Skip exporting data files"
    )
    
    args = parser.parse_args()
    
    # Check config file exists
    config_path = Path(args.config_file)
    if not config_path.exists():
        print(f"Error: Configuration file not found: {args.config_file}")
        sys.exit(1)
    
    # Create output directory
    output_dir = Path(args.output_dir)
    output_dir.mkdir(exist_ok=True)
    
    try:
        # Load simulator
        print(f"Loading configuration from: {config_path}")
        simulator = EngineSimulator.from_config_file(str(config_path))
        print("Configuration loaded successfully!")
        
        # Run simulation
        print(f"\nRunning {args.mode} simulation...")
        
        if args.mode == "static":
            results, summary = simulator.run_static_analysis(
                min_rpm=args.rpm_min,
                max_rpm=args.rpm_max,
                rpm_step=args.rpm_step
            )
            
            # Console output
            console = ConsoleOutput()
            console.print_static_results(results, summary)
            
            # Generate plots
            if not args.no_plots:
                print("\nGenerating plots...")
                plotter = Plotter()
                
                plot_file = output_dir / "performance_curves.png"
                plotter.plot_performance_curves(results, str(plot_file), show=False)
                print(f"  - Performance curves: {plot_file}")
                
                plot_file = output_dir / "efficiency_curves.png"
                plotter.plot_efficiency_curves(results, str(plot_file), show=False)
                print(f"  - Efficiency curves: {plot_file}")
                
                plot_file = output_dir / "ecu_curves.png"
                plotter.plot_ecu_curves(results, str(plot_file), show=False)
                print(f"  - ECU curves: {plot_file}")
            
            # Export data
            if not args.no_export:
                print("\nExporting data...")
                exporter = DataExporter()
                
                csv_file = output_dir / "static_results.csv"
                exporter.export_static_results_to_csv(results, str(csv_file))
                print(f"  - CSV data: {csv_file}")
                
                json_file = output_dir / "static_results.json"
                exporter.export_static_results_to_json(results, str(json_file))
                print(f"  - JSON data: {json_file}")
                
                summary_file = output_dir / "summary.json"
                exporter.export_summary_to_json(summary, str(summary_file))
                print(f"  - Summary: {summary_file}")
        
        elif args.mode == "dynamic":
            history, metrics = simulator.run_dynamic_simulation(
                mode=args.sim_mode,
                duration_s=args.duration
            )
            
            # Console output
            console = ConsoleOutput()
            console.print_dynamic_results(history, metrics)
            
            # Generate plots
            if not args.no_plots:
                print("\nGenerating plots...")
                plotter = Plotter()
                
                plot_file = output_dir / "dynamic_run.png"
                plotter.plot_dynamic_run(history, str(plot_file), show=False)
                print(f"  - Dynamic run: {plot_file}")
            
            # Export data
            if not args.no_export:
                print("\nExporting data...")
                exporter = DataExporter()
                
                csv_file = output_dir / "dynamic_results.csv"
                exporter.export_dynamic_results_to_csv(history, str(csv_file))
                print(f"  - CSV data: {csv_file}")
                
                summary_file = output_dir / "dynamic_summary.json"
                exporter.export_summary_to_json(metrics, str(summary_file))
                print(f"  - Summary: {summary_file}")
        
        print("\n" + "="*60)
        print("Simulation complete!")
        print(f"Results saved to: {output_dir}")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

