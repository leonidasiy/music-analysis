import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from research.benchmarks import evaluate_pulse_selection as experiment
from research.benchmarks.evaluate_pulse_selection import select_pulse


class PulseSelectionTests(unittest.TestCase):
    def test_onset_evidence_can_select_half_or_double_model_pulse(self):
        sr = 22050
        slow = 60 * sr / (512 * 24)
        for model, lag, expected in ((slow*2, 24, slow), (slow, 12, slow*2)):
            with self.subTest(model=model):
                strength = np.zeros(345)
                strength[lag] = 1
                bpm, candidates = select_pulse(strength, sr, model)
                self.assertEqual(bpm, round(expected, 1))
                self.assertEqual(max(candidates, key=lambda row:row['score'])['bpm'], expected)
                self.assertTrue(all(row['bpm'] < 320 for row in candidates))

    def test_prior_prefers_120_on_equal_onset_support(self):
        bpm, candidates = select_pulse(np.ones(345), 22050, 60)
        self.assertEqual(bpm, 120)
        self.assertEqual({row['factor'] for row in candidates}, {1, .5, 2})

    def test_missing_model_or_periodic_evidence_is_not_a_tempo(self):
        self.assertEqual(select_pulse(np.ones(345), 22050, None), (None, []))
        strength = np.zeros(345)
        strength[0] = 1
        self.assertEqual(select_pulse(strength, 22050, 120), (None, []))
        self.assertEqual(select_pulse(np.ones(2), 22050, 1), (None, []))
        self.assertEqual(select_pulse(-np.ones(345), 22050, 120), (None, []))

    def test_negative_fft_roundoff_does_not_reject_real_periodic_support(self):
        strength = np.full(345, -np.finfo(float).eps)
        strength[24] = 1
        slow = 60*22050/(512*24)
        self.assertEqual(select_pulse(strength, 22050, slow*2)[0], round(slow, 1))

    def test_invalid_evidence_fails_instead_of_becoming_a_prediction(self):
        for strength, sr, bpm in (([],22050,120), ([[1,2]],22050,120),
                                  ([0,np.nan],22050,120),
                                  ([0,1],0,120), ([0,1],22050,0),
                                  ([0,1],22050,np.inf)):
            with self.subTest(strength=strength, sr=sr, bpm=bpm):
                with self.assertRaises(ValueError):
                    select_pulse(strength,sr,bpm)

    def archive(self, root):
        for name in ('analyzer.py', 'research/benchmark.py', 'research/benchmarks/evaluate_pulse_selection.py'):
            target = root/name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text('# preserved source\n')
        (root/'audio.wav').write_bytes(b'unchanged audio')
        (root/'annotation.jams').write_text('{}')
        case = dict(id='one', expected_tempo=120, audio_path='audio.wav',
                    audio_sha256=hashlib.sha256((root/'audio.wav').read_bytes()).hexdigest(),
                    annotation_path='annotation.jams',
                    annotation_sha256=hashlib.sha256(b'{}').hexdigest())
        manifest = json.dumps({'cases':[case]})
        data = dict(state='finished', manifest=dict(text=manifest,
                    sha256=hashlib.sha256(manifest.encode()).hexdigest()),
                    sources={'analyzer.py':{'sha256':hashlib.sha256((root/'analyzer.py').read_bytes()).hexdigest()}},
                    candidate_checkpoint={'name':'frozen'},
                    cases=[dict(id='one', reference=case, annotation_text='{}',
                                baseline={'tempo_bpm':120}, candidate_tempo_bpm=60)])
        source = root/'predictions.json'
        source.write_text(json.dumps(data))
        return source

    def test_archive_comparison_preserves_evidence_and_refuses_changed_inputs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = self.archive(root)
            destination = root/'result.json'
            with patch.object(experiment, 'ROOT', root), \
                 patch.object(experiment.librosa, 'load', return_value=(np.arange(8.),22050)) as load, \
                 patch.object(experiment.analyzer, '_estimate_tempo', return_value={'tempo_bpm':120}), \
                 patch.object(experiment.librosa.onset, 'onset_strength', return_value=np.ones(8)), \
                 patch.object(experiment.librosa.feature, 'tempogram', return_value=np.ones((345,8))):
                result = experiment.evaluate(source, destination)
                self.assertEqual(result['state'], 'finished')
                self.assertEqual(result['cases'][0]['tempo_bpm']['selected'], 120)
                self.assertEqual(result['cases'][0]['scores']['selected']['tempo_relative_error'], 0)
                self.assertEqual(destination.stat().st_mode & 0o777, 0o600)
                self.assertEqual(json.loads(destination.read_text()), result)
                load.reset_mock()
                with self.assertRaises(FileExistsError):
                    experiment.evaluate(source, destination)
                (root/'audio.wav').write_bytes(b'changed')
                with self.assertRaisesRegex(ValueError, 'Changed audio'):
                    experiment.evaluate(source, root/'refused.json')
                load.assert_not_called()
                self.assertFalse((root/'refused.json').exists())

    def test_interrupted_comparison_retains_a_terminal_checkpoint(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = self.archive(root)
            destination = root/'interrupted.json'
            with patch.object(experiment, 'ROOT', root), \
                 patch.object(experiment.librosa, 'load', side_effect=KeyboardInterrupt), \
                 self.assertRaises(KeyboardInterrupt):
                experiment.evaluate(source, destination)
            saved = json.loads(destination.read_text())
            self.assertEqual(saved['state'], 'interrupted')
            self.assertEqual(saved['cases'], [])
            self.assertIn('finished_at', saved)


if __name__ == '__main__':
    unittest.main()
