"""Deploy the existing Flask app with: python -m modal deploy modal_app.py."""
from pathlib import Path

import modal

SOURCE_DIR = Path(__file__).resolve().parent
image = (
    modal.Image.from_dockerfile(SOURCE_DIR / "Dockerfile", context_dir=SOURCE_DIR)
    .env({"PYTHONPATH": "/app"})
    .add_local_file(SOURCE_DIR / "modal_app.py", "/app/modal_app.py")
)
app = modal.App("sonic-microscopy")


@app.function(
    image=image,
    cpu=2,
    memory=12288,
    min_containers=0,
    max_containers=1,
    timeout=50 * 60,  # Modal's browser redirect flow supports about 50 minutes.
    secrets=[modal.Secret.from_name("sonic-microscopy-login", required_keys=[
        "APP_USERNAME", "APP_PASSWORD", "APP_SESSION_SECRET",
    ])],
    include_source=False,
)
@modal.concurrent(max_inputs=2)
@modal.wsgi_app()
def web():
    from datetime import timedelta
    import hmac
    import os

    from flask import Response, request, session
    from server import app as web_app

    username = os.environ["APP_USERNAME"]
    password = os.environ["APP_PASSWORD"]
    session_secret = os.environ["APP_SESSION_SECRET"]
    if not username or not password or not session_secret:
        raise RuntimeError("Login credentials and APP_SESSION_SECRET must all be nonempty")

    web_app.config.update(
        # A password change invalidates cookies; the stored random key survives restarts.
        SECRET_KEY=hmac.digest(session_secret.encode(), password.encode(), "sha256"),
        PERMANENT_SESSION_LIFETIME=timedelta(days=30),
        SESSION_REFRESH_EACH_REQUEST=False,
        SESSION_COOKIE_NAME="__Host-sonic-session",
        SESSION_COOKIE_SECURE=True,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )

    @web_app.before_request
    def require_login():
        if session.get("username") == username:
            return
        auth = request.authorization
        if (
            not auth or auth.type != "basic"
            or not hmac.compare_digest((auth.username or "").encode(), username.encode())
            or not hmac.compare_digest((auth.password or "").encode(), password.encode())
        ):
            return Response("Authentication required", 401, {
                "WWW-Authenticate": 'Basic realm="Sonic Microscopy", charset="UTF-8"',
            })
        session.clear()
        session.permanent = True
        session["username"] = username

    return web_app
