# secslm

Security-specialized small language model for source code vulnerability detection,
CWE classification, line localization and remediation.

## Setup
    python3 -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    pip install -e .
    cp .env.example .env             # then fill in tokens

## Check your machine
    python scripts/check_env.py
## GPU runs (benchmark, training): test conditions
Laptop GPUs throttle hard on the default power profile (measured: 8.6x slower, identical outputs).
Before any timed GPU run: plug in AC power and run `powerprofilesctl set performance`.
Log conditions during the run:
    nvidia-smi --query-gpu=timestamp,temperature.gpu,clocks.sm,power.draw,utilization.gpu,pstate --format=csv -l 10 > logs/gpu_<run>.csv &
