"""
Veggie entity for Darwinbots.
Represents an autotroph (plant-like organism) that produces energy.
"""


class Veggie:
    """
    Represents a veggie (autotroph) in the simulation.
    Veggies gain energy from the environment each cycle.
    """
    
    # Class variable for ID generation
    _next_id = 1
    
    def __init__(self, x: float, y: float, energy_gain_per_cycle: float = 10.0):
        """
        Initialize a veggie.
        
        Args:
            x: X position
            y: Y position
            energy_gain_per_cycle: Energy gained each cycle
        """
        self.id = Veggie._next_id
        Veggie._next_id += 1
        
        # Position (veggies don't move)
        self.x = x
        self.y = y
        self.vx = 0.0
        self.vy = 0.0
        
        # Energy
        self.energy = 500.0
        self.max_energy = 2000.0
        self.energy_gain_per_cycle = energy_gain_per_cycle
        
        # Age
        self.age = 0
        
        # Visual properties
        self.radius = 10
        self.color = (0, 200, 0)  # Green
        
        # Alive status
        self.alive = True
    
    def update(self):
        """Update veggie (gain energy from environment)."""
        self.age += 1
        
        # Gain energy from photosynthesis/environment
        self.energy += self.energy_gain_per_cycle
        
        # Cap energy
        if self.energy > self.max_energy:
            self.energy = self.max_energy
        
        # Die if energy depleted
        if self.energy <= 0:
            self.alive = False
    
    def reproduce(self) -> 'Veggie':
        """
        Veggies can reproduce when they have excess energy.
        
        Returns:
            New Veggie if reproduction occurred, None otherwise
        """
        if self.energy > self.max_energy * 0.8:
            # Take half the energy for the child
            child_energy = self.energy * 0.5
            self.energy -= child_energy
            
            # Create child at same location (will drift apart due to physics)
            child = Veggie(self.x + 20, self.y, self.energy_gain_per_cycle)
            child.energy = child_energy
            
            return child
        
        return None
