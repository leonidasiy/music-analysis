"""Default application tempo path: native mono input, no implicit DSP fallback."""
import unittest
from unittest.mock import patch
from pathlib import Path
import tempfile
import numpy as np
import soundfile as sf
import analyzer


class TempoIntegrationTests(unittest.TestCase):
    def exercise(self, tempo):
        sr = 32000
        t = np.arange(sr * 3, dtype=np.float32) / sr
        mono = (.1 * np.sin(2 * np.pi * 440 * t)).astype(np.float32)
        stereo = np.column_stack([mono, mono * .5])
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'no-label-metadata.wav'
            sf.write(source, stereo, sr, subtype='FLOAT')
            with patch.object(analyzer, 'predict_tempo', return_value=tempo) as estimate, \
                 patch.object(analyzer, '_estimate_tempo', side_effect=AssertionError('Legacy DSP must not silently replace direct model')), \
                 patch.object(analyzer, 'predict_chords', return_value=[]), \
                 patch.object(analyzer, '_estimate_time_signature', return_value={'status':'unclear'}), \
                 patch.object(analyzer, '_ensemble_instruments', return_value=([],[],[],[])), \
                 patch.object(analyzer, '_lead_scores', return_value=[]):
                report = analyzer.analyze(str(source), max_duration_s=300)
            estimate.assert_called_once()
            wave, actual_sr = estimate.call_args.args
            self.assertEqual(actual_sr, sr)
            np.testing.assert_allclose(wave, stereo.mean(axis=1), atol=1e-7)
            self.assertEqual(wave.ndim, 1)
            for key, value in tempo.items():
                self.assertEqual(report[key], value)
            self.assertEqual(report['techniques']['tempo_bpm'], tempo['tempo_bpm'])
            return report

    def test_default_path_uses_direct_native_audio_and_provenance(self):
        self.exercise(dict(tempo_bpm=119.0476190476, tempo_candidates=[], tempo_status='estimated',
                           tempo_reason='Fixed direct model', tempo_method='beat_this_direct',
                           tempo_model='single_final0'))

    def test_missing_stays_missing_in_both_report_locations(self):
        self.exercise(dict(tempo_bpm=None, tempo_candidates=[], tempo_status='unclear',
                           tempo_reason='Fewer than four events', tempo_method='beat_this_direct',
                           tempo_model='single_final0'))


if __name__ == '__main__':
    unittest.main()
