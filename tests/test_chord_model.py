"""Focused tests for the inference-only Consonance-ACE adapter."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch
from torch import nn

import chord_model


class _TinyModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.linear = nn.Linear(2, 1)


class _FixedFrames(nn.Module):
    def __init__(self, roots, basses, chord_notes):
        super().__init__()
        self.anchor = nn.Parameter(torch.zeros(1))
        self.roots = roots
        self.basses = basses
        self.chord_notes = chord_notes

    def forward(self, features):
        frames = len(self.roots)
        root = torch.full((1, frames, 13), -10.0)
        bass = torch.full((1, frames, 13), -10.0)
        chord = torch.full((1, frames, 12), -10.0)
        for i, (root_id, bass_id, notes) in enumerate(
            zip(self.roots, self.basses, self.chord_notes)
        ):
            root[0, i, root_id] = 10.0
            bass[0, i, bass_id] = 10.0
            chord[0, i, list(notes)] = 10.0
        return {"root": root, "bass": bass, "onehot": chord}


class CheckpointLoadingTests(unittest.TestCase):
    def setUp(self):
        chord_model._MODEL = None
        self.tempdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tempdir.cleanup)
        self.checkpoint = Path(self.tempdir.name) / "checkpoint.ckpt"

    def tearDown(self):
        chord_model._MODEL = None

    def write_payload(self, state, hparams=None):
        torch.save(
            {
                "state_dict": state,
                "hyper_parameters": chord_model._EXPECTED_HPARAMS if hparams is None else hparams,
            },
            self.checkpoint,
        )

    def load_with_tiny_model(self):
        return patch("model_assets.checkpoint", return_value=self.checkpoint), patch.object(
            chord_model, "_new_model", side_effect=_TinyModel
        )

    def test_weights_only_loader_strictly_checks_hparams_and_state_keys(self):
        tiny = _TinyModel()
        state = tiny.state_dict()
        state["loss.similarity_matrix"] = torch.zeros(1)
        state["unrecognized.training_key"] = torch.zeros(1)
        self.write_payload(state)
        checkpoint_patch, model_patch = self.load_with_tiny_model()
        with checkpoint_patch, model_patch, patch.object(torch, "load", wraps=torch.load) as load:
            with self.assertRaisesRegex(ValueError, "state keys"):
                chord_model._load_model()
            self.assertIs(load.call_args.kwargs["weights_only"], True)

    def test_hparam_mismatch_fails_before_constructing_model(self):
        bad_hparams = dict(chord_model._EXPECTED_HPARAMS, input_dim=143)
        self.write_payload({}, bad_hparams)
        checkpoint_patch, model_patch = self.load_with_tiny_model()
        with checkpoint_patch, model_patch as construct:
            with self.assertRaisesRegex(ValueError, "hyperparameters"):
                chord_model._load_model()
            construct.assert_not_called()

    def test_only_training_similarity_matrix_is_removed_before_strict_load(self):
        tiny = _TinyModel()
        state = {key: torch.ones_like(value) for key, value in tiny.state_dict().items()}
        state["loss.similarity_matrix"] = torch.zeros(1)
        self.write_payload(state)
        checkpoint_patch, model_patch = self.load_with_tiny_model()
        with checkpoint_patch, model_patch:
            model = chord_model._load_model()
        self.assertTrue(torch.equal(model.linear.weight, torch.ones_like(model.linear.weight)))
        self.assertTrue(torch.equal(model.linear.bias, torch.ones_like(model.linear.bias)))


class CqtFeatureTests(unittest.TestCase):
    def test_twenty_second_a440_has_the_evaluated_time_grid_and_pitch_bin(self):
        time = np.arange(chord_model.CHUNK_SAMPLES) / chord_model.SAMPLE_RATE
        tone = np.sin(2 * np.pi * 440 * time).astype(np.float32)
        features = chord_model._cqt_features(tone)
        self.assertEqual(tuple(features.shape), (1, 1, 144, 216))
        self.assertTrue(torch.isfinite(features).all())
        self.assertEqual(int(features[0, 0, :, 32:-32].mean(dim=1).argmax()), 90)


class ChordDecodingTests(unittest.TestCase):
    def test_major_minor_reduction_removes_extensions_and_inversions_in_every_key(self):
        for root, name in enumerate(chord_model._NOTE_NAMES):
            for degrees, quality in (((0, 4, 7, 11), 'maj'), ((0, 4, 7, 10), 'maj'),
                                     ((0, 3, 7, 10), 'min'), ((0, 4, 7, 2, 9), 'maj'),
                                     ((0, 3), 'min')):
                chord = np.zeros(12, dtype=np.float32)
                chord[(np.asarray(degrees) + root) % 12] = .9
                with self.subTest(root=root, degrees=degrees):
                    self.assertEqual(chord_model._decode_chord(root, (root+7) % 12, chord),
                                     f'{name}:{quality}')
                    self.assertEqual(chord_model._decode_chord(12, root, chord), 'N')

    def test_sus_power_dim_aug_and_ambiguous_thirds_are_unclear_not_no_chord(self):
        for degrees in ((0, 2, 7), (0, 5, 7), (0, 7), (0, 3, 6, 10),
                        (0, 4, 8), (0, 3, 4, 7), (4, 7), ()):
            chord = np.zeros(12, dtype=np.float32)
            chord[list(degrees)] = .9
            with self.subTest(degrees=degrees):
                self.assertEqual(chord_model._decode_chord(0, 0, chord), 'X')
        chord = np.full(12, .2, dtype=np.float32)
        chord[4] = .5
        self.assertEqual(chord_model._decode_chord(0, 0, chord), 'X')

    def test_extension_changes_merge_before_short_event_filtering(self):
        model = _FixedFrames([0]*4, [0, 7, 0, 7],
                             [(0, 4, 7), (0, 4, 7, 11), (0, 4, 7, 10), (0, 4, 7)])
        intervals, labels = chord_model._predict_segment(model, torch.zeros(1, 1, 144, 4))
        self.assertEqual(labels, ['C:maj'])
        np.testing.assert_allclose(intervals, [[0., 20.]])

    def test_short_first_frame_is_removed_using_official_forward_merge(self):
        roots = [12] + [0] * 99
        basses = [12] + [0] * 99
        triad = (0, 4, 7)
        model = _FixedFrames(roots, basses, [triad] * 100)
        intervals, labels = chord_model._predict_segment(model, torch.zeros(1, 1, 144, 100))
        self.assertEqual(labels, ["C:maj"])
        np.testing.assert_allclose(intervals, [[0.0, 20.0]])


class WaveformInferenceTests(unittest.TestCase):
    def setUp(self):
        self.load_patch = patch.object(chord_model, "_load_model", return_value=object())
        self.features_patch = patch.object(
            chord_model, "_cqt_features", side_effect=lambda chunk: torch.zeros(1, 1, 144, 2)
        )
        self.segment_patch = patch.object(
            chord_model,
            "_predict_segment",
            return_value=(np.asarray([[0.0, 20.0]]), ["C:maj"]),
        )
        self.load_patch.start()
        self.features_patch.start()
        self.segment_patch.start()
        self.addCleanup(self.load_patch.stop)
        self.addCleanup(self.features_patch.stop)
        self.addCleanup(self.segment_patch.stop)

    def test_exact_silence_returns_n_without_loading_or_transforming(self):
        with patch.object(chord_model, "_load_model") as load, patch.object(
            chord_model, "_cqt_features"
        ) as transform:
            audio = np.zeros(4410, dtype=np.float32)
            self.assertEqual(
                chord_model.predict_chords(audio),
                [{"chord": "N", "start": 0.0, "dur": 0.2}],
            )
            load.assert_not_called()
            transform.assert_not_called()

    def test_short_audio_is_zero_padded_to_full_chunk_then_clipped(self):
        seen = []
        with patch.object(
            chord_model,
            "_cqt_features",
            side_effect=lambda chunk: seen.append(chunk.copy()) or torch.zeros(1, 1, 144, 2),
        ):
            audio = np.full(3969, 0.25, dtype=np.float32)
            result = chord_model.predict_chords(audio)
        self.assertEqual(len(seen), 1)
        self.assertEqual(len(seen[0]), chord_model.CHUNK_SAMPLES)
        self.assertEqual(float(seen[0][0]), 1.0)
        self.assertTrue(np.all(seen[0][3969:] == 0))
        self.assertAlmostEqual(result[0]["dur"], len(audio) / chord_model.SAMPLE_RATE)

    def test_full_chunk_is_one_segment_with_20_second_duration(self):
        seen = []
        with patch.object(
            chord_model,
            "_cqt_features",
            side_effect=lambda chunk: seen.append(len(chunk)) or torch.zeros(1, 1, 144, 2),
        ):
            result = chord_model.predict_chords(
                np.full(chord_model.CHUNK_SAMPLES, 0.25, dtype=np.float32)
            )
        self.assertEqual(seen, [chord_model.CHUNK_SAMPLES])
        self.assertEqual(result, [{"chord": "C:maj", "start": 0.0, "dur": 20.0}])

    def test_identical_chunks_merge_and_final_interval_clips_to_audio_end(self):
        audio = np.full(chord_model.CHUNK_SAMPLES + 5512, 0.25, dtype=np.float32)
        result = chord_model.predict_chords(audio)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["chord"], "C:maj")
        self.assertEqual(result[0]["start"], 0.0)
        self.assertAlmostEqual(result[0]["dur"], len(audio) / chord_model.SAMPLE_RATE)


if __name__ == "__main__":
    unittest.main()
