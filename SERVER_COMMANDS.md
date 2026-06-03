# Linux server commands

Recommended test platform used for the report:

- CPU: 2 x Intel Xeon E5-2697A v4
- RAM: 128 GB
- OS: Linux

## Setup

```bash
cd ~/brownian_motion_parallel_simulation
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
export MPLBACKEND=Agg
```

## Run server experiment set

```bash
python run_server_experiments.py
```

Generated files:

```text
results/benchmark.csv
results/server_run_log.txt
results/plots/execution_time_by_mode.png
results/plots/particles_lost_by_mode.png
results/plots/safe_modes_time_by_workers.png
results/plots/safe_modes_speedup_by_workers.png
results/plots/thread_pool_time_by_workers.png
results/plots/locked_time_by_workers.png
results/snapshots/
```

## Individual checks

```bash
python src/main.py --mode sequential --width 60 --height 60 --particles 1000 --steps 200 --snapshot-every 100
python src/main.py --mode unsafe --width 40 --height 40 --particles 1000 --steps 60 --workers 8 --snapshot-every 60 --race-delay 0.00003
python src/main.py --mode locked --width 60 --height 60 --particles 1000 --steps 120 --workers 16 --snapshot-every 120
python src/main.py --mode thread-pool --width 60 --height 60 --particles 1000 --steps 120 --workers 16 --snapshot-every 120
python src/main.py --mode particle-threads --width 50 --height 50 --particles 300 --steps 50 --snapshot-every 50
python src/main.py --mode deadlock-demo
python src/main.py --mode deadlock-free-demo
python src/main.py --mode benchmark --width 60 --height 60 --particles 1000 --steps 120 --workers 16 --snapshot-every 120 --race-delay 0.00003
```
