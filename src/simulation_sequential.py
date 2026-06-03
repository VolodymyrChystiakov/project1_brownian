from __future__ import annotations

import time

from config import SimulationConfig
from result import SimulationResult
from simulation_base import SimulationBase
from snapshots import SnapshotManager


class SequentialSimulation(SimulationBase):
    def run(self) -> SimulationResult:
        start = time.perf_counter()
        snapshots = SnapshotManager(self.config.output_dir, "sequential")
        snapshots.capture(0, self.grid.copy_counts())

        for step in range(1, self.config.steps + 1):
            for particle in self.particles:
                old_x, old_y = particle.x, particle.y
                new_x, new_y = self._next_position(particle)
                if (old_x, old_y) != (new_x, new_y):
                    self.grid.decrement_direct(old_x, old_y)
                    self.grid.increment_direct(new_x, new_y)
                    particle.x, particle.y = new_x, new_y

            if step % self.config.snapshot_every == 0 or step == self.config.steps:
                snapshots.capture(step, self.grid.copy_counts())

        elapsed_ms = (time.perf_counter() - start) * 1000
        final_total = self.grid.total_particles()
        status = "OK" if final_total == self.initial_total else "PARTICLE_COUNT_MISMATCH"
        return SimulationResult(
            mode="sequential",
            width=self.config.width,
            height=self.config.height,
            particles=self.config.particles,
            steps=self.config.steps,
            workers=1,
            elapsed_ms=elapsed_ms,
            initial_total=self.initial_total,
            final_total=final_total,
            snapshots=snapshots.count(),
            status=status,
        )
