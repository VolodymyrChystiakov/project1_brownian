from __future__ import annotations

from dataclasses import dataclass
import threading
import time


@dataclass
class DeadlockDemoResult:
    mode: str
    elapsed_ms: float
    detected: bool
    status: str


def run_deadlock_demo(timeout_seconds: float = 3.0) -> DeadlockDemoResult:
    """Run a small deadlock example and stop by timeout."""
    lock_a = threading.Lock()
    lock_b = threading.Lock()

    def worker_one() -> None:
        with lock_a:
            time.sleep(0.2)
            with lock_b:
                pass

    def worker_two() -> None:
        with lock_b:
            time.sleep(0.2)
            with lock_a:
                pass

    start = time.perf_counter()
    thread_one = threading.Thread(target=worker_one, daemon=True)
    thread_two = threading.Thread(target=worker_two, daemon=True)
    thread_one.start()
    thread_two.start()
    deadline = time.perf_counter() + timeout_seconds
    thread_one.join(max(0.0, deadline - time.perf_counter()))
    thread_two.join(max(0.0, deadline - time.perf_counter()))
    elapsed_ms = (time.perf_counter() - start) * 1000
    detected = thread_one.is_alive() or thread_two.is_alive()
    return DeadlockDemoResult(
        mode="deadlock_demo",
        elapsed_ms=elapsed_ms,
        detected=detected,
        status="DEADLOCK_DETECTED" if detected else "NO_DEADLOCK",
    )


def run_deadlock_free_demo(timeout_seconds: float = 3.0) -> DeadlockDemoResult:
    """Run the same example with ordered lock acquisition."""
    lock_a = threading.Lock()
    lock_b = threading.Lock()
    locks = {1: lock_a, 2: lock_b}

    def acquire_ordered(first_id: int, second_id: int) -> None:
        first, second = sorted([first_id, second_id])
        with locks[first]:
            time.sleep(0.2)
            with locks[second]:
                pass

    start = time.perf_counter()
    thread_one = threading.Thread(target=acquire_ordered, args=(1, 2), daemon=True)
    thread_two = threading.Thread(target=acquire_ordered, args=(2, 1), daemon=True)
    thread_one.start()
    thread_two.start()
    deadline = time.perf_counter() + timeout_seconds
    thread_one.join(max(0.0, deadline - time.perf_counter()))
    thread_two.join(max(0.0, deadline - time.perf_counter()))
    elapsed_ms = (time.perf_counter() - start) * 1000
    detected = thread_one.is_alive() or thread_two.is_alive()
    return DeadlockDemoResult(
        mode="deadlock_free_demo",
        elapsed_ms=elapsed_ms,
        detected=detected,
        status="DEADLOCK_DETECTED" if detected else "OK",
    )
