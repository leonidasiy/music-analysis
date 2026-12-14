"""Fixed-template CLAP diagnostic; no production prompt or text-cache changes."""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from research.benchmark import save_artifact
from research.benchmark_instruments import CLASS_LABELS, project_scores, summarize

TEMPLATES = {
    'featuring': 'a music recording featuring {instrument}',
    'playing': 'the sound of {instrument} playing in music',
    'audible': 'a recording with audible {instrument}',
}


def supported_names(baseline):
    development = next(case for case in baseline['cases'] if case['split'] == 'development')
    aliases = {name for names in CLASS_LABELS.values() for name in names}
    return sorted({row['instrument'] for row in development['model_scores']['clap']
                   if row['instrument'].casefold() in aliases})


def score_variant(cases, replacements=None, required_classes=None):
    copied = deepcopy(cases)
    if replacements is not None:
        for case in copied:
            if case['id'] not in replacements:
                raise ValueError(f"Missing variant predictions: {case['id']}")
            original = set(project_scores(case['model_scores']['clap']))
            replacement = replacements[case['id']]
            if set(project_scores(replacement)) != original:
                raise ValueError('Variant class support differs from the baseline')
            case['model_scores']['clap'] = replacement
    split_summary = summarize(copied)
    if len(split_summary) != 1:
        raise ValueError('Score one split at a time')
    summary = next(iter(split_summary.values()))['models']['clap']
    classes = (required_classes if required_classes is not None else
               sorted(label for label, row in summary['classes'].items()
                      if row['average_precision'] is not None))
    values = [summary['classes'][label]['average_precision'] for label in classes]
    if not values or any(value is None for value in values):
        raise ValueError('A fixed comparison class lacks both scored labels')
    return dict(classes=summary['classes'], comparison_classes=classes,
                macro_average_precision=sum(values)/len(values),
                classes_with_both_labels=len(values), completed=len(copied))


def choose_candidate(development):
    # Baseline first: exact ties retain production rather than favoring novelty.
    return max(['baseline', *TEMPLATES], key=lambda name: development[name]['macro_average_precision'])


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def audio_path(relative):
    # Baselines archived before research/ existed use the original ../output prefix.
    if relative.startswith('../output/'):
        return ROOT / relative.removeprefix('../')
    return ROOT / 'research/benchmarks' / relative


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', type=Path, default=ROOT/'output/openmic-baseline-2026-10-20.json')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Output exists; preserve the original and choose a new path')
    baseline_bytes = args.baseline.read_bytes()
    baseline = json.loads(baseline_bytes)
    manifest_bytes = baseline['manifest']['text'].encode()
    if (baseline['state'] != 'finished' or
            hashlib.sha256(manifest_bytes).hexdigest() != baseline['manifest']['sha256'] or
            baseline['mapping'] != CLASS_LABELS):
        raise ValueError('Baseline must be finished with its original manifest and current mapping')
    manifest = json.loads(manifest_bytes)
    if ({case['id'] for case in manifest['cases']} != {case['id'] for case in baseline['cases']}
            or any('error' in case for case in baseline['cases'])):
        raise ValueError('Baseline must contain every selected case without errors')
    for case in manifest['cases']:
        if digest(audio_path(case['audio'])) != case['sha256']:
            raise ValueError(f"Audio checksum mismatch: {case['id']}")
    names = supported_names(baseline)
    if not names:
        raise ValueError('No supported instrument names')
    cache = ROOT/'clap_text_cache.pt'
    cache_before = digest(cache) if cache.exists() else None
    result = dict(schema_version=1, state='declared', started_at=datetime.now(timezone.utc).isoformat(),
                  templates=TEMPLATES, instrument_names=names,
                  prompts={name: [template.format(instrument=instrument) for instrument in names]
                           for name, template in TEMPLATES.items()},
                  baseline_sha256=hashlib.sha256(baseline_bytes).hexdigest(),
                  baseline_manifest=baseline['manifest'], model_assets=baseline['model_assets'],
                  source_sha256={name: digest(ROOT/name) for name in
                                  ['research/benchmarks/evaluate_clap_prompts.py', 'research/benchmark_instruments.py',
                                   'analyzer.py', 'model_assets.json']},
                  packages={name: version(name) for name in baseline['packages']},
                  baseline_packages=baseline['packages'], production_text_cache_sha256=cache_before,
                  selection_rule='Highest development macro AP on identical baseline-supported classes and unanimous observed sample/class pairs; ties keep baseline then template declaration order. Baseline competes. Evaluate selected new template only; if baseline wins, separately diagnose best rejected new template without adopting it.',
                  scoring='Baseline and variant cosine rounded to 3 decimals before max alias projection and tied-score AP. Missing, disputed and duplicate-group labels unscored. Voice excluded. Full variant cosine retained separately.',
                  development_predictions={}, evaluation_predictions={})
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x'):
        args.output.chmod(0o600)
    save_artifact(args.output, result)  # Declare templates and selection before inference/evaluation.
    import analyzer
    import librosa
    import numpy as np
    import torch
    import torch.nn.functional as fn
    from model_assets import ASSETS
    if ASSETS != baseline['model_assets']:
        raise ValueError('Model assets changed since baseline')
    proc, text_model, audio_model = analyzer._load_clap()
    device = analyzer._device()
    text = [prompt for prompts in result['prompts'].values() for prompt in prompts]
    tokens = proc(text=text, return_tensors='pt', padding='max_length', truncation=True)
    with torch.no_grad():
        embeddings = fn.normalize(text_model(**{key: value.to(device) for key, value in tokens.items()}).text_embeds, dim=-1)
    text_embeddings = dict(zip(TEMPLATES, embeddings.split(len(names))))

    def infer(case, variants):
        y, _ = librosa.load(audio_path(case['reference']['audio']), sr=48000, mono=True, dtype=np.float32)
        windows = []
        for start, end in analyzer._windows(len(y), 48000):
            batch = proc(audio=[y[start:end]], return_tensors='pt', sampling_rate=48000)
            with torch.no_grad():
                audio = fn.normalize(audio_model(**{key: value.to(device) for key, value in batch.items()}).audio_embeds, dim=-1)
            windows.append(audio.squeeze(0))
        audio = torch.stack(windows)
        return {variant: [{'instrument': instrument, 'score': round(float(score), 3), 'cosine': float(score)}
                          for instrument, score in zip(names, (audio @ text_embeddings[variant].T).max(dim=0).values.cpu())]
                for variant in variants}

    try:
        result['state'] = 'development_running'
        development_cases = [case for case in baseline['cases'] if case['split'] == 'development']
        for case in development_cases:
            result['development_predictions'][case['id']] = infer(case, TEMPLATES)
            save_artifact(args.output, result)
            print('development', case['id'], flush=True)
        development = {'baseline': score_variant(development_cases)}
        for variant in TEMPLATES:
            replacements = {key: rows[variant] for key, rows in result['development_predictions'].items()}
            development[variant] = score_variant(development_cases, replacements, development['baseline']['comparison_classes'])
        result['development'] = development
        selected = choose_candidate(development)
        best_new = max(TEMPLATES, key=lambda name: development[name]['macro_average_precision'])
        evaluation_variant = selected if selected != 'baseline' else best_new
        result.update(selected_on_development=selected, evaluation_variant=evaluation_variant,
                      evaluation_purpose='selected candidate transfer check' if selected != 'baseline' else 'rejected alternative diagnostic; baseline retained',
                      state='selection_frozen_before_evaluation', selected_at=datetime.now(timezone.utc).isoformat())
        save_artifact(args.output, result)
        evaluation_cases = [case for case in baseline['cases'] if case['split'] == 'evaluation']
        for case in evaluation_cases:
            result['evaluation_predictions'][case['id']] = infer(case, [evaluation_variant])[evaluation_variant]
            save_artifact(args.output, result)
            print('evaluation', case['id'], flush=True)
        original = score_variant(evaluation_cases)
        result['evaluation'] = {'baseline': original,
            evaluation_variant: score_variant(evaluation_cases, result['evaluation_predictions'], original['comparison_classes'])}
        result['state'] = 'finished'
    except BaseException:
        result['state'] = 'interrupted'
        raise
    finally:
        result['finished_at'] = datetime.now(timezone.utc).isoformat()
        cache_after = digest(cache) if cache.exists() else None
        result['production_text_cache_unchanged'] = cache_after == cache_before
        save_artifact(args.output, result)
    if not result['production_text_cache_unchanged']:
        raise RuntimeError('Production text cache changed during the experiment')


if __name__ == '__main__':
    main()
