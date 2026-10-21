"""Generate the same analysis JSON as the web app for a local audio file."""
import argparse
import json
import math
import os
from pathlib import Path
import tempfile
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio", type=Path, help="input audio file")
    parser.add_argument("output", type=Path, help="output JSON file")
    parser.add_argument("--max-duration-seconds", type=float, help="reject longer audio before model inference")
    args = parser.parse_args()
    audio, output = args.audio.resolve(), args.output.resolve()
    if not audio.is_file():
        parser.error(f"Audio file does not exist: {audio}")
    if audio == output:
        parser.error("Output must be different from the input audio file")

    from analyzer import analyze, AudioValidationError, AudioTooShortError
    if args.max_duration_seconds is not None and (not math.isfinite(args.max_duration_seconds) or args.max_duration_seconds <= 0):
        parser.error("Maximum duration must be positive and finite")
    try:
        result = (analyze(str(audio)) if args.max_duration_seconds is None else
                  analyze(str(audio), max_duration_s=args.max_duration_seconds))
    except AudioValidationError as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(4 if isinstance(exc, AudioTooShortError) else 3) from exc
    result["file"] = audio.name
    output.parent.mkdir(parents=True, exist_ok=True)
    # Replace only after a complete write, preserving existing output on failure.
    tmp = tempfile.NamedTemporaryFile(mode="w", dir=output.parent, delete=False)
    try:
        with tmp:
            json.dump(result, tmp, indent=2, allow_nan=False)
        os.replace(tmp.name, output)
    finally:
        if os.path.exists(tmp.name):
            os.unlink(tmp.name)
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
