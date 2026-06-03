from dataclasses import dataclass


@dataclass(frozen=True)
class SimulationConfig:
    width: int = 50
    height: int = 50
    particles: int = 1000
    steps: int = 500
    snapshot_every: int = 50
    seed: int = 42
    workers: int = 4
    output_dir: str = "results"
    race_delay: float = 0.00001
    move_up_probability: float = 0.25
    move_down_probability: float = 0.25
    move_left_probability: float = 0.25
    move_right_probability: float = 0.25

    def validate(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError("width and height must be positive")
        if self.particles <= 0:
            raise ValueError("particles must be positive")
        if self.steps <= 0:
            raise ValueError("steps must be positive")
        if self.snapshot_every <= 0:
            raise ValueError("snapshot_every must be positive")
        if self.workers <= 0:
            raise ValueError("workers must be positive")

        total = (
            self.move_up_probability
            + self.move_down_probability
            + self.move_left_probability
            + self.move_right_probability
        )
        if abs(total - 1.0) > 1e-9:
            raise ValueError("movement probabilities must sum to 1.0")
