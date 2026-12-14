import unittest
from pathlib import Path
import tempfile
from unittest.mock import patch

from research.benchmarks import evaluate_clap_prompts
from research.benchmarks.evaluate_clap_prompts import TEMPLATES, choose_candidate, score_variant, supported_names


def case(identity, relevance, score, observations=None):
    rows = [{'instrument': 'guitar', 'score': score}]
    return dict(id=identity, split='development', reference=dict(observations=(
        observations if observations is not None else [dict(instrument='guitar', relevance=relevance)])),
        model_scores={name: rows for name in ['beats', 'efficientat', 'clap', 'combined', 'displayed']})


class ClapPromptTests(unittest.TestCase):
    def test_old_archives_and_relocated_manifests_find_the_same_audio(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            audio = root / 'output/openmic/pilot/example.ogg'
            audio.parent.mkdir(parents=True)
            audio.write_bytes(b'archived audio')
            (root / 'research/benchmarks').mkdir(parents=True)
            with patch.object(evaluate_clap_prompts, 'ROOT', root):
                for relative in ('../output/openmic/pilot/example.ogg',
                                 '../../output/openmic/pilot/example.ogg'):
                    with self.subTest(relative=relative):
                        resolved = evaluate_clap_prompts.audio_path(relative)
                        self.assertEqual(resolved.resolve(), audio.resolve())
                        self.assertEqual(resolved.read_bytes(), b'archived audio')

    def test_predeclared_templates_have_one_instrument_placeholder(self):
        self.assertEqual(len(TEMPLATES), 3)
        for template in TEMPLATES.values():
            self.assertEqual(template.count('{instrument}'), 1)
            self.assertIn('piano', template.format(instrument='piano'))

    def test_baseline_competes_and_ties_preserve_existing_behavior(self):
        values = {name: {'macro_average_precision': .5} for name in ['baseline', *TEMPLATES]}
        self.assertEqual(choose_candidate(values), 'baseline')
        values['playing']['macro_average_precision'] = .6
        self.assertEqual(choose_candidate(values), 'playing')
        values['featuring']['macro_average_precision'] = .6
        self.assertEqual(choose_candidate(values), 'featuring')

    def test_only_existing_supported_names_are_prompted(self):
        sample = case('a', 1, .5)
        sample['model_scores']['clap'] = [dict(instrument=name, score=.5)
                                         for name in ['guitar', 'guitar', 'oud', 'vocals singing', 'piano']]
        self.assertEqual(supported_names({'cases': [sample]}), ['guitar', 'piano'])

    def test_variant_uses_identical_sparse_observed_pairs(self):
        cases = [case('positive', 1, .9), case('negative', 0, .1),
                 case('unknown', 0, .99, []), case('disputed', .5, .99),
                 case('duplicated', 0, .99, [dict(instrument='guitar', relevance=0),
                                           dict(instrument='guitar', relevance=1)])]
        rows = {entry['id']: [dict(instrument='guitar', score=1-entry['model_scores']['clap'][0]['score'])]
                for entry in cases}
        baseline = score_variant(cases)
        variant = score_variant(cases, rows, baseline['comparison_classes'])
        self.assertEqual(baseline['macro_average_precision'], 1)
        self.assertEqual(variant['macro_average_precision'], .5)
        counts = variant['classes']['guitar']
        self.assertEqual((counts['positive'], counts['negative']), (1, 1))
        self.assertEqual(counts['disputed_excluded'], 1)
        self.assertEqual(counts['duplicate_groups_excluded'], 1)
        self.assertEqual(variant['comparison_classes'], ['guitar'])
        self.assertEqual(cases[0]['model_scores']['clap'][0]['score'], .9)

    def test_missing_predictions_or_changed_support_fail(self):
        cases = [case('a', 1, .9), case('b', 0, .1)]
        with self.assertRaisesRegex(ValueError, 'Missing variant'):
            score_variant(cases, {})
        with self.assertRaisesRegex(ValueError, 'support differs'):
            score_variant(cases, {'a': [dict(instrument='piano', score=.5)], 'b': []})


if __name__ == '__main__':
    unittest.main()
