# Solar System Simulator

A minimal but mathematically rigorous n-body gravitational simulator built with pygame.

## Features

- **Realistic Physics**: Implements Newton's law of universal gravitation with proper vector mathematics
- **N-body Simulation**: Computes gravitational interactions between all celestial bodies
- **Visual Trails**: Elegant orbital path visualization with fading effects
- **Interactive Controls**: Pause, speed up, or slow down time

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python solar_system.py
```

## Controls

- **SPACE** - Pause/Resume simulation
- **UP** - Speed up time
- **DOWN** - Slow down time
- **R** - Reset time scale to 1x
- **ESC/Q** - Quit

## Mathematical Framework

The simulator uses:
- **Vector operations** with numpy for position, velocity, and acceleration
- **Gravitational force**: `F = G * m₁ * m₂ / r²` in vector form
- **Euler integration** for time stepping (can be upgraded to Verlet/RK4)
- **Proper unit vectors** and dot products for force calculations

## Extending the Simulator

The code is designed to be modular and extensible:
- Add new bodies with `CelestialBody` class
- Modify integration schemes in the update methods
- Adjust visual parameters in the `Color` dataclass
- Scale constants for different scenarios (outer planets, moons, etc.)
