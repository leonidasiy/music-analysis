from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import soundfile as sf

import analyzer


@patch.object(analyzer, 'predict_chords', new=lambda wave: [dict(chord='N', start=0., dur=len(wave)/22050)])
@patch.object(analyzer, '_lead_scores', new=lambda *args, **kwargs: [])
class FullSectionInstrumentReuseTests(unittest.TestCase):
    def run_tone(self, seconds, extra_rate=None, split=False):
        sr = 22050
        wave = (.1*np.sin(2*np.pi*220*np.arange(int(seconds*sr))/sr)).astype(np.float32)
        outputs = []
        def ensemble(*args, **kwargs):
            value = ([dict(instrument='Piano', score=.9, coverage=1.0)],
                     [dict(technique='keyboard articulation', score=.7)], [],
                     [dict(family='keys', candidates=[dict(instrument='piano', score=.9)])])
            outputs.append(value)
            return value
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'tone.wav'
            sf.write(path, wave, sr, subtype='FLOAT')
            with patch.object(analyzer, '_ensemble_instruments', side_effect=ensemble) as score, \
                 patch.object(analyzer, '_estimate_tempo', return_value=dict(tempo_bpm=None)), \
                 patch.object(analyzer, '_estimate_time_signature', return_value=None):
                if extra_rate is not None:
                    waves = {rate: np.zeros(int(seconds*rate)+(rate==extra_rate), dtype=np.float32)
                             for rate in (16000,22050,32000,48000)}
                    for wave_at_rate in waves.values():
                        wave_at_rate[0] = .1  # Exercise inference/reuse, not the digital-silence bypass.
                    with patch.object(analyzer.librosa, 'load', return_value=(waves[22050],22050)), \
                         patch.object(analyzer.librosa, 'resample', side_effect=lambda audio, *, orig_sr, target_sr: waves[target_sr]):
                        report = analyzer.analyze(str(path), max_duration_s=300)
                elif split:
                    with patch.object(analyzer.ss, 'find_peaks', return_value=(np.array([172]), {})):
                        report = analyzer.analyze(str(path), max_duration_s=300)
                else:
                    report = analyzer.analyze(str(path), max_duration_s=300)
        return report, score, outputs

    def test_exact_full_recording_uses_one_instrument_pass(self):
        report, score, _ = self.run_tone(6)
        self.assertEqual(len(report['sections']), 1)
        self.assertEqual(score.call_count, 1)
        self.assertEqual(report['sections'][0]['instruments'], report['global_instruments'])

    def test_rounding_up_still_reuses_only_complete_samples(self):
        report, score, _ = self.run_tone(6.06)
        self.assertEqual(report['sections'][0]['end'], 6.1)
        self.assertEqual(score.call_count, 1)

    def test_rounding_down_keeps_independent_section_inference(self):
        report, score, _ = self.run_tone(6.04)
        self.assertEqual(report['sections'][0]['end'], 6.0)
        self.assertEqual(score.call_count, 2)
        self.assertTrue(all(len(part)<len(full) for part,full in zip(score.call_args_list[1].args,score.call_args_list[0].args)))

    def test_one_missing_sample_at_any_model_rate_prevents_reuse(self):
        for rate in (16000,32000,48000):
            with self.subTest(rate=rate):
                _, score, _ = self.run_tone(6, extra_rate=rate)
                self.assertEqual(score.call_count, 2)
                index = (16000,32000,48000).index(rate)
                self.assertEqual(len(score.call_args_list[0].args[index])-len(score.call_args_list[1].args[index]), 1)

    def test_real_partial_sections_keep_their_own_passes(self):
        report, score, _ = self.run_tone(9, split=True)
        self.assertEqual([(s['start'],s['end']) for s in report['sections']], [(0.0,4.0),(4.0,9.0)])
        self.assertEqual(score.call_count, 3)
        for call,seconds in zip(score.call_args_list[1:], (4,5)):
            self.assertEqual(tuple(map(len, call.args)), tuple(seconds*sr for sr in (16000,32000,48000)))

    def test_reused_rows_and_nested_candidates_have_separate_ownership(self):
        report, score, originals = self.run_tone(6)
        self.assertEqual(score.call_count, 1)
        section = report['sections'][0]
        section['instruments'][0]['score'] = .1
        self.assertEqual(report['global_instruments'][0]['score'], .9)
        section['family_uncertainty'][0]['candidates'][0]['score'] = .1
        self.assertEqual(originals[0][3][0]['candidates'][0]['score'], .9)

    def test_no_section_needs_only_the_global_pass(self):
        report, score, _ = self.run_tone(2)
        self.assertEqual(report['sections'], [])
        self.assertEqual(score.call_count, 1)


if __name__ == '__main__':
    unittest.main()
