"""Lookup table utilities for ECU maps."""

from typing import List
import numpy as np

from config.ecu_config import LookupTable2D as ConfigLookupTable


class LookupTableInterpolator:
    """Bilinear interpolation for ECU lookup tables."""
    
    def __init__(self, lookup_table: ConfigLookupTable):
        """
        Initialize interpolator from 2D lookup table.
        
        Args:
            lookup_table: Configuration lookup table
        """
        self.rpm_points = np.array(lookup_table.rpm_points)
        self.load_points = np.array(lookup_table.load_points)
        self.values = np.array(lookup_table.values)
    
    def lookup(self, rpm: float, load: float) -> float:
        """
        Interpolate value from lookup table using bilinear interpolation.
        
        Args:
            rpm: Engine RPM
            load: Load factor (0-1)
            
        Returns:
            Interpolated value
        """
        # Clamp to valid range
        rpm_clamped = np.clip(rpm, self.rpm_points[0], self.rpm_points[-1])
        load_clamped = np.clip(load, self.load_points[0], self.load_points[-1])
        
        # Find surrounding indices for RPM
        rpm_idx = np.searchsorted(self.rpm_points, rpm_clamped)
        if rpm_idx == 0:
            rpm_idx = 1
        elif rpm_idx >= len(self.rpm_points):
            rpm_idx = len(self.rpm_points) - 1
        
        # Find surrounding indices for load
        load_idx = np.searchsorted(self.load_points, load_clamped)
        if load_idx == 0:
            load_idx = 1
        elif load_idx >= len(self.load_points):
            load_idx = len(self.load_points) - 1
        
        # Get corner values
        x1, x2 = self.rpm_points[rpm_idx - 1], self.rpm_points[rpm_idx]
        y1, y2 = self.load_points[load_idx - 1], self.load_points[load_idx]
        
        z11 = self.values[rpm_idx - 1, load_idx - 1]
        z12 = self.values[rpm_idx - 1, load_idx]
        z21 = self.values[rpm_idx, load_idx - 1]
        z22 = self.values[rpm_idx, load_idx]
        
        # Bilinear interpolation
        if x2 == x1 or y2 == y1:
            return float(z11)
        
        result = (
            z11 * (x2 - rpm_clamped) * (y2 - load_clamped) +
            z21 * (rpm_clamped - x1) * (y2 - load_clamped) +
            z12 * (x2 - rpm_clamped) * (load_clamped - y1) +
            z22 * (rpm_clamped - x1) * (load_clamped - y1)
        ) / ((x2 - x1) * (y2 - y1))
        
        return float(result)
    
    def get_min_rpm(self) -> float:
        """Get minimum RPM value."""
        return float(self.rpm_points[0])
    
    def get_max_rpm(self) -> float:
        """Get maximum RPM value."""
        return float(self.rpm_points[-1])
    
    def get_min_load(self) -> float:
        """Get minimum load value."""
        return float(self.load_points[0])
    
    def get_max_load(self) -> float:
        """Get maximum load value."""
        return float(self.load_points[-1])

