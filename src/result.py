from dataclasses import dataclass


@dataclass
class SimulationResult:
    mode: str
    width: int
    height: int
    particles: int
    steps: int
    workers: int
    elapsed_ms: float
    initial_total: int
    final_total: int
    snapshots: int
    status: str

    @property
    def particles_lost(self) -> int:
        return self.initial_total - self.final_total
