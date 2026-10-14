"""Local server: / serves the app, /analyze runs models on uploaded audio."""
import os, json, tempfile, traceback
from flask import Flask, request, jsonify, send_from_directory
from analyzer import analyze

APP_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__, static_folder=None)

@app.route("/")
def index():
    return send_from_directory(APP_DIR, "index.html")

@app.route("/analyze", methods=["POST"])
def do_analyze():
    f = request.files.get("audio")
    if not f:
        return jsonify({"error": "no audio file uploaded"}), 400
    result_file = f.filename
    ext = os.path.splitext(f.filename)[1] or ".mp3"
    with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp:
        f.save(tmp.name)
        path = tmp.name
    try:
        result = analyze(path)
        result["file"] = result_file
        return jsonify(result)
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500
    finally:
        try: os.remove(path)
        except OSError: pass

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5017, debug=False, threaded=True)
