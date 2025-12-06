"""
Main entry point for Darwinbots simulation.
"""

import sys
import os
import yaml
import pygame
from pathlib import Path

from darwinbots.core.simulation import Simulation
from darwinbots.ui.renderer import Renderer


def load_config(config_path: str) -> dict:
    """
    Load configuration from YAML file.
    
    Args:
        config_path: Path to config file
        
    Returns:
        Configuration dictionary
    """
    if not os.path.exists(config_path):
        print(f"Config file not found: {config_path}")
        print("Using default configuration")
        return get_default_config()
    
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    return config


def get_default_config() -> dict:
    """Get default configuration if no config file exists."""
    return {
        'world': {
            'width': 2000,
            'height': 2000,
            'friction': 0.98,
            'brownian_motion': 0.1,
        },
        'simulation': {
            'target_fps': 60,
            'cycles_per_frame': 1,
        },
        'spawn': {
            'num_bots': 5,
            'num_veggies': 20,
            'bot_dna_file': None,
            'veggie_energy_gain': 10.0,
        },
        'render': {
            'window_width': 1200,
            'window_height': 800,
            'show_stats': True,
        }
    }


def main():
    """
    Main entry point for the Darwinbots simulation.
    """
    print("=" * 50)
    print("Darwinbots (Python Rewrite)")
    print("=" * 50)
    
    # Find config file
    # Look in the project root (parent of src directory)
    current_dir = Path(__file__).parent.parent.parent
    config_path = current_dir / "config.yaml"
    
    print(f"Loading configuration from: {config_path}")
    config = load_config(str(config_path))
    
    # Create simulation
    print("Initializing simulation...")
    simulation = Simulation(config)
    
    # Spawn initial population
    print("Spawning initial population...")
    simulation.spawn_initial_population()
    print(f"  - Bots: {len(simulation.bots)}")
    print(f"  - Veggies: {len(simulation.veggies)}")
    
    # Create renderer
    render_cfg = config.get('render', {})
    renderer = Renderer(
        render_cfg.get('window_width', 1200),
        render_cfg.get('window_height', 800),
        config['world']['width'],
        config['world']['height']
    )
    
    # Main loop
    print("\nStarting main loop...")
    print("\nControls:")
    print("  SPACE - Pause/Resume")
    print("  Arrow Keys - Pan camera")
    print("  +/- - Zoom in/out")
    print("  ESC - Quit")
    print("-" * 50)
    
    clock = pygame.time.Clock()
    running = True
    
    sim_cfg = config.get('simulation', {})
    target_fps = sim_cfg.get('target_fps', 60)
    cycles_per_frame = sim_cfg.get('cycles_per_frame', 1)
    
    try:
        while running:
            # Handle input
            running = renderer.handle_input(simulation)
            
            # Update simulation
            for _ in range(cycles_per_frame):
                simulation.update()
            
            # Render
            renderer.render(simulation)
            
            # Cap frame rate
            clock.tick(target_fps)
            
    except KeyboardInterrupt:
        print("\nSimulation interrupted by user")
    
    except Exception as e:
        print(f"\nError during simulation: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Cleanup
        print("\nCleaning up...")
        renderer.cleanup()
        
        # Print final stats
        print("\nFinal Statistics:")
        print(f"  Cycles: {simulation.cycle}")
        print(f"  Bots: {simulation.stats['total_bots']}")
        print(f"  Veggies: {simulation.stats['total_veggies']}")
        print(f"  Shots: {simulation.stats['total_shots']}")
        
        print("\nGoodbye!")
        sys.exit(0)


if __name__ == "__main__":
    main()
