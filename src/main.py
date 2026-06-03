from __future__ import annotations

import argparse
from pathlib import Path

from benchmark import run_benchmark
from config import SimulationConfig
from deadlock_demo import run_deadlock_demo, run_deadlock_free_demo
from result import SimulationResult
from simulation_locked import LockedSimulation
from simulation_particle_threads import ParticleThreadSimulation
from simulation_sequential import SequentialSimulation
from simulation_thread_pool import ThreadPoolSimulation
from simulation_unsafe import UnsafeSimulation


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Parallel Brownian motion simulation in a 2D crystal grid."
    )
    parser.add_argument(
        "--mode",
        choices=[
            "sequential",
            "unsafe",
            "locked",
            "thread-pool",
            "particle-threads",
            "deadlock-demo",
            "deadlock-free-demo",
            "benchmark",
        ],
        default="sequential",
    )
    parser.add_argument("--width", type=int, default=50)
    parser.add_argument("--height", type=int, default=50)
    parser.add_argument("--particles", type=int, default=1000)
    parser.add_argument("--steps", type=int, default=500)
    parser.add_argument("--snapshot-every", type=int, default=50)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--output-dir", default="results")
    parser.add_argument(
        "--race-delay",
        "--artificial-delay",
        dest="race_delay",
        type=float,
        default=0.00001,
        help="Delay used by unsafe mode to make race condition easier to observe.",
    )
    return parser


def make_config(args: argparse.Namespace) -> SimulationConfig:
    return SimulationConfig(
        width=args.width,
        height=args.height,
        particles=args.particles,
        steps=args.steps,
        snapshot_every=args.snapshot_every,
        seed=args.seed,
        workers=args.workers,
        output_dir=args.output_dir,
        race_delay=args.race_delay,
    )


def print_result(result: SimulationResult) -> None:
    print(f"Mode: {result.mode}")
    print(f"Grid: {result.width}x{result.height}")
    print(f"Particles: {result.particles}")
    print(f"Steps: {result.steps}")
    print(f"Workers: {result.workers}")
    print(f"Initial particles: {result.initial_total}")
    print(f"Final particles: {result.final_total}")
    print(f"Particles lost: {result.particles_lost}")
    print(f"Snapshots saved: {result.snapshots}")
    print(f"Elapsed time: {result.elapsed_ms:.2f} ms")
    print(f"Status: {result.status}")


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    Path(args.output_dir).mkdir(parents=True, exist_ok=True)

    if args.mode == "deadlock-demo":
        result = run_deadlock_demo()
        print(f"Mode: {result.mode}")
        print(f"Elapsed time: {result.elapsed_ms:.2f} ms")
        print(f"Status: {result.status}")
        return

    if args.mode == "deadlock-free-demo":
        result = run_deadlock_free_demo()
        print(f"Mode: {result.mode}")
        print(f"Elapsed time: {result.elapsed_ms:.2f} ms")
        print(f"Status: {result.status}")
        return

    config = make_config(args)

    if args.mode == "sequential":
        result = SequentialSimulation(config).run()
        print_result(result)
    elif args.mode == "unsafe":
        result = UnsafeSimulation(config).run()
        print_result(result)
    elif args.mode == "locked":
        result = LockedSimulation(config).run()
        print_result(result)
    elif args.mode == "thread-pool":
        result = ThreadPoolSimulation(config).run()
        print_result(result)
    elif args.mode == "particle-threads":
        result = ParticleThreadSimulation(config).run()
        print_result(result)
    elif args.mode == "benchmark":
        results = run_benchmark(config)
        print("Benchmark completed.")
        print(f"Results saved to: {Path(config.output_dir) / 'benchmark.csv'}")
        for result in results:
            print(
                f"{result.mode:18} workers={result.workers:<4} "
                f"time={result.elapsed_ms:10.2f} ms status={result.status} "
                f"final={result.final_total}"
            )


if __name__ == "__main__":
    main()
