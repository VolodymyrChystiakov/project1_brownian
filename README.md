# Brownian motion parallel simulation

Навчальний проєкт №1 з дисципліни **«Методи і технології паралельного програмування»**.

Проєкт моделює броунівський рух частинок домішки у двовимірному кристалі та демонструє типові проблеми багатопоточності: `race condition`, `deadlock`, неконсистентні оновлення спільного стану та погане масштабування моделі `1 atom = 1 thread`.

## Реалізовані можливості

- 2D-кристал `width x height`.
- Випадковий рух частинок у 4 напрямки.
- Відбиття від меж кристалу.
- PNG heatmap snapshots стану кристалу.
- Перевірка збереження загальної кількості частинок.
- Режим `unsafe` для демонстрації race condition.
- Режими `locked` і `thread-pool` для усунення race condition.
- Режим `deadlock-demo`.
- Режим `deadlock-free-demo` з глобальним порядком захоплення блокувань.
- Режим `particle-threads` для демонстрації підходу `1 атом = 1 потік`.
- Режим `thread-pool` з chunking як рішення проблеми масштабування.
- Benchmark CSV і графіки продуктивності.

## Структура

```text
brownian_motion_parallel_simulation/
├── src/
│   ├── main.py
│   ├── config.py
│   ├── grid.py
│   ├── particle.py
│   ├── simulation_sequential.py
│   ├── simulation_unsafe.py
│   ├── simulation_locked.py
│   ├── simulation_thread_pool.py
│   ├── simulation_particle_threads.py
│   ├── deadlock_demo.py
│   ├── benchmark.py
│   ├── snapshots.py
│   └── visualization.py
├── results/
│   ├── benchmark.csv
│   ├── server_run_log.txt
│   ├── plots/
│   └── snapshots/
├── report/
│   └── Project1_Report.docx
├── run_experiments.py
├── run_server_experiments.py
├── SERVER_COMMANDS.md
├── requirements.txt
└── README.md
```

## Installation

### Windows

```bat
py -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
export MPLBACKEND=Agg
```

## Basic commands

```bash
python src/main.py --mode sequential --width 50 --height 50 --particles 1000 --steps 500 --snapshot-every 100
python src/main.py --mode unsafe --width 50 --height 50 --particles 1000 --steps 500 --workers 4 --snapshot-every 500
python src/main.py --mode locked --width 50 --height 50 --particles 1000 --steps 500 --workers 4 --snapshot-every 500
python src/main.py --mode thread-pool --width 50 --height 50 --particles 1000 --steps 500 --workers 4 --snapshot-every 500
python src/main.py --mode particle-threads --width 30 --height 30 --particles 300 --steps 50 --snapshot-every 50
python src/main.py --mode deadlock-demo
python src/main.py --mode deadlock-free-demo
```

## Benchmark

Small local benchmark:

```bash
python src/main.py --mode benchmark --width 50 --height 50 --particles 1000 --steps 300 --workers 8 --snapshot-every 300
```

Full server benchmark used for the report:

```bash
python run_server_experiments.py
```

The server benchmark writes:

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

## Test platform used in the report

The final report is written for a Linux server run:

```text
CPU: 2 x Intel Xeon E5-2697A v4
RAM: 128 GB
OS: Linux
```

Python threading in CPython is affected by GIL, so the main goal of the benchmark is not ideal CPU speedup. The benchmark is used to compare synchronization overhead, correctness, particle conservation, and scalability of the `thread-pool + chunking` approach against the naive `1 atom = 1 thread` model.

## Expected results

- `sequential`, `locked`, `thread-pool`, `particle-threads`: particle count is conserved.
- `unsafe`: race condition is detected by a mismatch between initial and final particle count.
- `deadlock-demo`: deadlock is detected by timeout.
- `deadlock-free-demo`: finishes successfully using ordered lock acquisition.
