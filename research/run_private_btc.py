"""Launch the pinned private BTC chord backend on loopback only.

This is an explicitly research-only, noncommercial path. The ordinary
``server.py`` launcher remains unchanged and does not select this backend.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

ACK_VALUE = "research-only-noncommercial"
CHECKPOINT_SHA256 = "e0a12ca6d881f81e01dfb459b4836ec7dac8d8f87b0170a412b5807256b3a1fc"
DEFAULT_CONFIG = ".env.private-btc"


def port_number(value):
    try:
        port = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("port must be an integer from 1 to 65535") from exc
    if not 1 <= port <= 65535:
        raise argparse.ArgumentTypeError("port must be from 1 to 65535")
    return port


def parser():
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--config", default=str(Path(__file__).resolve().parents[1] / DEFAULT_CONFIG),
                        help="private JSON config file (default: %(default)s)")
    result.add_argument("--checkpoint", help="explicit checkpoint path; requires --ack")
    result.add_argument("--ack", help="must equal research-only-noncommercial")
    result.add_argument("--port", type=port_number, default=5017)
    result.add_argument("--check", action="store_true", help="validate configuration and checkpoint, then exit")
    return result


def validated_checkpoint(args):
    if args.checkpoint:
        if args.ack != ACK_VALUE:
            raise ValueError("explicit --checkpoint requires --ack research-only-noncommercial")
        ack, checkpoint_value = args.ack, args.checkpoint
    else:
        if args.ack is not None:
            raise ValueError("--ack is accepted only with --checkpoint")
        try:
            config = json.loads(Path(args.config).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError("private BTC config is unavailable or invalid JSON") from exc
        if not isinstance(config, dict):
            raise ValueError("private BTC config must be a JSON object")
        ack, checkpoint_value = config.get("ack"), config.get("checkpoint")
    if ack != ACK_VALUE:
        raise ValueError("research-only noncommercial acknowledgement required")
    if not isinstance(checkpoint_value, str):
        raise ValueError("checkpoint path is missing")
    checkpoint = Path(checkpoint_value)
    if not checkpoint.is_absolute() or not checkpoint.is_file():
        raise ValueError("checkpoint must be an existing absolute file")
    digest = hashlib.sha256()
    try:
        with checkpoint.open("rb") as handle:
            for block in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(block)
    except OSError as exc:
        raise ValueError("checkpoint cannot be read") from exc
    if digest.hexdigest() != CHECKPOINT_SHA256:
        raise ValueError("checkpoint SHA256 does not match the pinned BTC checkpoint")
    return checkpoint.resolve()


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        checkpoint = validated_checkpoint(args)
    except ValueError as exc:
        parser().error(str(exc))
    if args.check:
        print(f"Private BTC launcher ready (checkpoint verified; loopback port {args.port}).")
        return 0

    # Configure CPU threads before the request subprocess imports PyTorch.
    # The backend library itself preserves a caller's existing thread pool.
    os.environ.update(
        OMP_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
        MUSIC_CHORD_BACKEND="btc",
        MUSIC_PRIVATE_CHORD_ACK=ACK_VALUE,
        MUSIC_BTC_CHECKPOINT=str(checkpoint),
        MUSIC_PRIVATE_CHORD_HYBRID="0",
    )
    # Import only after fail-closed configuration checks; no numerical model
    # dependencies are imported by this launcher itself.
    from server import app
    app.run(host="127.0.0.1", port=args.port, debug=False, threaded=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
