import unittest
from unittest.mock import patch

import librosa
import numpy as np

import analyzer
from research.benchmarks.evaluate_dsp import profile_scores


class DSPQualityTests(unittest.TestCase):
    def test_silence_and_dc_have_no_key_or_tempo(self):
        for value in (0.0, 0.2):
            with self.subTest(value=value), patch.object(librosa.feature, 'chroma_cqt') as chroma:
                y = np.full(22050, value, dtype=np.float32)
                key = analyzer._estimate_key(y, 22050)
                tempo = analyzer._estimate_tempo(y, 22050)
                self.assertEqual(key['key']['key'], 'Unclear')
                self.assertEqual(key['key_candidates'], [])
                self.assertEqual(key['key_status'], 'unclear')
                self.assertIsNone(tempo['tempo_bpm'])
                self.assertEqual(tempo['tempo_candidates'], [])
                chroma.assert_not_called()

    def test_uniform_pitch_profile_does_not_fabricate_a_key(self):
        self.assertEqual(analyzer._key_profile_scores(np.ones((12, 5), dtype=np.float32)), [])
        self.assertEqual(analyzer._key_profile_scores(np.zeros((12, 5), dtype=np.float32)), [])

    def test_energy_disagreement_is_explicit_without_changing_primary(self):
        chroma = np.zeros((12, 10), dtype=np.float32)
        chroma[[0, 4, 7], :9] = np.array([1, .8, .7])[:, None]
        chroma[[2, 6, 9], 9] = [100, 80, 70]
        original = profile_scores(librosa.util.normalize(chroma, axis=0))
        with patch.object(librosa.feature, 'chroma_cqt', return_value=chroma):
            result = analyzer._estimate_key(np.array([0.0, 1.0]), 22050)
        self.assertEqual(result['key'], original[0])
        self.assertEqual(result['key_candidates'], original[:5])
        self.assertEqual(result['key_status'], 'ambiguous')
        self.assertNotEqual(result['key']['key'], result['key_alternative']['key'])

    def test_fewer_than_three_onsets_cannot_establish_recurring_tempo(self):
        for count in range(3):
            with self.subTest(count=count), \
                 patch.object(librosa.onset, 'onset_strength', return_value=np.array([0, 1, 0.])), \
                 patch.object(librosa.onset, 'onset_detect', return_value=np.arange(count)), \
                 patch.object(librosa.feature, 'tempo') as estimate:
                result = analyzer._estimate_tempo(np.array([0.0, 1.0]), 22050)
                self.assertIsNone(result['tempo_bpm'])
                self.assertEqual(result['tempo_status'], 'unclear')
                estimate.assert_not_called()

    def test_click_tempo_retains_original_estimate_and_measured_alternatives(self):
        sr = 22050
        y = librosa.clicks(times=np.arange(.5, 8, .5), sr=sr, length=8 * sr)
        original = round(float(librosa.feature.tempo(y=y, sr=sr)[0]), 1)
        result = analyzer._estimate_tempo(y, sr)
        self.assertEqual(result['tempo_bpm'], original)
        self.assertEqual(result['tempo_status'], 'estimated')
        self.assertTrue(result['tempo_candidates'])
        strengths = [c['strength'] for c in result['tempo_candidates']]
        self.assertEqual(strengths, sorted(strengths, reverse=True))
        for candidate in result['tempo_candidates']:
            self.assertGreater(candidate['bpm'], 0)
            self.assertTrue(np.isfinite(candidate['strength']))

    def test_steady_tone_does_not_get_a_tempo_from_the_prior(self):
        sr = 22050
        y = np.sin(2 * np.pi * 440 * np.arange(sr * 4) / sr).astype(np.float32)
        self.assertIsNone(analyzer._estimate_tempo(y, sr)['tempo_bpm'])

    def test_key_refactor_matches_original_profile_scores_for_triad(self):
        sr = 22050
        t = np.arange(sr * 4) / sr
        y = sum(np.sin(2 * np.pi * f * t) for f in [261.625565, 329.627557, 391.995436]).astype(np.float32)
        expected = profile_scores(librosa.feature.chroma_cqt(y=y, sr=sr))
        actual = analyzer._estimate_key(y, sr)
        self.assertEqual(actual['key'], expected[0])
        self.assertEqual(actual['key_candidates'], expected[:5])
        self.assertEqual(actual['key']['key'], 'C major')


if __name__ == '__main__':
    unittest.main()
