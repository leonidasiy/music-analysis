"""Local GuitarSet DSP diagnostics; never loads instrument models or uses cloud services."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import librosa
import numpy as np
import scipy.stats

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import analyzer
from research.benchmarks.prepare_guitarset import prepare


def profile_scores(chroma):
    mean = chroma.mean(axis=1)
    names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    profiles = {'major': [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88],
                'minor': [6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17]}
    scores = []
    for i, name in enumerate(names):
        for mode, profile in profiles.items():
            a = mean - mean.mean()
            b = np.roll(profile, i) - np.mean(profile)
            score = float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))
            scores.append({'key': f'{name} {mode}', 'score': round(score, 3)})
    return sorted(scores, key=lambda r: -r['score'])


def predictions(y, sr):
    harmonic = librosa.effects.harmonic(y)
    onset = librosa.onset.onset_strength(y=y, sr=sr)
    return {
        'key_normalized_cqt': profile_scores(librosa.feature.chroma_cqt(y=y, sr=sr)),
        'key_energy_cqt': profile_scores(librosa.feature.chroma_cqt(y=y, sr=sr, norm=None)),
        'key_harmonic_cqt': profile_scores(librosa.feature.chroma_cqt(y=harmonic, sr=sr)),
        'quality_report': {**analyzer._estimate_key(y, sr), **analyzer._estimate_tempo(y, sr)},
        'tempo_default': float(librosa.feature.tempo(onset_envelope=onset, sr=sr)[0]),
        # The documented example's 30–330 BPM uniform prior; not a validity threshold.
        'tempo_uniform': float(librosa.feature.tempo(onset_envelope=onset, sr=sr,
                                                   prior=scipy.stats.uniform(30, 300))[0]),
    }


def evaluate(selection, split, destination):
    prepare(selection)
    raw = selection.read_bytes()
    data = json.loads(raw)
    result = dict(selection=json.loads(raw), selection_sha256=hashlib.sha256(raw).hexdigest(),
                  librosa_version=librosa.__version__,
                  source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  analyzer_sha256=hashlib.sha256((ROOT / 'analyzer.py').read_bytes()).hexdigest(), cases=[])
    # Exclusive creation preserves the first run instead of replacing its evidence.
    with destination.open('x') as stream:
        for case in data['cases']:
            if case['split'] != split:
                continue
            path = ROOT / case['audio_path']
            if hashlib.sha256(path.read_bytes()).hexdigest() != case['audio_sha256']:
                raise ValueError(f"Audio checksum mismatch: {case['id']}")
            y, sr = librosa.load(path, sr=22050)
            result['cases'].append(dict(id=case['id'], expected_key=case['expected_key'],
                                       expected_tempo=case['expected_tempo'], predictions=predictions(y, sr)))
            stream.seek(0)
            json.dump(result, stream, indent=2)
            stream.truncate()
            stream.flush()
            print(case['id'], flush=True)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--selection', type=Path, default=ROOT / 'research/benchmarks/guitarset-dsp.json')
    parser.add_argument('--split', choices=['development', 'fresh_recordings'], required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    evaluate(args.selection, args.split, args.output)
