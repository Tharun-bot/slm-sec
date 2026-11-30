"""Creates the project's working folders so no script has to worry about it."""
from pathlib import Path

from secslm.common.config import get_path, load_config


def ensure_dirs() -> list[Path]:
    """Create every folder listed under 'paths:' in config.yaml. Safe to call many times."""
    cfg = load_config()
    created = []
    for key in cfg["paths"]:
        p = get_path(key)
        p.mkdir(parents=True, exist_ok=True)
        created.append(p)
    return created