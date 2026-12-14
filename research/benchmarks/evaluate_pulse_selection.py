"""Experimental onset-based pulse selection on archived model predictions; no app changes."""
import argparse
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import platform
import sys

import librosa
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import analyzer
from research.benchmark import save_artifact, score_report


def select_pulse(strength, sr, model_bpm):
    """Compare three pulse levels with the existing librosa tempo evidence/prior."""
    strength = np.asarray(strength, dtype=float)
    if (strength.ndim != 1 or len(strength) < 2 or not np.isfinite(strength).all()
            or not np.isfinite(sr) or sr <= 0):
        raise ValueError('Expected finite autocorrelation and positive sample rate')
    # Only positive periodic support is evidence; FFT autocorrelation can have negative roundoff.
    strength = np.maximum(strength, 0)
    if model_bpm is None or not np.any(strength[1:]):
        return None, []
    if not np.isfinite(model_bpm) or model_bpm <= 0:
        raise ValueError('Model tempo must be positive and finite')
    candidates = []
    for factor in (1, .5, 2):
        bpm = model_bpm * factor
        lag = 60 * sr / (512 * bpm)
        # Same upper search bound as the existing primary estimator.
        if bpm >= 320 or not 1 <= lag <= len(strength)-1:
            continue
        support = float(np.interp(lag, np.arange(len(strength)), strength))
        logprior = float(-.5 * (np.log2(bpm) - np.log2(120))**2)
        score = float(np.log1p(1e6 * support) + logprior)
        candidates.append(dict(bpm=bpm, factor=factor, lag=lag, onset_support=support,
                               logprior=logprior, score=score))
    best = max(candidates, key=lambda row: row['score']) if candidates else None
    return (round(best['bpm'], 1) if best else None), candidates


def evaluate(predictions, destination):
    if destination.exists():
        raise FileExistsError(destination)
    raw = predictions.read_bytes()
    archive = json.loads(raw)
    manifest_raw = archive['manifest']['text'].encode()
    if archive['state'] != 'finished' or hashlib.sha256(manifest_raw).hexdigest() != archive['manifest']['sha256']:
        raise ValueError('Require a completed archive with the unchanged manifest')
    manifest = json.loads(manifest_raw)
    rows = archive['cases']
    ids = [row['id'] for row in rows]
    references = {case['id']: case for case in manifest['cases']}
    if not ids or len(set(ids)) != len(ids) or set(ids) != set(references):
        raise ValueError('Require every selected case exactly once')
    inputs = []
    for row in rows:
        case = references[row['id']]
        if row['reference'] != case:
            raise ValueError(f'Changed reference: {row["id"]}')
        for kind in ('audio', 'annotation'):
            path = ROOT/case[kind+'_path']
            if hashlib.sha256(path.read_bytes()).hexdigest() != case[kind+'_sha256']:
                raise ValueError(f'Changed {kind}: {row["id"]}')
        if hashlib.sha256(row['annotation_text'].encode()).hexdigest() != case['annotation_sha256']:
            raise ValueError(f'Changed archived annotation: {row["id"]}')
        inputs.append((row, case))
    engine = hashlib.sha256((ROOT/'analyzer.py').read_bytes()).hexdigest()
    if archive['sources']['analyzer.py']['sha256'] != engine:
        raise ValueError('Current primary estimator differs from the archived baseline')
    result = dict(state='declared', started_at=datetime.now(timezone.utc).isoformat(),
                  workflow='Diagnostic only. Archived Beat This median pulse and unchanged primary DSP '
                           'versus original/half/double pulse selected by the existing 8-second mean '
                           'onset autocorrelation and 120 BPM prior. Linear interpolation in lag. '
                           'No fitting, threshold selection, meter conversion or application change.',
                  predictions={'path':str(predictions), 'sha256':hashlib.sha256(raw).hexdigest()},
                  manifest=archive['manifest'], checkpoint=archive['candidate_checkpoint'],
                  sources={name:dict(text=(ROOT/name).read_text(),
                                    sha256=hashlib.sha256((ROOT/name).read_bytes()).hexdigest())
                           for name in ('analyzer.py','research/benchmark.py','research/benchmarks/evaluate_pulse_selection.py')},
                  python=platform.python_version(), platform=platform.platform(),
                  packages={name:version(name) for name in ('librosa','numpy','scipy','soundfile','soxr')}, cases=[])
    with destination.open('x'):
        destination.chmod(0o600)
    save_artifact(destination, result)
    try:
        result['state'] = 'running'
        for row, case in inputs:
            y, sr = librosa.load(ROOT/case['audio_path'], sr=22050, mono=True, dtype=np.float32, duration=300)
            baseline = analyzer._estimate_tempo(y, sr)
            if baseline != row['baseline']:
                raise ValueError(f'Primary predictions changed: {row["id"]}')
            model_bpm = row['candidate_tempo_bpm']
            if baseline['tempo_bpm'] is None:
                selected, candidates = None, []
            else:
                onset = librosa.onset.onset_strength(y=y, sr=sr)
                strength = librosa.feature.tempogram(onset_envelope=onset, sr=sr,
                    win_length=int(librosa.time_to_frames(8., sr=sr))).mean(axis=-1)
                selected, candidates = select_pulse(strength, sr, model_bpm)
            values = dict(baseline=baseline['tempo_bpm'],
                          model_median=round(model_bpm, 1) if model_bpm is not None else None,
                          selected=selected)
            expected = {'tempo_bpm':case['expected_tempo']}
            result['cases'].append(dict(id=case['id'], reference=case,
                annotation_text=row['annotation_text'], tempo_bpm=values, candidates=candidates,
                scores={method:score_report({'tempo_bpm':bpm}, expected) for method,bpm in values.items()}))
            save_artifact(destination, result)
            print(row['id'], values, flush=True)
        result['state'] = 'finished'
    except BaseException:
        result['state'] = 'interrupted'
        raise
    finally:
        result['finished_at'] = datetime.now(timezone.utc).isoformat()
        save_artifact(destination, result)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--predictions', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    evaluate(args.predictions, args.output)
