# Darwinbots Python Rewrite

A Python implementation of the Darwinbots artificial life simulator, faithfully recreating the mechanics from the original Visual Basic 6 project.

## Features

- **DNA Virtual Machine** - Stack-based genetic programming with 25+ operators
- **9-Eye Vision System** - Realistic distance-based vision with 280° FOV
- **Physics Simulation** - Circle collisions, friction, Brownian motion, boundaries
- **Multi-Species Support** - Run multiple bot species with different DNA simultaneously
- **Real-time Visualization** - Pygame-based renderer with camera controls
- **Energy System** - Bots compete for energy through hunting or feeding on veggies
- **Evolution** - Asexual reproduction with DNA inheritance
- **Configurable** - YAML-based configuration for world, physics, and populations

## Quick Start

```bash
# Install dependencies
pip install -e .

# Run simulation
python -m darwinbots.main
```

**Controls:**
- `SPACE` - Pause/Resume
- `Arrow Keys` - Pan camera
- `+/-` - Zoom in/out
- `ESC` - Quit

See [QUICKSTART.md](QUICKSTART.md) for detailed configuration and bot creation guide.

## Project Structure

```
darwinbots_python_rewrite/
├── src/darwinbots/
│   ├── main.py              # Application entry point
│   ├── core/
│   │   └── simulation.py    # Simulation engine
│   ├── entities/
│   │   ├── bot.py          # Bot entity
│   │   ├── shot.py         # Projectile entity
│   │   └── veggie.py       # Autotroph entity
│   ├── physics/
│   │   ├── world.py        # World physics
│   │   └── collision.py    # Collision detection
│   ├── vm/
│   │   ├── stack.py        # FILO stack
│   │   ├── parser.py       # DNA parser
│   │   └── executor.py     # VM executor
│   └── ui/
│       └── renderer.py      # Pygame renderer
├── more_data/               # Bot DNA files and docs
├── config.yaml              # Configuration file
└── QUICKSTART.md           # Detailed usage guide
```

## Example: Multi-Species Ecosystem

Edit `config.yaml`:

```yaml
spawn:
  species:
    - name: "Cannibal"
      count: 8
      dna_file: "more_data/bot_cannibal.txt"
      color: [255, 0, 0]
    
    - name: "Herbivore"
      count: 12
      dna_file: null
      color: [0, 255, 0]
  
  num_veggies: 40
```

Watch red cannibals hunt green herbivores in real-time!

## Implementation Status

### ✅ Phase 1 MVP (Complete)
- World boundaries and physics
- DNA Virtual Machine
- 9-eye vision system
- Movement and rotation
- Shooting mechanism (-1 hunting shots)
- Asexual reproduction
- Bot, Shot, and Veggie entities
- Real-time Pygame visualization
- YAML configuration
- Multi-species support
- Enhanced statistics

### 🔲 Phase 2 (Planned)
- Tie connections and multibots
- Sexual reproduction
- Viruses
- Defense mechanisms (shell, slime, venom)
- Genetic mutations
- Save/load simulation state
- GUI settings panel

## Requirements

- Python 3.10+
- pygame >= 2.5.0
- numpy >= 1.24.0
- pyyaml >= 6.0

## Documentation

- [QUICKSTART.md](QUICKSTART.md) - Configuration and bot creation guide
- [docs/mechanical_specification.md](docs/mechanical_specification.md) - Core mechanics
- [more_data/](more_data/) - Original Darwinbots wiki documentation

## Testing

The implementation has been tested with:
- Default mover DNA (simple forward movement + reproduction)
- Complex cannibal bot DNA (hunting, reproduction, tie management)
- Multi-species ecosystems (predator-prey dynamics)
- Extended runs (600+ cycles with stable populations)

## License

See [LICENSE](LICENSE) file for details.

## Credits

Based on the original Darwinbots project. This Python rewrite aims to preserve the core mechanics while providing a modern, extensible codebase.

## Contributing

This is a learning project implementing the Darwinbots specification. Feel free to fork and experiment with your own enhancements!
