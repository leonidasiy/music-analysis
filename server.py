"""Local and protected-preview server; model inference runs in a killable process."""
import json
import os
import signal
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import Lock
from time import monotonic
from uuid import uuid4

from flask import Flask, request, jsonify, send_from_directory
from werkzeug.exceptions import RequestEntityTooLarge

APP_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__, static_folder=None)
app.config.update(MAX_CONTENT_LENGTH=50 * 1024 * 1024,
                  ANALYSIS_MAX_DURATION_SECONDS=300, ANALYSIS_TIMEOUT_SECONDS=600)
app.logger.setLevel("INFO")
analysis_lock = Lock()


def log_job(job_id, event, started, **fields):
    log = app.logger.error if event == "failed" else app.logger.info
    log(json.dumps(dict(job_id=job_id, event=event,
        elapsed_seconds=round(monotonic() - started, 3), **fields)))


def run_analysis(path, output):
    # shortcut: reload models per upload; use a persistent worker after measuring demand.
    command = [sys.executable, os.path.join(APP_DIR, "generate_analysis.py"),
        str(path), str(output), "--max-duration-seconds",
        str(app.config["ANALYSIS_MAX_DURATION_SECONDS"])]
    with subprocess.Popen(command, start_new_session=True, stdout=subprocess.DEVNULL) as worker:
        try:
            returncode = worker.wait(timeout=app.config["ANALYSIS_TIMEOUT_SECONDS"])
        except BaseException:
            # Include decoder subprocesses, then reap before deleting their input.
            try:
                os.killpg(worker.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass  # Worker exited at the timeout boundary.
            worker.wait()
            raise
    if returncode:
        raise subprocess.CalledProcessError(returncode, command)


@app.errorhandler(RequestEntityTooLarge)
def upload_too_large(error):
    return jsonify(error="Upload exceeds the 50 MiB request limit.", error_code="upload_too_large"), 413


@app.route("/")
def index():
    return send_from_directory(APP_DIR, "index.html")


@app.route("/analyze", methods=["POST"])
def do_analyze():
    f = request.files.get("audio")
    if not f:
        return jsonify(error="No audio file uploaded.", error_code="missing_audio"), 400
    if not analysis_lock.acquire(blocking=False):
        return jsonify(error="An analysis is already running. Try again when it finishes.", error_code="busy"), 409
    job_id, started = uuid4().hex, monotonic()
    log_job(job_id, "accepted", started)
    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            # The decoder inspects content; never use an untrusted name as a path.
            path = Path(temp_dir) / "audio"
            output = Path(temp_dir) / "report.json"
            f.save(path)
            log_job(job_id, "running", started, upload_bytes=path.stat().st_size)
            run_analysis(path, output)
            result = json.loads(output.read_text())
            result["file"] = f.filename
            log_job(job_id, "completed", started, duration_seconds=result["duration_s"])
            return jsonify(result)
    except subprocess.TimeoutExpired:
        log_job(job_id, "failed", started, error_code="analysis_timeout")
        return jsonify(error="Analysis exceeded the 10-minute processing limit. Try a shorter clip.",
                       error_code="analysis_timeout", job_id=job_id), 504
    except subprocess.CalledProcessError as exc:
        if exc.returncode == 4:
            log_job(job_id, "failed", started, error_code="audio_too_short", worker_exit_code=4)
            return jsonify(error="Audio is too short for analysis. Use a recording of at least 0.175 seconds.",
                           error_code="audio_too_short", job_id=job_id), 422
        code = "invalid_audio" if exc.returncode == 3 else "analysis_failed"
        log_job(job_id, "failed", started, error_code=code, worker_exit_code=exc.returncode)
        return jsonify(error=("Audio is invalid or exceeds the 5-minute duration limit. Try a valid MP3 or WAV."
            if code == "invalid_audio" else "Analysis failed. Try another clip."),
            error_code=code, job_id=job_id), 422 if code == "invalid_audio" else 500
    except Exception as exc:
        log_job(job_id, "failed", started, error_code="server_error", error_type=type(exc).__name__)
        return jsonify(error="Analysis could not be completed.", error_code="server_error", job_id=job_id), 500
    finally:
        analysis_lock.release()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5017, debug=False, threaded=True)
