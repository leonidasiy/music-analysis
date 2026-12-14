import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("prepare_openmic", Path(__file__).parents[1]/"research/benchmarks/prepare_openmic.py")
preparer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(preparer)


class OpenMicPreparationTests(unittest.TestCase):
    def fixture(self, root):
        archive = root/"source.tgz"
        with tarfile.open(archive, "w:gz") as stream:
            for name, content in (("audio/chosen.ogg", b"selected fixture"), ("audio/other.ogg", b"unused")):
                entry = tarfile.TarInfo(name)
                entry.size = len(content)
                stream.addfile(entry, io.BytesIO(content))
        case = dict(id="chosen", archive_member="audio/chosen.ogg", audio="pilot/chosen.ogg",
                    sha256=hashlib.sha256(b"selected fixture").hexdigest(),
                    metadata={"license_url": "http://creativecommons.org/licenses/by/4.0/"})
        data = dict(archive={"path": "source.tgz", "sha256": hashlib.sha256(archive.read_bytes()).hexdigest()}, cases=[case])
        manifest = root/"manifest.json"
        manifest.write_text(json.dumps(data))
        return manifest, data

    def test_extracts_only_selected_and_preserves_identical_file(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            manifest, _ = self.fixture(root)
            preparer.prepare(manifest)
            preparer.prepare(manifest)
            self.assertEqual((root/"pilot/chosen.ogg").read_bytes(), b"selected fixture")
            self.assertFalse((root/"pilot/other.ogg").exists())

    def test_rejects_changed_archive_member_or_unapproved_license(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            manifest, data = self.fixture(root)
            data["cases"][0]["sha256"] = "wrong"
            manifest.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, "Audio checksum mismatch"):
                preparer.prepare(manifest)
            self.assertFalse((root/"pilot/chosen.ogg").exists())
            manifest, data = self.fixture(root)
            data["cases"][0]["metadata"]["license_url"] = "noncommercial"
            manifest.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, "license outside"):
                preparer.prepare(manifest)
            manifest, _ = self.fixture(root)
            (root/"source.tgz").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "archive checksum"):
                preparer.prepare(manifest)

    def test_refuses_overwrite_and_missing_members(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            manifest, data = self.fixture(root)
            preparer.prepare(manifest)
            destination = root/"pilot/chosen.ogg"
            destination.write_bytes(b"user changes")
            with self.assertRaisesRegex(ValueError, "Refusing to overwrite"):
                preparer.prepare(manifest)
            self.assertEqual(destination.read_bytes(), b"user changes")
            data["cases"][0]["archive_member"] = "missing.ogg"
            manifest.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, "Missing audio members"):
                preparer.prepare(manifest)


if __name__ == "__main__":
    unittest.main()
