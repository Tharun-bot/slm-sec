"""Checks that this machine is ready for the project. Run: python scripts/check_env.py"""
import importlib.metadata
import shutil
import subprocess
import sys

import requests

from secslm.common.config import PROJECT_ROOT, get_secret, load_config
from secslm.common.logging_utils import get_logger
from secslm.common.paths import ensure_dirs

log = get_logger("check_env")

results = []  # (check name, status, detail) where status is PASS / WARN / FAIL


def record(name: str, status: str, detail: str) -> None:
    results.append((name, status, detail))


def check_python(min_version: str) -> None:
    need = tuple(int(x) for x in min_version.split("."))
    have = sys.version_info[: len(need)]
    current = ".".join(str(x) for x in sys.version_info[:3])
    if have >= need:
        record("Python", "PASS", current)
    else:
        record("Python", "FAIL", f"{current} (need >= {min_version})")


def check_packages() -> None:
    req_file = PROJECT_ROOT / "requirements.txt"
    for line in req_file.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        pkg = line.split("==")[0].split(">=")[0].strip()
        try:
            version = importlib.metadata.version(pkg)
            record(f"pkg:{pkg}", "PASS", version)
        except importlib.metadata.PackageNotFoundError:
            record(f"pkg:{pkg}", "FAIL", "not installed (pip install -r requirements.txt)")


def check_disk(min_free_gb: int) -> None:
    usage = shutil.disk_usage(PROJECT_ROOT)
    free_gb = usage.free / (1024**3)
    status = "PASS" if free_gb >= min_free_gb else "WARN"
    record("Disk free", status, f"{free_gb:.1f} GB (want >= {min_free_gb} GB)")


def check_tools(required: list, optional: list) -> None:
    for tool in required:
        path = shutil.which(tool)
        record(f"tool:{tool}", "PASS" if path else "FAIL", path or "not found on PATH")
    for tool in optional:
        path = shutil.which(tool)
        record(f"tool:{tool}", "PASS" if path else "WARN", path or "not found (needed in a later slice)")


def check_gpu() -> None:
    if not shutil.which("nvidia-smi"):
        record("GPU", "WARN", "no nvidia-smi. Fine for slices 0-4; slices 5-6 need a GPU")
        return
    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
            capture_output=True, text=True, timeout=20, check=True,
        ).stdout.strip()
        for i, row in enumerate(out.splitlines()):
            record(f"GPU {i}", "PASS", row.strip())
    except (subprocess.SubprocessError, OSError) as e:
        record("GPU", "WARN", f"nvidia-smi failed: {e}")


def check_hf_token() -> None:
    token = get_secret("HF_TOKEN")
    if not token:
        record("HF token", "WARN", "HF_TOKEN not set in .env (needed from slice 5 for gated models)")
        return
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=15,
        )
        if r.status_code == 200:
            record("HF token", "PASS", f"valid, user = {r.json().get('name')}")
        else:
            record("HF token", "FAIL", f"Hugging Face rejected the token (HTTP {r.status_code})")
    except requests.RequestException as e:
        record("HF token", "WARN", f"could not reach huggingface.co: {e}")


def main() -> int:
    cfg = load_config()
    env = cfg["environment"]

    created = ensure_dirs()
    log.info("Project root: %s (%d working folders ready)", PROJECT_ROOT, len(created))

    check_python(env["min_python"])
    check_packages()
    check_disk(env["min_free_disk_gb"])
    check_tools(env["required_tools"], env["optional_tools"])
    check_gpu()
    check_hf_token()

    print()
    print(f"{'CHECK':<20} {'STATUS':<6} DETAIL")
    print("-" * 80)
    for name, status, detail in results:
        print(f"{name:<20} {status:<6} {detail}")
    print("-" * 80)

    fails = sum(1 for _, s, _ in results if s == "FAIL")
    warns = sum(1 for _, s, _ in results if s == "WARN")
    print(f"{fails} failed, {warns} warnings")
    log.info("Environment check finished: %d failed, %d warnings", fails, warns)

    # non-zero exit code lets CI or other scripts stop when the machine is not ready
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())