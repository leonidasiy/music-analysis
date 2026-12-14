"""Moved research commands remain usable without a caller-supplied PYTHONPATH."""
import os
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ResearchCommandTests(unittest.TestCase):
    def test_help_from_outside_the_repository(self):
        environment = {key: value for key, value in os.environ.items() if key != "PYTHONPATH"}
        with tempfile.TemporaryDirectory() as directory:
            for command in ("benchmark.py", "benchmark_instruments.py", "run_private_btc.py",
                            "run_private_chords.py", "benchmarks/evaluate_chords.py",
                            "benchmarks/evaluate_clap_fusion.py"):
                with self.subTest(command=command):
                    result = subprocess.run(
                        [sys.executable, "-B", str(ROOT / "research" / command), "--help"],
                        cwd=directory, env=environment, capture_output=True, text=True, timeout=60,
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn("usage:", result.stdout)

    def test_private_btc_default_config_stays_at_repository_root(self):
        from research.run_private_btc import parser

        self.assertEqual(Path(parser().parse_args([]).config), ROOT / ".env.private-btc")

    def test_frozen_manifests_pin_the_relocated_prior_selections(self):
        for path in (ROOT / "research/benchmarks").glob("*.json"):
            data = json.loads(path.read_text())
            previous = data.get("previous_selections", [])
            if "previous_selection" in data:
                previous = [data["previous_selection"]]
            for reference in previous:
                with self.subTest(manifest=path.name, previous=reference["path"]):
                    actual = hashlib.sha256((path.parent / reference["path"]).read_bytes()).hexdigest()
                    self.assertEqual(actual, reference["sha256"])


if __name__ == "__main__":
    unittest.main()
