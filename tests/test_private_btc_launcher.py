import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


APP = Path(__file__).resolve().parents[1]
LAUNCHER = APP / "research/run_private_btc.py"
PIN = "e0a12ca6d881f81e01dfb459b4836ec7dac8d8f87b0170a412b5807256b3a1fc"
ACK = "research-only-noncommercial"


class PrivateBtcLauncherTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.checkpoint = self.root / "checkpoint.bin"
        self.checkpoint.write_bytes(b"test checkpoint fixture")
        self.config = self.root / "config.json"
        self.write_config()

    def write_config(self, ack=ACK, checkpoint=None):
        self.config.write_text(json.dumps({"ack": ack, "checkpoint": str(checkpoint or self.checkpoint)}))

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(LAUNCHER), "--config", str(self.config), *args],
                              text=True, capture_output=True, env={**os.environ, "PYTHONPATH": str(APP)})

    def test_check_accepts_only_pinned_checkpoint_and_ack_without_model_import(self):
        self.checkpoint.write_bytes(b"pinned fixture")
        # Adapt the pin only inside this isolated fixture process.
        digest = hashlib.sha256(self.checkpoint.read_bytes()).hexdigest()
        code = ("import hashlib,sys; from research import run_private_btc as m; "
                "m.CHECKPOINT_SHA256=hashlib.sha256(b'pinned fixture').hexdigest(); "
                "sys.exit(m.main(['--config',sys.argv[1],'--check']))")
        proc = subprocess.run([sys.executable, "-c", code, str(self.config)],
                              cwd=APP, text=True, capture_output=True)
        self.assertEqual(digest, hashlib.sha256(b"pinned fixture").hexdigest())
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("ready", proc.stdout.lower())
        self.assertNotIn("torch", proc.stdout + proc.stderr)

    def test_wrong_ack_fails_closed(self):
        self.write_config(ack="")
        proc = self.run_cli("--check")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("acknowledgement", proc.stderr.lower())

    def test_wrong_hash_fails_closed(self):
        proc = self.run_cli("--check")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("sha256", proc.stderr.lower())

    def test_port_range_is_validated(self):
        proc = self.run_cli("--check", "--port", "65536")
        self.assertNotEqual(proc.returncode, 0)

    def test_import_has_no_numerical_dependencies(self):
        proc = subprocess.run([sys.executable, "-c", "from research import run_private_btc; import sys; print('torch' in sys.modules, 'librosa' in sys.modules)"],
                              cwd=APP, text=True, capture_output=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("False False", proc.stdout)

    def test_cli_checkpoint_requires_explicit_ack(self):
        proc = subprocess.run([sys.executable, str(LAUNCHER), "--checkpoint", str(self.checkpoint), "--check"],
                              text=True, capture_output=True)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("--ack", proc.stderr)


if __name__ == "__main__":
    unittest.main()
