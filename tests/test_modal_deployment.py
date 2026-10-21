import importlib.util
import os
from pathlib import Path
import unittest
from unittest.mock import patch

from flask import Flask


@unittest.skipUnless(importlib.util.find_spec("modal"), "Install requirements-deploy.txt to check Modal deployment")
class ModalDeploymentTests(unittest.TestCase):
    def make_app(self):
        import modal_app

        app = Flask(__name__)
        app.add_url_rule("/", endpoint="index", view_func=lambda: "ready")
        app.add_url_rule("/analyze", endpoint="analyze", view_func=lambda: "analysis accepted", methods=["POST"])
        with patch("server.app", app):
            return modal_app.web.local()

    @patch.dict(os.environ, {"APP_USERNAME": "listener", "APP_PASSWORD": "test-password-π",
                            "APP_SESSION_SECRET": "test-only-session-secret"})
    def test_login_protects_page_and_analysis(self):
        app = self.make_app()
        for path, method in [("/", "GET"), ("/analyze", "POST")]:
            for auth in (None, ("wrong", "test-password-π"), ("listener", "wrong")):
                client = app.test_client()
                response = client.open(path, method=method, auth=auth)
                self.assertEqual(response.status_code, 401)
                self.assertIn('Basic realm="Sonic Microscopy"', response.headers["WWW-Authenticate"])
            client = app.test_client()
            response = client.open(path, method=method, base_url="https://localhost",
                auth=("listener", "test-password-π"))
            self.assertEqual(response.status_code, 200)
            for attribute in ("__Host-sonic-session=", "Expires=", "Secure", "HttpOnly", "SameSite=Lax"):
                self.assertIn(attribute, response.headers["Set-Cookie"])
            self.assertEqual(app.permanent_session_lifetime.days, 30)
            self.assertFalse(app.config["SESSION_REFRESH_EACH_REQUEST"])
            self.assertEqual(client.open(path, method=method,
                base_url="https://localhost").status_code, 200)
        self.assertEqual(app.test_client().get("/", headers={"Authorization": "Bearer invalid"}).status_code, 401)

    def test_missing_or_empty_credentials_prevent_startup(self):
        for credentials in ({}, {"APP_USERNAME": "", "APP_PASSWORD": "test"},
                            {"APP_USERNAME": "listener", "APP_PASSWORD": ""}):
            with patch.dict(os.environ, credentials, clear=True):
                with self.assertRaises((KeyError, RuntimeError)):
                    self.make_app()

    def test_build_context_includes_code_and_excludes_private_artifacts(self):
        from modal import FilePatternMatcher

        root = Path(__file__).resolve().parents[1]
        ignore = FilePatternMatcher.from_file(root / ".dockerignore")
        included = ["server.py", "analyzer.py", "chord_model.py", "licenses/consonance-ACE-LICENSE", "generate_analysis.py", "model_assets.py", "model_assets.json", "index.html", "requirements.txt",
                    "audioset_ontology.json", "world_instruments.json", "beats/audioset_labels.csv", "beats/LICENSE",
                    "efficientat_repo/LICENSE", "efficientat_repo/metadata/class_labels_indices.csv"]
        for directory in ("beats", "efficientat_repo/models", "efficientat_repo/helpers"):
            included.extend(str(path.relative_to(root)) for path in (root / directory).rglob("*.py"))
        for path in included:
            self.assertFalse(ignore(Path(path)), path)
        for path in (".env", ".git/config", "analysis.json", "clip.wav", ".venv/bin/python", "consonance/model.ckpt", "licenses/private.wav",
                     "beats/model.pt", "beats/private.wav", "beats/.env",
                     "efficientat_repo/resources/model.pt", "efficientat_repo/helpers/.env",
                     "efficientat_repo/models/mn/model.pt", "efficientat_repo/models/mn/private.wav",
                     "efficientat_repo/metadata/private.json"):
            self.assertTrue(ignore(Path(path)), path)


if __name__ == "__main__":
    unittest.main()
