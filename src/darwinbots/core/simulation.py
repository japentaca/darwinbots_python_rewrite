"""
Enhanced simulation engine with multi-species support.
"""

import random
import os
from typing import List, Dict, Any, Optional
from ..entities.bot import Bot
from ..entities.shot import Shot
from ..entities.veggie import Veggie
from ..physics.world import World
from ..physics.collision import circle_collision
from ..vm.parser import parse_dna_file


class Simulation:
    """
    Main simulation engine that manages the world and all entities.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the simulation.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        
        # Create world
        world_cfg = config.get('world', {})
        self.world = World(
            width=world_cfg.get('width', 2000),
            height=world_cfg.get('height', 2000)
        )
        self.world.friction = world_cfg.get('friction', 0.98)
        self.world.brownian_motion = world_cfg.get('brownian_motion', 0.1)
        
        # Entity lists
        self.bots: List[Bot] = []
        self.shots: List[Shot] = []
        self.veggies: List[Veggie] = []
        
        # Species tracking
        self.species_colors = {}
        self.next_species_id = 0
        
        # Simulation state
        self.cycle = 0
        self.paused = False
        
        # Statistics
        self.stats = {
            'total_bots': 0,
            'total_veggies': 0,
            'total_shots': 0,
            'total_births': 0,
            'total_deaths': 0,
        }
    
    def spawn_initial_population(self):
        """Spawn initial bots and veggies with support for multiple species."""
        spawn_cfg = self.config.get('spawn', {})
        
        # Spawn veggies
        num_veggies = spawn_cfg.get('num_veggies', 20)
        for _ in range(num_veggies):
            x = random.uniform(100, self.world.width - 100)
            y = random.uniform(100, self.world.height - 100)
            veggie = Veggie(x, y, spawn_cfg.get('veggie_energy_gain', 10.0))
            self.veggies.append(veggie)
        
        # Spawn bots - support for multiple species
        species_list = spawn_cfg.get('species', [])
        
        if species_list:
            # Multi-species mode
            for species_cfg in species_list:
                self._spawn_species(species_cfg)
        else:
            # Single species mode (backward compatibility)
            num_bots = spawn_cfg.get('num_bots', 5)
            dna_file = spawn_cfg.get('bot_dna_file')
            self._spawn_species({
                'count': num_bots,
                'dna_file': dna_file,
                'name': 'Default'
            })
    
    def _spawn_species(self, species_cfg: Dict[str, Any]):
        """
        Spawn a species of bots.
        
        Args:
            species_cfg: Species configuration with count, dna_file, name, color
        """
        num_bots = species_cfg.get('count', 5)
        dna_file = species_cfg.get('dna_file')
        species_name = species_cfg.get('name', 'Unknown')
        species_color = species_cfg.get('color')
        
        # Load DNA if file specified
        dna = None
        if dna_file:
            # Resolve path relative to project root
            if not os.path.isabs(dna_file):
                project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
                dna_file = os.path.join(project_root, dna_file)
            
            if os.path.exists(dna_file):
                print(f"Loading {species_name} DNA from: {dna_file}") 
                dna = parse_dna_file(dna_file)
            else:
                print(f"Warning: DNA file not found: {dna_file}")
                print(f"Using default DNA for {species_name}")
        
        # Assign species color
        if not species_color:
            species_id = self.next_species_id
            self.next_species_id += 1
            species_color = self._generate_species_color(species_id)
        
        self.species_colors[species_name] = species_color
        
        # Spawn bots
        for _ in range(num_bots):
            x = random.uniform(100, self.world.width - 100)
            y = random.uniform(100, self.world.height - 100)
            
            # Use loaded DNA or create basic mover DNA
            if dna:
                bot = Bot(x, y, dna, self.world)
            else:
                bot = Bot(x, y, self._create_basic_dna(), self.world)
            
            # Set species attributes
            bot.species_name = species_name
            bot.color = species_color
            
            self.bots.append(bot)
    
    def _generate_species_color(self, species_id: int) -> tuple:
        """Generate a distinct color for a species."""
        colors = [
            (0, 255, 0),    # Green
            (255, 0, 0),    # Red
            (0, 0, 255),    # Blue
            (255, 255, 0),  # Yellow
            (255, 0, 255),  # Magenta
            (0, 255, 255),  # Cyan
            (255, 128, 0),  # Orange
            (128, 0, 255),  # Purple
            (0, 255, 128),  # Spring green
            (255, 0, 128),  # Pink
        ]
        return colors[species_id % len(colors)]
    
    def _create_basic_dna(self) -> List[Any]:
        """Create a basic DNA for testing (simple mover)."""
        from ..vm.parser import Gene
        
        # Gene 1: Move forward
        gene1 = Gene(1)
        gene1.conditions = []
        gene1.body = ['10', '.up', 'store']
        
        # Gene 2: Reproduce when energy > 2000
        gene2 = Gene(2)
        gene2.conditions = ['*.nrg', '2000', '>']
        gene2.body = ['50', '.repro', 'store']
        
        # Gene 3: Random turn occasionally
        gene3 = Gene(3)
        gene3.conditions = ['*.robage', '50', 'mod', '0', '=']
        gene3.body = ['628', 'rnd', '*.aimdx', 'add', '.aimdx', 'store']
        
        return [gene1, gene2, gene3]
    
    def update(self):
        """Run one simulation cycle."""
        if self.paused:
            return
        
        self.cycle += 1
        
        # Update all entities in proper order (per order of operations)
        all_entities = self.bots + self.veggies
        
        # 1. Update vision for all bots
        for bot in self.bots:
            if bot.alive:
                bot.update_vision(all_entities)
        
        # 2-4. Tie management (deferred for now)
        
        # 5-7. Update bots (DNA execution, movement, physics)
        for bot in self.bots:
            if bot.alive:
                bot.update()
        
        # 8. Process shooting
        self._process_shooting()
        
        # 9. Process reproduction
        self._process_reproduction()
        
        # Update shots
        for shot in self.shots:
            if shot.alive:
                shot.update()
        
        # Update veggies
        for veggie in self.veggies:
            if veggie.alive:
                veggie.update()
        
        # Check shot collisions
        self._check_shot_collisions()
        
        # 10. Remove dead entities
        self._remove_dead_entities()
        
        # Update stats
        self._update_stats()
    
    def _process_shooting(self):
        """Process all bot shooting requests."""
        import math
        
        for bot in self.bots:
            if not bot.alive:
                continue
                
            # Check if bot wants to shoot
            if bot.shoot_val != 0:
                shot_type = int(bot.shoot_val)
                
                # For hunting shots (-1), create a shot
                if shot_type == -1:
                    # Calculate shot velocity based on bot's aim
                    shot_speed = 5.0
                    shot_vx = math.cos(bot.aim) * shot_speed
                    shot_vy = math.sin(bot.aim) * shot_speed
                    
                    # Create shot at bot's position
                    shot_energy = min(100, bot.shoot_strength)
                    bot.energy -= shot_energy * 0.1  # Cost to shoot
                    
                    shot = Shot(
                        bot.x + math.cos(bot.aim) * bot.radius,
                        bot.y + math.sin(bot.aim) * bot.radius,
                        shot_vx, shot_vy,
                        shot_energy, bot.id, shot_type
                    )
                    self.shots.append(shot)
                
                # Reset shoot trigger
                bot.shoot_val = 0
    
    def _process_reproduction(self):
        """Process bot reproduction."""
        new_bots = []
        
        for bot in self.bots:
            if not bot.alive:
                continue
                
            child = bot.reproduce()
            if child:
                # Inherit species from parent
                if hasattr(bot, 'species_name'):
                    child.species_name = bot.species_name
                    child.color = bot.color
                new_bots.append(child)
                self.stats['total_births'] += 1
        
        # Add new bots
        self.bots.extend(new_bots)
        
        # Process veggie reproduction
        new_veggies = []
        for veggie in self.veggies:
            if veggie.alive:
                child = veggie.reproduce()
                if child:
                    new_veggies.append(child)
        
        self.veggies.extend(new_veggies)
    
    def _check_shot_collisions(self):
        """Check for shot-entity collisions."""
        all_entities = self.bots + self.veggies
        
        for shot in self.shots:
            if not shot.alive:
                continue
                
            for entity in all_entities:
                if not hasattr(entity, 'alive') or not entity.alive:
                    continue
                    
                # Check collision
                if circle_collision(shot.x, shot.y, shot.radius,
                                   entity.x, entity.y, entity.radius):
                    shot.hit_entity(entity)
                    
                    # Transfer energy to owner
                    if shot.shot_type == -1:
                        for bot in self.bots:
                            if bot.id == shot.owner_id and bot.alive:
                                bot.energy += shot.energy * 0.9  # 90% efficiency
                                break
    
    def _remove_dead_entities(self):
        """Remove dead entities from lists."""
        # Count deaths
        deaths = sum(1 for b in self.bots if not b.alive)
        self.stats['total_deaths'] += deaths
        
        self.bots = [b for b in self.bots if b.alive]
        self.shots = [s for s in self.shots if s.alive]
        self.veggies = [v for v in self.veggies if v.alive]
    
    def _update_stats(self):
        """Update simulation statistics."""
        self.stats['total_bots'] = len(self.bots)
        self.stats['total_veggies'] = len(self.veggies)
        self.stats['total_shots'] = len(self.shots)
    
    def get_all_entities(self) -> List[Any]:
        """Get all entities in the simulation."""
        return self.bots + self.veggies + self.shots
    
    def toggle_pause(self):
        """Toggle simulation pause state."""
        self.paused = not self.paused
    
    def get_species_counts(self) -> Dict[str, int]:
        """Get count of bots per species."""
        counts = {}
        for bot in self.bots:
            species = getattr(bot, 'species_name', 'Unknown')
            counts[species] = counts.get(species, 0) + 1
        return counts
