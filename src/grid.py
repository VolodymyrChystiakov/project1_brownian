from __future__ import annotations

import threading
import time
from typing import List

import numpy as np


class CrystalGrid:
    """2D grid with particle counters and per-cell locks."""

    def __init__(self, width: int, height: int, race_delay: float = 0.0) -> None:
        self.width = width
        self.height = height
        self.race_delay = race_delay
        self._counts: List[List[int]] = [[0 for _ in range(width)] for _ in range(height)]
        self._locks: List[List[threading.RLock]] = [
            [threading.RLock() for _ in range(width)] for _ in range(height)
        ]

    def cell_id(self, x: int, y: int) -> int:
        return y * self.width + x

    def lock_for(self, x: int, y: int) -> threading.RLock:
        return self._locks[y][x]

    def increment_direct(self, x: int, y: int) -> None:
        self._counts[y][x] += 1

    def decrement_direct(self, x: int, y: int) -> None:
        self._counts[y][x] -= 1

    def add_unsafe(self, x: int, y: int, delta: int) -> None:
        value = self._counts[y][x]
        if self.race_delay > 0:
            time.sleep(self.race_delay)
        else:
            time.sleep(0)
        self._counts[y][x] = value + delta

    def move_unsafe(self, old_x: int, old_y: int, new_x: int, new_y: int) -> None:
        if old_x == new_x and old_y == new_y:
            return
        self.add_unsafe(old_x, old_y, -1)
        self.add_unsafe(new_x, new_y, 1)

    def move_locked_ordered(self, old_x: int, old_y: int, new_x: int, new_y: int) -> None:
        if old_x == new_x and old_y == new_y:
            return

        first = (old_x, old_y)
        second = (new_x, new_y)
        if self.cell_id(*second) < self.cell_id(*first):
            first, second = second, first

        first_lock = self.lock_for(*first)
        second_lock = self.lock_for(*second)
        with first_lock:
            with second_lock:
                self._counts[old_y][old_x] -= 1
                self._counts[new_y][new_x] += 1

    def total_particles(self) -> int:
        return sum(sum(row) for row in self._counts)

    def copy_counts(self) -> np.ndarray:
        return np.array(self._counts, dtype=np.int64)

    def copy_counts_locked(self) -> np.ndarray:
        acquired = []
        try:
            for y in range(self.height):
                for x in range(self.width):
                    lock = self.lock_for(x, y)
                    lock.acquire()
                    acquired.append(lock)
            return self.copy_counts()
        finally:
            for lock in reversed(acquired):
                lock.release()
