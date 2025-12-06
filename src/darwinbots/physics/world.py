"""
World class for Darwinbots simulation.
Manages the simulation world boundaries, physics constants, and global parameters.
"""

import math
import random
from typing import Tuple


class World:
    """
    Represents the simulation world with finite rectangular boundaries.
    """
    
    def __init__(self, width: int = 2000, height: int = 2000):
        """
        Initialize the world.
        
        Args:
            width: Width of the world in pixels
            height: Height of the world in pixels
        """
        self.width = width
        self.height = height
        
        # Physics constants
        self.friction = 0.98  # Velocity multiplier per cycle (0.98 = 2% friction)
        self.brownian_motion = 0.1  # Random velocity added per cycle
        
        # Simulation constants
        self.gravity = 0.0  # No gravity by default
        self.max_bot_radius = 50  # Maximum bot radius regardless of .body value
        
    def apply_brownian_motion(self, vx: float, vy: float) -> Tuple[float, float]:
        """
        Apply Brownian motion (random jitter) to velocity.
        
        Args:
            vx: Current x velocity
            vy: Current y velocity
            
        Returns:
            Tuple of (new_vx, new_vy) with Brownian motion applied
        """
        if self.brownian_motion > 0:
            vx += random.uniform(-self.brownian_motion, self.brownian_motion)
            vy += random.uniform(-self.brownian_motion, self.brownian_motion)
        return vx, vy
    
    def apply_friction(self, vx: float, vy: float) -> Tuple[float, float]:
        """
        Apply friction to velocity.
        
        Args:
            vx: Current x velocity
            vy: Current y velocity
            
        Returns:
            Tuple of (new_vx, new_vy) with friction applied
        """
        return vx * self.friction, vy * self.friction
    
    def clamp_position(self, x: float, y: float, radius: float) -> Tuple[float, float]:
        """
        Clamp position to world boundaries.
        
        Args:
            x: X position
            y: Y position
            radius: Entity radius
            
        Returns:
            Tuple of (clamped_x, clamped_y)
        """
        x = max(radius, min(x, self.width - radius))
        y = max(radius, min(y, self.height - radius))
        return x, y
    
    def bounce_at_boundary(self, x: float, y: float, vx: float, vy: float, 
                          radius: float) -> Tuple[float, float, float, float]:
        """
        Handle bouncing at world boundaries.
        
        Args:
            x: Current x position
            y: Current y position
            vx: Current x velocity
            vy: Current y velocity
            radius: Entity radius
            
        Returns:
            Tuple of (new_x, new_y, new_vx, new_vy) after bouncing
        """
        # Check left/right boundaries
        if x - radius < 0:
            x = radius
            vx = abs(vx)  # Reverse and make positive
        elif x + radius > self.width:
            x = self.width - radius
            vx = -abs(vx)  # Reverse and make negative
            
        # Check top/bottom boundaries
        if y - radius < 0:
            y = radius
            vy = abs(vy)  # Reverse and make positive
        elif y + radius > self.height:
            y = self.height - radius
            vy = -abs(vy)  # Reverse and make negative
            
        return x, y, vx, vy
    
    def is_in_bounds(self, x: float, y: float) -> bool:
        """
        Check if a position is within world boundaries.
        
        Args:
            x: X position
            y: Y position
            
        Returns:
            True if position is in bounds, False otherwise
        """
        return 0 <= x <= self.width and 0 <= y <= self.height
    
    def calculate_bot_radius(self, body: float) -> float:
        """
        Calculate bot radius based on .body value.
        Radius increases with body but is capped at max_bot_radius.
        
        Args:
            body: Bot's .body value
            
        Returns:
            Calculated radius
        """
        # Base radius is proportional to sqrt of body (since area ~ r^2)
        radius = math.sqrt(max(100, body)) / 2
        return min(radius, self.max_bot_radius)
