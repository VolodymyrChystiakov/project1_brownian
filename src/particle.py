from dataclasses import dataclass, field
import random


@dataclass
class Particle:
    particle_id: int
    x: int
    y: int
    rng: random.Random = field(repr=False)
