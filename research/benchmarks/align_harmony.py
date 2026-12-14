"""Archive literal annotation/prediction overlap; no chord reduction or scoring."""
import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import inspect
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from research.benchmark import save_artifact


def _sha(content):
    return hashlib.sha256(content).hexdigest()


def _intervals(rows, *, annotation=False):
    if not isinstance(rows, list):
        raise ValueError('Intervals must be a list')
    intervals = []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError('Each interval must be an object')
        start, duration, label = (row.get(key) for key in
                                  (('time', 'duration', 'value') if annotation else ('start', 'dur', 'chord')))
        if (type(start) not in (int, float) or type(duration) not in (int, float)
                or not math.isfinite(start) or not math.isfinite(duration)
                or duration <= 0 or not math.isfinite(start + duration)
                or not isinstance(label, str) or not label.strip()
                or (not annotation and start < 0)):
            raise ValueError('Intervals need finite times, positive durations and literal labels')
        intervals.append((float(start), float(start + duration), label))
    return intervals


def _union_seconds(intervals):
    spans = []
    for start, end in sorted(intervals):
        if spans and start <= spans[-1][1]:
            spans[-1][1] = max(end, spans[-1][1])
        else:
            spans.append([start, end])
    return math.fsum(end - start for start, end in spans)


def align_intervals(observations, predictions):
    """Keep exact labels and all positive intersections, including overlapping inputs."""
    reference = _intervals(observations, annotation=True)
    estimated = _intervals(predictions)
    cells = defaultdict(list)
    intersections = []
    for start, end, label in reference:
        for first, last, chord in estimated:
            left, right = max(start, first), min(end, last)
            if right > left:
                cells[label, chord].append(right - left)
                intersections.append((left, right))
    matrix = [dict(reference_label=label, predicted_label=chord, seconds=math.fsum(values))
              for (label, chord), values in sorted(cells.items())]
    reference_seconds = _union_seconds((a, b) for a, b, _ in reference)
    prediction_seconds = _union_seconds((a, b) for a, b, _ in estimated)
    common_seconds = _union_seconds(intersections)
    return dict(matrix=matrix, reference_covered_seconds=reference_seconds,
                prediction_covered_seconds=prediction_seconds, common_covered_seconds=common_seconds,
                # Contained-union subtraction can become slightly negative from roundoff.
                reference_without_prediction_seconds=max(0.0, reference_seconds - common_seconds),
                prediction_without_reference_seconds=max(0.0, prediction_seconds - common_seconds),
                pair_overlap_seconds=math.fsum(cell['seconds'] for cell in matrix))


def align(snapshot_path, comparison_path, output):
    snapshot_raw, comparison_raw = snapshot_path.read_bytes(), comparison_path.read_bytes()
    snapshot, comparison = json.loads(snapshot_raw), json.loads(comparison_raw)
    if snapshot.get('state') != 'finished' or comparison.get('state') != 'finished':
        raise ValueError('Both input archives must be finished')
    if comparison.get('snapshot_sha256') != _sha(snapshot_raw):
        raise ValueError('Comparison refers to a different snapshot')
    original_cases, paired_cases = snapshot['cases'], comparison['cases']
    ids = [case['id'] for case in original_cases]
    if (not ids or any(not isinstance(name, str) or not name for name in ids)
            or len(ids) != len(set(ids)) or ids != [case['id'] for case in paired_cases]):
        raise ValueError('The archives must contain the same ordered, unique recording IDs')
    for bundle in (snapshot['manifest'], *comparison['engines'].values()):
        if not isinstance(bundle['text'], str) or _sha(bundle['text'].encode()) != bundle['sha256']:
            raise ValueError('Embedded provenance text has changed')
    cases = []
    for original, paired in zip(original_cases, paired_cases):
        reference = original['reference']
        if (reference != paired['reference']
                or _sha(original['annotation_text'].encode()) != reference['annotation_sha256']
                or original['predictions']['chords'] != paired['variants']['before']['chords']):
            raise ValueError(f"Reference or baseline mismatch: {original['id']}")
        annotations = json.loads(original['annotation_text'])['annotations']
        tracks = []
        for index, annotation in enumerate(annotations):
            if annotation['namespace'] != 'chord':
                continue
            tracks.append(dict(annotation_index=index, annotation=annotation,
                variants={name: align_intervals(annotation['data'], variant['chords'])
                          for name, variant in paired['variants'].items()}))
        if not tracks:
            raise ValueError(f"Missing chord annotations: {original['id']}")
        cases.append(dict(id=original['id'], reference=reference,
                          predictions={name: variant['chords'] for name, variant in paired['variants'].items()},
                          chord_tracks=tracks))
    result = dict(schema_version=1, state='finished', created_at=datetime.now(timezone.utc).isoformat(),
        workflow='Archive-only literal interval intersections. No audio/model access, label canonicalization, '
                 'chord reduction, annotation-track selection, boundary tolerance, accuracy score or adoption gate. '
                 'All tracks and labels remain separate. Pair overlap can exceed common coverage when inputs '
                 'overlap; common coverage is their interval union. Rounded report duration is never a denominator.',
        inputs=dict(snapshot=dict(path=str(snapshot_path), sha256=_sha(snapshot_raw)),
                    comparison=dict(path=str(comparison_path), sha256=_sha(comparison_raw))),
        manifest=snapshot['manifest'], engines=comparison['engines'],
        python=sys.version, runner_source=Path(__file__).read_text(),
        artifact_writer_source=inspect.getsource(save_artifact), cases=cases)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x'):
        output.chmod(0o600)
    save_artifact(output, result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot', type=Path, required=True)
    parser.add_argument('--comparison', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = align(args.snapshot, args.comparison, args.output)
    print(f"Aligned {len(result['cases'])} recordings without scoring or inference: {args.output}")


if __name__ == '__main__':
    main()
