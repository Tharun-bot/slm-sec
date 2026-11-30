"""One place to set up logging: console + a log file."""
import logging

from secslm.common.config import PROJECT_ROOT, load_config

_configured = False


def get_logger(name: str) -> logging.Logger:
    global _configured
    if not _configured:
        cfg = load_config()
        level = getattr(logging, cfg["logging"]["level"].upper(), logging.INFO)
        log_file = PROJECT_ROOT / cfg["logging"]["file"]
        log_file.parent.mkdir(parents=True, exist_ok=True)

        fmt = logging.Formatter("%(asctime)s | %(levelname)-7s | %(name)s | %(message)s")

        console = logging.StreamHandler()
        console.setFormatter(fmt)

        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(fmt)

        root = logging.getLogger("secslm")
        root.setLevel(level)
        root.addHandler(console)
        root.addHandler(file_handler)
        root.propagate = False
        _configured = True

    # all our loggers live under "secslm" so they share the handlers above
    if not name.startswith("secslm"):
        name = f"secslm.{name}"
    return logging.getLogger(name)