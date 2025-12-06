# Darwinbots Mechanical Specification

*Derived from the Internet Archive of wiki.darwinbots.com (circa 2014)*

## 1. Core Simulation Concepts
**Darwinbots** is an artificial life simulation where "bots" (virtual organisms) compete for energy in a 2D physics environment.

- **World**: A continuous 2D plane (no grid). Bots move freely.
- **Energy (nrg)**: The currency of life. Bots consume energy to move, process DNA, and exist. Running out of energy results in death.
- **Bots**: Represented as circular bodies. Key anatomical features:
  - **Eyes**: 9 simple eyes ("eye1" to "eye9") providing vision in a sector.
  - **Body**: Stored physical structure.
  - **DNA**: A script defining behavior.

## 2. Physics & Environment
- **Units**:
  - **Angles**: The circle is divided into **1256** units (approx $200 \times 2\pi$).
  - **Coordinates**: Cartesian (X, Y).
- **Movement**: 
  - Simulated with velocity vectors.
  - Friction and Brownian motion simulate fluid dynamics.
  - Collision detection handles bumping and energy exchange via shots.

## 3. The DNA Language
Bots operate on a **Stack-Based** Finite State Machine language.
- **Structure**: Filo (First In, Last Out).
- **Genes**: Code blocks separated by `cond` (condition) and `start` (action) statements.
  - A gene executes only if the condition block pushes a non-zero value to the stack.
  - `stop` ends a gene.

### Operators
| Category | Operators |
|:--- |:--- |
| **Flow** | `cond`, `stop`, `end`, `start`, `else`, `store` |
| **Basic Math** | `add` (+), `sub` (-), `mult` (*), `div` (/), `rnd` (random), `mod`, `sgn`, `abs` |
| **Advanced Math** | `angle`, `dist`, `ceil`, `floor`, `pyth` (magnitude), `root`, `logx`, `sin`, `cos` |
| **Comparison** | `>`, `<`, `>=`, `<=`, `=`, `!=`, `%=`, `!%=`, `!<`, `!<=`, `!>=` |
| **Logic** | `true`, `false`, `and`, `or`, `not`, `xor` |
| **Stack** | `clear`, `drop`, `dup`, `swap`, `over` (Integer & Boolean variants) |
| **Bitwise** | `~` (NOT), `&` (AND), `\|` (OR), `^` (XOR), `<<` (LSHIFT), `>>` (RSHIFT) |
| **Increment** | `++`, `--`, `-` (negate) |

## 4. System Variables (Sysvars)
Sysvars are memory addresses used to interact with the bot's sensors and actuators.

### I. Sensors
| Sysvar | Address | Description |
|:--- |:--- |:--- |
| **Eyes** | 501-509 | `.eye1` (Left) to `.eye9` (Right). `.eye5` is center. Returns "apparent size" (~ size/dist). |
| **Eye Focus** | 510 | `.eyef`? |
| **Eye Dir** | 521-529 | `.eyeXdir` |
| **Eye Width** | 531-539 | `.eyeXwidth` |
| **Position** | 219, 217 | `.xpos`, `.ypos` (implied from wiki `219 217` mention) |
| **Daytime** | 218 | `.daytime` |
| **Velocity** | 196 | `.velscalar` (Speed) |
| **Velocity (Rel)**| 197-200 | `.velsx`, `.veldx`, `.veldn`, `.velup` |
| **Energy** | 310 | `.nrg` (Current Energy) |
| **Body** | 311 | `.body` (Stored Body structure) |
| **Waste** | 828 | `.waste` |

### II. Actuators & Actions
| Sysvar | Address | Description |
|:--- |:--- |:--- |
| **Movement** | 1-4 | `.up` (1), `.dn` (2), `.sx` (3), `.dx` (4) - Force application. |
| **Rotation** | 5, 6 | `.aimdx` (Right), `.aimsx` (Left). |
| **Shooting** | 7 | `.shoot` (Command to fire). -1 = Feed, -6 = Poison (context dependent). |
| **Shoot Val** | 8 | `.shootval` (Energy/Power of shot?) |
| **Reproduction**| 300 | `.repro` (Threshold/Command). |
| **Tie** | 400+ | Various tie commands (`.tie`, `.tielen`, etc - inferred). |

### III. Ref Variables (Target Identification)
Variables to read the state of the bot currently in focus (standard `.eye5`).
- `.refaimdx`, `.refnrg`, `.refbody`, `.refshell`, `.refmulti` (Is multibot?)
- `.refvelscalar` (Target speed), `.refvelup` (Target relative velocity)

### IV. Advanced/Defense
- **Shell**: `.mkshell` (Make shell), `.shell` (Current level).
- **Slime**: `.mkslime`, `.slime`.
- **Virus**: `.mkvirus`.
- **Chloroplasts**: `.mkchlr` (Make chloroplasts), `.chlr` (Current), `.availability` (Sunlight?).

## 5. Emulation Targets
To strictly emulate the VB6 version, the following behaviors are critical:
1.  **Stack Fidelity**: The stack must behave exactly as the VB6 implementation (FILO).
2.  **Order of Operations**:
    - Input Phase (Update sensors)
    - DNA Execution Phase (Run script)
    - Physics/Action Phase (Apply forces, shots, cost deduction)
3.  **Cost Model**: Every action (movement, thinking, shooting) must have a specific energy cost (e.g., `cost * mass * velocity_change`).
4.  **1256-Degree Circle**: Ensure angular math uses the 0-1255 range for compatibility with existing DNA scripts.
