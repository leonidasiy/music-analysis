"""Score archived GuitarSet comping runs, with optional tetrad diagnostics.

Requires evaluation-only mir_eval==0.8.2; never imports the analysis engine.
"""
import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from research.benchmark import save_artifact
from research.benchmarks.align_harmony import _intervals, _union_seconds, align_intervals


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def prediction_label(label):
    from mir_eval import chord

    if label == 'N':
        return label
    if not isinstance(label, str) or label == 'X':
        raise ValueError(f'Unexpected product chord: {label!r}')
    match = re.fullmatch(r'([A-G](?:#|b)?)([a-z0-9]+)', label)
    normalized = ':'.join(match.groups()) if match and match[2] in chord.QUALITIES else label
    try:
        chord.encode(normalized)
    except chord.InvalidChordException as exc:
        raise ValueError(f'Unexpected product chord: {label!r}') from exc
    return normalized


def score(observations, predictions, *, metric='triads', abstentions_wrong=False):
    """Optionally count predicted X as wrong, retaining all reference time."""
    from mir_eval import chord

    if metric not in ('triads', 'tetrads'):
        raise ValueError('Use the approved triad or secondary tetrad comparison')

    # Ambiguous prediction overlap counts wrong, even for floating-point slivers.
    ambiguous = []
    for rows, annotation in ((observations, True), (predictions, False)):
        spans = sorted(_intervals(rows, annotation=annotation))
        for left, right in zip(spans, spans[1:]):
            if right[0] < left[1] and annotation:
                raise ValueError('Overlapping reference intervals are not supported')
        if not annotation:
            ambiguous = [(max(a, c), min(b, d)) for i, (a, b, _) in enumerate(spans)
                         for c, d, _ in spans[i + 1:] if min(b, d) > max(a, c)]
        for _, _, label in spans:
            label = label if annotation or (abstentions_wrong and label == 'X') else prediction_label(label)
            chord.encode(label)
            if annotation and label == 'X':
                raise ValueError('Unknown reference X labels are not supported')
    overlap = align_intervals(observations, predictions)
    matching_labels = set()
    for cell in overlap['matrix']:
        agreement = 0.0 if cell['predicted_label'] == 'X' else float(getattr(chord, metric)(
            [cell['reference_label']], [prediction_label(cell['predicted_label'])])[0])
        if agreement not in (0.0, 1.0):
            raise ValueError(f'Unscorable reference: {cell["reference_label"]}')
        cell['triad_agreement' if metric == 'triads' else 'tetrad_agreement'] = agreement
        if agreement:
            matching_labels.add((cell['reference_label'], cell['predicted_label']))
    matching_spans = [(max(a, c), min(b, d))
                      for a, b, label in _intervals(observations, annotation=True)
                      for c, d, predicted in _intervals(predictions)
                      if (label, predicted) in matching_labels and min(b, d) > max(a, c)]
    ambiguous_matches = [(max(a, c), min(b, d)) for a, b in matching_spans
                         for c, d in ambiguous if min(b, d) > max(a, c)]
    matched = _union_seconds(matching_spans) - _union_seconds(ambiguous_matches)
    labeled = overlap['reference_covered_seconds']
    if labeled <= 0:
        raise ValueError('No labeled reference time')
    spans = _intervals(observations, annotation=True)
    reference_span = max(end for _, end, _ in spans) - min(start for start, _, _ in spans)
    return dict(**overlap, matched_seconds=matched, labeled_seconds=labeled,
                score=matched / labeled,
                internal_reference_gap_seconds=max(0.0, reference_span - labeled),
                ambiguous_prediction_overlap_seconds=_union_seconds(ambiguous),
                excluded_reference_seconds=0.0)


def aggregate(rows):
    matched = math.fsum(row['matched_seconds'] for row in rows)
    labeled = math.fsum(row['labeled_seconds'] for row in rows)
    return dict(recordings=len(rows), matched_seconds=matched, labeled_seconds=labeled,
                score=matched / labeled,
                per_recording_mean=math.fsum(row['score'] for row in rows) / len(rows),
                internal_reference_gap_seconds=math.fsum(row['internal_reference_gap_seconds'] for row in rows),
                reference_without_prediction_seconds=math.fsum(row['reference_without_prediction_seconds'] for row in rows))


def evaluate(current_path, comparison_path, output):
    if version('mir_eval') != '0.8.2':
        raise ValueError('Use the approved mir_eval==0.8.2 evaluator')
    raw, paired_raw = current_path.read_bytes(), comparison_path.read_bytes()
    current, paired = json.loads(raw), json.loads(paired_raw)
    if current.get('state') != 'finished' or paired.get('state') != 'finished':
        raise ValueError('Input archives must be finished')
    for source in (current['manifest'], *current['sources'].values(), *paired['engines'].values()):
        if sha(source['text'].encode()) != source['sha256']:
            raise ValueError('Embedded source checksum mismatch')
    manifest = json.loads(current['manifest']['text'])
    ids = [row['id'] for row in current['cases']]
    if (not ids or len(ids) != len(set(ids)) or ids != [c['id'] for c in manifest['cases']]
            or any(not name.endswith('_comp') for name in ids)):
        raise ValueError('Require ordered unique comping cases matching the manifest')
    paired_cases = {row['id']: row for row in paired['cases']}
    if len(paired_cases) != len(paired['cases']):
        raise ValueError('Duplicate comparison case IDs')
    cases = []
    for row in current['cases']:
        try:
            old = paired_cases[row['id']]
            if (row['reference'] != old['reference']
                    or sha(row['annotation_text'].encode()) != row['reference']['annotation_sha256']
                    or row['predictions']['chords'] != old['variants']['after']['chords']):
                raise ValueError('Reference changed or current chords differ from applied timing repair')
            annotations = json.loads(row['annotation_text'])['annotations']
            tracks = [(i, a) for i, a in enumerate(annotations) if a['namespace'] == 'chord']
            if len(tracks) != 2:
                raise ValueError('Expected instructed and performed tracks')
            instructed, performed = tracks
            if (instructed[1]['annotation_metadata']['data_source'] != ''
                    or performed[1]['annotation_metadata']['data_source'] !=
                    'Semi-automatic chord transcription with manual verification'):
                raise ValueError('Unexpected chord-track metadata')
            cases.append(dict(id=row['id'], performer=row['id'].split('_')[0],
                style=re.match(r'[A-Za-z]+', row['reference']['source_track'])[0],
                annotation_text=row['annotation_text'], reference=row['reference'],
                predictions=dict(before=old['variants']['before']['chords'],
                                 current=row['predictions']['chords']),
                tracks={name: dict(annotation_index=i,
                    variants={variant: score(a['data'], predictions) for variant, predictions in
                        [('before', old['variants']['before']['chords']),
                         ('current', row['predictions']['chords'])]})
                    for name, (i, a) in [('performed', performed), ('instructed', instructed)]}))
        except Exception as exc:
            raise ValueError(f'{row["id"]}: {exc}') from exc
    summaries = {}
    for track in ('performed', 'instructed'):
        groups = defaultdict(list)
        for row in cases:
            groups['all'].append(row)
            groups['performer:' + row['performer']].append(row)
            groups['style:' + row['style']].append(row)
        summaries[track] = {}
        for name, group in groups.items():
            summary = {v: aggregate([row['tracks'][track]['variants'][v] for row in group])
                       for v in ('before', 'current')}
            before, after = (summary[v]['score'] for v in ('before', 'current'))
            summary.update(percentage_point_change=100 * (after - before),
                           relative_percent_change=100 * (after - before) / before if before else None)
            summaries[track][name] = summary
    result = dict(state='finished', created_at=datetime.now(timezone.utc).isoformat(),
        policy='Performed-track duration-weighted triad agreement; instructed secondary; '
               'comping only; precise endpoints; no collar; missing predictions wrong; '
               'reference gaps unlabeled; dependent previously inspected diagnostic data.',
        inputs={str(p): sha(b) for p, b in [(current_path, raw), (comparison_path, paired_raw)]},
        scorer_source=Path(__file__).read_text(), packages={p: version(p) for p in
            ('mir_eval', 'numpy', 'scipy', 'decorator')},
        current_sources=current['sources'], historical_engines=paired['engines'],
        cases=cases, summaries=summaries)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x'):
        output.chmod(0o600)
    save_artifact(output, result)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--current', type=Path, required=True)
    parser.add_argument('--comparison', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = evaluate(args.current, args.comparison, args.output)
    print(json.dumps({k: v['all'] for k, v in result['summaries'].items()}, indent=2))
