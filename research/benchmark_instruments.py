"""Offline OpenMIC diagnostic: score observed unanimous labels, never missing labels."""
import argparse
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
import math
from pathlib import Path

import sys
from time import monotonic

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from research.benchmark import save_artifact


# Closed OpenMIC classes mapped to AudioSet/CLAP names, not exact-instrument truth.
CLASS_LABELS = {
    "accordion": ["accordion"], "banjo": ["banjo"],
    "bass": ["bass guitar", "double bass", "bass (instrument role)"],
    "cello": ["cello"], "clarinet": ["clarinet"],
    "cymbals": ["cymbal", "hi-hat", "crash cymbal"],
    "drums": ["drum", "drum kit", "bass drum", "snare drum", "tom-tom", "timpani"],
    "flute": ["flute"],
    "guitar": ["guitar", "acoustic guitar", "electric guitar", "steel guitar, slide guitar"],
    "mallet_percussion": ["mallet percussion", "marimba, xylophone", "marimba", "xylophone", "glockenspiel", "vibraphone"],
    "mandolin": ["mandolin"], "organ": ["organ", "electronic organ", "hammond organ"],
    "piano": ["piano", "electric piano", "rhodes piano", "toy piano"],
    "saxophone": ["saxophone", "alto saxophone", "soprano saxophone"],
    "synthesizer": ["synthesizer"], "trombone": ["trombone"],
    "trumpet": ["trumpet"], "ukulele": ["ukulele"], "violin": ["violin", "violin, fiddle"],
}


def project_scores(rows):
    scores = {}
    for row in rows:
        name, value = row["instrument"].casefold(), row["score"]
        if type(value) not in (int, float) or not math.isfinite(value):
            raise ValueError("Instrument scores must be finite numbers")
        scores[name] = max(scores.get(name, -math.inf), value)
    # Missing source vocabulary stays unsupported instead of an invented score of zero.
    return {label: max(scores[name] for name in names if name in scores)
            for label, names in CLASS_LABELS.items() if any(name in scores for name in names)}


def average_precision(pairs):
    """Non-interpolated AP; equal scores share a threshold (order cannot break ties)."""
    positives = sum(target for _, target in pairs)
    if not positives or positives == len(pairs):
        return None  # A one-sided sample cannot establish discrimination.
    groups = {}
    for score, target in pairs:
        groups.setdefault(score, []).append(target)
    seen = found = 0
    total = 0.0
    for score in sorted(groups, reverse=True):
        targets = groups[score]
        seen += len(targets)
        hits = sum(targets)
        found += hits
        total += hits / positives * found / seen
    return total


def summarize(cases):
    """Keep sparse unknowns and disputed crowd labels out of binary accuracy counts."""
    output = {}
    for split in sorted({case["split"] for case in cases}):
        group = [case for case in cases if case["split"] == split and "error" not in case]
        models = {}
        for model in ("beats", "efficientat", "clap", "combined", "displayed"):
            classes = {}
            for label in CLASS_LABELS:
                pairs, tp, fp, fn, tn, disputed, unsupported, duplicated = [], 0, 0, 0, 0, 0, 0, 0
                for case in group:
                    if model != "displayed" and case["model_scores"].get("inference", {}).get("status") == "skipped":
                        continue
                    observations = [row for row in case["reference"]["observations"]
                                    if row["instrument"] == label]
                    if not observations:
                        continue
                    if len(observations) > 1:
                        duplicated += 1
                        continue  # The release contains duplicate groups; do not choose a row silently.
                    relevance = float(observations[0]["relevance"])
                    if relevance not in (0.0, 1.0):
                        disputed += 1
                        continue
                    mapped = project_scores(case["model_scores"][model])
                    if model == "combined" and label not in mapped:
                        supported = any(label in project_scores(case["model_scores"][source])
                                        for source in ("beats", "efficientat", "clap"))
                        if supported:
                            mapped[label] = 0.0
                    if model == "displayed":
                        # Absence from a displayed list is the production decision, unlike
                        # absence from a source vocabulary. AP is only for dense source scores.
                        predicted = label in mapped
                        tp += predicted and relevance == 1
                        fp += predicted and relevance == 0
                        fn += not predicted and relevance == 1
                        tn += not predicted and relevance == 0
                    elif label not in mapped:
                        unsupported += 1
                    else:
                        pairs.append((mapped[label], int(relevance)))
                classes[label] = dict(positive=sum(t for _, t in pairs), negative=sum(1-t for _, t in pairs),
                    disputed_excluded=disputed, duplicate_groups_excluded=duplicated, unsupported=unsupported,
                    average_precision=average_precision(pairs))
                if model == "displayed":
                    classes[label].update(positive=tp+fn, negative=fp+tn, tp=tp, fp=fp, fn=fn, tn=tn,
                        precision=tp/(tp+fp) if tp+fp else None, recall=tp/(tp+fn) if tp+fn else None)
            ap = [row["average_precision"] for row in classes.values() if row["average_precision"] is not None]
            models[model] = dict(classes=classes, macro_average_precision=sum(ap)/len(ap) if ap else None,
                                 classes_with_both_labels=len(ap))
            skipped = sum(case["model_scores"].get("inference", {}).get("status") == "skipped" for case in group)
            if model != "displayed" and skipped:
                models[model]["inference_skipped"] = skipped
        common = sorted(set.intersection(*(set(label for label, row in models[model]["classes"].items()
                           if row["average_precision"] is not None)
                           for model in ("beats", "efficientat", "clap", "combined"))))
        for model in ("beats", "efficientat", "clap", "combined"):
            models[model]["shared_class_macro_ap"] = (sum(models[model]["classes"][label]["average_precision"]
                                                          for label in common)/len(common) if common else None)
        output[split] = dict(completed=len(group), models=models, shared_ap_classes=common)
    return output


def validate_manifest(manifest, directory):
    """Verify all admitted inputs before any model runs."""
    identities, audio_splits, artists = set(), {}, {}
    if not manifest["cases"]:
        raise ValueError("Manifest has no recordings")
    for case in manifest["cases"]:
        if not case["id"] or case["id"] in identities or case["split"] not in ("development", "evaluation"):
            raise ValueError("Case IDs must be unique and splits must be development/evaluation")
        identities.add(case["id"])
        if case["sha256"] in audio_splits and audio_splits[case["sha256"]] != case["split"]:
            raise ValueError("Duplicate audio crosses development/evaluation")
        audio_splits[case["sha256"]] = case["split"]
        artist = case["metadata"]["artist_id"]
        if not artist or (artist in artists and artists[artist] != case["split"]):
            raise ValueError("Missing artist identity or artist crosses development/evaluation")
        artists[artist] = case["split"]
        path = directory / case["audio"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != case["sha256"]:
            raise ValueError(f"Audio checksum mismatch: {case['id']}")
        if case["metadata"]["license_url"] != "http://creativecommons.org/licenses/by/4.0/":
            raise ValueError(f"Recording license is outside this pilot: {case['id']}")
        for row in case["observations"]:
            label, relevance = row["instrument"], float(row["relevance"])
            if (label not in {*CLASS_LABELS, "voice"} or not 0 <= relevance <= 1
                    or int(row["num_responses"]) <= 0):
                raise ValueError(f"Invalid observed label: {case['id']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Output already exists; choose a new artifact")
    content = args.manifest.read_bytes()
    manifest = json.loads(content)
    validate_manifest(manifest, args.manifest.parent)
    import analyzer
    from model_assets import ASSETS, checkpoint, clap_snapshot
    checkpoint("beats"); checkpoint("efficientat"); clap_snapshot()
    root = Path(__file__).resolve().parents[1]
    sources = [root/name for name in ("analyzer.py", "research/benchmark_instruments.py", "research/benchmark.py",
               "model_assets.py", "model_assets.json", "world_instruments.json", "audioset_ontology.json",
               "efficientat_repo/metadata/class_labels_indices.csv")]
    for directory in ("beats", "efficientat_repo/models", "efficientat_repo/helpers"):
        sources.extend(sorted((root/directory).rglob("*.py")))
    result = dict(schema_version=1, state="running", started_at=datetime.now(timezone.utc).isoformat(),
        workflow="local analyzer.analyze, all three pinned models; no cloud or training",
        manifest=dict(text=content.decode(), sha256=hashlib.sha256(content).hexdigest()),
        model_assets=ASSETS, mapping=CLASS_LABELS,
        scoring="Unanimous relevance 0/1 only; unknown, disputed and duplicate label groups unscored; voice excluded by product policy. Source AP uses mapped max score; displayed output uses presence.",
        source_sha256={str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest() for path in sources},
        packages={name: version(name) for name in ("librosa", "numpy", "scipy", "torch", "transformers")}, cases=[])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x"):
        args.output.chmod(0o600)
    save_artifact(args.output, result)
    try:
        for reference in manifest["cases"]:
            started = monotonic()
            item = dict(id=reference["id"], split=reference["split"], reference=reference)
            try:
                diagnostics = {}
                item["report"] = analyzer.analyze(str(args.manifest.parent/reference["audio"]),
                                                   max_duration_s=300, instrument_diagnostics=diagnostics)
                item["model_scores"] = diagnostics
            except Exception as exc:
                item["error"] = dict(type=type(exc).__name__, message=str(exc))
            item["wall_seconds"] = round(monotonic()-started, 3)
            result["cases"].append(item)
            save_artifact(args.output, result)
            print(item["id"], item.get("error", "completed"), item["wall_seconds"], flush=True)
        result["state"] = "finished"
    except BaseException:
        result["state"] = "interrupted"
        raise
    finally:
        result["summary"] = summarize(result["cases"])
        result["finished_at"] = datetime.now(timezone.utc).isoformat()
        save_artifact(args.output, result)
    if any("error" in case for case in result["cases"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
