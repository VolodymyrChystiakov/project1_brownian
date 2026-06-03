from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List

import numpy as np

from visualization import save_heatmap


@dataclass
class Snapshot:
    step: int
    counts: np.ndarray
    total_particles: int


class SnapshotManager:
    def __init__(self, output_dir: str, mode: str) -> None:
        self.output_dir = Path(output_dir)
        self.mode = mode
        self.snapshots_dir = self.output_dir / "snapshots" / mode
        self.snapshots_dir.mkdir(parents=True, exist_ok=True)
        self.snapshots: List[Snapshot] = []

    def capture(self, step: int, counts: np.ndarray) -> None:
        snapshot = Snapshot(
            step=step,
            counts=counts.copy(),
            total_particles=int(counts.sum()),
        )
        self.snapshots.append(snapshot)
        save_heatmap(
            counts=snapshot.counts,
            path=self.snapshots_dir / f"snapshot_step_{step:05d}.png",
            title=f"{self.mode}: step {step}, particles={snapshot.total_particles}",
        )

    def count(self) -> int:
        return len(self.snapshots)
