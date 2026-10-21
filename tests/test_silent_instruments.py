from pathlib import Path
import json
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import soundfile as sf

import analyzer


@patch.object(analyzer, 'predict_chords', new=lambda wave: [dict(chord='N', start=0., dur=len(wave)/22050)])
class SilentInstrumentTests(unittest.TestCase):
    def analyze(self, wave, sr=22050, **kwargs):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'input.wav'
            sf.write(path, wave, sr, subtype='FLOAT')
            return analyzer.analyze(str(path), max_duration_s=300, **kwargs)

    def test_exact_zero_skips_global_and_section_models_and_retains_no_scores(self):
        for sr in (8000, 16000, 22050, 48000):
            for seconds in (.25, 2.5, 6.04):
                diagnostics = dict(beats=[{'score': .9}], efficientat=[{'score': .8}],
                                   clap=[{'score': .7}], unrelated='preserved')
                with self.subTest(sr=sr, seconds=seconds), \
                     patch.object(analyzer, '_ensemble_instruments', side_effect=AssertionError('Silence inference')):
                    report = self.analyze(np.zeros(int(sr*seconds), dtype=np.float32), sr,
                                          instrument_diagnostics=diagnostics)
                self.assertEqual(report['instrument_analysis'],
                    dict(status='unavailable', reason='digital_silence'))
                self.assertEqual(report['global_instruments'], [])
                self.assertEqual(report['family_groups'], [])
                for section in report['sections']:
                    for field in ('instruments', 'instrument_techniques', 'family_uncertainty'):
                        self.assertEqual(section[field], [])
                if seconds >= 3:
                    self.assertTrue(report['sections'])
                self.assertEqual(diagnostics, dict(inference=dict(status='skipped', reason='digital_silence'),
                                                  combined=[], displayed=[], unrelated='preserved'))
                for field in ('instruments', 'instruments_open_vocab'):
                    self.assertEqual(report['models_used'][field], 'Not run: digital silence')
                self.assertEqual(json.loads(json.dumps(report, allow_nan=False)), report)

    def test_short_zero_and_nonzero_keep_typed_error_before_inference(self):
        for samples in (1, 160, 2799):
            for value in (0., .1):
                with self.subTest(samples=samples, value=value), \
                     patch.object(analyzer, '_ensemble_instruments', side_effect=AssertionError('Short inference')):
                    with self.assertRaisesRegex(analyzer.AudioTooShortError, '0.175 seconds'):
                        self.analyze(np.full(samples, value, dtype=np.float32), 16000)

    def test_exact_minimum_zero_is_supported_without_padding_or_models(self):
        with patch.object(analyzer, '_ensemble_instruments', side_effect=AssertionError('Silence inference')):
            report = self.analyze(np.zeros(2800, dtype=np.float32), 16000)
        self.assertEqual(report['instrument_analysis']['reason'], 'digital_silence')
        self.assertEqual(report['sections'], [])

    def test_nonzero_controls_keep_inference_and_have_no_unavailable_status(self):
        sr = 22050
        t = np.arange(sr*6+882)/sr
        tone = (.1*np.sin(2*np.pi*220*t)).astype(np.float32)
        impulse = np.zeros(len(t), dtype=np.float32)
        impulse[-1] = .1
        passage = tone.copy()
        passage[:sr*4] = 0
        for wave in (tone*1e-8, impulse, np.full(len(t), 1e-8, dtype=np.float32), passage):
            diagnostics = dict(inference=dict(status='skipped', reason='digital_silence'))
            with self.subTest(nonzero_samples=np.count_nonzero(wave)), \
                 patch.object(analyzer, '_ensemble_instruments', return_value=([], [], [], [])) as inference:
                report = self.analyze(wave, instrument_diagnostics=diagnostics)
            self.assertGreater(inference.call_count, 0)
            self.assertNotIn('instrument_analysis', report)
            self.assertNotIn('inference', diagnostics)
            self.assertNotEqual(report['models_used']['instruments'], 'Not run: digital silence')

    def test_every_analysis_rate_must_be_zero_to_skip_models(self):
        for nonzero_rate in (16000, 22050, 32000, 48000):
            waves = {sr: np.zeros(sr*4, dtype=np.float32) for sr in (16000, 22050, 32000, 48000)}
            waves[nonzero_rate][-1] = .1
            with self.subTest(nonzero_rate=nonzero_rate), \
                 patch.object(analyzer.librosa, 'load', return_value=(waves[22050], 22050)), \
                 patch.object(analyzer.librosa, 'resample', side_effect=lambda audio, *, orig_sr, target_sr: waves[target_sr]), \
                 patch.object(analyzer, '_ensemble_instruments', return_value=([], [], [], [])) as inference:
                report = analyzer.analyze('unused', max_duration_s=300)
            self.assertGreater(inference.call_count, 0)
            self.assertNotIn('instrument_analysis', report)


if __name__ == '__main__':
    unittest.main()
