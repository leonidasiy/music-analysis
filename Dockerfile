FROM python:3.12-slim-bookworm

ENV PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    HOME=/home/app

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl ca-certificates ffmpeg libsndfile1 libgomp1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
# Use CPU wheels on both Oracle ARM and ordinary x86 Linux hosts.
RUN python -m pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu \
        torch==2.14.1 torchaudio==2.11.0 torchvision==0.29.1 \
    && python -m pip install --no-cache-dir -r requirements.txt gunicorn==26.2.0

RUN useradd --create-home --uid 1000 app && chown app:app /app
USER app
COPY --chown=app:app server.py analyzer.py index.html audioset_ontology.json world_instruments.json ./
COPY --chown=app:app beats/ ./beats/
COPY --chown=app:app efficientat_repo/models/ ./efficientat_repo/models/
COPY --chown=app:app efficientat_repo/helpers/ ./efficientat_repo/helpers/
COPY --chown=app:app efficientat_repo/metadata/ ./efficientat_repo/metadata/
COPY --chown=app:app efficientat_repo/LICENSE ./efficientat_repo/LICENSE

RUN curl --fail --location --retry 3 \
        https://huggingface.co/THUdyh/Ola_speech_encoders/resolve/bf5c344/BEATs_iter3_plus_AS2M_finetuned_on_AS2M_cpt2.pt \
        --output beats/BEATs_iter3_plus_AS2M_finetuned_on_AS2M_cpt2.pt \
    && echo 'e5815275a04b6885e7b8af63d120b29bffae2cd2225cf4915e1ec6d819d3022c  beats/BEATs_iter3_plus_AS2M_finetuned_on_AS2M_cpt2.pt' | sha256sum --check -
# Download and check all models during the build, before accepting uploads.
RUN python -c 'from analyzer import _load_beats, _load_efficientat, _load_clap; _load_beats(); _load_efficientat(); _load_clap()'
RUN python -c 'from server import app; assert app.test_client().get("/").status_code == 200'

# One process shares the existing model lock; threads keep busy responses available.
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "1", "--threads", "2", "--timeout", "0", "--error-logfile", "-", "server:app"]
