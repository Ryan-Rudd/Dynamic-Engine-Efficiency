"""Lookup table utilities for ECU maps."""

from typing import List
import numpy as np
from scipy.interpolate import griddata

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
        
        # Create grid for interpolation
        self.rpm_grid, self.load_grid = np.meshgrid(self.rpm_points, self.load_points, indexing='ij')
        
        # Flatten for griddata
        self.points = np.column_stack([self.rpm_grid.ravel(), self.load_grid.ravel()])
        self.values_flat = self.values.ravel()
    
    def lookup(self, rpm: float, load: float) -> float:
        """
        Interpolate value from lookup table.
        
        Args:
            rpm: Engine RPM
            load: Load factor (0-1)
            
        Returns:
            Interpolated value
        """
        # Clamp to valid range
        rpm_clamped = np.clip(rpm, self.rpm_points[0], self.rpm_points[-1])
        load_clamped = np.clip(load, self.load_points[0], self.load_points[-1])
        
        # Perform bilinear interpolation
        point = np.array([[rpm_clamped, load_clamped]])
        result = griddata(self.points, self.values_flat, point, method='linear')
        
        # Handle extrapolation
        if np.isnan(result):
            # Fall back to nearest neighbor for extrapolation
            result = griddata(self.points, self.values_flat, point, method='nearest')
        
        return float(result[0])
    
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

