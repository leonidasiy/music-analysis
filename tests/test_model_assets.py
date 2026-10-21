import copy
import hashlib
import io
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch

import analyzer
import model_assets
import torch


class ModelAssetTests(unittest.TestCase):
    def test_missing_and_changed_checkpoints_fail_before_loading_or_network(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "model.pt"
            assets = {"beats": dict(path=path.name, url="https://example.org/model", sha256="incorrect")}
            with patch.object(model_assets, "ROOT", path.parent), patch.object(model_assets, "ASSETS", assets), \
                 patch.object(model_assets, "urlopen") as network, patch.object(torch, "load") as load, \
                 patch.object(analyzer, "_BEATS", None):
                with self.assertRaisesRegex(FileNotFoundError, "--download"):
                    analyzer._load_beats()
                path.write_bytes(b"changed")
                with self.assertRaisesRegex(ValueError, "checksum mismatch"):
                    analyzer._load_beats()
                network.assert_not_called()
                load.assert_not_called()

    def test_download_is_verified_before_installation_and_failure_leaves_no_partial_file(self):
        content = b"fixture checkpoint"
        digest = hashlib.sha256(content).hexdigest()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            assets = {"beats": dict(path="model.pt", url="https://example.org/model", sha256=digest)}
            with patch.object(model_assets, "ROOT", root), patch.object(model_assets, "ASSETS", assets):
                with patch.object(model_assets, "urlopen", return_value=io.BytesIO(b"wrong")):
                    with self.assertRaises(ValueError):
                        model_assets.checkpoint("beats", download=True)
                self.assertEqual(list(root.iterdir()), [])
                with patch.object(model_assets, "urlopen", side_effect=OSError("network unavailable")):
                    with self.assertRaises(OSError):
                        model_assets.checkpoint("beats", download=True)
                self.assertEqual(list(root.iterdir()), [])
                with patch.object(model_assets, "urlopen", return_value=io.BytesIO(content)) as network:
                    path = model_assets.checkpoint("beats", download=True)
                    self.assertEqual(path.read_bytes(), content)
                    network.assert_called_once_with(assets["beats"]["url"], timeout=60)
                path.write_bytes(b"changed")
                with patch.object(model_assets, "urlopen") as network, self.assertRaises(ValueError):
                    model_assets.checkpoint("beats", download=True)
                network.assert_not_called()
                self.assertEqual(path.read_bytes(), b"changed")

    def test_clap_files_are_checked_at_the_exact_revision_offline_by_default(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            files = {name: hashlib.sha256(name.encode()).hexdigest() for name in ("config.json", "pytorch_model.bin")}
            for name in files:
                (root / name).write_bytes(name.encode())
            asset = dict(repo_id="fixture/model", revision="a" * 40, files=files)
            with patch.object(model_assets, "ASSETS", {"clap": asset}), \
                 patch("huggingface_hub.hf_hub_download", side_effect=lambda repo, name, **kw: str(root / name)) as fetch:
                self.assertEqual(model_assets.clap_snapshot(), root)
                for call in fetch.call_args_list:
                    self.assertEqual(call.kwargs, dict(revision=asset["revision"], local_files_only=True))
                fetch.reset_mock()
                model_assets.clap_snapshot(download=True)
                self.assertTrue(all(call.kwargs["local_files_only"] is False for call in fetch.call_args_list))
                (root / "pytorch_model.bin").write_bytes(b"changed")
                with self.assertRaisesRegex(ValueError, "checksum mismatch"):
                    model_assets.clap_snapshot()

    def test_efficientat_loads_strictly_without_upstream_download_or_fallback(self):
        original_directory = os.getcwd()
        factory = MagicMock()
        modules = {"models.mn.model": SimpleNamespace(get_model=factory),
                   "models.preprocess": SimpleNamespace(AugmentMelSTFT=MagicMock()),
                   "helpers.utils": SimpleNamespace(NAME_TO_WIDTH=lambda name: 4, labels=["fixture"])}
        with patch.dict("sys.modules", modules), patch.object(analyzer, "checkpoint", return_value=Path("weights.pt")), \
             patch.object(analyzer, "_device", return_value="cpu"), patch.object(torch, "load", return_value={"fixture": 1}) as load:
            for failure in (None, RuntimeError("incompatible state dict")):
                with patch.object(analyzer, "_EFF", None):
                    factory.return_value.load_state_dict.side_effect = failure
                    if failure:
                        with self.assertRaisesRegex(RuntimeError, "incompatible"):
                            analyzer._load_efficientat()
                        self.assertIsNone(analyzer._EFF)
                    else:
                        analyzer._load_efficientat()
                    self.assertEqual(os.getcwd(), original_directory)
                    self.assertNotIn("pretrained_name", factory.call_args.kwargs)
                    load.assert_called_with(Path("weights.pt"), map_location="cpu", weights_only=True)
                    factory.return_value.load_state_dict.assert_called_with({"fixture": 1})

    def test_clap_loads_only_verified_local_files_and_restores_logging_on_failure(self):
        import transformers

        verbosity = transformers.logging.get_verbosity()
        with patch.object(analyzer, "_CLAP", None), patch.object(analyzer, "clap_snapshot", return_value=Path("fixture")), \
             patch.object(analyzer, "_device", return_value="cpu"), \
             patch.object(transformers.ClapProcessor, "from_pretrained") as processor, \
             patch.object(transformers.ClapTextModelWithProjection, "from_pretrained") as text, \
             patch.object(transformers.ClapAudioModelWithProjection, "from_pretrained") as audio:
            analyzer._load_clap()
            processor.assert_called_once_with("fixture", local_files_only=True)
            for loader in (text, audio):
                loader.assert_called_once_with("fixture", local_files_only=True, use_safetensors=False)
            self.assertEqual(transformers.logging.get_verbosity(), verbosity)
            analyzer._CLAP = None
            text.side_effect = RuntimeError("fixture failure")
            with self.assertRaises(RuntimeError):
                analyzer._load_clap()
            self.assertIsNone(analyzer._CLAP)
            self.assertEqual(transformers.logging.get_verbosity(), verbosity)

    def test_text_embeddings_refresh_for_changed_model_labels_and_legacy_cache(self):
        processor = MagicMock(return_value={"input_ids": torch.tensor([[1]])})
        text = MagicMock(return_value=SimpleNamespace(text_embeds=torch.tensor([[1., 2.]])))
        with tempfile.TemporaryDirectory() as directory, \
             patch.object(analyzer, "_CLAP_TEXT_CACHE", str(Path(directory) / "text.pt")), \
             patch.object(analyzer, "_device", return_value="cpu"), \
             patch.object(analyzer, "ASSETS", copy.deepcopy(model_assets.ASSETS)):
            labels = ["a recording of piano"]
            first = analyzer._clap_text_embeddings(processor, text, labels)
            second = analyzer._clap_text_embeddings(processor, text, labels)
            self.assertTrue(torch.equal(first, second))
            self.assertEqual(text.call_count, 1)
            analyzer.ASSETS["clap"]["revision"] = "b" * 40
            analyzer._clap_text_embeddings(processor, text, labels)
            self.assertEqual(text.call_count, 2)
            analyzer._clap_text_embeddings(processor, text, labels + ["a recording of guitar"])
            self.assertEqual(text.call_count, 3)
            torch.save(dict(key="|".join(labels), embeddings=first), analyzer._CLAP_TEXT_CACHE)
            analyzer._clap_text_embeddings(processor, text, labels)
            self.assertEqual(text.call_count, 4)


if __name__ == "__main__":
    unittest.main()
