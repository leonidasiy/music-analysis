"""Local-only tempo contract; optional smoke uses TEMPO_TEST_CHECKPOINT, never downloads."""
import errno
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch

import numpy as np
import torch

import model_assets
import tempo_model as tempo


VERSIONS = {"beat-this": "1.1.0", "einops": "0.8.2", "rotary-embedding-torch": "0.9.1"}
SHA256 = "38b96e499575734e71f66fa27538ecc5a24f057bdd67e5228b4efff219ac95dc"


class TempoTests(unittest.TestCase):
    def setUp(self):
        self.cache = patch.object(tempo, "_MODEL", None)
        self.cache.start()
        self.addCleanup(self.cache.stop)
        self.wave = np.linspace(-0.1, 0.1, 4096, dtype=np.float32)

    def assert_schema(self, result, status):
        self.assertEqual(set(result), {"tempo_bpm", "tempo_candidates", "tempo_status",
                                       "tempo_reason", "tempo_method", "tempo_model"})
        self.assertEqual(result["tempo_status"], status)
        self.assertEqual(result["tempo_candidates"], [])
        self.assertEqual(result["tempo_model"], "single_final0")
        self.assertEqual(result["tempo_method"], "beat_this_direct")
        json.dumps(result, allow_nan=False)

    def test_events_use_full_precision_median_not_mean(self):
        events = [0.0, 0.47, 0.94, 2.7]
        with patch.object(tempo, "_load_model") as load:
            result = tempo.tempo_from_events(events)
        self.assert_schema(result, "estimated")
        self.assertEqual(result["tempo_bpm"], 60 / np.median(np.diff(events)))
        self.assertIsNone(result["tempo_reason"])
        load.assert_not_called()

    def test_events_never_clip_or_correct_octaves(self):
        for step in (0.1, 0.25, 2.5):
            with self.subTest(step=step):
                result = tempo.tempo_from_events(np.arange(5) * step)
                self.assertEqual(result["tempo_bpm"], 60 / step)

    def test_fewer_than_four_events_is_unclear(self):
        for events in ([], [0], [0, 1], [0, 1, 2]):
            result = tempo.tempo_from_events(events)
            self.assert_schema(result, "unclear")
            self.assertIsNone(result["tempo_bpm"])
            self.assertEqual(result["tempo_reason"], "insufficient_beats: fewer than four beat events")

    def test_events_must_be_finite_nonnegative_strictly_increasing(self):
        for events in ([0, 1, 1, 2], [0, 2, 1, 3], [-1, 0, 1, 2],
                       [0, 1, np.nan, 3], [0, 1, np.inf, 3], [[0, 1, 2, 3]]):
            with self.subTest(events=events), self.assertRaises(ValueError):
                tempo.tempo_from_events(events)

    def test_candidates_are_not_mutable_across_results(self):
        result = tempo.tempo_from_events([0, 1, 2, 3])
        result["tempo_candidates"].append("changed")
        self.assertEqual(tempo.tempo_from_events([0, 1, 2, 3])["tempo_candidates"], [])

    def test_logits_use_real_upstream_direct_postprocessor_at_50fps(self):
        from beat_this.model.postprocessor import Postprocessor
        a = np.full(200, -5.0, dtype=np.float32)
        b = a.copy()
        a[[10, 35, 60, 85, 110, 135, 160, 185]] = 5
        # Adjacent ties are deduplicated by upstream, not a replacement decoder.
        a[11] = 5
        b[[10, 110]] = 4
        expected, _ = Postprocessor(type="minimal", fps=50)(torch.from_numpy(a), torch.from_numpy(b))
        with patch.object(tempo, "_load_model") as load:
            result = tempo.tempo_from_logits(a, b)
        self.assertEqual(result, tempo.tempo_from_events(expected))
        self.assertEqual(result["tempo_bpm"], 120.0)
        load.assert_not_called()

    def test_zero_logit_threshold_is_strict(self):
        for value in (0, -1):
            a = np.full(200, value, dtype=np.float32)
            self.assertEqual(tempo.tempo_from_logits(a, a)["tempo_status"], "unclear")

    def test_malformed_logits_are_rejected_before_postprocessing(self):
        valid = np.zeros(10, dtype=np.float32)
        for a, b in (([], []), (valid, valid[:2]), (valid[None], valid[None]),
                     (valid + np.nan, valid), (valid, valid + np.inf)):
            with self.subTest(a=a, b=b), self.assertRaises(ValueError):
                tempo.tempo_from_logits(a, b)

    def test_nonfinite_float32_conversion_of_logits_is_rejected(self):
        with np.errstate(over="ignore"), self.assertRaises(ValueError):
            tempo.tempo_from_logits(np.full(10, 1e100), np.zeros(10))

    def test_silence_and_dc_do_not_load_backend(self):
        with patch.object(tempo, "_load_model") as load:
            for wave in (np.zeros(200, dtype=np.float32), np.full(200, 0.1, dtype=np.float32)):
                result = tempo.predict_tempo(wave, 44100)
                self.assert_schema(result, "unclear")
                self.assertEqual(result["tempo_reason"], "silent_or_constant_audio")
            load.assert_not_called()

    def test_invalid_audio_rejected_without_loading(self):
        invalid = (np.array([], dtype=np.float32), np.zeros((2, 20), dtype=np.float32),
                   np.array([0, np.nan], dtype=np.float32), np.array([0, np.inf], dtype=np.float32),
                   np.zeros(20, dtype=np.int16), np.zeros(20, dtype=np.complex64))
        with patch.object(tempo, "_load_model") as load:
            for wave in invalid:
                with self.subTest(wave=wave), self.assertRaises((ValueError, TypeError)):
                    tempo.predict_tempo(wave, 22050)
            load.assert_not_called()

    def test_sample_rate_must_be_positive_finite_real(self):
        with patch.object(tempo, "_load_model") as load:
            for sr in (0, -1, np.nan, np.inf, True, "22050", None):
                with self.subTest(sr=sr), self.assertRaises((ValueError, TypeError)):
                    tempo.predict_tempo(self.wave, sr)
            load.assert_not_called()

    def test_original_mono_audio_and_sample_rate_reach_model(self):
        model = MagicMock(return_value=(torch.full((200,), -1.0), torch.full((200,), -1.0)))
        with patch.object(tempo, "_load_model", return_value=model):
            result = tempo.predict_tempo(self.wave, 44100)
        self.assert_schema(result, "unclear")
        self.assertIs(model.call_args.args[0], self.wave)
        self.assertEqual(model.call_args.args[1], 44100)

    def test_ordinary_missing_or_broken_backend_is_unavailable_without_dsp_fallback(self):
        for error in (ImportError("missing backend"), FileNotFoundError("missing checkpoint"),
                      ValueError("checksum mismatch"), RuntimeError("unsupported operation")):
            with self.subTest(error=error), patch.object(tempo, "_load_model", side_effect=error):
                result = tempo.predict_tempo(self.wave, 22050)
            self.assert_schema(result, "unavailable")
            self.assertIsNone(result["tempo_bpm"])
            self.assertTrue(result["tempo_reason"].startswith("backend_unavailable"))

    def test_backend_reason_never_leaks_exception_messages_or_host_paths(self):
        with patch.object(tempo, "_load_model", side_effect=FileNotFoundError("/private/host/secret.ckpt")):
            result = tempo.predict_tempo(self.wave, 22050)
        self.assertEqual(result["tempo_reason"], "backend_unavailable:FileNotFoundError")
        self.assertNotIn("/private", json.dumps(result))

    def test_bad_model_outputs_are_unavailable(self):
        model = MagicMock(return_value=(np.array([np.nan]), np.array([0])))
        with patch.object(tempo, "_load_model", return_value=model):
            self.assertEqual(tempo.predict_tempo(self.wave, 22050)["tempo_status"], "unavailable")

    def test_resource_failures_propagate_instead_of_becoming_estimates(self):
        for error in (MemoryError("cap"), RuntimeError("MPS backend out of memory"),
                      OSError(errno.ENOMEM, "allocation"), OSError(errno.ENOSPC, "disk full")):
            for during_inference in (False, True):
                backend = MagicMock(side_effect=error) if during_inference else None
                kwargs = {"return_value": backend} if during_inference else {"side_effect": error}
                with self.subTest(error=error, inference=during_inference), \
                     patch.object(tempo, "_load_model", **kwargs), self.assertRaises(type(error)):
                    tempo.predict_tempo(self.wave, 22050)

    def test_all_three_runtime_versions_are_enforced(self):
        for package in VERSIONS:
            versions = dict(VERSIONS, **{package: "unexpected"})
            with self.subTest(package=package), patch.object(tempo.metadata, "version", side_effect=versions.__getitem__), \
                 self.assertRaisesRegex(RuntimeError, package):
                tempo._check_versions()
        with patch.object(tempo.metadata, "version", side_effect=VERSIONS.__getitem__) as version:
            tempo._check_versions()
        self.assertEqual({c.args[0] for c in version.call_args_list}, set(VERSIONS))

    def test_logits_readout_checks_versions_without_loading_checkpoint(self):
        with patch.object(tempo, "_check_versions", side_effect=RuntimeError("version drift")), \
             patch.object(tempo, "_load_model") as load, self.assertRaisesRegex(RuntimeError, "version drift"):
            tempo.tempo_from_logits(np.ones(10), np.ones(10))
        load.assert_not_called()

    def test_device_policy_mps_else_cpu_never_cuda(self):
        for available, expected in ((True, "mps"), (False, "cpu")):
            with patch.object(torch.backends.mps, "is_available", return_value=available):
                self.assertEqual(str(tempo._device()), expected)

    def test_asset_manifest_and_preparation_cli_include_fixed_local_model(self):
        asset = model_assets.ASSETS["beat_this"]
        self.assertEqual(asset["sha256"], SHA256)
        self.assertEqual(asset["path"], "tempo_weights/single_final0.ckpt")
        self.assertEqual(asset["url"], "https://huggingface.co/oulianov/beat_this/resolve/fea475438eb3b8e509c7661a44f1ca97ffbe9829/single_final0.ckpt")
        with patch("sys.argv", ["model_assets.py"]), patch.object(model_assets, "checkpoint") as checkpoint, \
             patch.object(model_assets, "clap_snapshot"), patch("sys.stdout", new_callable=io.StringIO):
            model_assets.main()
        self.assertIn(unittest.mock.call("beat_this", download=False), checkpoint.call_args_list)

    def test_missing_or_changed_asset_never_deserializes_or_uses_upstream_network(self):
        import beat_this.inference as upstream
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(model_assets, "ROOT", Path(directory)), \
                 patch.object(torch, "load") as deserialize, patch.object(upstream, "load_model") as load, \
                 patch.object(torch.hub, "load_state_dict_from_url") as network:
                with self.assertRaises(FileNotFoundError):
                    tempo._load_model()
                file = Path(directory) / model_assets.ASSETS["beat_this"]["path"]
                file.parent.mkdir()
                file.write_bytes(b"changed")
                with self.assertRaisesRegex(ValueError, "checksum mismatch"):
                    tempo._load_model()
                deserialize.assert_not_called()
                load.assert_not_called()
                network.assert_not_called()

    def test_disappearing_verified_asset_does_not_enter_upstream_loader(self):
        import beat_this.inference as upstream
        with tempfile.TemporaryDirectory() as directory, \
             patch.object(tempo, "checkpoint", return_value=Path(directory) / "gone.ckpt"), \
             patch.object(upstream, "load_model") as load, patch.object(torch.hub, "load_state_dict_from_url") as network:
            with self.assertRaises(FileNotFoundError):
                tempo._load_model()
            load.assert_not_called()
            network.assert_not_called()

    def test_changed_file_after_checkpoint_verification_is_checked_again(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "changed.ckpt"
            path.write_bytes(b"changed after first verification")
            with patch.object(tempo, "checkpoint", return_value=path), patch.object(torch, "load") as deserialize:
                with self.assertRaisesRegex(ValueError, "checksum mismatch"):
                    tempo._load_model()
                deserialize.assert_not_called()

    def test_checkpoint_metadata_must_explicitly_match_single_split(self):
        valid = {"state_dict": {}, "hyper_parameters": {}, "datamodule_hyper_parameters": {"fold": None, "no_val": False}}
        for dm in ({}, {"fold": 0, "no_val": False}, {"fold": None, "no_val": True}, {"fold": None, "no_val": 0}):
            payload = dict(valid, datamodule_hyper_parameters=dm)
            with self.subTest(dm=dm), self.assertRaisesRegex(ValueError, "metadata"):
                tempo._validate_payload(payload)
        tempo._validate_payload(valid)
        for payload in ({}, {"state_dict": [], "hyper_parameters": {}, "datamodule_hyper_parameters": valid["datamodule_hyper_parameters"]}):
            with self.assertRaises(ValueError):
                tempo._validate_payload(payload)

    def test_loader_safe_stream_and_cached_only_after_success(self):
        content = b"verified fixture, deserialization mocked"
        payload = {"state_dict": {}, "hyper_parameters": {}, "datamodule_hyper_parameters": {"fold": None, "no_val": False}}
        model = object()
        def deserialize(stream, **kwargs):
            self.assertEqual(kwargs, {"map_location": "cpu", "weights_only": True})
            self.assertEqual(stream.read(), content)
            return payload
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.ckpt"
            path.write_bytes(content)
            with patch.object(tempo, "checkpoint", return_value=path) as checkpoint, \
                 patch.object(tempo, "CHECKPOINT_SHA256", hashlib.sha256(content).hexdigest()), \
                 patch.object(torch, "load", side_effect=deserialize) as load, \
                 patch.object(tempo, "_build_audio2frames", side_effect=[RuntimeError("failed build"), model]) as build:
                with self.assertRaisesRegex(RuntimeError, "failed build"):
                    tempo._load_model()
                self.assertIsNone(tempo._MODEL)
                self.assertIs(tempo._load_model(), model)
                self.assertIs(tempo._load_model(), model)
                self.assertEqual(load.call_count, 2)
                self.assertEqual(build.call_count, 2)
                checkpoint.assert_called_with("beat_this")

    def test_build_reuses_upstream_audio_methods_without_calling_network_capable_init(self):
        import beat_this.inference as upstream
        payload = {"hyper_parameters": {"n_layers": 6, "training_only": 1},
                   "state_dict": {"model.layer.weight": torch.zeros(1)}}
        import inspect
        network = MagicMock()
        factory = MagicMock()
        factory.__signature__ = inspect.signature(upstream.BeatThis)
        with patch.object(upstream, "load_model", network), patch.object(upstream.Audio2Frames, "__init__", side_effect=AssertionError("unsafe init")), \
             patch.object(upstream, "BeatThis", factory), \
             patch.object(upstream, "LogMelSpect", return_value=MagicMock()):
            model = tempo._build_audio2frames(payload, torch.device("cpu"))
            self.assertIsInstance(model, upstream.Audio2Frames)
            self.assertFalse(model.float16)
            self.assertEqual(model.device, torch.device("cpu"))
            self.assertIs(model.signal2spect.__func__, upstream.Audio2Frames.signal2spect)
            network.assert_not_called()
            factory.assert_called_once_with(n_layers=6)
            factory.return_value.load_state_dict.assert_called_once()
            self.assertEqual(factory.return_value.load_state_dict.call_args.kwargs, {"strict": True})
            self.assertEqual(set(factory.return_value.load_state_dict.call_args.args[0]), {"layer.weight"})
            factory.return_value.to.assert_called_once_with(device=torch.device("cpu"), dtype=torch.float32)

    def test_loader_version_failure_precedes_checkpoint_or_deserialization(self):
        with patch.object(tempo, "_check_versions", side_effect=RuntimeError("version drift")), \
             patch.object(tempo, "checkpoint") as checkpoint, patch.object(torch, "load") as load:
            with self.assertRaisesRegex(RuntimeError, "version drift"):
                tempo._load_model()
            checkpoint.assert_not_called()
            load.assert_not_called()

    def test_nonfinite_derived_event_tempo_is_rejected(self):
        for events in ([0, 1e-310, 2e-310, 3e-310], [0, 1e308, 1.5e308, 1.7e308]):
            if events[1] < 1:
                with self.assertRaises(ValueError):
                    tempo.tempo_from_events(events)
            else:
                self.assertGreater(tempo.tempo_from_events(events)["tempo_bpm"], 0)

    @unittest.skipUnless(os.environ.get("TEMPO_TEST_CHECKPOINT"), "set existing verified TEMPO_TEST_CHECKPOINT for real smoke")
    def test_real_checkpoint_load_and_synthetic_original_rate_inference(self):
        import beat_this.inference as upstream
        path = Path(os.environ["TEMPO_TEST_CHECKPOINT"])
        with patch.object(model_assets, "ROOT", path.parent), \
             patch.dict(model_assets.ASSETS, {"beat_this": dict(model_assets.ASSETS["beat_this"], path=path.name)}), \
             patch.object(upstream, "load_model", side_effect=AssertionError("upstream reload forbidden")), \
             patch.object(torch.hub, "load_state_dict_from_url", side_effect=AssertionError("network forbidden")):
            sr = 44100
            wave = np.zeros(sr * 8, dtype=np.float32)
            for at in np.arange(0.25, 8, 0.5):
                start = int(at * sr)
                wave[start:start + 100] = np.hanning(100).astype(np.float32) * 0.8
            model = tempo._load_model()
            result = tempo.predict_tempo(wave, sr)
            self.assert_schema(result, "estimated")
            self.assertEqual(result["tempo_bpm"], 120.0)
            model = tempo._load_model()
            self.assertEqual(str(model.device), "mps" if torch.backends.mps.is_available() else "cpu")
            self.assertFalse(model.float16)
            self.assertEqual({p.dtype for p in model.model.parameters()}, {torch.float32})
            self.assertFalse(model.model.training)
            print("REAL_TEMPO_SMOKE", json.dumps(result), "device", model.device)


if __name__ == "__main__":
    unittest.main()
