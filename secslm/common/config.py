"""Loads config/config.yaml and the .env file once, and exposes them to the rest of the project."""
import os
from pathlib import Path

import yaml
from dotenv import load_dotenv

# secslm/common/config.py -> parents[2] is the project root folder
PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_FILE = PROJECT_ROOT / "config" / "config.yaml"

_config_cache = None


def load_config(path: Path = CONFIG_FILE) -> dict:
    """Read the YAML config. Cached so every module sees the same values."""
    global _config_cache
    if _config_cache is not None:
        return _config_cache

    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")

    with open(path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    if not isinstance(cfg, dict):
        raise ValueError(f"Config file is empty or invalid: {path}")

    for key in ("project", "paths", "logging", "environment"):
        if key not in cfg:
            raise ValueError(f"Missing required section '{key}' in {path}")

    # Secrets come from .env / environment variables, never from config.yaml
    load_dotenv(PROJECT_ROOT / ".env")

    _config_cache = cfg
    return cfg


def get_path(name: str) -> Path:
    """Return an absolute path for a key under 'paths:' in config.yaml."""
    cfg = load_config()
    if name not in cfg["paths"]:
        raise KeyError(f"Unknown path key '{name}'. Available: {list(cfg['paths'])}")
    return PROJECT_ROOT / cfg["paths"][name]


def get_secret(name: str, required: bool = False) -> str | None:
    """Read a secret (like HF_TOKEN) from the environment."""
    load_config()  # makes sure .env has been loaded
    value = os.environ.get(name)
    if required and not value:
        raise RuntimeError(f"Environment variable {name} is not set. Add it to your .env file.")
    return value