"""Inference-only Consonance-ACE chord recognition adapter.

Forward, feature, and decoding routines derive from andreamust/consonance-ACE at
commit d17633aea4e68e616e735d09df97b97ae3428e71; see
licenses/consonance-ACE-LICENSE. Paper: Poltronieri, Serra, and Rocamora,
“From Discord to Harmony” (ISMIR 2025), https://arxiv.org/abs/2509.01588.
"""

from __future__ import annotations

import math
import os
import warnings

import librosa
import numpy as np
import torch
from torch import nn
from torchaudio.models import Conformer


SAMPLE_RATE = 22050
HOP_LENGTH = 2048  # Paper/config grid improves agreement in the paired local comparison.
CHUNK_SECONDS = 20.0
CHUNK_SAMPLES = int(SAMPLE_RATE * CHUNK_SECONDS)
THRESHOLD = 0.5
MIN_CHORD_SECONDS = 0.5
_NOTE_NAMES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
_MODEL: nn.Module | None = None

_EXPECTED_HPARAMS = {
    "vocabularies": {
        "simplified": 50,
        "root": 13,
        "bass": 13,
        "mode": 8,
        "majmin": 26,
        "onehot": 12,
        "complete": 170,
    },
    "input_dim": 144,
    "conformer_dim": 144,
    "num_heads": 4,
    "ffn_dim": 1024,
    "num_layers": 6,
    "depthwise_conv_kernel_size": 31,
    "use_group_norm": False,
    "convolution_first": True,
    "dropout": 0.4,
    "learning_rate": 0.0008,
    "root_weight": 1.0,
    "bass_weight": 1.0,
    "chord_weight": 2.0,
    "min_notes_weight": 0.05,
    "smoothing_alpha": 0.075,
    "positional_encoding": True,
    "mir_eval_on_validation": False,
}


class _PositionalEncoding(nn.Module):
    def __init__(self, hidden_size: int, max_len: int = 5000):
        super().__init__()
        position = torch.arange(max_len, dtype=torch.float).unsqueeze(1)
        div_term = torch.exp(
            torch.arange(0, hidden_size, 2).float() * (-math.log(10000.0) / hidden_size)
        )
        pe = torch.zeros(max_len, hidden_size)
        pe[:, 0::2] = torch.sin(position * div_term)
        pe[:, 1::2] = torch.cos(position * div_term)
        self.register_buffer("pe", pe.unsqueeze(0))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return x + self.pe[:, : x.size(1)]


class _ConsonanceDecomposedModel(nn.Module):
    """The checkpoint's forward architecture without Lightning or training losses."""

    def __init__(self):
        super().__init__()
        conformer_dim = 144
        num_chords = 12
        self.positional_encodings = _PositionalEncoding(conformer_dim)
        self.input_projection = nn.Linear(144, conformer_dim)
        self.conformer = Conformer(
            input_dim=conformer_dim,
            num_heads=4,
            ffn_dim=1024,
            num_layers=6,
            depthwise_conv_kernel_size=31,
            dropout=0.4,
            use_group_norm=False,
            convolution_first=True,
        )
        self.output_chord = nn.Linear(conformer_dim, num_chords)
        self.bass_fusion = nn.Sequential(
            nn.Linear(conformer_dim + num_chords, conformer_dim),
            nn.LayerNorm(conformer_dim),
            nn.GELU(),
            nn.Dropout(0.1),
        )
        self.output_bass = nn.Linear(conformer_dim, 13)
        self.root_fusion = nn.Sequential(
            nn.Linear(conformer_dim + num_chords, conformer_dim),
            nn.LayerNorm(conformer_dim),
            nn.GELU(),
            nn.Dropout(0.1),
        )
        self.output_root = nn.Linear(conformer_dim, 13)

    def forward(self, x: torch.Tensor) -> dict[str, torch.Tensor]:
        x = x.squeeze(1)
        lengths = torch.full((x.shape[0],), x.shape[2], dtype=torch.long, device=x.device)
        x = self.input_projection(x.transpose(1, 2))
        x = self.positional_encodings(x)
        x, _ = self.conformer(x, lengths=lengths)
        chord_logits = self.output_chord(x)
        fused = torch.cat((x, chord_logits), dim=-1)
        bass_logits = self.output_bass(self.bass_fusion(fused))
        root_logits = self.output_root(self.root_fusion(fused))
        return {"root": root_logits, "bass": bass_logits, "onehot": chord_logits}


def _new_model() -> nn.Module:
    return _ConsonanceDecomposedModel()


def _load_model() -> nn.Module:
    """Load and strictly validate the pinned, weights-only checkpoint once."""
    global _MODEL
    if _MODEL is not None:
        return _MODEL

    from model_assets import checkpoint

    try:
        path = checkpoint("consonance")
        payload = torch.load(path, map_location="cpu", weights_only=True)
    except Exception as exc:
        raise RuntimeError(f"Could not load the pinned Consonance-ACE checkpoint: {exc}") from exc

    if not isinstance(payload, dict) or not isinstance(payload.get("state_dict"), dict):
        raise ValueError("Consonance-ACE checkpoint is missing its state_dict")
    hparams = payload.get("hyper_parameters")
    if hparams != _EXPECTED_HPARAMS:
        actual_keys = set(hparams) if isinstance(hparams, dict) else set()
        expected_keys = set(_EXPECTED_HPARAMS)
        missing = sorted(expected_keys - actual_keys)
        extra = sorted(actual_keys - expected_keys)
        different = sorted(
            key for key in expected_keys & actual_keys
            if hparams[key] != _EXPECTED_HPARAMS[key]
        ) if isinstance(hparams, dict) else []
        raise ValueError(
            "Consonance-ACE checkpoint hyperparameters do not match the pinned architecture "
            f"(missing={missing}, extra={extra}, different={different})"
        )

    state = payload["state_dict"].copy()
    if "loss.similarity_matrix" not in state:
        raise ValueError("Consonance-ACE checkpoint is missing its training-only loss.similarity_matrix")
    del state["loss.similarity_matrix"]
    if any(not isinstance(key, str) or not isinstance(value, torch.Tensor) for key, value in state.items()):
        raise ValueError("Consonance-ACE checkpoint state_dict must contain only named tensors")

    model = _new_model()
    expected = set(model.state_dict())
    actual = set(state)
    missing = sorted(expected - actual)
    extra = sorted(actual - expected)
    if missing or extra:
        raise ValueError(
            f"Consonance-ACE checkpoint state keys do not match the model (missing={missing}, extra={extra})"
        )
    try:
        model.load_state_dict(state, strict=True)
    except RuntimeError as exc:
        raise ValueError(f"Consonance-ACE checkpoint tensor shapes do not match the model: {exc}") from exc

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    _MODEL = model.eval().to(device)
    return _MODEL


def _cqt_features(chunk: np.ndarray) -> torch.Tensor:
    """Apply the upstream 144-bin, 24-bin-per-octave CQT to a normalized chunk."""
    cqt = np.abs(
        librosa.cqt(
            torch.from_numpy(chunk).unsqueeze(0).numpy(),
            sr=SAMPLE_RATE,
            hop_length=HOP_LENGTH,
            bins_per_octave=24,
            n_bins=144,
            fmin=librosa.note_to_hz("C1"),
        )
    )
    return torch.from_numpy(cqt).unsqueeze(0)


def _decode_chord(root: int, bass: int, chord: np.ndarray, threshold: float = THRESHOLD) -> str:
    """Emit major/minor only; X is unsupported harmony, N is model no-chord."""
    if root == 12:
        return "N"
    notes = np.roll(chord, -root) > threshold
    # Keep the existing missing-fifth tolerance, but never force sus/dim/aug into major/minor.
    if not notes[0] or notes[3] == notes[4] or notes[6] or notes[8]:
        return "X"
    return f"{_NOTE_NAMES[root]}:{'maj' if notes[4] else 'min'}"


def _remove_short_chords(
    intervals: list[tuple[float, float]] | np.ndarray,
    labels: list[str],
    min_duration: float = MIN_CHORD_SECONDS,
) -> tuple[np.ndarray, list[str]]:
    """Port ACE's short-event removal, including its edge-merge behavior."""
    if len(intervals) == 0:
        return np.asarray(intervals), labels

    source = list(intervals)
    filtered_intervals: list[tuple[float, float]] = []
    filtered_labels: list[str] = []
    for i, interval in enumerate(source):
        if interval[1] - interval[0] < min_duration:
            if filtered_intervals:
                filtered_intervals[-1] = (filtered_intervals[-1][0], interval[1])
            elif i + 1 < len(source):
                source[i + 1] = (interval[0], source[i + 1][1])
        else:
            filtered_intervals.append(interval)
            filtered_labels.append(labels[i])
    return np.asarray(filtered_intervals, dtype=float).reshape((-1, 2)), filtered_labels


def _predict_segment(model: nn.Module, features: torch.Tensor) -> tuple[np.ndarray, list[str]]:
    device = next(model.parameters()).device
    with torch.inference_mode():
        outputs = model(features.to(device))
        roots = outputs["root"].argmax(dim=-1)[0].cpu().numpy()
        basses = outputs["bass"].argmax(dim=-1)[0].cpu().numpy()
        chords = torch.sigmoid(outputs["onehot"])[0].cpu().numpy()

    labels = [_decode_chord(int(root), int(bass), chord) for root, bass, chord in zip(roots, basses, chords)]
    frame_duration = CHUNK_SECONDS / len(labels)
    intervals: list[tuple[float, float]] = []
    run_labels: list[str] = []
    starts = 0
    current = labels[0]
    for i in range(1, len(labels)):
        if labels[i] != current:
            intervals.append((starts * frame_duration, i * frame_duration))
            run_labels.append(current)
            starts, current = i, labels[i]
    intervals.append((starts * frame_duration, CHUNK_SECONDS))
    run_labels.append(current)
    return _remove_short_chords(intervals, run_labels)


def _merge_identical(intervals: np.ndarray, labels: list[str]) -> tuple[np.ndarray, list[str]]:
    if len(labels) == 0:
        return np.asarray(intervals), labels
    merged_intervals = [list(intervals[0])]
    merged_labels = [labels[0]]
    for interval, label in zip(intervals[1:], labels[1:]):
        if label == merged_labels[-1]:
            merged_intervals[-1][1] = interval[1]
        else:
            merged_intervals.append(list(interval))
            merged_labels.append(label)
    return np.asarray(merged_intervals, dtype=float), merged_labels


_DEFAULT_BACKEND_DESCRIPTION = (
    "Consonance-ACE pretrained decomposed Conformer (major/minor reduction; X=unclear, N=no chord)"
)
class _FallbackEvents(list):
    """Preserve the actual fallback provider and mark the failed BTC request."""

    def __init__(self, events):
        super().__init__(events)
        actual = getattr(events, "backend_description", _DEFAULT_BACKEND_DESCRIPTION)
        self.backend_description = actual + " (fallback: requested BTC-CL unavailable)"


def _select_chord_backend(audio):
    """Return (optional BTC events, fallback-needed) with call-local state."""
    if os.environ.get("MUSIC_CHORD_BACKEND") != "btc":
        return None, False
    if os.environ.get("MUSIC_PRIVATE_CHORD_ACK") != "research-only-noncommercial":
        warnings.warn("BTC private noncommercial acknowledgement missing; using existing chords.",
                      RuntimeWarning, stacklevel=2)
        return None, True
    try:
        from research.btc_chord_model import predict_chords as predict_btc
        return predict_btc(audio), False
    except Exception as exc:
        # No file paths or exception messages leak into the report. The process
        # lifetime remains bounded by the application's existing worker timeout.
        warnings.warn(f"BTC unavailable ({type(exc).__name__}); using existing chords.",
                      RuntimeWarning, stacklevel=2)
        return None, True


def predict_chords(wav22: np.ndarray | torch.Tensor) -> list[dict[str, float | str]]:
    """Recognize chords in mono 22,050 Hz audio and clip intervals to its duration."""
    if isinstance(wav22, torch.Tensor):
        wav22 = wav22.detach().cpu().numpy()
    audio = np.asarray(wav22)
    if audio.ndim != 1:
        raise ValueError("Consonance-ACE expects a mono one-dimensional waveform at 22050 Hz")
    if not np.issubdtype(audio.dtype, np.floating):
        raise TypeError("Consonance-ACE expects a floating-point waveform")
    audio = audio.astype(np.float32, copy=False)
    if not np.isfinite(audio).all():
        raise ValueError("Consonance-ACE waveform contains NaN or infinite samples")

    duration = len(audio) / SAMPLE_RATE
    if not np.any(audio):
        return [{"chord": "N", "start": 0.0, "dur": duration}]

    btc, btc_failed = _select_chord_backend(audio)
    if btc is not None:
        return btc

    model = _load_model()
    intervals: list[np.ndarray] = []
    labels: list[str] = []
    chunk_count = (len(audio) + CHUNK_SAMPLES - 1) // CHUNK_SAMPLES
    for index in range(chunk_count):
        start = index * CHUNK_SAMPLES
        source = audio[start : start + CHUNK_SAMPLES]
        chunk = np.zeros(CHUNK_SAMPLES, dtype=np.float32)
        chunk[: len(source)] = source
        peak = np.abs(chunk).max()
        if peak > 0:
            chunk /= peak
        features = _cqt_features(chunk)
        segment_intervals, segment_labels = _predict_segment(model, features)
        if len(segment_intervals):
            shifted = segment_intervals.copy()
            shifted[:, 0] += index * CHUNK_SECONDS
            shifted[:, 1] += index * CHUNK_SECONDS
            intervals.append(shifted)
            labels.extend(segment_labels)

    if not intervals:
        return _FallbackEvents([]) if btc_failed else []

    merged_intervals, merged_labels = _remove_short_chords(np.vstack(intervals), labels)
    merged_intervals, merged_labels = _merge_identical(merged_intervals, merged_labels)
    result = []
    for (start, end), label in zip(merged_intervals, merged_labels):
        start = max(0.0, float(start))
        end = min(duration, float(end))
        if end > start:
            result.append({"chord": label, "start": start, "dur": end - start})
    import os
    if (os.environ.get('MUSIC_PRIVATE_CHORD_HYBRID') == '1'
            and os.environ.get('MUSIC_PRIVATE_CHORD_ACK') == 'research-only-noncommercial'):
        try:
            from research.private_chord_hybrid import maybe_refine_chords
        except ImportError:
            import warnings
            warnings.warn('Private chord refinement unavailable; using baseline.', RuntimeWarning, stacklevel=2)
        else:
            result = maybe_refine_chords(audio, result)
    if btc_failed:
        return _FallbackEvents(result)
    return result
