import os
import unittest
from pathlib import Path

import numpy as np

from research import btc_chord_model as btc


class BTCBackendTests(unittest.TestCase):
    def test_fixed_contract_feature_and_event_clocks(self):
        self.assertEqual((btc.SAMPLE_RATE, btc.HOP_LENGTH, btc.SEQ_LEN, btc.N_CLASSES), (22050, 2048, 108, 170))
        cqt = np.zeros((144, 2), dtype=np.complex64)
        cqt[0, 1] = 1j
        got = btc.features_from_cqt(cqt)
        np.testing.assert_allclose(got, np.log(np.abs(cqt) + 1e-6).T.astype(np.float32))
        self.assertEqual(btc.events_from_labels(['N', 'C', 'C:maj'], 1.0, 0.25), [
            {'chord': 'N', 'start': 0.0, 'dur': 0.25},
            {'chord': 'C:maj', 'start': 0.25, 'dur': 0.25},
            {'chord': 'C:maj', 'start': 0.5, 'dur': 0.25},
        ])
        with self.assertRaises(ValueError):
            btc.events_from_labels(['X'], 1.0, 0.25)

    def test_normalize_before_zero_padding(self):
        matrix = np.full((107, 1), 3.0, dtype=np.float32)
        out = btc.normalize_then_pad(matrix, np.array([1.0]), np.array([2.0]))
        self.assertEqual(out.shape, (108, 1))
        np.testing.assert_allclose(out[0], [1.0])
        np.testing.assert_allclose(out[-1], [-0.5])

    def test_bad_shape_and_nonfinite_audio_rejected(self):
        for data in (np.zeros((2, 2), dtype=np.float32), np.array([np.nan], dtype=np.float32), np.array([], dtype=np.float32)):
            with self.assertRaises(ValueError):
                btc.validate_audio(data)

    def test_missing_checkpoint_does_not_download(self):
        old_ack, old_path = os.environ.get('MUSIC_PRIVATE_CHORD_ACK'), os.environ.get('MUSIC_BTC_CHECKPOINT')
        try:
            os.environ['MUSIC_PRIVATE_CHORD_ACK'] = btc.ACK_VALUE
            os.environ['MUSIC_BTC_CHECKPOINT'] = '/nonexistent/btc-checkpoint.pth'
            with self.assertRaises(FileNotFoundError):
                btc.load_backend()
        finally:
            if old_ack is None: os.environ.pop('MUSIC_PRIVATE_CHORD_ACK', None)
            else: os.environ['MUSIC_PRIVATE_CHORD_ACK'] = old_ack
            if old_path is None: os.environ.pop('MUSIC_BTC_CHECKPOINT', None)
            else: os.environ['MUSIC_BTC_CHECKPOINT'] = old_path

    def test_ack_required_before_checkpoint_lookup(self):
        old_ack = os.environ.pop('MUSIC_PRIVATE_CHORD_ACK', None)
        try:
            with self.assertRaises(PermissionError):
                btc.load_backend()
        finally:
            if old_ack is not None: os.environ['MUSIC_PRIVATE_CHORD_ACK'] = old_ack

    def test_checkpoint_pin_format_and_bad_vocabulary(self):
        self.assertRegex(btc.CHECKPOINT_SHA256, r'^[0-9a-f]{64}$')
        with self.assertRaises(ValueError):
            btc.validate_checkpoint_metadata({'idx_to_chord': {0: 'C'}, 'normalization': {}, 'model_state_dict': {}})
        with self.assertRaises(ValueError):
            btc.validate_checkpoint_metadata({'idx_to_chord': {i: f'L{i}' for i in range(170)},
                                              'normalization': {'mean': [0.0], 'std': [-1.0]},
                                              'model_state_dict': {'weight': 'not-a-tensor'}})

    def test_malformed_weight_file_is_rejected_by_pin(self):
        import tempfile
        old_ack = os.environ.get('MUSIC_PRIVATE_CHORD_ACK')
        try:
            os.environ['MUSIC_PRIVATE_CHORD_ACK'] = btc.ACK_VALUE
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / 'weights.pth'
                path.write_bytes(b'not a checkpoint')
                with self.assertRaisesRegex(ValueError, 'SHA256'):
                    btc.load_backend(path)
        finally:
            if old_ack is None: os.environ.pop('MUSIC_PRIVATE_CHORD_ACK', None)
            else: os.environ['MUSIC_PRIVATE_CHORD_ACK'] = old_ack

    def test_hard_vote_tie_uses_lowest_index_and_nonoverlap(self):
        got = btc.aggregate_window_predictions(4, [(0, np.array([2, 1, 1])), (1, np.array([3, 3, 3]))], 170)
        np.testing.assert_array_equal(got, [2, 1, 1, 3])
        tie = btc.aggregate_window_predictions(1, [(0, np.array([4])), (0, np.array([2]))], 170)
        np.testing.assert_array_equal(tie, [2])

    def test_events_clip_tail_omit_silence_and_reject_x(self):
        self.assertEqual(btc.events_from_labels(['C', 'C', 'N'], 0.3, 0.2), [{'chord': 'C:maj', 'start': 0.0, 'dur': 0.3}])
        with self.assertRaises(ValueError):
            btc.events_from_labels(['X'], 1.0, 0.2)

    def test_backend_description(self):
        self.assertTrue(issubclass(btc.BTCEvents, list))
        self.assertIn('noncommercial', btc.BTCEvents.backend_description)


if __name__ == '__main__':
    unittest.main()
