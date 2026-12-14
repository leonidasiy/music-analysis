"""Original, private-only conditional-quality adapter; no model code or weights.

The disabled path returns the caller's exact baseline object without I/O.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import warnings

_ROOTS = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
_QUALITIES = {'maj', 'min', 'dim', 'aug', 'sus4', 'sus2', '7', 'maj7', 'min7', 'dim7', 'hdim7', 'minmaj7', 'aug7', '7sus4', 'maj6', 'min6'}
_KEYS = {'schema', 'audio_sha256', 'duration_seconds', 'fps', 'qualities', 'roots', 'quality_ids'}
_MAX_OUTPUT = 10 * 1024 * 1024


def _tonal(label):
    if not isinstance(label, str) or label.count(':') != 1:
        return None
    note, quality = label.split(':')
    if quality not in _QUALITIES or not note or note[0] not in 'CDEFGAB':
        return None
    accidental = note[1:]
    if accidental not in ('', '#', 'b'):
        return None
    root = ({'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}[note[0]]
            + {'': 0, '#': 1, 'b': -1}[accidental]) % 12
    return note, root


def _clock(value):
    return type(value) in (int, float) and math.isfinite(value)


def _validate(data, digest, duration):
    if not isinstance(data, dict) or set(data) != _KEYS:
        raise ValueError('protocol')
    if type(data['schema']) is not int or data['schema'] != 1:
        raise ValueError('schema')
    if data['audio_sha256'] != digest:
        raise ValueError('hash')
    if not _clock(data['duration_seconds']) or data['duration_seconds'] != duration:
        raise ValueError('duration')
    if not _clock(data['fps']) or data['fps'] != 10:
        raise ValueError('fps')
    if data['roots'] != _ROOTS:
        raise ValueError('roots')
    qualities = data['qualities']
    if (not isinstance(qualities, list) or len(qualities) != 16
            or not all(isinstance(q, str) for q in qualities)
            or set(qualities) != _QUALITIES):
        raise ValueError('qualities')
    rows = data['quality_ids']
    if not isinstance(rows, list) or len(rows) != 12:
        raise ValueError('rows')
    if not isinstance(rows[0], list) or not rows[0]:
        raise ValueError('frames')
    frames = len(rows[0])
    if abs(frames - round(duration * 10)) > 2:
        raise ValueError('clock')
    for row in rows:
        if (not isinstance(row, list) or len(row) != frames
                or any(type(x) is not int or not 0 <= x < 16 for x in row)):
            raise ValueError('ids')
    return qualities, rows, frames


def _provider(audio, provider, python):
    # Numerical/audio dependencies are deliberately imported only after opt-in.
    import numpy as np
    import soundfile as sf

    waveform = np.asarray(audio)
    if (waveform.ndim != 1 or not 0 < len(waveform) <= 300 * 22050
            or not np.issubdtype(waveform.dtype, np.floating)
            or not np.isfinite(waveform).all()):
        raise ValueError('waveform')
    waveform = waveform.astype(np.float32, copy=False)
    if not np.isfinite(waveform).all():
        raise ValueError('waveform')
    duration = len(waveform) / 22050
    with tempfile.TemporaryDirectory(prefix='private-chord-') as directory:
        # Canonicalize only our freshly created directory (macOS /var aliases /private/var).
        owned = Path(directory).resolve(strict=True)
        wav = owned / 'audio.wav'
        output = owned / 'output.json'
        sf.write(str(wav), waveform, 22050, format='WAV', subtype='FLOAT')
        digest = hashlib.sha256(wav.read_bytes()).hexdigest()
        read_fd = write_fd = None
        process = None
        try:
            read_fd, write_fd = os.pipe()
            env = os.environ.copy()
            env['PRIVATE_CHORD_PARENT_FD'] = str(read_fd)
            process = subprocess.Popen(
                [python, '-B', provider, '--audio', str(wav), '--output', str(output)],
                shell=False, start_new_session=True, pass_fds=(read_fd,), env=env,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            process.communicate(timeout=180)
            if process.returncode != 0:
                raise ValueError('provider')
            with output.open('rb') as stream:
                raw = stream.read(_MAX_OUTPUT + 1)
            if len(raw) > _MAX_OUTPUT:
                raise ValueError('output size')
            data = json.loads(raw)
            return _validate(data, digest, duration)
        finally:
            # Own session/group only: kill even after the leader exited, then reap.
            try:
                if process is not None:
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    finally:
                        process.wait()
            finally:
                for fd in (read_fd, write_fd):
                    if fd is not None:
                        os.close(fd)


class RefinedChordRuns(list):
    backend_description = ('Consonance-ACE baseline roots/N/X + Two-Stage ACR conditional qualities '
                           '(private experimental, noncommercial only)')


def _refine(baseline, qualities, rows, frames):
    result = []
    for event in baseline:
        tonal = _tonal(event['chord'])
        if tonal is None or event['dur'] == 0:
            result.append(event)
            continue
        start, end = event['start'], event['start'] + event['dur']
        cuts = [start]
        cuts.extend(i / 10 for i in range(math.floor(start * 10) + 1, math.ceil(end * 10))
                    if start < i / 10 < end)
        cuts.append(end)
        runs = []
        note, root = tonal
        for left, right in zip(cuts, cuts[1:]):
            frame = min(frames - 1, math.floor(((left + right) / 2) * 10))
            chord = note + ':' + qualities[rows[root][frame]]
            if runs and runs[-1][1] == left and runs[-1][2] == chord:
                runs[-1] = (runs[-1][0], right, chord)
            else:
                runs.append((left, right, chord))
        # Never coalesce separate baseline events, even across tiny gaps.
        if len(runs) == 1:
            result.append(dict(event, chord=runs[0][2]))
        else:
            result.extend({'start': left, 'dur': right - left, 'chord': chord}
                          for left, right, chord in runs)
    return RefinedChordRuns(result)


def maybe_refine_chords(audio, baseline):
    """Refine known qualities only, or return the identical baseline on failure."""
    if (os.environ.get('MUSIC_PRIVATE_CHORD_HYBRID') != '1'
            or os.environ.get('MUSIC_PRIVATE_CHORD_ACK') != 'research-only-noncommercial'):
        return baseline
    try:
        if not any(_tonal(event.get('chord')) is not None for event in baseline):
            return baseline
        provider = os.environ.get('MUSIC_PRIVATE_CHORD_PROVIDER', '')
        python = os.environ.get('MUSIC_PRIVATE_CHORD_PYTHON', sys.executable)
        if not os.path.isabs(provider) or not os.path.isabs(python):
            raise ValueError('configuration')
        for event in baseline:
            if (not _clock(event['start']) or not _clock(event['dur'])
                    or event['start'] < 0 or event['dur'] < 0
                    or not math.isfinite(event['start'] + event['dur'])):
                raise ValueError('event clock')
        return _refine(baseline, *_provider(audio, provider, python))
    except Exception:
        warnings.warn('Private chord refinement unavailable; using baseline.', RuntimeWarning, stacklevel=2)
        return baseline
