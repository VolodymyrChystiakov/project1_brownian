from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
MAIN = ROOT / "src" / "main.py"

# Small experiment set used to regenerate report artifacts.
COMMANDS = [
    ["--mode", "sequential", "--width", "40", "--height", "40", "--particles", "1000", "--steps", "200", "--snapshot-every", "50"],
    ["--mode", "unsafe", "--width", "20", "--height", "20", "--particles", "800", "--steps", "40", "--workers", "8", "--snapshot-every", "10", "--race-delay", "0.00002"],
    ["--mode", "locked", "--width", "30", "--height", "30", "--particles", "500", "--steps", "50", "--workers", "4", "--snapshot-every", "25"],
    ["--mode", "thread-pool", "--width", "30", "--height", "30", "--particles", "500", "--steps", "50", "--workers", "4", "--snapshot-every", "25"],
    ["--mode", "particle-threads", "--width", "15", "--height", "15", "--particles", "40", "--steps", "8", "--snapshot-every", "4"],
    # Run these checks separately when needed:
    # python src/main.py --mode deadlock-demo
    # python src/main.py --mode deadlock-free-demo
    # python src/main.py --mode benchmark --width 20 --height 20 --particles 150 --steps 15 --workers 4 --snapshot-every 15
]


def main() -> None:
    for command in COMMANDS:
        print("\n=== Running:", sys.executable, MAIN, " ".join(command), "===", flush=True)
        completed = subprocess.run([sys.executable, str(MAIN), *command], cwd=ROOT)
        if completed.returncode != 0:
            raise SystemExit(completed.returncode)


if __name__ == "__main__":
    main()
