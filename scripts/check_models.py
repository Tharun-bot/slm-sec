"""Check that every enabled model is reachable with your token, show its exact revision and size,
and optionally download it.

  python scripts/check_models.py
  python scripts/check_models.py --download
"""
import argparse
import sys

from huggingface_hub import HfApi, hf_hub_download, snapshot_download
from huggingface_hub.utils import GatedRepoError, HfHubHTTPError, RepositoryNotFoundError

from secslm.bench.models import load_models
from secslm.common.config import get_secret
from secslm.common.logging_utils import get_logger

log = get_logger("check_models")
WEIGHT_PATTERNS = ["*.json", "*.safetensors", "*.model", "*.txt", "*.jinja", "tokenizer*"]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--download", action="store_true", help="download the weights into the HF cache")
    args = parser.parse_args()

    token = get_secret("HF_TOKEN")
    api = HfApi(token=token)
    failed = []

    for m in load_models():
        try:
            info = api.model_info(m["hf_id"], revision=m["revision"], files_metadata=True)
            # metadata is public even for gated models: download one small file to prove real access
            hf_hub_download(m["hf_id"], "config.json", revision=info.sha, token=token)
            size_gb = sum((s.size or 0) for s in info.siblings if s.rfilename.endswith(".safetensors")) / 1e9
            log.info("%-22s OK  sha=%s  weights=%.1f GB  gated=%s", m["name"], info.sha, size_gb, info.gated)
            if m["revision"] == "main":
                log.info("%-22s pin it: set revision: %s in config/models.yaml", "", info.sha)
            if args.download:
                path = snapshot_download(m["hf_id"], revision=info.sha, token=token, allow_patterns=WEIGHT_PATTERNS)
                log.info("%-22s downloaded to %s", "", path)
        except GatedRepoError:
            log.error("%-22s GATED: request access at https://huggingface.co/%s (and make sure HF_TOKEN is set)",
                      m["name"], m["hf_id"])
            failed.append(m["name"])
        except (RepositoryNotFoundError, HfHubHTTPError) as e:
            log.error("%-22s FAILED: %s", m["name"], str(e).splitlines()[0])
            failed.append(m["name"])

    if failed:
        log.error("Not available: %s", ", ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
