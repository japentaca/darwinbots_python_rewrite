"""
Shot entity for Darwinbots.
Represents a projectile fired by a bot.
"""

import math
from typing import Any, Optional


class Shot:
    """
    Represents a shot/projectile in the simulation.
    """
    
    # Class variable for ID generation
    _next_id = 1
    
    def __init__(self, x: float, y: float, vx: float, vy: float, 
                 energy: float, owner_id: int, shot_type: int):
        """
        Initialize a shot.
        
        Args:
            x: Initial x position
            y: Initial y position
            vx: X velocity
            vy: Y velocity
            energy: Shot energy
            owner_id: ID of the bot that fired this shot
            shot_type: Type of shot (-1 = hunting, etc.)
        """
        self.id = Shot._next_id
        Shot._next_id += 1
        
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.energy = energy
        self.owner_id = owner_id
        self.shot_type = shot_type
        
        # Visual properties
        self.radius = 2  # Small projectile
        self.color = (255, 0, 0)  # Red
        
        # Lifetime
        self.age = 0
        self.max_age = 100  # Shots disappear after 100 cycles
        self.alive = True
    
    def update(self):
        """Update shot position and check lifetime."""
        self.x += self.vx
        self.y += self.vy
        self.age += 1
        
        if self.age >= self.max_age:
            self.alive = False
    
    def hit_entity(self, entity: Any) -> bool:
        """
        Handle collision with an entity.
        
        Args:
            entity: Entity that was hit
            
        Returns:
            True if shot should be removed, False otherwise
        """
        # Don't hit owner
        if hasattr(entity, 'id') and entity.id == self.owner_id:
            return False
        
        # For hunting shots (-1), transfer energy from target to owner
        if self.shot_type == -1:
            if hasattr(entity, 'energy'):
                # Take energy from target
                energy_taken = self.energy
                entity.energy -= energy_taken
                
                # Shot is consumed
                self.alive = False
                return True
        
        return False
