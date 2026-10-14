import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import generate_analysis
import server


class ServerTests(unittest.TestCase):
    def upload(self):
        return server.app.test_client().post(
            "/analyze", data={"audio": (io.BytesIO(b"audio"), "clip.wav")}
        )

    def test_missing_upload(self):
        response = server.app.test_client().post("/analyze")
        self.assertEqual(response.status_code, 400)

    def test_busy_request_does_not_run_pipeline(self):
        with server.analysis_lock, patch.object(server, "analyze") as analyze:
            self.assertEqual(self.upload().status_code, 409)
            analyze.assert_not_called()

    def test_success_cleans_upload_and_releases_lock(self):
        paths = []

        def analyze(path):
            paths.append(Path(path))
            self.assertEqual(paths[-1].read_bytes(), b"audio")
            # Another client cannot enter the pipeline while this request runs.
            self.assertEqual(self.upload().status_code, 409)
            return {"duration_s": 6}

        with patch.object(server, "analyze", side_effect=analyze):
            response = self.upload()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["file"], "clip.wav")
        self.assertFalse(paths[0].exists())
        self.assertFalse(server.analysis_lock.locked())

    def test_pipeline_failure_cleans_upload_and_allows_retry(self):
        paths = []

        def fail(path):
            paths.append(Path(path))
            raise RuntimeError("decoder failed")

        with patch.object(server, "analyze", side_effect=fail), self.assertLogs(server.app.logger, "ERROR"):
            response = self.upload()
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json["error"], "decoder failed")
        self.assertFalse(paths[0].exists())
        self.assertFalse(server.analysis_lock.locked())
        with patch.object(server, "analyze", return_value={}):
            self.assertEqual(self.upload().status_code, 200)

    def test_save_failure_releases_lock(self):
        with patch("werkzeug.datastructures.FileStorage.save", side_effect=OSError("disk full")), self.assertLogs(server.app.logger, "ERROR"):
            self.assertEqual(self.upload().status_code, 500)
        self.assertFalse(server.analysis_lock.locked())


class GeneratorTests(unittest.TestCase):
    def test_output_uses_shared_pipeline_and_filename(self):
        with tempfile.TemporaryDirectory() as directory:
            audio = Path(directory) / "clip.wav"
            audio.write_bytes(b"audio")
            output = Path(directory) / "nested" / "result.json"
            with patch("sys.argv", ["generate_analysis.py", str(audio), str(output)]), patch("analyzer.analyze", return_value={"duration_s": 6}) as analyze:
                generate_analysis.main()
            analyze.assert_called_once_with(str(audio.resolve()))
            self.assertEqual(json.loads(output.read_text()), {"duration_s": 6, "file": "clip.wav"})
            self.assertEqual(list(output.parent.iterdir()), [output])

    def test_failed_write_preserves_existing_output(self):
        with tempfile.TemporaryDirectory() as directory:
            audio = Path(directory) / "clip.wav"
            audio.write_bytes(b"audio")
            output = Path(directory) / "result.json"
            output.write_text("previous result")
            with patch("sys.argv", ["generate_analysis.py", str(audio), str(output)]), patch("analyzer.analyze", return_value={"score": float("nan")}):
                with self.assertRaises(ValueError):
                    generate_analysis.main()
            self.assertEqual(output.read_text(), "previous result")
            self.assertEqual(set(output.parent.iterdir()), {audio, output})

    def test_input_cannot_be_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            audio = Path(directory) / "clip.wav"
            audio.write_bytes(b"audio")
            with patch("sys.argv", ["generate_analysis.py", str(audio), str(audio)]), patch("analyzer.analyze") as analyze:
                with self.assertRaises(SystemExit) as error:
                    generate_analysis.main()
            self.assertEqual(error.exception.code, 2)
            analyze.assert_not_called()
            self.assertEqual(audio.read_bytes(), b"audio")


if __name__ == "__main__":
    unittest.main()
