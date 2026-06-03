from __future__ import annotations

import random
from typing import Iterable, List, Tuple

from config import SimulationConfig
from direction import Direction
from grid import CrystalGrid
from particle import Particle


class SimulationBase:

    def __init__(self, config: SimulationConfig) -> None:
        config.validate()
        self.config = config
        self.grid = CrystalGrid(config.width, config.height, config.race_delay)
        self.particles: List[Particle] = []
        self._initialize_particles()
        self.initial_total = self.grid.total_particles()

    @property
    def name(self) -> str:
        return self.__class__.__name__

    def _initialize_particles(self) -> None:
        placement_rng = random.Random(self.config.seed)
        for particle_id in range(self.config.particles):
            x = placement_rng.randrange(self.config.width)
            y = placement_rng.randrange(self.config.height)
            particle_rng = random.Random(self.config.seed + particle_id * 1_000_003)
            particle = Particle(particle_id=particle_id, x=x, y=y, rng=particle_rng)
            self.particles.append(particle)
            self.grid.increment_direct(x, y)

    def _choose_direction(self, particle: Particle) -> Direction:
        r = particle.rng.random()
        cfg = self.config
        if r < cfg.move_up_probability:
            return Direction.UP
        if r < cfg.move_up_probability + cfg.move_down_probability:
            return Direction.DOWN
        if r < cfg.move_up_probability + cfg.move_down_probability + cfg.move_left_probability:
            return Direction.LEFT
        return Direction.RIGHT

    def _next_position(self, particle: Particle) -> Tuple[int, int]:
        direction = self._choose_direction(particle)
        new_x = particle.x + direction.dx
        new_y = particle.y + direction.dy
        if new_x < 0 or new_x >= self.config.width:
            new_x = particle.x
        if new_y < 0 or new_y >= self.config.height:
            new_y = particle.y
        return new_x, new_y

    @staticmethod
    def chunks(items: List[Particle], chunk_count: int) -> Iterable[List[Particle]]:
        if chunk_count <= 1:
            yield items
            return
        chunk_size = max(1, (len(items) + chunk_count - 1) // chunk_count)
        for start in range(0, len(items), chunk_size):
            yield items[start : start + chunk_size]
