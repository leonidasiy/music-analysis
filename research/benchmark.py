"""Benchmark the real upload workflow locally; never invokes Modal or uploads audio remotely."""
import argparse
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
import math
import os
from pathlib import Path

import sys
import platform
import re
import tempfile
from time import monotonic
import wave

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np


def validate_expected(expected):
    if not isinstance(expected, dict) or not expected or set(expected) - {"tempo_bpm", "keys", "chord", "instruments"}:
        raise ValueError("Expected annotations must use tempo_bpm, keys, chord, or instruments")
    if "tempo_bpm" in expected:
        value = expected["tempo_bpm"]
        if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
            raise ValueError("Expected tempo must be positive and finite")
    for key in ("keys", "instruments"):
        if key in expected and (not isinstance(expected[key], list)
                or any(not isinstance(name, str) or not name.strip() for name in expected[key])
                or (key == "keys" and not expected[key])):
            raise ValueError(f"{key} must be a list of labels; keys cannot be empty")
    if "chord" in expected and (not isinstance(expected["chord"], str) or not expected["chord"].strip()):
        raise ValueError("Expected chord must be a label")


def _chord_notation(label):
    # Historical synthetic fixtures use compact major/minor labels.
    return re.sub(r'^([A-G](?:#|b)?)(maj|min)$', r'\1:\2', label)


def score_report(report, expected):
    """Report smoke diagnostics; real-music chord agreement uses evaluate_chords.py."""
    validate_expected(expected)
    scores = {}
    if "tempo_bpm" in expected:
        target = expected["tempo_bpm"]
        actual = report["tempo_bpm"]
        scores["tempo_estimate_available"] = actual is not None
        scores["tempo_relative_error"] = abs(actual / target - 1) if actual is not None else None
        scores["tempo_octave_relative_error"] = (min(abs(actual / (target * factor) - 1)
                                                     for factor in (0.5, 1, 2)) if actual is not None else None)
    if "keys" in expected:
        keys = set(expected["keys"])
        scores["key_top1_correct"] = report["key"]["key"] in keys
        scores["key_top5_correct"] = any(k["key"] in keys for k in report["key_candidates"])
    if "chord" in expected:
        target = _chord_notation(expected["chord"])
        covered = sum(run["dur"] for run in report["chords"] if _chord_notation(run["chord"]) == target)
        scores["expected_chord_time_fraction"] = covered / report["duration_s"]
    if "instruments" in expected:
        truth = {name.casefold() for name in expected["instruments"]}
        predicted = {r["instrument"].casefold() for r in report["global_instruments"]}
        scores["instrument_true_positives"] = len(truth & predicted)
        scores["instrument_false_positives"] = len(predicted - truth)
        scores["instrument_false_negatives"] = len(truth - predicted)
        scores["instrument_precision"] = len(truth & predicted) / len(predicted) if predicted else None
        scores["instrument_recall"] = len(truth & predicted) / len(truth) if truth else None
    return scores


def synthetic_cases(directory):
    # Synthetic triads and clicks test DSP behavior, not recognition of real instruments.
    sr = 22050
    cases = []
    for name, bpm, notes, chord, key in [
        ("c-major-120", 120, [261.6256, 329.6276, 391.9954], "Cmaj", "C major"),
        ("a-minor-90", 90, [220, 261.6256, 329.6276], "Amin", "A minor"),
        ("clicks-150", 150, [], None, None),
    ]:
        t = np.arange(sr * 16) / sr
        audio = sum((0.12 * np.sin(2 * np.pi * note * t) for note in notes), np.zeros_like(t))
        click_t = np.arange(int(sr * 0.025)) / sr
        click = 0.4 * np.sin(2 * np.pi * 1800 * click_t) * np.exp(-click_t * 200)
        for beat in np.arange(0, 16, 60 / bpm):
            start = round(beat * sr)
            length = min(len(click), len(audio) - start)
            audio[start:start + length] += click[:length]
        path = directory / (name + ".wav")
        with wave.open(str(path), "wb") as wav:
            wav.setparams((1, 2, sr, 0, "NONE", "not compressed"))
            wav.writeframes((np.clip(audio, -1, 1) * 32767).astype("<i2").tobytes())
        expected = {"tempo_bpm": bpm}
        if chord:
            expected.update(chord=chord, keys=[key])
        provenance = {kind: dict(source="research/benchmark.py:synthetic_cases", license="Project-generated signal/labels",
                                attribution="Sonic Microscopy", method="Deterministic sine tones and clicks")
                      for kind in ("audio", "annotations")}
        cases.append(dict(id=name, audio=path, expected=expected, license="Generated synthetic signal",
                          provenance=provenance))
    return cases


def load_cases(manifest, content=None):
    data = json.loads(manifest.read_bytes() if content is None else content)
    cases = data["cases"]
    if not cases:
        raise ValueError("Manifest has no labeled recordings; populate it before running")
    ids = set()
    for case in cases:
        if not isinstance(case["id"], str) or not case["id"] or case["id"] in ids:
            raise ValueError("Case IDs must be nonempty and unique")
        ids.add(case["id"])
        if not case["license"] or not isinstance(case["expected"], dict) or not case["expected"]:
            raise ValueError(f"Case {case['id']} requires usage rights and expected annotations")
        validate_expected(case["expected"])
        path = (manifest.parent / case["audio"]).resolve()
        if hashlib.sha256(path.read_bytes()).hexdigest() != case["sha256"]:
            raise ValueError(f"Audio checksum mismatch for {case['id']}")
        provenance = case.get("provenance", {})
        for kind in ("audio", "annotations"):
            source = provenance.get(kind, {}) if isinstance(provenance, dict) else {}
            if not isinstance(source, dict) or any(not isinstance(source.get(key), str) or not source[key].strip()
                    for key in ("source", "license", "attribution")):
                raise ValueError(f"Case {case['id']} requires {kind} provenance: source, license, attribution")
        case["annotation_artifacts"] = []
        annotation_files = case.get("annotation_files", [])
        if not isinstance(annotation_files, list):
            raise ValueError(f"Case {case['id']} annotation_files must be a list")
        for annotation in annotation_files:
            if not isinstance(annotation, dict) or any(not isinstance(annotation.get(key), str) or not annotation[key]
                    for key in ("path", "sha256")):
                raise ValueError(f"Case {case['id']} annotation files require path and sha256")
            content = (manifest.parent / annotation["path"]).read_bytes()
            digest = hashlib.sha256(content).hexdigest()
            if digest != annotation["sha256"]:
                raise ValueError(f"Annotation checksum mismatch for {case['id']}: {annotation['path']}")
            case["annotation_artifacts"].append(dict(path=annotation["path"], sha256=digest,
                                                      text=content.decode("utf-8")))
        case["audio"] = path
    return cases


def run_cases(cases):
    from server import app

    for case in cases:
        audio = case["audio"]
        started = monotonic()
        item = dict(id=case["id"], sha256=hashlib.sha256(audio.read_bytes()).hexdigest(),
                    reference={key: value for key, value in case.items() if key != "audio"}, status=None)
        try:
            with audio.open("rb") as stream:
                response = app.test_client().post("/analyze", data={"audio": (stream, "benchmark.wav")})
            item["status"] = response.status_code
            payload = response.get_json(silent=True)
            if payload is None:
                item["response"] = response.get_data(as_text=True)
            if response.status_code == 200:
                item["report"] = payload
                try:
                    item["scores"] = score_report(payload, case["expected"])
                except (KeyError, TypeError, ValueError, ZeroDivisionError) as exc:
                    item.update(error_code="scoring_failed", error_type=type(exc).__name__)
            else:
                item["response"] = payload if payload is not None else response.get_data(as_text=True)
                item["error_code"] = payload.get("error_code", "http_error") if isinstance(payload, dict) else "http_error"
        except Exception as exc:
            item.update(error_code="request_failed", error_type=type(exc).__name__)
        item["wall_seconds"] = round(monotonic() - started, 3)
        print(f"{item['id']}: HTTP {item['status']}, {item['wall_seconds']:.2f}s"
              + (f", {item['error_code']}" if "error_code" in item else ""), flush=True)
        yield item


def save_artifact(output, result):
    """Replace a reserved output atomically, retaining the last complete checkpoint."""
    content = json.dumps(result, indent=2, allow_nan=False)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=output.parent, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(content)
            stream.close()
            os.replace(temporary, output)
        finally:
            temporary.unlink(missing_ok=True)


def main():
    from server import app

    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--synthetic", action="store_true")
    source.add_argument("--manifest", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    # Avoid overwriting a manifest or corpus audio with benchmark results.
    output = args.output.resolve()
    if output.exists():
        parser.error("Output already exists; choose a new result filename")
    root = Path(__file__).resolve().parents[1]
    from model_assets import ASSETS, clap_snapshot, checkpoint
    # Verify before admission: an archive must describe the assets actually used.
    for name in ("beats", "efficientat"):
        checkpoint(name)
    clap_snapshot()
    sources = [root / name for name in ("analyzer.py", "server.py", "generate_analysis.py", "research/benchmark.py",
               "world_instruments.json", "audioset_ontology.json", "model_assets.py", "model_assets.json",
               "beats/audioset_labels.csv", "efficientat_repo/metadata/class_labels_indices.csv")]
    for directory in ("beats", "efficientat_repo/models", "efficientat_repo/helpers"):
        sources.extend(sorted((root / directory).rglob("*.py")))
    result = dict(schema_version=2, state="running", started_at=datetime.now(timezone.utc).isoformat(),
        corpus="synthetic DSP smoke check" if args.synthetic else "annotated recordings",
        python=platform.python_version(), platform=platform.platform(),
        packages={name: version(name) for name in ("flask", "librosa", "numpy", "scipy", "torch", "torchaudio",
                   "torchvision", "transformers", "huggingface-hub", "tokenizers", "safetensors")},
        model_assets=ASSETS,
        clap_cached_revision=ASSETS["clap"]["revision"],
        source_sha256={str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest() for path in sources},
        model_assets_sha256={**{ASSETS[name]["path"]: ASSETS[name]["sha256"] for name in ("beats", "efficientat")},
                             **{f"clap/{name}": digest for name, digest in ASSETS["clap"]["files"].items()}},
        limits={key: value for key, value in app.config.items()
                if key in ("MAX_CONTENT_LENGTH", "ANALYSIS_MAX_DURATION_SECONDS", "ANALYSIS_TIMEOUT_SECONDS")},
        completed=0, cases=[],
        cost_note="Local wall time is not Modal billable usage. See docs/phase0.md for measurement procedure.")
    with tempfile.TemporaryDirectory() as temp_dir:
        manifest_content = args.manifest.read_bytes() if args.manifest else None
        cases = synthetic_cases(Path(temp_dir)) if args.synthetic else load_cases(args.manifest.resolve(), manifest_content)
        result["requests"] = len(cases)
        result["manifest"] = (dict(sha256=hashlib.sha256(manifest_content).hexdigest(), text=manifest_content.decode("utf-8"))
                              if manifest_content is not None else None)
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("x"):
            output.chmod(0o600)
        save_artifact(output, result)
        try:
            for item in run_cases(cases):
                result["cases"].append(item)
                result["completed"] += item["status"] == 200 and "error_code" not in item
                save_artifact(output, result)
            result["state"] = "finished"
        except BaseException:
            result["state"] = "interrupted"
            raise
        finally:
            result["finished_at"] = datetime.now(timezone.utc).isoformat()
            save_artifact(output, result)
    if result["completed"] != result["requests"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
