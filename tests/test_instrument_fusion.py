import math
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np
from scipy.io import wavfile
import torch

import analyzer
from benchmark_instruments import project_scores


@patch.object(analyzer, 'predict_chords', new=lambda wave: [dict(chord='N', start=0., dur=len(wave)/22050)])
@patch.object(analyzer, '_lead_scores', new=lambda *args, **kwargs: [])
class InstrumentFusionTests(unittest.TestCase):
    def test_clap_keeps_the_best_canonical_description_after_the_existing_transform(self):
        labels = ['a recording of piano', 'a recording of struck keyboard strings',
                  'a recording of a flute']
        vocabulary = [dict(name='piano', desc_prompt='struck keyboard strings')]
        embeddings = torch.tensor([[.8, .6], [.3, math.sqrt(.91)], [.7, math.sqrt(.51)]])
        processor = lambda **kwargs: {'input': torch.zeros(1)}
        audio_model = lambda **kwargs: SimpleNamespace(audio_embeds=torch.tensor([[1., 0.]]))
        with patch.object(analyzer, '_device', return_value=torch.device('cpu')), \
             patch.object(analyzer, '_clap_labels', return_value=labels), \
             patch.object(analyzer, '_load_world_instruments', return_value=vocabulary), \
             patch.object(analyzer, '_clap_text_embeddings', return_value=embeddings):
            rows, raw, coverage = analyzer._clap_scores((processor, None, audio_model), np.zeros(48000))
        self.assertEqual([row['instrument'] for row in rows], ['piano', 'flute'])
        self.assertEqual(raw, [dict(instrument='piano', score=.8), dict(instrument='flute', score=.7)])
        for row, value in zip(rows, (.8, .7)):
            expected = round(1 / (1 + math.exp(-(value - .6) / (.5 * .35))), 3)
            self.assertEqual(row['score'], expected)
        self.assertEqual(coverage, {'piano': 1., 'flute': 0.})
        original = [dict(instrument=name, score=score) for name, score in
                    [('piano', .8), ('piano', .3), ('flute', .7)]]
        self.assertEqual(project_scores(raw), project_scores(original))
        self.assertEqual(len(labels), 3)  # All prompts, including weaker descriptions, were encoded.

    def test_report_does_not_reintroduce_raw_global_or_section_suggestions(self):
        global_rows = [dict(instrument='Piano', score=.20), dict(instrument='Harp', score=.8)]
        raw_global = [dict(instrument='Banjo', score=.99), dict(instrument='vocals singing', score=.98)]
        raw_section = [dict(instrument='Banjo', score=.99), dict(instrument='Harp', score=.98)]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'tone.wav'
            wave = (.1*np.sin(2*np.pi*220*np.arange(4*22050)/22050)).astype(np.float32)
            wavfile.write(path, 22050, wave)
            for section_rows in ([dict(instrument='Piano', score=.20)],
                                 [dict(instrument='Piano', score=.20), dict(instrument='Harp', score=.199)]):
                with self.subTest(section_rows=section_rows), \
                     patch.object(analyzer, '_ensemble_instruments', side_effect=[
                        (global_rows, [], raw_global, []), (section_rows, [], raw_section, [])]):
                    report = analyzer.analyze(str(path), max_duration_s=4)
                self.assertEqual(report['global_instruments'], global_rows)
                self.assertEqual(report['sections'][0]['instruments'], [dict(instrument='Piano', score=.20)])
                self.assertEqual({row['instrument'] for group in report['family_groups']
                                  for row in group['instruments']}, {'Piano', 'Harp'})

    def test_fused_world_instruments_remain_supported(self):
        raw = [dict(instrument='kalimba', score=.8), dict(instrument='koto', score=.7)]
        with patch.object(analyzer, '_load_beats'), patch.object(analyzer, '_load_efficientat'), \
             patch.object(analyzer, '_load_clap'), \
             patch.object(analyzer, '_beats_scores', return_value=([], {})), \
             patch.object(analyzer, '_eff_scores', return_value=([], {})), \
             patch.object(analyzer, '_clap_scores', return_value=(raw, raw, {'kalimba': 1., 'koto': 1.})):
            rows, _, _, _ = analyzer._ensemble_instruments([], [], [])
        self.assertEqual([row['instrument'] for row in rows], ['kalimba', 'koto'])
        self.assertEqual(rows[0]['score'], .7)


if __name__ == '__main__':
    unittest.main()
