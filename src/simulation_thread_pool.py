from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import time
from typing import List

from config import SimulationConfig
from particle import Particle
from result import SimulationResult
from simulation_base import SimulationBase
from snapshots import SnapshotManager


class ThreadPoolSimulation(SimulationBase):
    """Thread pool implementation with particle chunking."""

    def _move_chunk(self, chunk: List[Particle]) -> None:
        for particle in chunk:
            old_x, old_y = particle.x, particle.y
            new_x, new_y = self._next_position(particle)
            self.grid.move_locked_ordered(old_x, old_y, new_x, new_y)
            particle.x, particle.y = new_x, new_y

    def run(self) -> SimulationResult:
        start = time.perf_counter()
        snapshots = SnapshotManager(self.config.output_dir, "thread_pool")
        snapshots.capture(0, self.grid.copy_counts_locked())
        chunks = list(self.chunks(self.particles, self.config.workers))

        with ThreadPoolExecutor(max_workers=self.config.workers) as executor:
            for step in range(1, self.config.steps + 1):
                futures = [executor.submit(self._move_chunk, chunk) for chunk in chunks]
                for future in futures:
                    future.result()

                if step % self.config.snapshot_every == 0 or step == self.config.steps:
                    snapshots.capture(step, self.grid.copy_counts_locked())

        elapsed_ms = (time.perf_counter() - start) * 1000
        final_total = self.grid.total_particles()
        status = "OK" if final_total == self.initial_total else "PARTICLE_COUNT_MISMATCH"
        return SimulationResult(
            mode="thread_pool",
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
