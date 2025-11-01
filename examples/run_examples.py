#!/usr/bin/env python3
"""
Run example simulations to demonstrate the engine simulation system.

Usage:
    python examples/run_examples.py
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from simulation import EngineSimulator
from output import Plotter, ConsoleOutput


def run_turbo_4cyl_example():
    """Run example with turbocharged 4-cylinder engine."""
    print("\n" + "="*80)
    print("EXAMPLE 1: Turbocharged 4-Cylinder Engine")
    print("="*80 + "\n")
    
    config_file = Path("config/examples/turbo_4cyl_engine.json")
    
    if not config_file.exists():
        print(f"Error: Configuration file not found: {config_file}")
        return
    
    # Load simulator
    simulator = EngineSimulator.from_config_file(str(config_file))
    
    # Run static analysis
    results, summary = simulator.run_static_analysis(
        min_rpm=1000,
        max_rpm=7000,
        rpm_step=100
    )
    
    # Display results
    console = ConsoleOutput()
    console.print_static_results(results, summary)
    
    # Generate plots
    print("\nGenerating plots...")
    plotter = Plotter()
    plotter.plot_performance_curves(results, show=True)
    plotter.plot_efficiency_curves(results, show=True)
    plotter.plot_ecu_curves(results, show=True)


def run_na_4cyl_example():
    """Run example with naturally aspirated 4-cylinder engine."""
    print("\n" + "="*80)
    print("EXAMPLE 2: Naturally Aspirated 4-Cylinder Engine")
    print("="*80 + "\n")
    
    config_file = Path("config/examples/na_4cyl_engine.json")
    
    if not config_file.exists():
        print(f"Error: Configuration file not found: {config_file}")
        return
    
    # Load simulator
    simulator = EngineSimulator.from_config_file(str(config_file))
    
    # Run static analysis
    results, summary = simulator.run_static_analysis(
        min_rpm=1500,
        max_rpm=8000,
        rpm_step=100
    )
    
    # Display results
    console = ConsoleOutput()
    console.print_static_results(results, summary)
    
    # Generate plots
    print("\nGenerating plots...")
    plotter = Plotter()
    plotter.plot_performance_curves(results, show=True)


def run_dynamic_example():
    """Run dynamic simulation example."""
    print("\n" + "="*80)
    print("EXAMPLE 3: Dynamic Simulation - Full Throttle Pull")
    print("="*80 + "\n")
    
    config_file = Path("config/examples/turbo_4cyl_engine.json")
    
    if not config_file.exists():
        print(f"Error: Configuration file not found: {config_file}")
        return
    
    # Load simulator
    simulator = EngineSimulator.from_config_file(str(config_file))
    
    # Run dynamic simulation
    history, metrics = simulator.run_dynamic_simulation(
        mode="full_throttle_pull",
        duration_s=15.0
    )
    
    # Display results
    console = ConsoleOutput()
    console.print_dynamic_results(history, metrics)
    
    # Generate plots
    print("\nGenerating plots...")
    plotter = Plotter()
    plotter.plot_dynamic_run(history, show=True)


def main():
    """Main entry point."""
    print("\nEngine Simulation System - Example Demonstrations")
    print("="*80)
    
    # Check if we're in the right directory
    if not Path("config/examples").exists():
        print("\nError: Please run from the project root directory")
        return
    
    try:
        # Run examples
        run_turbo_4cyl_example()
        
        input("\nPress Enter to continue to next example...")
        
        run_na_4cyl_example()
        
        input("\nPress Enter to continue to dynamic simulation...")
        
        run_dynamic_example()
        
        print("\n" + "="*80)
        print("All examples completed!")
        print("="*80 + "\n")
        
    except KeyboardInterrupt:
        print("\n\nExamples interrupted by user")
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

