import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from research import benchmark
import server
from flask import Response


class BenchmarkTests(unittest.TestCase):
    def setUp(self):
        for name in ("checkpoint", "clap_snapshot"):
            preparation = patch(f"model_assets.{name}")
            preparation.start()
            self.addCleanup(preparation.stop)

    def test_bad_annotations_rejected_before_running_models(self):
        for expected in ({"keys": "C major"}, {"instruments": [3]}, {"tempo_bpm": True},
                         {"tempo_bpm": float("nan")}, {"typo": 120}, {"chord": ""}):
            with self.subTest(expected=expected), self.assertRaises(ValueError):
                benchmark.validate_expected(expected)

    def test_metrics_keep_octave_errors_separate_and_count_false_positives(self):
        report = dict(tempo_bpm=120, duration_s=10, key={"key": "C major"},
            key_candidates=[{"key": "C major"}, {"key": "A minor"}],
            chords=[{"chord": "Cmaj", "dur": 6}, {"chord": "Amin", "dur": 4}],
            global_instruments=[{"instrument": "Piano"}, {"instrument": "Flute"}])
        scores = benchmark.score_report(report, dict(tempo_bpm=60, keys=["A minor"],
            chord="Cmaj", instruments=["piano", "guitar"]))
        self.assertEqual(scores["tempo_relative_error"], 1)
        self.assertEqual(scores["tempo_octave_relative_error"], 0)
        self.assertFalse(scores["key_top1_correct"])
        self.assertTrue(scores["key_top5_correct"])
        self.assertEqual(scores["expected_chord_time_fraction"], 0.6)
        self.assertEqual(scores["instrument_precision"], 0.5)
        self.assertEqual(scores["instrument_recall"], 0.5)
        self.assertEqual(scores["instrument_false_positives"], 1)

    def test_synthetic_generation_is_deterministic(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            first = benchmark.synthetic_cases(Path(a))
            second = benchmark.synthetic_cases(Path(b))
            self.assertEqual(len(first), 3)
            self.assertEqual([c["audio"].read_bytes() for c in first], [c["audio"].read_bytes() for c in second])

    def test_chord_smoke_score_accepts_native_notation_without_loosening_quality(self):
        report = dict(duration_s=10, chords=[
            {"chord": "C:maj", "dur": 4}, {"chord": "Cmaj", "dur": 2},
            {"chord": "C:min", "dur": 2}, {"chord": "C:maj7", "dur": 2}])
        for expected in ("Cmaj", "C:maj"):
            self.assertEqual(benchmark.score_report(report, {"chord": expected})
                             ["expected_chord_time_fraction"], 0.6)

    def test_tempo_abstention_keeps_case_and_records_missing_estimate(self):
        scores = benchmark.score_report({"tempo_bpm": None}, {"tempo_bpm": 120})
        self.assertFalse(scores["tempo_estimate_available"])
        self.assertIsNone(scores["tempo_relative_error"])
        self.assertIsNone(scores["tempo_octave_relative_error"])

    def test_manifest_rejects_empty_corpus_and_changed_audio(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_text('{"cases": []}')
            with self.assertRaisesRegex(ValueError, "no labeled recordings"):
                benchmark.load_cases(path)
            (path.parent / "audio.wav").write_bytes(b"changed")
            path.write_text(json.dumps(dict(cases=[dict(id="sample", audio="audio.wav",
                sha256="wrong", license="owned", expected={"tempo_bpm": 120})])))
            with self.assertRaisesRegex(ValueError, "checksum mismatch"):
                benchmark.load_cases(path)

    def make_manifest(self, directory):
        audio = directory / "audio.wav"
        audio.write_bytes(b"fixture audio; inference is mocked")
        annotation = directory / "reference.json"
        annotation.write_text('{"tempo": 120, "review": "ambiguous half tempo"}\n')
        provenance = {kind: dict(source="https://example.org/fixture-v1", license="Fixture only",
                                 attribution="Test author") for kind in ("audio", "annotations")}
        case = dict(id="fixture", audio=audio.name, sha256=hashlib.sha256(audio.read_bytes()).hexdigest(),
            license="Fixture only", expected={"tempo_bpm": 120}, provenance=provenance,
            annotation_files=[dict(path=annotation.name, sha256=hashlib.sha256(annotation.read_bytes()).hexdigest())],
            source_track="fixture-source", split="held-out", ambiguity="Half tempo also plausible")
        manifest = directory / "manifest.json"
        manifest.write_text(json.dumps(dict(description="Fixture corpus", cases=[case])))
        return manifest

    def test_provenance_and_annotation_hashes_checked_before_inference(self):
        with tempfile.TemporaryDirectory() as directory:
            manifest = self.make_manifest(Path(directory))
            data = json.loads(manifest.read_text())
            data["cases"][0]["provenance"]["annotations"]["license"] = " "
            manifest.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, "annotations provenance"):
                benchmark.load_cases(manifest)
            manifest = self.make_manifest(Path(directory))
            (manifest.parent / "reference.json").write_text("changed")
            with self.assertRaisesRegex(ValueError, "Annotation checksum mismatch"):
                benchmark.load_cases(manifest)

    def test_archive_can_be_rescored_without_inputs_or_model_calls(self):
        report = dict(duration_s=16, tempo_bpm=120, key={"key": "C major"},
                      chords=[{"chord": "Cmaj", "dur": 16}],
                      global_instruments=[{"instrument": "Piano", "score": 0.7}],
                      sections=[{"start": 0, "end": 16, "energy": 0.3}])
        def analyze(audio, output):
            output.write_text(json.dumps(report))
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            manifest = self.make_manifest(directory)
            original = manifest.read_bytes()
            output = directory / "run.json"
            with patch("sys.argv", ["research/benchmark.py", "--manifest", str(manifest), "--output", str(output)]), \
                 patch.object(server, "run_analysis", side_effect=analyze) as model:
                benchmark.main()
                model.assert_called_once()
            manifest.unlink()
            (directory / "reference.json").unlink()
            (directory / "audio.wav").unlink()
            saved = json.loads(output.read_text())
            self.assertEqual(saved["schema_version"], 2)
            self.assertEqual(saved["state"], "finished")
            self.assertEqual(len(saved["model_assets"]["clap"]["revision"]), 40)
            self.assertIn("clap/pytorch_model.bin", saved["model_assets_sha256"])
            self.assertEqual(saved["manifest"]["sha256"], hashlib.sha256(original).hexdigest())
            self.assertEqual(saved["manifest"]["text"].encode(), original)
            case = saved["cases"][0]
            self.assertEqual(case["report"], dict(report, file="benchmark.wav"))
            self.assertEqual(case["scores"], benchmark.score_report(case["report"], case["reference"]["expected"]))
            self.assertEqual(case["reference"]["split"], "held-out")
            self.assertEqual(case["reference"]["provenance"]["annotations"]["attribution"], "Test author")
            annotation = case["reference"]["annotation_artifacts"][0]
            self.assertEqual(hashlib.sha256(annotation["text"].encode()).hexdigest(), annotation["sha256"])
            self.assertEqual(output.stat().st_mode & 0o777, 0o600)

    def test_failed_predictions_and_http_failures_are_retained_and_do_not_stop_next_case(self):
        calls = 0
        def invalid_report(audio, output):
            nonlocal calls
            calls += 1
            if calls == 1:
                raise subprocess.CalledProcessError(3, "worker")
            output.write_text('{"duration_s": 16, "key": {"key": "C major"}}')
        with tempfile.TemporaryDirectory() as directory:
            manifest = self.make_manifest(Path(directory))
            cases = benchmark.load_cases(manifest) * 3
            with patch.object(server, "run_analysis", side_effect=invalid_report):
                saved = list(benchmark.run_cases(cases))
            self.assertEqual(len(saved), 3)
            self.assertEqual(saved[0]["status"], 422)
            self.assertEqual(saved[0]["response"]["error_code"], "invalid_audio")
            self.assertEqual(saved[1]["error_code"], "scoring_failed")
            self.assertIn("duration_s", saved[1]["report"])
            self.assertEqual(saved[2]["error_code"], "scoring_failed")

    def test_transport_and_non_json_errors_remain_visible(self):
        with tempfile.TemporaryDirectory() as directory:
            cases = benchmark.load_cases(self.make_manifest(Path(directory))) * 2
            with patch("flask.testing.FlaskClient.post", side_effect=[RuntimeError("fixture"),
                    Response("Unavailable", status=503, content_type="text/plain")]):
                saved = list(benchmark.run_cases(cases))
            self.assertEqual(saved[0]["error_code"], "request_failed")
            self.assertIsNone(saved[0]["status"])
            self.assertEqual(saved[1]["response"], "Unavailable")
            self.assertEqual(saved[1]["error_code"], "http_error")

    def test_checkpoint_survives_interruption_and_existing_output_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            manifest = self.make_manifest(directory)
            output = directory / "run.json"
            def interrupted(cases):
                yield dict(id="finished-first", status=200, report={"complete": True})
                raise KeyboardInterrupt()
            args = ["research/benchmark.py", "--manifest", str(manifest), "--output", str(output)]
            with patch("sys.argv", args), patch.object(benchmark, "run_cases", side_effect=interrupted):
                with self.assertRaises(KeyboardInterrupt):
                    benchmark.main()
            original = output.read_bytes()
            saved = json.loads(original)
            self.assertEqual(saved["state"], "interrupted")
            self.assertEqual(saved["cases"][0]["report"], {"complete": True})
            with patch("sys.argv", args), patch.object(benchmark, "run_cases") as run:
                with self.assertRaises(SystemExit):
                    benchmark.main()
                run.assert_not_called()
            self.assertEqual(output.read_bytes(), original)

    def test_changed_model_asset_prevents_admission_and_does_not_create_a_run_archive(self):
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            manifest = self.make_manifest(directory)
            output = directory / "run.json"
            with patch("sys.argv", ["research/benchmark.py", "--manifest", str(manifest), "--output", str(output)]), \
                 patch("model_assets.checkpoint", side_effect=ValueError("Model asset checksum mismatch")), \
                 patch.object(benchmark, "run_cases") as run:
                with self.assertRaisesRegex(ValueError, "checksum mismatch"):
                    benchmark.main()
                run.assert_not_called()
                self.assertFalse(output.exists())
