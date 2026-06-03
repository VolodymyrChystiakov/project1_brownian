@echo off
REM Quick commands for Windows. Run this file from the project root.

if not exist .venv (
    py -m venv .venv
)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo.
echo === Sequential ===
python src/main.py --mode sequential --width 50 --height 50 --particles 1000 --steps 500 --snapshot-every 100

echo.
echo === Unsafe race condition demo ===
python src/main.py --mode unsafe --width 20 --height 20 --particles 800 --steps 40 --workers 8 --snapshot-every 10 --race-delay 0.00002

echo.
echo === Locked safe mode ===
python src/main.py --mode locked --width 30 --height 30 --particles 500 --steps 50 --workers 4 --snapshot-every 25

echo.
echo === Thread pool chunking ===
python src/main.py --mode thread-pool --width 30 --height 30 --particles 500 --steps 50 --workers 4 --snapshot-every 25

echo.
echo === Deadlock demo ===
python src/main.py --mode deadlock-demo

echo.
echo === Deadlock-free demo ===
python src/main.py --mode deadlock-free-demo

echo.
echo === Benchmark ===
python src/main.py --mode benchmark --width 20 --height 20 --particles 150 --steps 15 --workers 4 --snapshot-every 15
