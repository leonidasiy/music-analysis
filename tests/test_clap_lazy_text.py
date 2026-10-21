from importlib.metadata import version
from pathlib import Path
from types import ModuleType, SimpleNamespace
import copy
import tempfile
import unittest
from unittest.mock import patch

import torch

import analyzer
import model_assets


class _FakeModel:
    def __init__(self, *, text=False):
        self.is_text = text
        self.eval_calls = 0
        self.devices = []
        self.forward_calls = 0

    def eval(self):
        self.eval_calls += 1
        return self

    def to(self, device):
        self.devices.append(device)
        return self

    def __call__(self, **inputs):
        self.forward_calls += 1
        return SimpleNamespace(text_embeds=torch.tensor([[3.0, 4.0]]))


class _FakeProcessor:
    def __init__(self):
        self.text_calls = 0

    def __call__(self, **kwargs):
        self.text_calls += 1
        return {"input_ids": torch.tensor([[1]])}


class _FakeTransformers:
    def __init__(self, *, text_failures=0):
        self.logging = SimpleNamespace(
            verbosity=17,
            get_verbosity=lambda: self.logging.verbosity,
            set_verbosity_error=lambda: setattr(self.logging, "verbosity", 40),
            set_verbosity=lambda value: setattr(self.logging, "verbosity", value),
        )
        self.processor = _FakeProcessor()
        self.text_model = _FakeModel(text=True)
        self.audio_model = _FakeModel()
        self.calls = {"processor": [], "text": [], "audio": []}
        self.text_failures = text_failures
        module = ModuleType("transformers")
        module.logging = self.logging
        module.ClapProcessor = SimpleNamespace(from_pretrained=self._load_processor)
        module.ClapTextModelWithProjection = SimpleNamespace(from_pretrained=self._load_text)
        module.ClapAudioModelWithProjection = SimpleNamespace(from_pretrained=self._load_audio)
        self.module = module

    def _load_processor(self, *args, **kwargs):
        self.calls["processor"].append((args, kwargs))
        return self.processor

    def _load_text(self, *args, **kwargs):
        self.calls["text"].append((args, kwargs))
        if self.text_failures:
            self.text_failures -= 1
            raise RuntimeError("fixture text load failure")
        return self.text_model

    def _load_audio(self, *args, **kwargs):
        self.calls["audio"].append((args, kwargs))
        return self.audio_model


class ClapLazyTextTests(unittest.TestCase):
    def _cache_key(self, labels):
        return dict(labels=labels, model=analyzer.ASSETS["clap"],
                    transformers=version("transformers"))

    def test_valid_text_cache_skips_text_model_constructor(self):
        labels = ["a recording of piano"]
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory) / "text.pt"
            cached = torch.tensor([[0.6, 0.8]])
            torch.save({"key": self._cache_key(labels), "embeddings": cached}, cache)
            fake = _FakeTransformers()
            with patch.object(analyzer, "_CLAP", None), \
                 patch.object(analyzer, "_CLAP_TEXT_CACHE", str(cache)), \
                 patch.object(analyzer, "clap_snapshot", return_value=Path("fixture")), \
                 patch.object(analyzer, "_device", return_value="cpu"), \
                 patch.dict("sys.modules", {"transformers": fake.module}):
                proc, tm, am = analyzer._load_clap(load_text=False)
                result = analyzer._clap_text_embeddings(proc, tm, labels)
                self.assertIsNone(tm)
                self.assertIs(am, fake.audio_model)
                self.assertTrue(torch.equal(result, cached))
                self.assertEqual(fake.calls["text"], [])
                self.assertEqual(fake.calls["processor"], [(("fixture",), {"local_files_only": True})])
                self.assertEqual(fake.logging.get_verbosity(), 17)

    def test_cache_miss_loads_text_once_and_writes_embeddings(self):
        labels = ["a recording of piano"]
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory) / "text.pt"
            fake = _FakeTransformers()
            with patch.object(analyzer, "_CLAP", None), \
                 patch.object(analyzer, "_CLAP_TEXT_CACHE", str(cache)), \
                 patch.object(analyzer, "clap_snapshot", return_value=Path("fixture")), \
                 patch.object(analyzer, "_device", return_value="cpu"), \
                 patch.dict("sys.modules", {"transformers": fake.module}):
                proc, tm, _ = analyzer._load_clap(load_text=False)
                first = analyzer._clap_text_embeddings(proc, tm, labels)
                second = analyzer._clap_text_embeddings(proc, tm, labels)
                self.assertTrue(torch.equal(first, second))
                self.assertEqual(len(fake.calls["text"]), 1)
                self.assertEqual(fake.processor.text_calls, 1)
                self.assertIs(analyzer._CLAP[1], fake.text_model)
                self.assertEqual(fake.text_model.eval_calls, 1)
                self.assertEqual(fake.text_model.devices, ["cpu"])
                self.assertTrue(cache.is_file())
                self.assertEqual(fake.logging.get_verbosity(), 17)

    def test_lazy_cache_refreshes_for_model_labels_and_legacy_keys(self):
        labels = ["a recording of piano"]
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory) / "text.pt"
            fake = _FakeTransformers()
            with patch.object(analyzer, "_CLAP", None), \
                 patch.object(analyzer, "_CLAP_TEXT_CACHE", str(cache)), \
                 patch.object(analyzer, "ASSETS", copy.deepcopy(model_assets.ASSETS)), \
                 patch.object(analyzer, "clap_snapshot", return_value=Path("fixture")), \
                 patch.object(analyzer, "_device", return_value="cpu"), \
                 patch.dict("sys.modules", {"transformers": fake.module}):
                proc, tm, _ = analyzer._load_clap(load_text=False)
                original_key = self._cache_key(labels)
                torch.save({"key": original_key, "embeddings": torch.tensor([[1.0, 0.0]])}, cache)
                analyzer._clap_text_embeddings(proc, tm, labels)
                self.assertEqual(len(fake.calls["text"]), 0)

                analyzer.ASSETS["clap"]["revision"] = "b" * 40
                analyzer._clap_text_embeddings(proc, tm, labels)
                self.assertEqual(len(fake.calls["text"]), 1)
                self.assertEqual(fake.processor.text_calls, 1)
                self.assertEqual(torch.load(cache, weights_only=True)["key"], self._cache_key(labels))

                new_labels = labels + ["a recording of guitar"]
                analyzer._clap_text_embeddings(proc, tm, new_labels)
                self.assertEqual(len(fake.calls["text"]), 1)
                self.assertEqual(fake.processor.text_calls, 2)
                self.assertEqual(torch.load(cache, weights_only=True)["key"], self._cache_key(new_labels))

                torch.save({"key": "legacy", "embeddings": torch.tensor([[1.0, 0.0]])}, cache)
                analyzer._clap_text_embeddings(proc, tm, new_labels)
                self.assertEqual(fake.processor.text_calls, 3)

    def test_default_loader_contract_includes_text_model_for_benchmark_callers(self):
        fake = _FakeTransformers()
        with patch.object(analyzer, "_CLAP", None), \
             patch.object(analyzer, "clap_snapshot", return_value=Path("fixture")), \
             patch.object(analyzer, "_device", return_value="cpu"), \
             patch.dict("sys.modules", {"transformers": fake.module}):
            proc, text_model, audio_model = analyzer._load_clap()
            self.assertIs(proc, fake.processor)
            self.assertIs(text_model, fake.text_model)
            self.assertIs(audio_model, fake.audio_model)
            self.assertEqual(len(fake.calls["text"]), 1)
            self.assertEqual(text_model.eval_calls, 1)
            self.assertEqual(text_model.devices, ["cpu"])

    def test_failed_lazy_text_load_restores_logging_and_keeps_retryable_partial_state(self):
        labels = ["a recording of piano"]
        with tempfile.TemporaryDirectory() as directory:
            fake = _FakeTransformers(text_failures=1)
            with patch.object(analyzer, "_CLAP", None), \
                 patch.object(analyzer, "_CLAP_TEXT_CACHE", str(Path(directory) / "text.pt")), \
                 patch.object(analyzer, "clap_snapshot", return_value=Path("fixture")), \
                 patch.object(analyzer, "_device", return_value="cpu"), \
                 patch.dict("sys.modules", {"transformers": fake.module}):
                proc, tm, audio_model = analyzer._load_clap(load_text=False)
                partial = analyzer._CLAP
                self.assertIsNone(tm)
                with self.assertRaisesRegex(RuntimeError, "fixture text load failure"):
                    analyzer._clap_text_embeddings(proc, tm, labels)
                self.assertEqual(fake.logging.get_verbosity(), 17)
                self.assertIs(analyzer._CLAP, partial)
                self.assertEqual(analyzer._CLAP, (proc, None, audio_model))

                analyzer._clap_text_embeddings(proc, tm, labels)
                self.assertIs(analyzer._CLAP[1], fake.text_model)
                self.assertEqual(len(fake.calls["text"]), 2)
                self.assertEqual(fake.logging.get_verbosity(), 17)

    def test_instrument_ensemble_requests_text_free_clap_pack(self):
        with patch.object(analyzer, "_load_beats", return_value=object()), \
             patch.object(analyzer, "_beats_scores", return_value=([], {})), \
             patch.object(analyzer, "_load_efficientat", return_value=object()), \
             patch.object(analyzer, "_eff_scores", return_value=([], {})), \
             patch.object(analyzer, "_load_clap", return_value=object()) as load_clap, \
             patch.object(analyzer, "_clap_scores", side_effect=RuntimeError("stop after loader")), \
             self.assertRaisesRegex(RuntimeError, "stop after loader"):
            analyzer._ensemble_instruments([], [], [])
        load_clap.assert_called_once_with(load_text=False)


if __name__ == "__main__":
    unittest.main()
