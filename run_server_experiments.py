from __future__ import annotations

import os
import platform
import subprocess
import sys
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parent
MAIN = ROOT / "src" / "main.py"
RESULTS = ROOT / "results"
LOG = RESULTS / "server_run_log.txt"

COMMANDS = [
    ["--mode", "sequential", "--width", "60", "--height", "60", "--particles", "1000", "--steps", "200", "--snapshot-every", "100"],
    ["--mode", "unsafe", "--width", "40", "--height", "40", "--particles", "1000", "--steps", "60", "--workers", "8", "--snapshot-every", "60", "--race-delay", "0.00003"],
    ["--mode", "locked", "--width", "60", "--height", "60", "--particles", "1000", "--steps", "120", "--workers", "16", "--snapshot-every", "120"],
    ["--mode", "thread-pool", "--width", "60", "--height", "60", "--particles", "1000", "--steps", "120", "--workers", "16", "--snapshot-every", "120"],
    ["--mode", "particle-threads", "--width", "50", "--height", "50", "--particles", "300", "--steps", "50", "--snapshot-every", "50"],
    ["--mode", "deadlock-demo"],
    ["--mode", "deadlock-free-demo"],
    ["--mode", "benchmark", "--width", "60", "--height", "60", "--particles", "1000", "--steps", "120", "--workers", "16", "--snapshot-every", "120", "--race-delay", "0.00003"],
]


def run_command(command: list[str], log_file) -> None:
    full_command = [sys.executable, str(MAIN), *command]
    header = "\n=== " + " ".join(full_command) + " ===\n"
    print(header, end="")
    log_file.write(header)
    started = perf_counter()
    completed = subprocess.run(
        full_command,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    elapsed = perf_counter() - started
    print(completed.stdout, end="")
    print(f"[command_elapsed_sec={elapsed:.2f}]\n")
    log_file.write(completed.stdout)
    log_file.write(f"[command_elapsed_sec={elapsed:.2f}]\n")
    if completed.returncode != 0:
        raise SystemExit(completed.returncode)


def main() -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("MPLBACKEND", "Agg")

    with LOG.open("w", encoding="utf-8") as log_file:
        log_file.write("Project 1 server experiment log\n")
        log_file.write(f"Python: {sys.version}\n")
        log_file.write(f"Platform: {platform.platform()}\n")
        log_file.write("Hardware used in report: 2 x Intel Xeon E5-2697A v4, 128 GB RAM\n")
        log_file.write("\n")
        for command in COMMANDS:
            run_command(command, log_file)

    print("Server experiments completed.")
    print(f"Log saved to: {LOG}")
    print(f"Benchmark saved to: {RESULTS / 'benchmark.csv'}")
    print(f"Plots saved to: {RESULTS / 'plots'}")


if __name__ == "__main__":
    main()
