"""Archive current GuitarSet chord/meter DSP predictions; no scoring or instrument inference."""
import argparse
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import platform
import sys
from time import monotonic
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from research.benchmark import save_artifact


def checked_bytes(path, expected):
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != expected:
        raise ValueError(f'Checksum mismatch: {path.name}')
    return content


def collect(manifest_path, output):
    import analyzer

    manifest_bytes = manifest_path.read_bytes()
    manifest = json.loads(manifest_bytes)
    cases = manifest['cases']
    ids = [case['id'] for case in cases]
    if not ids or any(not isinstance(name, str) or not name for name in ids) or len(ids) != len(set(ids)):
        raise ValueError('Recordings require nonempty unique IDs')
    inputs = []
    for case in cases:
        audio = ROOT/case['audio_path']
        checked_bytes(audio, case['audio_sha256'])
        annotation = checked_bytes(ROOT/case['annotation_path'], case['annotation_sha256'])
        namespaces = [row['namespace'] for row in json.loads(annotation)['annotations']]
        if 'chord' not in namespaces or 'beat_position' not in namespaces:
            raise ValueError(f'Missing chord or beat annotations: {case["id"]}')
        inputs.append((case, audio, annotation.decode()))

    result = dict(schema_version=1, state='declared', started_at=datetime.now(timezone.utc).isoformat(),
        workflow='Local analyzer.analyze with instrument ensemble replaced by an empty result. '
                 'Only chord/meter fields are retained; this is not a complete analysis report. '
                 'Their DSP runs before instrument inference. No model loading, training, cloud, '
                 'reference reduction, scoring policy or product standard is introduced.',
        manifest=dict(text=manifest_bytes.decode(), sha256=hashlib.sha256(manifest_bytes).hexdigest()),
        sources={name: dict(text=(ROOT/name).read_text(), sha256=hashlib.sha256((ROOT/name).read_bytes()).hexdigest())
                 for name in ('analyzer.py','research/benchmarks/collect_harmony.py','research/benchmark.py')},
        python=platform.python_version(), platform=platform.platform(),
        packages={name:version(name) for name in ('librosa','numpy','scipy','torch','soundfile','soxr')}, cases=[])
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x'):
        output.chmod(0o600)
    save_artifact(output, result)
    try:
        result['state'] = 'running'
        for case, audio, annotation in inputs:
            started = monotonic()
            with patch.object(analyzer, '_ensemble_instruments', return_value=([], [], [], [])):
                report = analyzer.analyze(str(audio), max_duration_s=300)
            result['cases'].append(dict(id=case['id'], reference=case, annotation_text=annotation,
                predictions={key:report[key] for key in ('duration_s','chords','main_chord_progression','time_signature')},
                wall_seconds=round(monotonic()-started, 3)))
            save_artifact(output, result)
            print(case['id'], 'chord/meter predictions archived', flush=True)
        result['state'] = 'finished'
    except BaseException:
        result['state'] = 'interrupted'
        raise
    finally:
        result['finished_at'] = datetime.now(timezone.utc).isoformat()
        save_artifact(output, result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, default=Path(__file__).with_name('guitarset-dsp.json'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    collect(args.manifest, args.output)


if __name__ == '__main__':
    main()
