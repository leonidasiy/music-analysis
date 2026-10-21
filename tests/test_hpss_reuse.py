from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import librosa
import numpy as np
import soundfile as sf

import analyzer


@patch.object(analyzer, 'predict_chords', new=lambda wave: [dict(chord='N', start=0., dur=len(wave)/22050)])
class HPSSRatioReuseTests(unittest.TestCase):
    def analyze_tone(self, duration, silent=False):
        sr = 22050
        wave = (.1 * np.sin(2 * np.pi * 220 * np.arange(int(duration*sr)) / sr)).astype(np.float32)
        if silent:
            wave[:] = 0
        with tempfile.TemporaryDirectory() as folder:
            audio = Path(folder)/'tone.wav'
            sf.write(audio,wave,sr,subtype='FLOAT')
            with patch.object(analyzer,'_ensemble_instruments',return_value=([],[],[],[])), \
                 patch.object(analyzer,'_hpss_components',wraps=analyzer._hpss_components) as separate:
                report = analyzer.analyze(str(audio),max_duration_s=300)
        return report,separate.call_count

    def test_whole_recording_section_reuses_exact_report_ratio(self):
        report,count = self.analyze_tone(6)
        self.assertEqual(len(report['sections']),1)
        self.assertEqual(count,1)
        self.assertEqual(report['techniques']['percussive_harmonic_ratio'],
                         report['sections'][0]['articulation']['metrics']['p_h_ratio'])

    def test_zero_ratio_is_reused(self):
        with patch.object(analyzer,'_hpss_components',
                          side_effect=lambda spectrum: (spectrum, np.zeros_like(spectrum))):
            report,count = self.analyze_tone(6)
        self.assertEqual(count,1)
        self.assertEqual(report['sections'][0]['articulation']['metrics']['p_h_ratio'],0)
        self.assertEqual(report['techniques']['percussive_harmonic_ratio'],0)

    def test_silent_section_is_unavailable_but_global_ratio_is_still_measured(self):
        report,count = self.analyze_tone(6,silent=True)
        self.assertEqual(count,1)
        self.assertIsNone(report['sections'][0]['articulation']['metrics']['p_h_ratio'])
        self.assertEqual(report['techniques']['percussive_harmonic_ratio'],0)

    def test_rounded_endpoint_that_omits_samples_does_not_reuse(self):
        report,count = self.analyze_tone(6.04)
        self.assertEqual(len(report['sections']),1)
        self.assertEqual(report['sections'][0]['end'],6)
        self.assertEqual(count,2)

    def test_no_section_still_computes_global_ratio(self):
        report,count = self.analyze_tone(2)
        self.assertEqual(report['sections'],[])
        self.assertEqual(count,1)
        self.assertTrue(np.isfinite(report['techniques']['percussive_harmonic_ratio']))


if __name__ == '__main__':
    unittest.main()
