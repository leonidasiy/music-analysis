"""Portable, fixed-contract BTC-CL chord backend (private, noncommercial use only).

The vendored model code is MIT-licensed; checkpoint rights are separate. No weights
are downloaded and no model is loaded until predict_chords is explicitly called.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path

import numpy as np

SAMPLE_RATE = 22050
HOP_LENGTH = 2048
N_BINS = 144
BINS_PER_OCTAVE = 24
SEQ_LEN = 108
N_CLASSES = 170
BATCH_SIZE = 32
CHECKPOINT_SHA256 = "e0a12ca6d881f81e01dfb459b4836ec7dac8d8f87b0170a412b5807256b3a1fc"
ACK_VALUE = "research-only-noncommercial"


class BTCEvents(list):
    """List of chord events marked as private BTC-CL, not a production license."""
    backend_description = "BTC-CL pinned author-compatible backend (private noncommercial research-only; CPU)"


def validate_audio(audio22):
    audio = np.asarray(audio22, dtype=np.float32)
    if audio.ndim != 1:
        raise ValueError("BTC requires mono 22050-Hz audio")
    if audio.size == 0:
        raise ValueError("BTC requires nonempty audio")
    if not np.isfinite(audio).all():
        raise ValueError("audio contains nonfinite samples")
    return np.ascontiguousarray(audio)


def features_from_cqt(cqt):
    """Author feature transform: log(abs(CQT)+1e-6), transpose, float32."""
    cqt = np.asarray(cqt)
    if cqt.ndim != 2 or cqt.shape[0] != N_BINS:
        raise ValueError("CQT must have shape (144, frames)")
    if not np.isfinite(cqt).all():
        raise ValueError("CQT contains nonfinite values")
    return np.log(np.abs(cqt) + 1e-6).T.astype(np.float32)


def extract_song_features(audio22):
    """Apply pinned author ChordMini CQT parameters directly to app-bound PCM."""
    import librosa
    audio = validate_audio(audio22)
    cqt = librosa.cqt(audio, sr=SAMPLE_RATE, n_bins=N_BINS,
                      bins_per_octave=BINS_PER_OCTAVE, hop_length=HOP_LENGTH,
                      fmin=librosa.note_to_hz("C1"))
    return features_from_cqt(cqt), HOP_LENGTH / SAMPLE_RATE


def normalize_then_pad(matrix, mean, std, seq_len=SEQ_LEN):
    """Mirror author inference order: right-pad raw features, then normalize windows.

    The returned normalized padded matrix is equivalent for the fixed scalar stats;
    padded zero features therefore become (0-mean)/(std+1e-8), not normalized zero.
    """
    x = np.asarray(matrix, dtype=np.float32)
    if x.ndim != 2 or x.shape[0] == 0:
        raise ValueError("feature matrix must be nonempty 2-D")
    if not np.isfinite(x).all():
        raise ValueError("features contain nonfinite values")
    seq_len = int(seq_len)
    if seq_len != SEQ_LEN:
        raise ValueError("BTC sequence length must be 108")
    m = np.asarray(mean, dtype=np.float32).reshape(-1)
    s = np.asarray(std, dtype=np.float32).reshape(-1)
    if m.size != 1 or s.size != 1 or not np.isfinite(m).all() or not np.isfinite(s).all() or not (s > 0).all():
        raise ValueError("checkpoint normalization must be finite scalar mean and positive scalar std")
    remainder = len(x) % seq_len
    pad = 0 if remainder == 0 else seq_len - remainder
    padded = np.pad(x, ((0, pad), (0, 0)), mode="constant") if pad else x
    return (padded - m) / (s + 1e-8)


def aggregate_window_predictions(num_frames, windows, n_classes=N_CLASSES):
    """Author hard-vote aggregation with lower class index winning ties."""
    accum = np.zeros((num_frames, n_classes), dtype=np.float32)
    for start, prediction in windows:
        pred = np.asarray(prediction, dtype=np.int64)
        for offset, label in enumerate(pred):
            frame = int(start) + offset
            if 0 <= frame < num_frames:
                if label < 0 or label >= n_classes:
                    raise ValueError("predicted class outside vocabulary")
                accum[frame, label] += 1.0
    result = np.zeros(num_frames, dtype=np.int64)
    valid = accum.sum(axis=1) > 0
    result[valid] = np.argmax(accum[valid], axis=1)
    return result


def events_from_labels(labels, duration, frame_duration):
    """Merge consecutive labels, retain explicit N, and clip to PCM duration."""
    events = []
    start = 0
    for i in range(1, len(labels) + 1):
        if i == len(labels) or labels[i] != labels[start]:
            label = str(labels[start])
            if label == "X":
                raise ValueError("BTC checkpoint emitted unsupported X label")
            if label != "N" and ":" not in label:
                label += ":maj"
            a = min(float(duration), start * float(frame_duration))
            b = min(float(duration), i * float(frame_duration))
            if b > a:
                events.append({"chord": label, "start": float(a), "dur": float(b - a)})
            start = i
    return BTCEvents(events)


def validate_checkpoint_metadata(checkpoint):
    """Strictly validate checkpoint metadata without permitting vocab fallbacks."""
    vocab = checkpoint.get("idx_to_chord")
    norm = checkpoint.get("normalization")
    state = checkpoint.get("model_state_dict")
    if not isinstance(vocab, dict) or len(vocab) != N_CLASSES:
        raise ValueError("checkpoint vocabulary must contain 170 entries")
    try:
        ids = {int(i) for i in vocab}
    except (TypeError, ValueError) as exc:
        raise ValueError("checkpoint vocabulary keys must be integer indices") from exc
    if ids != set(range(N_CLASSES)) or any(not isinstance(v, str) or not v for v in vocab.values()):
        raise ValueError("checkpoint vocabulary indices/labels do not match fixed contract")
    if not isinstance(norm, dict):
        raise ValueError("checkpoint normalization missing")
    mean = np.asarray(norm.get("mean"), dtype=np.float32).reshape(-1)
    std = np.asarray(norm.get("std"), dtype=np.float32).reshape(-1)
    if mean.size != 1 or std.size != 1 or not np.isfinite(mean).all() or not np.isfinite(std).all() or not (std > 0).all():
        raise ValueError("invalid checkpoint normalization")
    if not isinstance(state, dict):
        raise ValueError("checkpoint model_state_dict missing")
    return vocab, mean, std, state


def load_backend(checkpoint_path=None):
    if os.environ.get("MUSIC_PRIVATE_CHORD_ACK") != ACK_VALUE:
        raise PermissionError("set MUSIC_PRIVATE_CHORD_ACK=research-only-noncommercial to enable private BTC")
    raw = checkpoint_path if checkpoint_path is not None else os.environ.get("MUSIC_BTC_CHECKPOINT")
    if not raw:
        raise FileNotFoundError("set MUSIC_BTC_CHECKPOINT to the pinned local checkpoint file")
    path = Path(raw).expanduser()
    if not path.is_absolute():
        raise ValueError("BTC checkpoint path must be absolute")
    if not path.is_file():
        raise FileNotFoundError(path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != CHECKPOINT_SHA256:
        raise ValueError("BTC checkpoint SHA256 does not match pinned artifact")
    import torch
    checkpoint = torch.load(str(path), map_location="cpu", weights_only=True)
    vocab, mean, std, state = validate_checkpoint_metadata(checkpoint)
    config = dict(feature_size=144, seq_len=108, num_chords=170, hidden_size=128,
                  num_layers=8, num_heads=4, total_key_depth=128,
                  total_value_depth=128, filter_size=128, input_dropout=0.2,
                  layer_dropout=0.2, attention_dropout=0.2, relu_dropout=0.2)
    if len(state) == 0:
        raise ValueError("empty checkpoint state dictionary")
    from research.btc_vendor.models.btc_model import BTC_model
    model = BTC_model(config)
    model.load_state_dict(state, strict=True)
    model.eval()
    return model, vocab, mean, std


def predict_chords(audio22, checkpoint_path=None):
    audio = validate_audio(audio22)
    model, vocab, mean, std = load_backend(checkpoint_path)
    features, frame_duration = extract_song_features(audio)
    original_frames = len(features)
    padded = normalize_then_pad(features, mean, std)
    windows = []
    with __import__("torch").no_grad():
        for start in range(0, len(padded), SEQ_LEN):
            chunk = padded[start:start + SEQ_LEN]
            if len(chunk) != SEQ_LEN:
                raise RuntimeError("fixed BTC padded-window invariant violated")
            tensor = __import__("torch").from_numpy(chunk[None, ...]).float()
            indices = model.predict(tensor, per_frame=True, smooth=False).detach().cpu().numpy()[0]
            valid = min(SEQ_LEN, max(0, original_frames - start))
            if valid:
                windows.append((start, indices[:valid]))
    ids = aggregate_window_predictions(original_frames, windows)
    labels = [str(vocab[int(i)] if int(i) in vocab else vocab[str(int(i))]) for i in ids]
    return events_from_labels(labels, len(audio) / SAMPLE_RATE, frame_duration)
