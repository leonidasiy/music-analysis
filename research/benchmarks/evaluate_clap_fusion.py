"""Paired full-vocabulary CLAP wording experiment through unchanged production fusion."""
import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import sys
from time import monotonic
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from research.benchmark import save_artifact
from research.benchmark_instruments import CLASS_LABELS, project_scores, summarize, validate_manifest

TEMPLATE = 'the sound of {instrument} playing in music'


def candidate_prompts(labels):
    prompts = []
    for label in labels:
        prefix = 'a recording of '
        if not label.startswith(prefix):
            raise ValueError(f'Unexpected production prompt: {label}')
        name = label[len(prefix):]
        for article in ('a ', 'an ', 'the '):
            if name.startswith(article):
                name = name[len(article):]
                break
        if not name:
            raise ValueError('Empty instrument description')
        prompts.append(TEMPLATE.format(instrument=name))
    return prompts


def validate_fresh(manifest, previous):
    for field in ('id', 'sha256', 'source_track'):
        values = [case[field] for case in manifest['cases']]
        if len(values) != len(set(values)) or set(values) & {case[field] for case in previous['cases']}:
            raise ValueError(f'Fresh selection repeats {field}')
    artists = [case['metadata']['artist_id'] for case in manifest['cases']]
    if len(artists) != len(set(artists)) or set(artists) & {
            case['metadata']['artist_id'] for case in previous['cases']}:
        raise ValueError('Fresh selection repeats artist')
    partition = next(item['text'] for item in manifest['evidence'] if item['name'] == 'split01_test.csv')
    if any(case['id'] not in partition.splitlines() or case['source_partition'] != 'test'
           or case['split'] != 'evaluation' for case in manifest['cases']):
        raise ValueError('Fresh cases must come from the original test partition')


def compare_case(reference, before, after):
    old = project_scores(before['displayed'])
    new = project_scores(after['displayed'])
    groups = defaultdict(list)
    for row in reference['observations']:
        groups[row['instrument']].append(float(row['relevance']))
    observed = {name: values[0] for name, values in groups.items()
                if name in CLASS_LABELS and len(values) == 1 and values[0] in (0., 1.)}
    changes = [dict(instrument=name, target=observed[name],
                    before=name in old, after=name in new)
               for name in sorted(observed) if (name in old) != (name in new)]
    # Unannotated display changes are a review burden, never fabricated errors.
    labels = {name for label in observed for name in CLASS_LABELS[label]}
    names_before = {row['instrument'].casefold() for row in before['displayed']}
    names_after = {row['instrument'].casefold() for row in after['displayed']}
    return dict(observed_changes=changes,
                unscored_added_names=sorted(names_after - names_before - labels),
                unscored_removed_names=sorted(names_before - names_after - labels))


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, default=Path(__file__).with_name('openmic-fusion.json'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Output exists; preserve the original artifact')
    content = args.manifest.read_bytes()
    manifest = json.loads(content)
    prior_path = args.manifest.parent/manifest['previous_selection']['path']
    if digest(prior_path) != manifest['previous_selection']['sha256']:
        raise ValueError('Previous selection checksum mismatch')
    if manifest['mapping'] != CLASS_LABELS:
        raise ValueError('Class mapping changed')
    validate_manifest(manifest, args.manifest.parent)
    validate_fresh(manifest, json.loads(prior_path.read_bytes()))
    import analyzer
    from model_assets import ASSETS, checkpoint, clap_snapshot
    labels = list(analyzer._clap_labels())
    prompts = {'baseline': labels, 'playing': candidate_prompts(labels)}
    cache = Path(analyzer._CLAP_TEXT_CACHE)
    cache_before = digest(cache) if cache.exists() else None
    sources = ['analyzer.py', 'research/benchmark_instruments.py', 'research/benchmark.py',
               'research/benchmarks/evaluate_clap_fusion.py', 'model_assets.py', 'model_assets.json',
               'audioset_ontology.json', 'world_instruments.json',
               'efficientat_repo/metadata/class_labels_indices.csv']
    for directory in ('beats', 'efficientat_repo/models', 'efficientat_repo/helpers'):
        sources.extend(str(path.relative_to(ROOT)) for path in sorted((ROOT/directory).rglob('*.py')))
    result = dict(schema_version=1, state='declared', started_at=datetime.now(timezone.utc).isoformat(),
        workflow='Local paired analyzer.analyze; all 71 production prompts, unchanged canonical mapping, transforms, fusion and display. Only text embeddings vary; no training or production cache writes.',
        prompts=prompts, candidate_template=TEMPLATE,
        manifest=dict(text=content.decode(), sha256=hashlib.sha256(content).hexdigest()),
        previous_manifest=dict(text=prior_path.read_text(), sha256=digest(prior_path)),
        model_assets=ASSETS, mapping=CLASS_LABELS,
        source_sha256={name: digest(ROOT/name) for name in sources},
        packages={name: version(name) for name in ('librosa', 'numpy', 'scipy', 'torch', 'transformers')},
        production_text_cache_sha256=cache_before,
        comparison='Single previously selected template, fixed before fresh inference. Primary: paired displayed TP/FP/FN/TN and every changed observed pair. Secondary: raw CLAP and combined AP on identical classes/pairs. Unknown, disputed, duplicate groups and voice unscored. Tabulate unscored display changes for listening review. Do not adopt on source AP alone or claim general accuracy; retain production if display trade-offs or inadequate evidence remain.',
        cases=[])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x'):
        args.output.chmod(0o600)
    save_artifact(args.output, result)  # Freeze the complete paired protocol before model execution.
    try:
        checkpoint('beats'); checkpoint('efficientat'); clap_snapshot()
        import torch
        import torch.nn.functional as fn
        proc, text_model, _ = analyzer._load_clap()
        device = analyzer._device()
        embeddings = {}
        for variant, texts in prompts.items():
            tokens = proc(text=texts, return_tensors='pt', padding='max_length', truncation=True)
            with torch.no_grad():
                embeddings[variant] = fn.normalize(text_model(**{
                    key: value.to(device) for key, value in tokens.items()}).text_embeds, dim=-1)
        result['state'] = 'running'
        for reference in manifest['cases']:
            item = dict(id=reference['id'], reference=reference, variants={})
            for variant in prompts:
                def text_embeddings(_proc, _model, actual_labels):
                    if actual_labels != labels:
                        raise ValueError('Production labels changed during paired inference')
                    return embeddings[variant]
                diagnostics = {}
                started = monotonic()
                with patch.object(analyzer, '_clap_text_embeddings', side_effect=text_embeddings):
                    report = analyzer.analyze(str(args.manifest.parent/reference['audio']),
                        max_duration_s=300, instrument_diagnostics=diagnostics)
                item['variants'][variant] = dict(report=report, model_scores=diagnostics,
                                                 wall_seconds=round(monotonic()-started, 3))
            item['comparison'] = compare_case(reference, item['variants']['baseline']['model_scores'],
                                             item['variants']['playing']['model_scores'])
            result['cases'].append(item)
            save_artifact(args.output, result)
            print(reference['id'], 'paired', flush=True)
        result['summary'] = {variant: summarize([
            dict(id=case['id'], split=case['reference']['split'], reference=case['reference'],
                 model_scores=case['variants'][variant]['model_scores']) for case in result['cases']])
            for variant in prompts}
        result['state'] = 'finished'
    except BaseException:
        result['state'] = 'interrupted'
        raise
    finally:
        result['finished_at'] = datetime.now(timezone.utc).isoformat()
        result['production_text_cache_unchanged'] = (digest(cache) if cache.exists() else None) == cache_before
        save_artifact(args.output, result)
    if not result['production_text_cache_unchanged']:
        raise RuntimeError('Production text cache changed')


if __name__ == '__main__':
    main()
