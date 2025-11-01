"""Matplotlib visualization for simulation results."""

from typing import List, Optional
import matplotlib.pyplot as plt
import numpy as np

from simulation.static_analyzer import StaticResult
from simulation.dynamic_simulator import DynamicState


class Plotter:
    """Create plots for engine simulation results."""
    
    def __init__(self, figsize: tuple = (12, 8)):
        """
        Initialize plotter.
        
        Args:
            figsize: Figure size tuple
        """
        self.figsize = figsize
    
    def plot_all_static_curves(
        self,
        results: List[StaticResult],
        save_path: Optional[str] = None,
        show: bool = True
    ):
        """
        Plot all static analysis curves in a single figure.
        
        Args:
            results: List of static analysis results
            save_path: Optional path to save figure
            show: Whether to display plot
        """
        # Create figure with multiple subplots
        fig = plt.figure(figsize=(16, 12))
        gs = fig.add_gridspec(3, 2, hspace=0.3, wspace=0.3)
        
        rpm = [r.rpm for r in results]
        torque = [r.brake_torque_nm for r in results]
        power_kw = [r.power_kw for r in results]
        power_hp = [r.power_hp for r in results]
        ve = [r.volumetric_efficiency for r in results]
        bsfc = [r.bsfc_g_per_kwh for r in results]
        thermal_eff = [r.thermal_efficiency for r in results]
        afr = [r.target_afr for r in results]
        timing = [r.ignition_timing_deg for r in results]
        boost = [r.boost_psi for r in results]
        
        # Row 1: Performance
        ax1 = fig.add_subplot(gs[0, 0])
        ax1.plot(rpm, torque, 'b-', linewidth=2, label='Torque')
        ax1.set_ylabel('Torque (Nm)', fontsize=11)
        ax1.grid(True, alpha=0.3)
        ax1.legend()
        ax1.set_title('Torque Curve', fontsize=12, fontweight='bold')
        
        ax2 = fig.add_subplot(gs[0, 1])
        ax2.plot(rpm, power_kw, 'r-', linewidth=2, label='Power (kW)')
        ax2_twin = ax2.twinx()
        ax2_twin.plot(rpm, power_hp, 'g--', linewidth=2, label='Power (HP)', alpha=0.7)
        ax2.set_ylabel('Power (kW)', fontsize=11, color='r')
        ax2_twin.set_ylabel('Power (HP)', fontsize=11, color='g')
        ax2.grid(True, alpha=0.3)
        ax2.legend(loc='upper left')
        ax2_twin.legend(loc='upper right')
        ax2.set_title('Power Curve', fontsize=12, fontweight='bold')
        
        # Row 2: Efficiency
        ax3 = fig.add_subplot(gs[1, 0])
        ax3.plot(rpm, ve, 'b-', linewidth=2, label='Volumetric Efficiency')
        ax3.set_ylabel('VE', fontsize=11)
        ax3.grid(True, alpha=0.3)
        ax3.legend()
        ax3.set_title('Volumetric Efficiency', fontsize=12, fontweight='bold')
        
        ax4 = fig.add_subplot(gs[1, 1])
        ax4.plot(rpm, bsfc, 'r-', linewidth=2, label='BSFC')
        ax4_twin = ax4.twinx()
        ax4_twin.plot(rpm, thermal_eff, 'g--', linewidth=2, label='Thermal Eff', alpha=0.7)
        ax4.set_xlabel('RPM', fontsize=11)
        ax4.set_ylabel('BSFC (g/kWh)', fontsize=11, color='r')
        ax4_twin.set_ylabel('Thermal Efficiency', fontsize=11, color='g')
        ax4.grid(True, alpha=0.3)
        ax4.legend(loc='upper left')
        ax4_twin.legend(loc='upper right')
        ax4.set_title('Efficiency Metrics', fontsize=12, fontweight='bold')
        
        # Row 3: ECU Control
        ax5 = fig.add_subplot(gs[2, 0])
        ax5.plot(rpm, afr, 'b-', linewidth=2, label='AFR')
        ax5.axhline(y=14.7, color='r', linestyle='--', alpha=0.5, label='Stoich')
        ax5.set_xlabel('RPM', fontsize=11)
        ax5.set_ylabel('AFR', fontsize=11)
        ax5.grid(True, alpha=0.3)
        ax5.legend()
        ax5.set_title('Air-Fuel Ratio', fontsize=12, fontweight='bold')
        
        ax6 = fig.add_subplot(gs[2, 1])
        ax6.plot(rpm, timing, 'g-', linewidth=2, label='Timing')
        ax6.set_xlabel('RPM', fontsize=11)
        ax6.set_ylabel('Timing (deg BTDC)', fontsize=11)
        ax6.grid(True, alpha=0.3)
        ax6.legend()
        ax6.set_title('Ignition Timing', fontsize=12, fontweight='bold')
        
        # Add boost plot if any boost is present
        if any(b > 0.1 for b in boost):
            ax6.plot(rpm, boost, 'm--', linewidth=2, label='Boost', alpha=0.7)
            ax6.legend()
        
        fig.suptitle('Engine Simulation - Complete Analysis', fontsize=16, fontweight='bold', y=0.98)
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
        
        if show:
            plt.show()
        else:
            plt.close(fig)
    
    def plot_performance_curves(
        self,
        results: List[StaticResult],
        save_path: Optional[str] = None,
        show: bool = True
    ):
        """
        Plot torque and power curves.
        
        Args:
            results: List of static analysis results
            save_path: Optional path to save figure
            show: Whether to display plot
        """
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=self.figsize, sharex=True)
        
        rpm = [r.rpm for r in results]
        torque = [r.brake_torque_nm for r in results]
        power_kw = [r.power_kw for r in results]
        power_hp = [r.power_hp for r in results]
        
        # Torque curve
        ax1.plot(rpm, torque, 'b-', linewidth=2, label='Torque')
        ax1.set_ylabel('Torque (Nm)', fontsize=12)
        ax1.grid(True, alpha=0.3)
        ax1.legend()
        ax1.set_title('Engine Performance Curves', fontsize=14, fontweight='bold')
        
        # Power curves
        ax2.plot(rpm, power_kw, 'r-', linewidth=2, label='Power (kW)')
        ax2_twin = ax2.twinx()
        ax2_twin.plot(rpm, power_hp, 'g--', linewidth=2, label='Power (HP)', alpha=0.7)
        ax2.set_xlabel('RPM', fontsize=12)
        ax2.set_ylabel('Power (kW)', fontsize=12, color='r')
        ax2_twin.set_ylabel('Power (HP)', fontsize=12, color='g')
        ax2.grid(True, alpha=0.3)
        ax2.legend(loc='upper left')
        ax2_twin.legend(loc='upper right')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
        
        if show:
            plt.show()
        else:
            plt.close(fig)
    
    def plot_efficiency_curves(
        self,
        results: List[StaticResult],
        save_path: Optional[str] = None,
        show: bool = True
    ):
        """
        Plot efficiency metrics (BSFC, thermal efficiency, VE).
        
        Args:
            results: List of static analysis results
            save_path: Optional path to save figure
            show: Whether to display plot
        """
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=self.figsize, sharex=True)
        
        rpm = [r.rpm for r in results]
        ve = [r.volumetric_efficiency for r in results]
        bsfc = [r.bsfc_g_per_kwh for r in results]
        thermal_eff = [r.thermal_efficiency for r in results]
        
        # Volumetric efficiency
        ax1.plot(rpm, ve, 'b-', linewidth=2, label='Volumetric Efficiency')
        ax1.set_ylabel('Volumetric Efficiency', fontsize=12)
        ax1.grid(True, alpha=0.3)
        ax1.legend()
        ax1.set_title('Engine Efficiency Metrics', fontsize=14, fontweight='bold')
        
        # BSFC and thermal efficiency
        ax2.plot(rpm, bsfc, 'r-', linewidth=2, label='BSFC (g/kWh)')
        ax2_twin = ax2.twinx()
        ax2_twin.plot(rpm, thermal_eff, 'g--', linewidth=2, label='Thermal Efficiency', alpha=0.7)
        ax2.set_xlabel('RPM', fontsize=12)
        ax2.set_ylabel('BSFC (g/kWh)', fontsize=12, color='r')
        ax2_twin.set_ylabel('Thermal Efficiency', fontsize=12, color='g')
        ax2.grid(True, alpha=0.3)
        ax2.legend(loc='upper left')
        ax2_twin.legend(loc='upper right')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
        
        if show:
            plt.show()
        else:
            plt.close(fig)
    
    def plot_ecu_curves(
        self,
        results: List[StaticResult],
        save_path: Optional[str] = None,
        show: bool = True
    ):
        """
        Plot ECU control curves (AFR, ignition timing, boost).
        
        Args:
            results: List of static analysis results
            save_path: Optional path to save figure
            show: Whether to display plot
        """
        fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=self.figsize, sharex=True)
        
        rpm = [r.rpm for r in results]
        afr = [r.target_afr for r in results]
        timing = [r.ignition_timing_deg for r in results]
        boost = [r.boost_psi for r in results]
        
        # AFR
        ax1.plot(rpm, afr, 'b-', linewidth=2, label='Air-Fuel Ratio')
        ax1.axhline(y=14.7, color='r', linestyle='--', alpha=0.5, label='Stoichiometric')
        ax1.set_ylabel('AFR', fontsize=12)
        ax1.grid(True, alpha=0.3)
        ax1.legend()
        ax1.set_title('ECU Control Parameters', fontsize=14, fontweight='bold')
        
        # Ignition timing
        ax2.plot(rpm, timing, 'g-', linewidth=2, label='Ignition Timing')
        ax2.set_ylabel('Timing (deg BTDC)', fontsize=12)
        ax2.grid(True, alpha=0.3)
        ax2.legend()
        
        # Boost pressure
        ax3.plot(rpm, boost, 'm-', linewidth=2, label='Boost Pressure')
        ax3.set_xlabel('RPM', fontsize=12)
        ax3.set_ylabel('Boost (PSI)', fontsize=12)
        ax3.grid(True, alpha=0.3)
        ax3.legend()
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
        
        if show:
            plt.show()
        else:
            plt.close(fig)
    
    def plot_dynamic_run(
        self,
        history: List[DynamicState],
        save_path: Optional[str] = None,
        show: bool = True
    ):
        """
        Plot dynamic simulation results.
        
        Args:
            history: List of dynamic state snapshots
            save_path: Optional path to save figure
            show: Whether to display plot
        """
        fig, axes = plt.subplots(3, 2, figsize=(14, 10))
        
        time = [s.time_s for s in history]
        rpm = [s.rpm for s in history]
        speed = [s.vehicle_speed_kmh for s in history]
        boost = [s.boost_psi for s in history]
        power = [s.power_kw for s in history]
        acceleration = [s.acceleration_ms2 for s in history]
        afr = [s.afr for s in history]
        knock = [s.knock_level for s in history]
        
        # RPM vs time
        axes[0, 0].plot(time, rpm, 'b-', linewidth=2)
        axes[0, 0].set_ylabel('RPM')
        axes[0, 0].set_title('Engine Speed')
        axes[0, 0].grid(True, alpha=0.3)
        
        # Vehicle speed vs time
        axes[0, 1].plot(time, speed, 'g-', linewidth=2)
        axes[0, 1].set_ylabel('Speed (km/h)')
        axes[0, 1].set_title('Vehicle Speed')
        axes[0, 1].grid(True, alpha=0.3)
        
        # Boost vs time
        axes[1, 0].plot(time, boost, 'r-', linewidth=2)
        axes[1, 0].set_ylabel('Boost (PSI)')
        axes[1, 0].set_title('Boost Pressure')
        axes[1, 0].grid(True, alpha=0.3)
        
        # Power vs time
        axes[1, 1].plot(time, power, 'm-', linewidth=2)
        axes[1, 1].set_ylabel('Power (kW)')
        axes[1, 1].set_title('Engine Power')
        axes[1, 1].grid(True, alpha=0.3)
        
        # Acceleration vs time
        axes[2, 0].plot(time, acceleration, 'c-', linewidth=2)
        axes[2, 0].set_xlabel('Time (s)')
        axes[2, 0].set_ylabel('Acceleration (m/s²)')
        axes[2, 0].set_title('Acceleration')
        axes[2, 0].grid(True, alpha=0.3)
        
        # AFR and knock vs time
        ax_afr = axes[2, 1]
        ax_knock = ax_afr.twinx()
        ax_afr.plot(time, afr, 'b-', linewidth=2, label='AFR')
        ax_knock.plot(time, knock, 'r--', linewidth=2, label='Knock', alpha=0.7)
        ax_afr.set_xlabel('Time (s)')
        ax_afr.set_ylabel('AFR', color='b')
        ax_knock.set_ylabel('Knock Level', color='r')
        ax_afr.set_title('AFR & Knock')
        ax_afr.grid(True, alpha=0.3)
        ax_afr.legend(loc='upper left')
        ax_knock.legend(loc='upper right')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
        
        if show:
            plt.show()
        else:
            plt.close()

