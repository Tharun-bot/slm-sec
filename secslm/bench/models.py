"""Reads config/models.yaml."""
import yaml

from secslm.common.config import PROJECT_ROOT

MODELS_FILE = PROJECT_ROOT / "config" / "models.yaml"


def load_models(only_enabled: bool = True) -> list[dict]:
    with open(MODELS_FILE, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    defaults = data.get("defaults", {})
    models = []
    for m in data["models"]:
        for key in ("name", "hf_id", "revision", "params_b", "license"):
            if key not in m:
                raise ValueError(f"model entry {m.get('name', '?')} is missing '{key}'")
        merged = {**defaults, **m}          # per-model values override the defaults
        if only_enabled and not merged.get("enabled", True):
            continue
        models.append(merged)
    return models


def get_model(name: str) -> dict:
    for m in load_models(only_enabled=False):
        if m["name"] == name:
            return m
    raise KeyError(f"No model named '{name}' in {MODELS_FILE}")
