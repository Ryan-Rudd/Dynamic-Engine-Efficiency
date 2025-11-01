"""PID controller for closed-loop control."""

from dataclasses import dataclass
from typing import Dict


@dataclass
class PIDState:
    """State tracking for PID controller."""
    
    error_integral: float = 0.0
    error_previous: float = 0.0
    output: float = 0.0
    
    def reset(self):
        """Reset controller state."""
        self.error_integral = 0.0
        self.error_previous = 0.0
        self.output = 0.0


class PIDController:
    """Proportional-Integral-Derivative controller for ECU closed-loop control."""
    
    def __init__(self, kp: float = 0.8, ki: float = 0.05, kd: float = 0.1):
        """
        Initialize PID controller.
        
        Args:
            kp: Proportional gain
            ki: Integral gain
            kd: Derivative gain
        """
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.state = PIDState()
        self.sample_time_s = 0.01  # 100 Hz default
    
    def update(self, setpoint: float, measured: float, dt: float = None) -> float:
        """
        Update PID controller with new measurement.
        
        Args:
            setpoint: Desired value
            measured: Current measured value
            dt: Time step in seconds (uses default if None)
            
        Returns:
            Controller output
        """
        if dt is None:
            dt = self.sample_time_s
        
        # Calculate error
        error = setpoint - measured
        
        # Proportional term
        p_term = self.kp * error
        
        # Integral term with anti-windup
        self.state.error_integral += error * dt
        i_term = self.ki * self.state.error_integral
        
        # Derivative term
        error_rate = (error - self.state.error_previous) / dt if dt > 0 else 0.0
        d_term = self.kd * error_rate
        
        # Update state
        self.state.error_previous = error
        
        # Output
        self.state.output = p_term + i_term + d_term
        
        return self.state.output
    
    def reset(self):
        """Reset controller state."""
        self.state.reset()
    
    def set_gains(self, kp: float = None, ki: float = None, kd: float = None):
        """Update PID gains."""
        if kp is not None:
            self.kp = kp
        if ki is not None:
            self.ki = ki
        if kd is not None:
            self.kd = kd

