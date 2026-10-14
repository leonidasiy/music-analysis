"""Local server: / serves the app, /analyze runs models on uploaded audio."""
import os
import tempfile
from threading import Lock

from flask import Flask, request, jsonify, send_from_directory
from analyzer import analyze

APP_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__, static_folder=None)
analysis_lock = Lock()


@app.route("/")
def index():
    return send_from_directory(APP_DIR, "index.html")


@app.route("/analyze", methods=["POST"])
def do_analyze():
    f = request.files.get("audio")
    if not f:
        return jsonify({"error": "no audio file uploaded"}), 400
    # Shared models and their caches must not be initialized or used concurrently.
    if not analysis_lock.acquire(blocking=False):
        return jsonify({"error": "An analysis is already running. Try again when it finishes."}), 409
    try:
        ext = os.path.splitext(f.filename)[1] or ".mp3"
        with tempfile.TemporaryDirectory() as temp_dir:
            path = os.path.join(temp_dir, "audio" + ext)
            f.save(path)
            result = analyze(path)
            result["file"] = f.filename
            return jsonify(result)
    except Exception as e:
        app.logger.exception("Audio analysis failed")
        return jsonify({"error": str(e)}), 500
    finally:
        analysis_lock.release()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5017, debug=False, threaded=True)
