#!/usr/bin/env python3
"""
Simple GUI interface for engine simulation using tkinter.

Usage:
    python gui_interface.py
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import threading

from simulation import EngineSimulator
from output import Plotter, DataExporter, ConsoleOutput


class EngineSimGUI:
    """GUI application for engine simulation."""
    
    def __init__(self, root):
        """Initialize GUI."""
        self.root = root
        self.root.title("Engine Simulation Environment")
        self.root.geometry("800x600")
        
        self.config_file = None
        self.simulator = None
        self.results = None
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup user interface."""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Config file selection
        ttk.Label(main_frame, text="Configuration File:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.config_label = ttk.Label(main_frame, text="No file selected", foreground="gray")
        self.config_label.grid(row=0, column=1, sticky=tk.W, pady=5)
        
        ttk.Button(main_frame, text="Browse...", command=self.browse_config).grid(row=0, column=2, padx=5)
        
        # Separator
        ttk.Separator(main_frame, orient="horizontal").grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        # Simulation mode
        ttk.Label(main_frame, text="Simulation Mode:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.mode_var = tk.StringVar(value="static")
        mode_frame = ttk.Frame(main_frame)
        mode_frame.grid(row=2, column=1, sticky=tk.W, pady=5)
        
        ttk.Radiobutton(mode_frame, text="Static Analysis", variable=self.mode_var, value="static").grid(row=0, column=0)
        ttk.Radiobutton(mode_frame, text="Dynamic Simulation", variable=self.mode_var, value="dynamic").grid(row=0, column=1, padx=20)
        
        # RPM range (for static)
        self.rpm_frame = ttk.Frame(main_frame)
        self.rpm_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(self.rpm_frame, text="RPM Range:").grid(row=0, column=0, sticky=tk.W)
        self.rpm_min_var = tk.IntVar(value=1000)
        ttk.Entry(self.rpm_frame, textvariable=self.rpm_min_var, width=8).grid(row=0, column=1, padx=5)
        ttk.Label(self.rpm_frame, text="to").grid(row=0, column=2)
        self.rpm_max_var = tk.IntVar(value=7000)
        ttk.Entry(self.rpm_frame, textvariable=self.rpm_max_var, width=8).grid(row=0, column=3, padx=5)
        ttk.Label(self.rpm_frame, text="RPM").grid(row=0, column=4)
        
        ttk.Label(self.rpm_frame, text="Step:").grid(row=0, column=5, padx=(20, 0))
        self.rpm_step_var = tk.IntVar(value=100)
        ttk.Entry(self.rpm_frame, textvariable=self.rpm_step_var, width=8).grid(row=0, column=6, padx=5)
        ttk.Label(self.rpm_frame, text="RPM").grid(row=0, column=7)
        
        # Duration (for dynamic)
        self.duration_frame = ttk.Frame(main_frame)
        self.duration_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        self.duration_frame.grid_remove()
        
        ttk.Label(self.duration_frame, text="Duration:").grid(row=0, column=0, sticky=tk.W)
        self.duration_var = tk.DoubleVar(value=30.0)
        ttk.Entry(self.duration_frame, textvariable=self.duration_var, width=10).grid(row=0, column=1, padx=5)
        ttk.Label(self.duration_frame, text="seconds").grid(row=0, column=2)
        
        # Update frames when mode changes
        self.mode_var.trace('w', self.on_mode_change)
        self.on_mode_change()
        
        # Options
        self.options_frame = ttk.LabelFrame(main_frame, text="Options", padding="5")
        self.options_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        self.plot_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(self.options_frame, text="Generate Plots", variable=self.plot_var).grid(row=0, column=0, sticky=tk.W)
        
        self.export_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(self.options_frame, text="Export Data", variable=self.export_var).grid(row=0, column=1, sticky=tk.W, padx=20)
        
        # Run button
        self.run_button = ttk.Button(main_frame, text="Run Simulation", command=self.run_simulation, state=tk.DISABLED)
        self.run_button.grid(row=5, column=0, columnspan=3, pady=20)
        
        # Progress
        self.progress_var = tk.StringVar(value="")
        self.progress_label = ttk.Label(main_frame, textvariable=self.progress_var)
        self.progress_label.grid(row=6, column=0, columnspan=3, pady=5)
        
        # Output text
        output_frame = ttk.LabelFrame(main_frame, text="Output", padding="5")
        output_frame.grid(row=7, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        output_frame.columnconfigure(0, weight=1)
        output_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(7, weight=1)
        
        self.output_text = tk.Text(output_frame, wrap=tk.WORD, height=10, state=tk.DISABLED)
        self.output_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        output_scroll = ttk.Scrollbar(output_frame, orient=tk.VERTICAL, command=self.output_text.yview)
        output_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.output_text.config(yscrollcommand=output_scroll.set)
    
    def on_mode_change(self, *args):
        """Handle mode change."""
        mode = self.mode_var.get()
        if mode == "static":
            self.rpm_frame.grid()
            self.duration_frame.grid_remove()
        else:
            self.rpm_frame.grid_remove()
            self.duration_frame.grid()
    
    def browse_config(self):
        """Browse for configuration file."""
        filepath = filedialog.askopenfilename(
            title="Select Configuration File",
            filetypes=[("JSON files", "*.json"), ("YAML files", "*.yaml *.yml"), ("All files", "*.*")]
        )
        
        if filepath:
            self.config_file = filepath
            self.config_label.config(text=Path(filepath).name, foreground="black")
            self.run_button.config(state=tk.NORMAL)
            self.log_output(f"Loaded: {Path(filepath).name}")
    
    def log_output(self, message):
        """Log message to output text."""
        self.output_text.config(state=tk.NORMAL)
        self.output_text.insert(tk.END, message + "\n")
        self.output_text.see(tk.END)
        self.output_text.config(state=tk.DISABLED)
        self.root.update()
    
    def run_simulation(self):
        """Run simulation in separate thread."""
        if not self.config_file:
            messagebox.showerror("Error", "Please select a configuration file")
            return
        
        # Disable button during simulation
        self.run_button.config(state=tk.DISABLED)
        self.progress_var.set("Running simulation...")
        self.output_text.config(state=tk.NORMAL)
        self.output_text.delete(1.0, tk.END)
        self.output_text.config(state=tk.DISABLED)
        
        # Run in thread to keep UI responsive
        thread = threading.Thread(target=self._run_simulation_thread)
        thread.daemon = True
        thread.start()
    
    def _run_simulation_thread(self):
        """Run simulation in thread."""
        try:
            # Load simulator
            self.log_output(f"Loading configuration...")
            self.simulator = EngineSimulator.from_config_file(self.config_file)
            self.log_output("Configuration loaded!")
            
            # Run simulation
            mode = self.mode_var.get()
            self.log_output(f"\nRunning {mode} simulation...")
            
            if mode == "static":
                results, summary = self.simulator.run_static_analysis(
                    min_rpm=self.rpm_min_var.get(),
                    max_rpm=self.rpm_max_var.get(),
                    rpm_step=self.rpm_step_var.get()
                )
                
                self.log_output(f"\nPeak Power: {summary['peak_power_kw']:.1f} kW @ {summary['peak_power_rpm']:.0f} RPM")
                self.log_output(f"Peak Torque: {summary['peak_torque_nm']:.1f} Nm @ {summary['peak_torque_rpm']:.0f} RPM")
                self.log_output(f"Top Speed: {summary['top_speed_kmh']:.1f} km/h")
                
                # Generate plots if requested
                if self.plot_var.get():
                    self.log_output("\nGenerating plots...")
                    plotter = Plotter()
                    plotter.plot_all_static_curves(results, show=False)
                    self.log_output("All plots displayed in single window")
                
            elif mode == "dynamic":
                history, metrics = self.simulator.run_dynamic_simulation(
                    mode="full_throttle_pull",
                    duration_s=self.duration_var.get()
                )
                
                self.log_output(f"\nMax Speed: {metrics['max_speed_kmh']:.1f} km/h")
                self.log_output(f"Max Power: {metrics['max_power_kw']:.1f} kW")
                self.log_output(f"Duration: {metrics['duration_s']:.2f} s")
                
                if self.plot_var.get():
                    self.log_output("\nGenerating plots...")
                    plotter = Plotter()
                    plotter.plot_dynamic_run(history, show=False)
                    self.log_output("Plots displayed")
            
            self.log_output("\nSimulation complete!")
            self.progress_var.set("Complete")
            
        except Exception as e:
            self.log_output(f"\nERROR: {e}")
            self.progress_var.set("Error occurred")
        finally:
            self.run_button.config(state=tk.NORMAL)
            self.root.after(0, lambda: self.run_button.config(state=tk.NORMAL))


def main():
    """Main entry point."""
    root = tk.Tk()
    app = EngineSimGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()

