from __future__ import annotations

import threading
import time
from typing import List

from config import SimulationConfig
from particle import Particle
from result import SimulationResult
from simulation_base import SimulationBase
from snapshots import SnapshotManager


class UnsafeSimulation(SimulationBase):
    """Unsafe threaded mode for demonstrating race condition."""

    def _move_chunk(self, chunk: List[Particle]) -> None:
        for particle in chunk:
            old_x, old_y = particle.x, particle.y
            new_x, new_y = self._next_position(particle)
            self.grid.move_unsafe(old_x, old_y, new_x, new_y)
            particle.x, particle.y = new_x, new_y

    def run(self) -> SimulationResult:
        start = time.perf_counter()
        snapshots = SnapshotManager(self.config.output_dir, "unsafe")
        snapshots.capture(0, self.grid.copy_counts())

        chunks = list(self.chunks(self.particles, self.config.workers))
        for step in range(1, self.config.steps + 1):
            threads = [threading.Thread(target=self._move_chunk, args=(chunk,)) for chunk in chunks]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join()

            if step % self.config.snapshot_every == 0 or step == self.config.steps:
                snapshots.capture(step, self.grid.copy_counts())

        elapsed_ms = (time.perf_counter() - start) * 1000
        final_total = self.grid.total_particles()
        status = "RACE_CONDITION_DETECTED" if final_total != self.initial_total else "NO_MISMATCH_OBSERVED"
        return SimulationResult(
            mode="unsafe",
            width=self.config.width,
            height=self.config.height,
            particles=self.config.particles,
            steps=self.config.steps,
            workers=self.config.workers,
            elapsed_ms=elapsed_ms,
            initial_total=self.initial_total,
            final_total=final_total,
            snapshots=snapshots.count(),
            status=status,
        )
