"""The shared pipeline preserves the reduced decoder labels and precise intervals."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import soundfile as sf

import analyzer


class ChordPipelineTests(unittest.TestCase):
    def report(self, samples, predictions, error=None):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'input.wav'
            wave = np.ones(samples, dtype=np.float32) * .1
            sf.write(path, wave, 22050, subtype='FLOAT')
            with patch.object(analyzer,'_ensemble_instruments',return_value=([],[],[],[])), \
                 patch.object(analyzer, 'predict_chords', return_value=predictions, side_effect=error) as predict:
                report = analyzer.analyze(str(path), max_duration_s=300)
            np.testing.assert_array_equal(predict.call_args.args[0], wave)
            return report

    def test_supported_short_audio_keeps_precise_duration(self):
        predictions = [dict(chord='D:min', start=0., dur=.18)]
        report = self.report(3969, predictions)
        self.assertEqual(report['chords'], predictions)
        self.assertEqual(report['main_chord_progression']['chords'], [dict(chord='D:min', dur=.18)])

    def test_reduced_labels_and_precise_final_endpoint_survive_report(self):
        end = 19000 / 22050
        predictions = [dict(chord='C:maj', start=0., dur=.4),
                       dict(chord='X', start=.4, dur=end-.4)]
        report = self.report(19000, predictions)
        self.assertEqual(report['chords'], predictions)
        self.assertEqual(report['chord_summary'], [dict(chord=p['chord'], count=1) for p in predictions])
        self.assertAlmostEqual(report['chords'][-1]['start'] + report['chords'][-1]['dur'], end)
        self.assertIn('Consonance-ACE', report['models_used']['chords'])
        self.assertIn('major/minor reduction', report['models_used']['chords'])

    def test_model_failure_is_not_masked_as_a_successful_legacy_estimate(self):
        with self.assertRaisesRegex(RuntimeError, 'checkpoint mismatch'):
            self.report(3969, [], RuntimeError('checkpoint mismatch'))


if __name__ == '__main__':
    unittest.main()
