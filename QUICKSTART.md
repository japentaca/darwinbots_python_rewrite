# Darwinbots Python - Quick Start Guide

## Running the Simulation

### Basic Usage

```bash
# From project root
python -m darwinbots.main

# Or from src directory
cd src
python -m darwinbots.main
```

### Controls

- **SPACE** - Pause/Resume simulation
- **Arrow Keys** - Pan camera around the world
- **+/-** - Zoom in/out
- **ESC** - Quit simulation

## Configuration Examples

### Single Species with Default DNA

Edit `config.yaml`:

```yaml
spawn:
  num_bots: 10
  num_veggies: 30
  bot_dna_file: null  # Uses simple mover DNA
```

### Single Species with Custom DNA

```yaml
spawn:
  num_bots: 15
  num_veggies: 40
  bot_dna_file: "more_data/bot_cannibal.txt"
```

### Multi-Species Ecosystem

```yaml
spawn:
  species:
    - name: "Cannibal"
      count: 8
      dna_file: "more_data/bot_cannibal.txt"
      color: [255, 0, 0]  # Red
    
    - name: "Herbivore"
      count: 12
      dna_file: null
      color: [0, 255, 0]  # Green
    
    - name: "Custom"
      count: 5
      dna_file: "more_data/your_bot.txt"
      color: [0, 0, 255]  # Blue
  
  num_veggies: 50
```

## Available Bot DNA Files

The `more_data/` directory contains several pre-made bot DNA files:

- **bot_cannibal.txt** - Aggressive hunter bot that feeds on other bots
- **ties.txt** - Documentation on tie system mechanics  
- **tie-bots.txt** - Bots that use tie connections
- **veggies.txt** - Documentation on veggie mechanics
- **eyes.txt** - Documentation on vision system

## Creating Custom Bots

### DNA File Format

```
'Gene 1 - Move forward when nothing nearby
cond
*.eye5 40 <
start
8 .up store
stop

'Gene 2 - Hunt when prey detected
cond
*.eye5 40 >
*.refage 300 >
start
-1 .shoot store
*.refveldx .dx store
*.refvelup 10 add .up store
stop

'Gene 3 - Reproduce when high energy
cond
*.nrg 2000 >
start
50 .repro store
stop
```

### Key Sysvars

**Sensors (read with `*`):**
- `*.nrg` - Bot's energy level
- `*.body` - Bot's body mass
- `*.eye1` to `*.eye9` - Vision values (32000=touching, 0=nothing)
- `*.robage` - Bot's age in cycles
- `*.refage` - Age of bot in eye5
- `*.refveldx` - Target's relative velocity (sideways)
- `*.refvelup` - Target's relative velocity (forward)

**Actuators (write with `.`):**
- `.up` - Move forward
- `.dn` - Move backward
- `.dx` - Strafe right
- `.sx` - Strafe left
- `.aimdx` - Rotate clockwise (1256 = full circle)
- `.aimsx` - Rotate counter-clockwise
- `.shoot` - Fire shot (-1 = hunting shot)
- `.repro` - Reproduce (value = % of energy to give child)

**Operators:**
- Math: `add`, `sub`, `mult`, `div`, `mod`, `abs`, `sqrt`
- Compare: `=`, `!=`, `>`, `<`, `>=`, `<=`, `%=`
- Logic: `and`, `or`, `not`
- Stack: `dup`, `swap`, `pop`
- Random: `rnd` (random 0 to N)
- Special: `inc`, `dec`, `store`

## World Settings

```yaml
world:
  width: 2000          # World width in pixels
  height: 2000         # World height
  friction: 0.98       # Velocity decay per cycle
  brownian_motion: 0.1 # Random jitter amount

simulation:
  target_fps: 60            # Render framerate
  cycles_per_frame: 1       # Sim cycles per render
```

## Tips for Interesting Simulations

1. **Predator-Prey Dynamics**: Mix cannibals with herbivores
2. **Energy Balance**: Adjust veggie count and energy gain
3. **Population Control**: Start with fewer bots, let them reproduce
4. **Speed vs Detail**: Increase `cycles_per_frame` for faster evolution
5. **Species Colors**: Use distinct colors to track populations visually

## Troubleshooting

**Simulation runs too fast:**
```yaml
simulation:
  cycles_per_frame: 1  # Lower this value
```

**All bots die quickly:**
```yaml
spawn:
  num_veggies: 50  # Increase food supply
  veggie_energy_gain: 15.0  # More energy per veggie
```

**Can't see anything:**
- Use arrow keys to pan camera
- Use +/- to zoom in/out
- Check that world dimensions match your expectations

## Statistics Explained

- **Cycle** - Current simulation step
- **Bots** - Living bot count
- **Births** - Total bots born this session
- **Deaths** - Total bots died this session
- **Veggies** - Veggie count (they reproduce too!)
- **Shots** - Active projectiles
- **Species** - Breakdown by species name and color

## Next Steps

- Experiment with different DNA files
- Create your own bot behaviors
- Watch population dynamics over thousands of cycles
- Try extreme configurations (100+ bots, sparse veggies, etc.)
- Combine different hunting and defensive strategies

Have fun evolving digital life! 🧬🤖
