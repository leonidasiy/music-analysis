from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from scipy.io import wavfile

import analyzer


@patch.object(analyzer, 'predict_chords', new=lambda wave: [dict(chord='N', start=0., dur=len(wave)/22050)])
@patch.object(analyzer, '_lead_scores', new=lambda *args, **kwargs: [])
class InstrumentVocabularyTests(unittest.TestCase):
    def test_real_report_filters_generics_without_removing_source_evidence(self):
        raw = [(.9, 'Musical instrument'), (.8, 'Plucked string instrument'),
               (.7, 'Orchestra'), (.6, 'Choir'), (.5, 'Electronic organ')]
        coverage = {name: 1. for score, name in raw}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'tone.wav'
            wave = (.2 * np.sin(2 * np.pi * 220 * np.arange(3 * 22050) / 22050)).astype(np.float32)
            wavfile.write(path, 22050, wave)
            diagnostics = {}
            with patch.object(analyzer, '_load_beats'), patch.object(analyzer, '_load_efficientat'), \
                 patch.object(analyzer, '_load_clap'), \
                 patch.object(analyzer, '_beats_scores', return_value=(raw, coverage)), \
                 patch.object(analyzer, '_eff_scores', return_value=([], {})), \
                 patch.object(analyzer, '_clap_scores', return_value=([], [], {})):
                report = analyzer.analyze(str(path), instrument_diagnostics=diagnostics)
        expected = {'Choir', 'Electronic organ'}
        self.assertEqual({r['instrument'] for r in report['global_instruments']}, expected)
        for section in report['sections']:
            self.assertEqual({r['instrument'] for r in section['instruments']}, expected)
        self.assertEqual({r['instrument'] for group in report['family_groups'] for r in group['instruments']}, expected)
        self.assertEqual([(r['score'], r['instrument']) for r in diagnostics['beats']], raw)


if __name__ == '__main__':
    unittest.main()
