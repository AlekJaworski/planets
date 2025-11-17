#!/usr/bin/env python3
"""
Minimal Solar System Simulator
A mathematically rigorous n-body gravitational simulator using pygame.
"""

import pygame
import numpy as np
from dataclasses import dataclass
from typing import List
import sys


# Constants
G = 6.67430e-11  # Gravitational constant (m³/kg/s²)
AU = 1.496e11    # Astronomical Unit (m)
SCALE = 200 / AU  # Scale: 200 pixels = 1 AU
DT = 3600 * 24   # Time step: 1 day in seconds


@dataclass
class Color:
    """Color palette for aesthetic rendering"""
    BACKGROUND = (10, 10, 20)
    SUN = (255, 220, 100)
    MERCURY = (169, 169, 169)
    VENUS = (255, 198, 73)
    EARTH = (100, 149, 237)
    MARS = (188, 39, 50)
    JUPITER = (201, 153, 102)
    SATURN = (238, 217, 130)
    TRAIL = (80, 80, 100)


class CelestialBody:
    """Represents a celestial body with position, velocity, and mass."""

    def __init__(self, name: str, mass: float, position: np.ndarray,
                 velocity: np.ndarray, color: tuple, radius: int = 5):
        self.name = name
        self.mass = mass  # kg
        self.position = position.astype(float)  # m (2D vector)
        self.velocity = velocity.astype(float)  # m/s (2D vector)
        self.acceleration = np.zeros(2, dtype=float)  # m/s²
        self.color = color
        self.radius = radius
        self.trail = []  # Store previous positions for visual trail
        self.max_trail_length = 100

    def compute_gravitational_force(self, other: 'CelestialBody') -> np.ndarray:
        """
        Compute gravitational force vector from other body using Newton's law.
        F = G * m1 * m2 / r² * r_hat
        """
        # Displacement vector: r = other.pos - self.pos
        r_vec = other.position - self.position
        r_mag = np.linalg.norm(r_vec)

        # Avoid division by zero for self-interaction
        if r_mag < 1e3:  # Minimum distance threshold
            return np.zeros(2)

        # Unit vector in direction of force
        r_hat = r_vec / r_mag

        # Gravitational force magnitude
        f_mag = G * self.mass * other.mass / (r_mag ** 2)

        # Force vector
        return f_mag * r_hat

    def update_acceleration(self, bodies: List['CelestialBody']):
        """Compute net acceleration from all gravitational forces."""
        self.acceleration = np.zeros(2)

        for body in bodies:
            if body is not self:
                force = self.compute_gravitational_force(body)
                # F = ma => a = F/m
                self.acceleration += force / self.mass

    def update_velocity(self, dt: float):
        """Update velocity using current acceleration (Euler integration)."""
        self.velocity += self.acceleration * dt

    def update_position(self, dt: float):
        """Update position using current velocity (Euler integration)."""
        new_position = self.position + self.velocity * dt

        # Add to trail before updating position
        self.trail.append(self.position.copy())
        if len(self.trail) > self.max_trail_length:
            self.trail.pop(0)

        self.position = new_position

    def draw(self, screen: pygame.Surface, center: tuple):
        """Render the celestial body and its trail."""
        # Draw trail
        if len(self.trail) > 1:
            trail_points = []
            for pos in self.trail:
                screen_x = int(pos[0] * SCALE + center[0])
                screen_y = int(pos[1] * SCALE + center[1])
                trail_points.append((screen_x, screen_y))

            # Draw trail with fading effect
            for i in range(len(trail_points) - 1):
                alpha = int(255 * (i / len(trail_points)))
                color = tuple(int(c * alpha / 255) for c in Color.TRAIL)
                pygame.draw.line(screen, color, trail_points[i], trail_points[i + 1], 1)

        # Draw body
        screen_x = int(self.position[0] * SCALE + center[0])
        screen_y = int(self.position[1] * SCALE + center[1])
        pygame.draw.circle(screen, self.color, (screen_x, screen_y), self.radius)


class SolarSystem:
    """Container for the solar system simulation."""

    def __init__(self, width: int = 1200, height: int = 900):
        pygame.init()
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Solar System Simulator")
        self.clock = pygame.time.Clock()
        self.bodies: List[CelestialBody] = []
        self.paused = False
        self.time_scale = 1.0  # Speed multiplier

    def add_body(self, body: CelestialBody):
        """Add a celestial body to the simulation."""
        self.bodies.append(body)

    def update(self, dt: float):
        """Update all bodies using gravitational n-body simulation."""
        if self.paused:
            return

        # Compute accelerations for all bodies
        for body in self.bodies:
            body.update_acceleration(self.bodies)

        # Update velocities and positions
        for body in self.bodies:
            body.update_velocity(dt * self.time_scale)
            body.update_position(dt * self.time_scale)

    def draw(self):
        """Render the solar system."""
        self.screen.fill(Color.BACKGROUND)
        center = (self.width // 2, self.height // 2)

        # Draw all bodies
        for body in self.bodies:
            body.draw(self.screen, center)

        # Draw info text
        font = pygame.font.Font(None, 24)
        info_text = f"Time Scale: {self.time_scale:.1f}x | {'PAUSED' if self.paused else 'Running'}"
        text_surface = font.render(info_text, True, (200, 200, 200))
        self.screen.blit(text_surface, (10, 10))

        pygame.display.flip()

    def handle_events(self):
        """Handle user input."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.paused = not self.paused
                elif event.key == pygame.K_UP:
                    self.time_scale *= 1.5
                elif event.key == pygame.K_DOWN:
                    self.time_scale /= 1.5
                elif event.key == pygame.K_r:
                    # Reset time scale
                    self.time_scale = 1.0
                elif event.key == pygame.K_ESCAPE or event.key == pygame.K_q:
                    return False

        return True

    def run(self):
        """Main simulation loop."""
        running = True
        while running:
            running = self.handle_events()
            self.update(DT)
            self.draw()
            self.clock.tick(60)  # 60 FPS

        pygame.quit()


def create_inner_solar_system() -> SolarSystem:
    """Create a simulation of the inner solar system with realistic parameters."""
    sim = SolarSystem()

    # Sun (at origin)
    sun = CelestialBody(
        name="Sun",
        mass=1.989e30,
        position=np.array([0.0, 0.0]),
        velocity=np.array([0.0, 0.0]),
        color=Color.SUN,
        radius=10
    )
    sim.add_body(sun)

    # Mercury
    mercury = CelestialBody(
        name="Mercury",
        mass=3.285e23,
        position=np.array([0.387 * AU, 0.0]),
        velocity=np.array([0.0, 47.4e3]),  # Orbital velocity
        color=Color.MERCURY,
        radius=4
    )
    sim.add_body(mercury)

    # Venus
    venus = CelestialBody(
        name="Venus",
        mass=4.867e24,
        position=np.array([0.723 * AU, 0.0]),
        velocity=np.array([0.0, 35.0e3]),
        color=Color.VENUS,
        radius=6
    )
    sim.add_body(venus)

    # Earth
    earth = CelestialBody(
        name="Earth",
        mass=5.972e24,
        position=np.array([1.0 * AU, 0.0]),
        velocity=np.array([0.0, 29.8e3]),
        color=Color.EARTH,
        radius=6
    )
    sim.add_body(earth)

    # Mars
    mars = CelestialBody(
        name="Mars",
        mass=6.39e23,
        position=np.array([1.524 * AU, 0.0]),
        velocity=np.array([0.0, 24.1e3]),
        color=Color.MARS,
        radius=5
    )
    sim.add_body(mars)

    return sim


if __name__ == "__main__":
    print("Solar System Simulator")
    print("=" * 50)
    print("Controls:")
    print("  SPACE    - Pause/Resume")
    print("  UP       - Speed up time")
    print("  DOWN     - Slow down time")
    print("  R        - Reset time scale")
    print("  ESC/Q    - Quit")
    print("=" * 50)

    # Create and run the simulation
    solar_system = create_inner_solar_system()
    solar_system.run()
