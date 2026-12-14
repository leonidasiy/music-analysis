"""Run with the isolated evaluation Python, not production dependencies."""
import unittest
from importlib.util import find_spec

from research.benchmarks.evaluate_chords import prediction_label, score


@unittest.skipUnless(find_spec('mir_eval'), 'Requires the isolated chord evaluation environment')
class ChordEvaluationTests(unittest.TestCase):
    def test_triad_content_and_extensions(self):
        refs = [dict(time=i, duration=1, value=label) for i, label in enumerate(
            ['A:7', 'A:min', 'A:dim', 'A:sus2', 'A:aug', 'N'])]
        preds = [dict(start=i, dur=1, chord=label) for i, label in enumerate(
            ['Amaj', 'Amaj', 'Amin', 'Amaj', 'Amaj', 'N'])]
        result = score(refs, preds)
        self.assertEqual(result['matched_seconds'], 2)
        self.assertEqual(result['labeled_seconds'], 6)

    def test_gaps_missing_predictions_and_precise_endpoints(self):
        refs = [dict(time=0, duration=.03, value='C:maj'),
                dict(time=.1, duration=.2, value='C:maj')]
        result = score(refs, [dict(start=0, dur=.02, chord='Cmaj')])
        self.assertAlmostEqual(result['matched_seconds'], .02)
        self.assertAlmostEqual(result['labeled_seconds'], .23)
        self.assertAlmostEqual(result['reference_without_prediction_seconds'], .21)
        self.assertAlmostEqual(result['internal_reference_gap_seconds'], .07)
        self.assertEqual(score(refs, [])['score'], 0)

    def test_invalid_and_overlapping_inputs_fail(self):
        refs = [dict(time=0, duration=1, value='C:maj')]
        for label in ('Cpotato', '', 'X'):
            with self.assertRaises(ValueError):
                prediction_label(label)
        for label in ('bad', 'X'):
            with self.assertRaises(Exception):
                score([dict(time=0, duration=1, value=label)], [])
        with self.assertRaises(ValueError):
            score(refs * 2, [])

    def test_prediction_overlap_counts_wrong_without_a_timing_collar(self):
        import math
        refs = [dict(time=0, duration=1, value='C:maj')]
        preds = [dict(start=0, dur=math.nextafter(.5, 1), chord='Cmaj'),
                 dict(start=.5, dur=.5, chord='Cmaj')]
        result = score(refs, preds)
        self.assertGreater(result['ambiguous_prediction_overlap_seconds'], 0)
        self.assertAlmostEqual(result['score'], 1)
        preds[0]['dur'] = .50000001
        self.assertAlmostEqual(score(refs, preds)['score'], .99999999)

    def test_extended_labels_and_full_quality_scoring(self):
        refs = [dict(time=i, duration=1, value=label) for i, label in enumerate(
            ['C:7', 'C:sus4', 'A:min7', 'B:hdim7'])]
        preds = [dict(start=i, dur=1, chord=label) for i, label in enumerate(
            ['Cmaj', 'Csus4', 'Amin7', 'Bhdim7'])]
        self.assertEqual(score(refs, preds)['matched_seconds'], 4)
        self.assertEqual(score(refs, preds, metric='tetrads')['matched_seconds'], 3)
        for quality in ('sus2', 'sus4', '7', 'maj7', 'min7', 'dim', 'aug'):
            self.assertEqual(prediction_label('F#' + quality), 'F#:' + quality)
        with self.assertRaises(ValueError):
            score(refs, preds, metric='root')

    def test_explicit_abstention_policy_keeps_all_reference_time(self):
        refs = [dict(time=0, duration=1, value='C:maj'), dict(time=1, duration=1, value='N')]
        preds = [dict(start=0, dur=.5, chord='C:maj'), dict(start=.5, dur=1.5, chord='X')]
        with self.assertRaises(ValueError):
            score(refs, preds)
        for metric in ('triads', 'tetrads'):
            result = score(refs, preds, metric=metric, abstentions_wrong=True)
            self.assertEqual(result['score'], .25)
            self.assertEqual(result['labeled_seconds'], 2)
            self.assertEqual(result['excluded_reference_seconds'], 0)
            self.assertEqual(result['reference_without_prediction_seconds'], 0)
            self.assertTrue(any(c['predicted_label'] == 'X' for c in result['matrix']))
            self.assertEqual(score(refs, [dict(start=0, dur=2, chord='X')],
                                   metric=metric, abstentions_wrong=True)['score'], 0)
        with self.assertRaises(ValueError):
            score([dict(time=0, duration=1, value='X')], [], abstentions_wrong=True)
        with self.assertRaises(ValueError):
            score(refs, [dict(start=0, dur=2, chord='invalid')], abstentions_wrong=True)

    def test_abstention_overlap_still_counts_wrong(self):
        refs = [dict(time=0, duration=2, value='C:maj')]
        preds = [dict(start=0, dur=2, chord='C:maj'), dict(start=1, dur=1, chord='X')]
        result = score(refs, preds, abstentions_wrong=True)
        self.assertEqual(result['score'], .5)
        self.assertEqual(result['ambiguous_prediction_overlap_seconds'], 1)

    def test_native_inversions_keep_the_chord_root_and_are_not_penalized(self):
        refs = [dict(time=0, duration=3, value='C:maj')]
        predictions = [dict(start=i, dur=1, chord=label) for i, label in enumerate(
            ['C:maj', 'C:maj/3', 'C:maj/5'])]
        for metric in ('triads', 'tetrads'):
            self.assertEqual(score(refs, predictions, metric=metric)['score'], 1)
            self.assertEqual(score(refs, [dict(start=0, dur=3, chord='E:min')], metric=metric)['score'], 0)
        for label in ('C:maj7/5', 'D:sus2', 'F:(1,b3,5,b7)/b3'):
            self.assertEqual(prediction_label(label), label)


if __name__ == '__main__':
    unittest.main()
