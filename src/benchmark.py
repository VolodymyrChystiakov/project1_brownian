from __future__ import annotations

import csv
from dataclasses import asdict
from pathlib import Path
from typing import Iterable, List

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from config import SimulationConfig
from result import SimulationResult
from simulation_locked import LockedSimulation
from simulation_particle_threads import ParticleThreadSimulation
from simulation_sequential import SequentialSimulation
from simulation_thread_pool import ThreadPoolSimulation
from simulation_unsafe import UnsafeSimulation
from visualization import save_line_plot


def save_results_csv(results: Iterable[SimulationResult], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [asdict(result) | {"particles_lost": result.particles_lost} for result in results]
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _label(result: SimulationResult) -> str:
    return f"{result.mode}\nw={result.workers}"


def _save_mode_time_plot(results: list[SimulationResult], output_dir: Path) -> None:
    representative: list[SimulationResult] = []
    for mode in ["sequential", "unsafe", "locked", "thread_pool", "particle_threads"]:
        mode_results = [r for r in results if r.mode == mode]
        if not mode_results:
            continue
        if mode in {"locked", "thread_pool"}:
            representative.append(sorted(mode_results, key=lambda r: (-r.workers, r.elapsed_ms))[0])
        else:
            representative.append(mode_results[0])

    if not representative:
        return

    path = output_dir / "plots" / "execution_time_by_mode.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(9, 5.5))
    plt.bar([_label(r) for r in representative], [r.elapsed_ms for r in representative])
    plt.title("Execution time by simulation mode")
    plt.xlabel("Mode")
    plt.ylabel("Elapsed time, ms")
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(path, dpi=140)
    plt.close()


def _save_correctness_plot(results: list[SimulationResult], output_dir: Path) -> None:
    path = output_dir / "plots" / "particles_lost_by_mode.png"
    path.parent.mkdir(parents=True, exist_ok=True)

    plot_results: list[SimulationResult] = []
    for mode in ["sequential", "unsafe", "locked", "thread_pool", "particle_threads"]:
        mode_results = [r for r in results if r.mode == mode]
        if not mode_results:
            continue
        if mode in {"locked", "thread_pool"}:
            plot_results.append(sorted(mode_results, key=lambda r: (-r.workers, r.elapsed_ms))[0])
        else:
            plot_results.append(mode_results[0])

    plt.figure(figsize=(9, 5.5))
    plt.bar([_label(r) for r in plot_results], [r.particles_lost for r in plot_results])
    plt.title("Particle conservation check")
    plt.xlabel("Mode")
    plt.ylabel("Particles lost")
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(path, dpi=140)
    plt.close()


def _save_scaling_plot(results: list[SimulationResult], output_dir: Path) -> None:
    path = output_dir / "plots" / "safe_modes_time_by_workers.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(8, 5.5))

    for mode in ["locked", "thread_pool"]:
        mode_results = sorted([r for r in results if r.mode == mode], key=lambda r: r.workers)
        if mode_results:
            plt.plot(
                [r.workers for r in mode_results],
                [r.elapsed_ms for r in mode_results],
                marker="o",
                label=mode,
            )

    plt.title("Safe simulation modes: execution time by workers")
    plt.xlabel("Workers")
    plt.ylabel("Elapsed time, ms")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(path, dpi=140)
    plt.close()


def _save_speedup_plot(results: list[SimulationResult], output_dir: Path) -> None:
    baseline = next((r for r in results if r.mode == "sequential"), None)
    if baseline is None or baseline.elapsed_ms <= 0:
        return

    path = output_dir / "plots" / "safe_modes_speedup_by_workers.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(8, 5.5))

    for mode in ["locked", "thread_pool"]:
        mode_results = sorted([r for r in results if r.mode == mode], key=lambda r: r.workers)
        if mode_results:
            plt.plot(
                [r.workers for r in mode_results],
                [baseline.elapsed_ms / r.elapsed_ms for r in mode_results],
                marker="o",
                label=mode,
            )

    plt.axhline(1.0, linestyle="--", linewidth=1)
    plt.title("Safe simulation modes: speedup relative to sequential")
    plt.xlabel("Workers")
    plt.ylabel("Speedup")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(path, dpi=140)
    plt.close()


def save_benchmark_plots(results: list[SimulationResult], output_dir: Path) -> None:
    _save_mode_time_plot(results, output_dir)
    _save_correctness_plot(results, output_dir)
    _save_scaling_plot(results, output_dir)
    _save_speedup_plot(results, output_dir)

    thread_pool_results = [r for r in results if r.mode == "thread_pool"]
    if thread_pool_results:
        thread_pool_results = sorted(thread_pool_results, key=lambda r: r.workers)
        save_line_plot(
            x_values=[r.workers for r in thread_pool_results],
            y_values=[r.elapsed_ms for r in thread_pool_results],
            path=output_dir / "plots" / "thread_pool_time_by_workers.png",
            title="Thread pool execution time by workers",
            x_label="Workers",
            y_label="Elapsed time, ms",
        )

    locked_results = [r for r in results if r.mode == "locked"]
    if locked_results:
        locked_results = sorted(locked_results, key=lambda r: r.workers)
        save_line_plot(
            x_values=[r.workers for r in locked_results],
            y_values=[r.elapsed_ms for r in locked_results],
            path=output_dir / "plots" / "locked_time_by_workers.png",
            title="Locked simulation execution time by workers",
            x_label="Workers",
            y_label="Elapsed time, ms",
        )


def run_benchmark(config: SimulationConfig) -> List[SimulationResult]:
    results: List[SimulationResult] = []
    output_dir = Path(config.output_dir)

    bench_base = SimulationConfig(
        width=config.width,
        height=config.height,
        particles=config.particles,
        steps=config.steps,
        snapshot_every=max(config.steps, 1),
        seed=config.seed,
        workers=config.workers,
        output_dir=config.output_dir,
        race_delay=config.race_delay,
    )

    results.append(SequentialSimulation(bench_base).run())

    for workers in [1, 2, 4, 8, 16]:
        if workers > max(config.workers, 8) and config.workers < 16:
            continue
        worker_cfg = SimulationConfig(
            width=config.width,
            height=config.height,
            particles=config.particles,
            steps=config.steps,
            snapshot_every=max(config.steps, 1),
            seed=config.seed,
            workers=workers,
            output_dir=config.output_dir,
            race_delay=config.race_delay,
        )
        results.append(LockedSimulation(worker_cfg).run())
        results.append(ThreadPoolSimulation(worker_cfg).run())

    unsafe_cfg = SimulationConfig(
        width=config.width,
        height=config.height,
        particles=config.particles,
        steps=min(config.steps, 120),
        snapshot_every=max(min(config.steps, 120), 1),
        seed=config.seed,
        workers=max(config.workers, 4),
        output_dir=config.output_dir,
        race_delay=max(config.race_delay, 0.00001),
    )
    results.append(UnsafeSimulation(unsafe_cfg).run())

    particle_thread_cfg = SimulationConfig(
        width=config.width,
        height=config.height,
        particles=min(config.particles, 600),
        steps=min(config.steps, 80),
        snapshot_every=max(min(config.steps, 80), 1),
        seed=config.seed,
        workers=min(config.particles, 600),
        output_dir=config.output_dir,
        race_delay=config.race_delay,
    )
    results.append(ParticleThreadSimulation(particle_thread_cfg).run())

    csv_path = output_dir / "benchmark.csv"
    save_results_csv(results, csv_path)
    save_benchmark_plots(results, output_dir)
    return results
