import unittest
from unittest.mock import patch

import numpy as np
import torch

import analyzer


class AnalysisWindowTests(unittest.TestCase):
    def test_short_exact_and_hop_aligned_recordings_keep_existing_windows(self):
        self.assertEqual(analyzer._windows(8 * 100, 100), [(0, 800)])
        self.assertEqual(analyzer._windows(10 * 100, 100), [(0, 1000)])
        self.assertEqual(analyzer._windows(15 * 100, 100),
                         [(0, 1000), (250, 1250), (500, 1500)])

    def test_every_sample_including_the_tail_is_covered_at_each_model_rate(self):
        for sr in (16000, 32000, 48000):
            for n in (10 * sr + 1, 11 * sr, 13 * sr, 300 * sr - 1):
                with self.subTest(sr=sr, samples=n):
                    windows = analyzer._windows(n, sr)
                    self.assertEqual(windows[0][0], 0)
                    self.assertEqual(windows[-1][1], n)
                    self.assertEqual(len(windows), len(set(windows)))
                    for start, end in windows:
                        self.assertEqual(end - start, 10 * sr)
                        self.assertLessEqual(end, n)
                    for previous, current in zip(windows, windows[1:]):
                        self.assertLess(previous[0], current[0])
                        self.assertLessEqual(current[0], previous[1])

    def test_beats_scores_receive_an_event_only_at_the_recording_end(self):
        class Model:
            def extract_features(self, waveform):
                present = waveform.max()
                return (present.reshape(1, 1),)

        waveform = np.zeros(11 * 16000, dtype=np.float32)
        waveform[-1] = 1
        with patch.object(analyzer, '_device', return_value=torch.device('cpu')):
            scores, coverage = analyzer._beats_scores((Model(), {0: '/test'}, None), waveform)
        self.assertEqual(scores, [(1.0, '/test')])
        self.assertEqual(coverage['/test'], .5)


if __name__ == '__main__':
    unittest.main()
