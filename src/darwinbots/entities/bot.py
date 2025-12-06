"""
Bot entity for Darwinbots simulation.
Represents a single bot with DNA, energy, and physical properties.
"""

import math
import random
from typing import List, Dict, Any, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from ..vm.parser import Gene
    from ..vm.executor import Executor


class Bot:
    """
    Represents a bot entity in the simulation.
    """
    
    # Class variable for ID generation
    _next_id = 1
    
    def __init__(self, x: float, y: float, dna: List['Gene'], world: Any):
        """
        Initialize a bot.
        
        Args:
            x: Initial x position
            y: Initial y position
            dna: List of Gene objects
            world: Reference to World object
        """
        self.id = Bot._next_id
        Bot._next_id += 1
        
        # Position and movement
        self.x = x
        self.y = y
        self.vx = 0.0
        self.vy = 0.0
        self.aim = 0.0  # Direction in radians (0 = right, pi/2 = down)
        
        # Energy and body
        self.energy = 1000.0
        self.body = 100.0
        
        # Age
        self.age = 0
        
        # DNA
        self.dna = dna
        
        # Memory for custom variables
        self.memory: Dict[int, float] = {}
        
        # Actuator accumulators (reset each cycle)
        self.vel_up = 0.0    # Forward velocity
        self.vel_dn = 0.0    # Backward velocity
        self.vel_dx = 0.0    # Right strafe
        self.vel_sx = 0.0    # Left strafe
        self.aim_dx = 0.0    # Clockwise rotation
        self.aim_sx = 0.0    # Counter-clockwise rotation
        
        # Shooting
        self.shoot_val = 0.0
        self.shoot_strength = 100.0
        
        # Reproduction
        self.repro = 0.0
        
        # Ties (connections to other bots)
        self.tie_num = 0
        self.del_tie = 0
        self.ties: List[int] = []  # List of bot IDs
        
        # Tie sharing
        self.share_nrg = 0.0
        self.share_waste = 0.0
        
        # Vision
        self.eyes = [0.0] * 9  # 9 eye values
        self.eye_directions = self._init_eye_directions()
        
        # Reference values (from target in eye5)
        self.ref_age = 0
        self.ref_veldx = 0.0
        self.ref_velup = 0.0
        self.ref_eye_count = 0
        
        # World reference
        self.world = world
        
        # VM executor
        from ..vm.executor import Executor
        self.executor = Executor(self)
        
        # Visual properties
        self.radius = self.world.calculate_bot_radius(self.body)
        self.color = (0, 255, 0)  # Green by default
        
        # Alive status
        self.alive = True
        
    def _init_eye_directions(self) -> List[float]:
        """
        Initialize eye directions.
        Returns list of angles in radians relative to aim.
        """
        # 9 eyes spanning about 280 degrees (-140 to +140 from aim)
        # Eye 5 (index 4) is the center/focus eye
        fov = math.pi * 280 / 180  # 280 degrees in radians
        start_angle = -fov / 2
        angle_step = fov / 8  # 8 gaps between 9 eyes
        
        return [start_angle + i * angle_step for i in range(9)]
    
    def update_vision(self, entities: List[Any]):
        """
        Update vision by scanning for nearby entities.
        
        Args:
            entities: List of all entities in the world
        """
        from ..physics.collision import distance
        
        # Reset eye values
        self.eyes = [0.0] * 9
        
        # Check each eye direction
        for eye_idx in range(9):
            eye_angle = self.aim + self.eye_directions[eye_idx]
            closest_dist = float('inf')
            closest_entity = None
            
            # Find closest entity in this eye's direction
            for entity in entities:
                if entity is self or not hasattr(entity, 'x'):
                    continue
                
                # Calculate distance
                dist = distance(self.x, self.y, entity.x, entity.y)
                
                # Calculate angle to entity
                dx = entity.x - self.x
                dy = entity.y - self.y
                angle_to_entity = math.atan2(dy, dx)
                
                # Calculate angle difference
                angle_diff = ((angle_to_entity - eye_angle + math.pi) % (2 * math.pi)) - math.pi
                
                # Eye width is about 35 degrees (~0.6 radians)
                eye_width = 0.6
                
                if abs(angle_diff) < eye_width / 2 and dist < closest_dist:
                    closest_dist = dist
                    closest_entity = entity
            
            # Set eye value based on distance (inverse square law)
            # 32000 when touching, 1 when far away
            if closest_entity:
                # Entity radius
                radius = getattr(closest_entity, 'radius', 5)
               # Effective distance (to surface)
                effective_dist = max(1, closest_dist - radius - self.radius)
                
                # Inverse square: closer = higher value
                eye_value = min(32000, 32000 / (effective_dist ** 2 + 1))
                self.eyes[eye_idx] = eye_value
                
                # Update refvars for eye5 (focus eye)
                if eye_idx == 4 and hasattr(closest_entity, 'age'):
                    self.ref_age = closest_entity.age
                    self.ref_eye_count = 9 if isinstance(closest_entity, Bot) else 0
                    
                    # Calculate relative velocity components
                    rel_vx = closest_entity.vx - self.vx
                    rel_vy = closest_entity.vy - self.vy
                    
                    # Transform to bot's local frame (aim direction)
                    cos_aim = math.cos(self.aim)
                    sin_aim = math.sin(self.aim)
                    self.ref_velup = rel_vx * cos_aim + rel_vy * sin_aim
                    self.ref_veldx = -rel_vx * sin_aim + rel_vy * cos_aim
    
    def execute_dna(self):
        """Execute all DNA genes."""
        for gene in self.dna:
            if gene.enabled:
                self.executor.execute_gene(gene)
    
    def apply_movement(self):
        """Apply movement actuators to velocity and aim."""
        # Apply rotation
        aim_change = (self.aim_dx - self.aim_sx) / 1256.0 * (2 * math.pi)
        self.aim += aim_change
        self.aim = self.aim % (2 * math.pi)  # Keep in 0-2pi range
        
        # Calculate movement in local frame
        forward = self.vel_up - self.vel_dn
        strafe = self.vel_dx - self.vel_sx
        
        # Transform to world frame
        cos_aim = math.cos(self.aim)
        sin_aim = math.sin(self.aim)
        
        self.vx += forward * cos_aim - strafe * sin_aim
        self.vy += forward * sin_aim + strafe * cos_aim
        
        # Reset actuators
        self.vel_up = 0.0
        self.vel_dn = 0.0
        self.vel_dx = 0.0
        self.vel_sx = 0.0
        self.aim_dx = 0.0
        self.aim_sx = 0.0
    
    def apply_physics(self):
        """Apply physics (friction, Brownian motion, position update)."""
        # Apply friction
        self.vx, self.vy = self.world.apply_friction(self.vx, self.vy)
        
        # Apply Brownian motion
        self.vx, self.vy = self.world.apply_brownian_motion(self.vx, self.vy)
        
        # Update position
        self.x += self.vx
        self.y += self.vy
        
        # Handle boundaries (bounce)
        self.x, self.y, self.vx, self.vy = self.world.bounce_at_boundary(
            self.x, self.y, self.vx, self.vy, self.radius
        )
    
    def update_energy(self):
        """Update energy (costs for movement, body maintenance)."""
        # Energy cost for movement
        speed = math.sqrt(self.vx ** 2 + self.vy ** 2)
        movement_cost = speed * 0.01
        
        # Body maintenance cost
        body_cost = self.body * 0.001
        
        # Total cost
        self.energy -= movement_cost + body_cost
        
        # Check if dead
        if self.energy <= 0:
            self.alive = False
    
    def update(self):
        """Full update cycle for the bot."""
        self.age += 1
        self.execute_dna()
        self.apply_movement()
        self.apply_physics()
        self.update_energy()
        
    def reproduce(self) -> Optional['Bot']:
        """
        Attempt reproduction if .repro is set.
        
        Returns:
            New Bot if reproduction occurred, None otherwise
        """
        if self.repro > 0 and self.energy > 100:
            # Calculate energy to give to child
            child_energy = self.energy * (self.repro / 100.0)
            self.energy -= child_energy
            
            # Create child at slight offset
            offset_angle = random.uniform(0, 2 * math.pi)
            offset_dist = self.radius * 2
            child_x = self.x + math.cos(offset_angle) * offset_dist
            child_y = self.y + math.sin(offset_angle) * offset_dist
            
            # Clone DNA
            from copy import deepcopy
            child_dna = deepcopy(self.dna)
            
            # Create child
            child = Bot(child_x, child_y, child_dna, self.world)
            child.energy = child_energy
            child.aim = self.aim
            
            # Reset repro trigger
            self.repro = 0.0
            
            return child
        
        return None
