"""Prepare or verify the exact model assets in model_assets.json; no inference."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parent
ASSETS = json.loads((ROOT / "model_assets.json").read_text())


def verify_file(path, expected):
    if not path.is_file():
        raise FileNotFoundError(f"Missing model asset {path.name}; run python model_assets.py --download")
    with path.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    if actual != expected:
        raise ValueError(f"Model asset checksum mismatch: {path.name}; remove the changed file and prepare it again")
    return path


def checkpoint(name, download=False):
    asset = ASSETS[name]
    path = ROOT / asset["path"]
    if download and not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            try:
                with urlopen(asset["url"], timeout=60) as response:
                    shutil.copyfileobj(response, stream)
                stream.close()
                verify_file(temporary, asset["sha256"])
                os.replace(temporary, path)
            finally:
                temporary.unlink(missing_ok=True)
    return verify_file(path, asset["sha256"])


def clap_snapshot(download=False):
    from huggingface_hub import hf_hub_download

    asset = ASSETS["clap"]
    for filename, digest in asset["files"].items():
        path = Path(hf_hub_download(asset["repo_id"], filename, revision=asset["revision"],
                                    local_files_only=not download))
        verify_file(path, digest)
    return path.parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true", help="Fetch missing pinned assets; otherwise verify offline")
    args = parser.parse_args()
    for name in ("beats", "efficientat", "consonance", "beat_this"):
        checkpoint(name, download=args.download)
        print(f"{name}: verified {ASSETS[name]['sha256']}")
    clap_snapshot(download=args.download)
    print(f"clap: verified {ASSETS['clap']['revision']} ({len(ASSETS['clap']['files'])} files)")


if __name__ == "__main__":
    main()
