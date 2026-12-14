import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from research.benchmarks.prepare_guitarset import prepare


class GuitarSetPreparationTests(unittest.TestCase):
    def make_manifest(self, directory):
        archive = directory / "source.zip"
        with zipfile.ZipFile(archive, "w") as source:
            source.writestr("recording.wav", b"fixture recording")
            source.writestr("unselected.wav", b"not part of the pilot")
        member = dict(name="recording.wav", path="audio/recording.wav",
                      sha256=hashlib.sha256(b"fixture recording").hexdigest())
        data = dict(archives=[dict(path=archive.name,
            sha256=hashlib.sha256(archive.read_bytes()).hexdigest(), members=[member])])
        manifest = directory / "manifest.json"
        manifest.write_text(json.dumps(data))
        return manifest, data

    def test_extracts_only_selected_verified_bytes_and_can_repeat(self):
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            manifest, _ = self.make_manifest(directory)
            prepare(manifest)
            prepare(manifest)
            self.assertEqual((directory / "audio/recording.wav").read_bytes(), b"fixture recording")
            self.assertFalse((directory / "audio/unselected.wav").exists())

    def test_rejects_changed_archive_or_member_before_writing(self):
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            manifest, data = self.make_manifest(directory)
            data["archives"][0]["members"][0]["sha256"] = "changed"
            manifest.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, "Member checksum mismatch"):
                prepare(manifest)
            self.assertFalse((directory / "audio").exists())
            with (directory / "source.zip").open("ab") as stream:
                stream.write(b"changed")
            with self.assertRaisesRegex(ValueError, "Archive checksum mismatch"):
                prepare(manifest)

    def test_preserves_changed_existing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            manifest, _ = self.make_manifest(directory)
            prepare(manifest)
            destination = directory / "audio/recording.wav"
            destination.write_bytes(b"keep this")
            with self.assertRaisesRegex(ValueError, "Refusing to overwrite"):
                prepare(manifest)
            self.assertEqual(destination.read_bytes(), b"keep this")
