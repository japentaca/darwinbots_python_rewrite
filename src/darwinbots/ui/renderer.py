"""
Pygame-based renderer for Darwinbots simulation.
"""

import pygame
import math
from typing import Any, List, Dict


class Renderer:
    """
    Renders the simulation using Pygame.
    """
    
    def __init__(self, width: int, height: int, world_width: int, world_height: int):
        """
        Initialize the renderer.
        
        Args:
            width: Window width
            height: Window height
            world_width: Simulation world width
            world_height: Simulation world height
        """
        pygame.init()
        
        self.width = width
        self.height = height
        self.world_width = world_width
        self.world_height = world_height
        
        # Create window
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Darwinbots Python")
        
        # Camera/view transform
        self.camera_x = 0
        self.camera_y = 0
        self.zoom = min(width / world_width, height / world_height)
        
        # Fonts
        self.font = pygame.font.Font(None, 24)
        self.small_font = pygame.font.Font(None, 18)
        
        # Colors
        self.bg_color = (20, 20, 30)
        self.border_color = (100, 100, 120)
    
    def world_to_screen(self, x: float, y: float) -> tuple:
        """
        Convert world coordinates to screen coordinates.
        
        Args:
            x: World x coordinate
            y: World y coordinate
            
        Returns:
            Tuple of (screen_x, screen_y)
        """
        screen_x = int((x - self.camera_x) * self.zoom)
        screen_y = int((y - self.camera_y) * self.zoom)
        return screen_x, screen_y
    
    def render(self, simulation: Any):
        """
        Render the simulation.
        
        Args:
            simulation: Simulation object
        """
        # Clear screen
        self.screen.fill(self.bg_color)
        
        # Draw world boundaries
        self._draw_world_bounds(simulation.world)
        
        # Draw all entities
        for entity in simulation.get_all_entities():
            self._draw_entity(entity)
        
        # Draw stats
        self._draw_stats(simulation)
        
        # Update display
        pygame.display.flip()
    
    def _draw_world_bounds(self, world: Any):
        """Draw world boundaries."""
        # Convert world bounds to screen coordinates
        top_left = self.world_to_screen(0, 0)
        bottom_right = self.world_to_screen(world.width, world.height)
        
        width = bottom_right[0] - top_left[0]
        height = bottom_right[1] - top_left[1]
        
        pygame.draw.rect(
            self.screen, 
            self.border_color,
            (top_left[0], top_left[1], width, height),
            2
        )
    
    def _draw_entity(self, entity: Any):
        """Draw a single entity."""
        from ..entities.bot import Bot
        from ..entities.shot import Shot
        from ..entities.veggie import Veggie
        
        if not hasattr(entity, 'x') or not hasattr(entity, 'y'):
            return
        
        # Get screen position
        screen_x, screen_y = self.world_to_screen(entity.x, entity.y)
        
        # Get radius in screen coordinates
        screen_radius = max(2, int(entity.radius * self.zoom))
        
        # Draw based on entity type
        if isinstance(entity, Bot):
            # Draw bot body
            pygame.draw.circle(self.screen, entity.color, (screen_x, screen_y), screen_radius)
            
            # Draw bot direction indicator
            aim_end_x = screen_x + int(math.cos(entity.aim) * screen_radius * 1.5)
            aim_end_y = screen_y + int(math.sin(entity.aim) * screen_radius * 1.5)
            pygame.draw.line(self.screen, (255, 255, 255), 
                           (screen_x, screen_y), (aim_end_x, aim_end_y), 2)
            
            # Optional: Draw energy bar
            if screen_radius > 5:
                self._draw_energy_bar(screen_x, screen_y - screen_radius - 5, 
                                     screen_radius * 2, entity.energy, 2000)
            
        elif isinstance(entity, Veggie):
            # Draw veggie
            pygame.draw.circle(self.screen, entity.color, (screen_x, screen_y), screen_radius)
            pygame.draw.circle(self.screen, (0, 100, 0), (screen_x, screen_y), screen_radius, 2)
            
        elif isinstance(entity, Shot):
            # Draw shot
            pygame.draw.circle(self.screen, entity.color, (screen_x, screen_y), screen_radius)
    
    def _draw_energy_bar(self, x: int, y: int, width: int, energy: float, max_energy: float):
        """Draw an energy bar for a bot."""
        bar_height = 4
        fill_width = int(width * min(1.0, energy / max_energy))
        
        # Background
        pygame.draw.rect(self.screen, (50, 50, 50), (x, y, width, bar_height))
        
        # Energy fill
        color = (0, 255, 0) if energy > max_energy * 0.5 else (255, 255, 0) if energy > max_energy * 0.2 else (255, 0, 0)
        pygame.draw.rect(self.screen, color, (x, y, fill_width, bar_height))
    
    def _draw_stats(self, simulation: Any):
        """Draw simulation statistics."""
        stats = simulation.stats
        y_offset = 10
        
        # Get species counts
        species_counts = simulation.get_species_counts()
        
        # Calculate background height based on content
        num_lines = 5 + len(species_counts)
        bg_height = num_lines * 25 + 20
        
        # Background for stats
        pygame.draw.rect(self.screen, (0, 0, 0, 180), (10, 10, 280, bg_height))
        
        # Draw stats text
        lines = [
            f"Cycle: {simulation.cycle}",
            f"Bots: {stats['total_bots']} (Births: {stats.get('total_births', 0)}, Deaths: {stats.get('total_deaths', 0)})",
            f"Veggies: {stats['total_veggies']}",
            f"Shots: {stats['total_shots']}",
        ]
        
        # Add species breakdown
        if species_counts:
            lines.append("--- Species ---")
            for species, count in species_counts.items():
                lines.append(f"  {species}: {count}")
        
        lines.append(f"{'PAUSED' if simulation.paused else 'Running'}")
        
        for i, line in enumerate(lines):
            color = (255, 255, 0) if i == len(lines) - 1 and simulation.paused else (255, 255, 255)
            text = self.font.render(line, True, color)
            self.screen.blit(text, (20, y_offset + i * 25))
    
    def handle_input(self, simulation: Any) -> bool:
        """
        Handle input events.
        
        Args:
            simulation: Simulation object
            
        Returns:
            False if should quit, True otherwise
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    simulation.toggle_pause()
                elif event.key == pygame.K_ESCAPE:
                    return False
                    
                # Camera controls
                elif event.key == pygame.K_UP:
                    self.camera_y -= 50 / self.zoom
                elif event.key == pygame.K_DOWN:
                    self.camera_y += 50 / self.zoom
                elif event.key == pygame.K_LEFT:
                    self.camera_x -= 50 / self.zoom
                elif event.key == pygame.K_RIGHT:
                    self.camera_x += 50 / self.zoom
                    
                # Zoom
                elif event.key == pygame.K_EQUALS or event.key == pygame.K_PLUS:
                    self.zoom *= 1.2
                elif event.key == pygame.K_MINUS:
                    self.zoom /= 1.2
        
        return True
    
    def cleanup(self):
        """Cleanup pygame resources."""
        pygame.quit()
