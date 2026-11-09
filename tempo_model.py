"""Local-only Beat This! tempo inference, with no DSP or network fallback.

Frozen method: beat-this 1.1.0 / single_final0; upstream minimal postprocessor
at 50 fps (strict logit > 0), then 60 / median inter-beat seconds. Four finite,
nonnegative, strictly increasing beat events are required. There is no octave
correction, range clipping, or confidence score. See licenses/beat-this-LICENSE.

predict_tempo accepts the original mono floating-point waveform and sample rate;
resampling and spectral/chunk processing are upstream Audio2Frames methods.
Offline readout: tempo_from_logits(beat, downbeat), tempo_from_events(seconds).
Malformed caller inputs raise; ordinary backend failures return unavailable;
allocation/OOM and storage-resource failures propagate to the application.
"""
from __future__ import annotations

import errno
import hashlib
from importlib import metadata
import inspect
import numbers
import threading

import numpy as np

from model_assets import checkpoint


CHECKPOINT_SHA256 = "38b96e499575734e71f66fa27538ecc5a24f057bdd67e5228b4efff219ac95dc"
_RUNTIME_VERSIONS = {"beat-this": "1.1.0", "einops": "0.8.2", "rotary-embedding-torch": "0.9.1"}
_MODEL = None
_LOAD_LOCK = threading.Lock()


def _result(status, reason=None, bpm=None):
    return {
        "tempo_bpm": bpm,
        "tempo_candidates": [],
        "tempo_status": status,
        "tempo_reason": reason,
        "tempo_method": "beat_this_direct",
        "tempo_model": "single_final0",
    }


def _check_versions():
    """Do not silently substitute a different model implementation or decoder."""
    for package, expected in _RUNTIME_VERSIONS.items():
        actual = metadata.version(package)
        if actual != expected:
            raise RuntimeError(f"{package} must be {expected}; found {actual}")


def _device():
    import torch

    return torch.device("mps" if torch.backends.mps.is_available() else "cpu")


def _validate_payload(payload):
    if not isinstance(payload, dict):
        raise ValueError("Beat This! checkpoint must be a dictionary")
    state = payload.get("state_dict")
    if not isinstance(state, dict) or any(
        not isinstance(key, str) for key in state
    ):
        raise ValueError("Beat This! checkpoint is missing its named state_dict")
    if not isinstance(payload.get("hyper_parameters"), dict):
        raise ValueError("Beat This! checkpoint is missing its hyper_parameters")
    dm = payload.get("datamodule_hyper_parameters")
    if not isinstance(dm, dict) or "fold" not in dm or dm["fold"] is not None or dm.get("no_val") is not False:
        raise ValueError("Beat This! single_final0 metadata must declare fold=None, no_val=False")


def _build_audio2frames(payload, device):
    """Reuse pinned upstream methods, NEVER its network-capable checkpoint loader.

    This local subclass initializes from the already verified in-memory payload.
    Calling Audio2Frames.__init__ would deserialize again and could attempt a
    download if a previously verified file disappeared. No upstream globals are
    patched, and no checkpoint path/name is ever passed to an upstream loader.
    """
    import torch
    from beat_this.inference import Audio2Frames, BeatThis, LogMelSpect
    from beat_this.utils import replace_state_dict_key

    hparams = {
        key: value for key, value in payload["hyper_parameters"].items()
        if key in inspect.signature(BeatThis).parameters
    }
    model = BeatThis(**hparams)
    state = replace_state_dict_key(payload["state_dict"].copy(), "model.", "")
    model.load_state_dict(state, strict=True)
    model = model.to(device=device, dtype=torch.float32).eval()

    class _LocalAudio2Frames(Audio2Frames):
        def __init__(self):
            # Deliberately do not call super().__init__: see docstring above.
            self.device = torch.device(device)
            self.float16 = False
            self.model = model
            self.spect = LogMelSpect(device=self.device).float().eval()

    return _LocalAudio2Frames()


def _load_model():
    """Lazily validate and load the pinned local checkpoint once, in float32."""
    global _MODEL
    if _MODEL is not None:
        return _MODEL
    with _LOAD_LOCK:
        if _MODEL is not None:
            return _MODEL
        _check_versions()
        import torch

        path = checkpoint("beat_this")  # Offline verification; never download.
        # Hash the same open stream passed to torch.load, not just an earlier
        # pathname. This also catches replacement between checkpoint() and open.
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != CHECKPOINT_SHA256:
                raise ValueError("Beat This! checkpoint checksum mismatch")
            stream.seek(0)
            payload = torch.load(stream, map_location="cpu", weights_only=True)
        _validate_payload(payload)
        model = _build_audio2frames(payload, _device())
        _MODEL = model  # Never publish a partially initialized model.
        return model


def tempo_from_events(events):
    """Read saved beat timestamps (seconds); no model/dependency loading needed."""
    events = np.asarray(events, dtype=np.float64)
    if events.ndim != 1 or not np.isfinite(events).all() or np.any(events < 0):
        raise ValueError("Beat event times must be finite, nonnegative and one-dimensional")
    with np.errstate(over="ignore", invalid="ignore"):
        intervals = np.diff(events)
    if not np.isfinite(intervals).all() or np.any(intervals <= 0):
        raise ValueError("Beat event times must be strictly increasing with finite intervals")
    if len(events) < 4:
        return _result("unclear", "insufficient_beats: fewer than four beat events")
    with np.errstate(over="ignore", divide="ignore", invalid="ignore"):
        bpm = float(60.0 / np.median(intervals))
    if not np.isfinite(bpm) or bpm <= 0:
        raise ValueError("Beat event intervals do not yield a finite positive tempo")
    return _result("estimated", bpm=bpm)


def tempo_from_logits(beat_logits, downbeat_logits):
    """Read saved unbatched logits with the original upstream minimal decoder."""
    _check_versions()
    import torch
    from beat_this.model.postprocessor import Postprocessor

    def as_array(values):
        if isinstance(values, torch.Tensor):
            values = values.detach().cpu().numpy()
        with np.errstate(over="ignore", invalid="ignore"):
            return np.asarray(values, dtype=np.float32)

    beat, downbeat = as_array(beat_logits), as_array(downbeat_logits)
    if (beat.ndim != 1 or not beat.size or downbeat.shape != beat.shape
            or not np.isfinite(beat).all() or not np.isfinite(downbeat).all()):
        raise ValueError("Frame logits must be finite nonempty matching one-dimensional arrays")
    beats, _ = Postprocessor(type="minimal", fps=50)(torch.from_numpy(beat), torch.from_numpy(downbeat))
    return tempo_from_events(beats)


def _is_resource_error(exc):
    return (
        isinstance(exc, MemoryError)
        or isinstance(exc, OSError) and exc.errno in {errno.ENOMEM, errno.ENOSPC, errno.EDQUOT, errno.EFBIG}
        or any(text in str(exc).lower() for text in ("out of memory", "cannot allocate memory", "resource limit"))
    )


def predict_tempo(wave, sr):
    """Estimate tempo from finite nonempty mono floating-point audio at native sr.

    Float32 input is forwarded unchanged. Other real floating dtypes are converted
    to float32 and rechecked for overflow. Integers/complex audio and invalid sample
    rates are caller errors. Silence/DC exits without importing/loading the backend.
    """
    if isinstance(sr, (bool, np.bool_)) or not isinstance(sr, numbers.Real) or not np.isfinite(sr) or sr <= 0:
        raise ValueError("Sample rate must be a positive finite real number")
    audio = np.asarray(wave)
    if audio.ndim != 1 or not audio.size:
        raise ValueError("Beat This! requires a nonempty one-dimensional mono waveform")
    if not np.issubdtype(audio.dtype, np.floating):
        raise TypeError("Beat This! requires floating-point audio")
    with np.errstate(over="ignore", invalid="ignore"):
        audio = audio.astype(np.float32, copy=False)
    if not np.isfinite(audio).all():
        raise ValueError("Beat This! audio must contain only finite float32 samples")
    if np.all(audio == audio[0]):
        return _result("unclear", "silent_or_constant_audio")
    try:
        model = _load_model()
        beat, downbeat = model(audio, sr)
        return tempo_from_logits(beat, downbeat)
    except Exception as exc:
        if _is_resource_error(exc):
            raise
        return _result("unavailable", f"backend_unavailable:{type(exc).__name__}")
