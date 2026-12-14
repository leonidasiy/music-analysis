# Private optional chord-quality helper

Experimental private research only; disabled by default. This is original adapter/standard-theory code, not copied GPL model code. No weights, numerical model, downloads, installation, or inference implementation are included. An independently managed external provider is required. This helper is not a license grant or a sandbox for an untrusted provider.

## Explicit opt-in

Set both exact values, and an absolute provider script path:

```sh
export MUSIC_PRIVATE_CHORD_HYBRID=1
export MUSIC_PRIVATE_CHORD_ACK=research-only-noncommercial
export MUSIC_PRIVATE_CHORD_PROVIDER=/absolute/path/to/provider.py
# Optional; defaults to the running app's sys.executable:
export MUSIC_PRIVATE_CHORD_PYTHON=/absolute/path/to/python
```

Missing either gate returns the exact original result object without file/subprocess work. The final hook checks both gates before importing the optional helper, so deployed packages that omit the helper remain valid by default; an enabled but absent helper warns generically and returns the baseline. No recognized tonal events also skips the provider. The hook is lazy and only at the final return of `chord_model.predict_chords`; early silence/empty returns remain unchanged. Unsupported labels, N/X, original note spelling, event boundaries and all gaps remain baseline-owned. Only recognized tonal qualities are replaced. Each event is split independently on a 10 fps grid; only exactly adjacent equal subsegments within that event merge. No gap filling or cross-event merging occurs.

## External protocol

The enabled adapter accepts finite mono floating-point 22,050 Hz audio, at most 300 seconds, and writes a temporary mono FLOAT WAV. It invokes exactly:

```text
[python, '-B', provider, '--audio', temporary_wav, '--output', temporary_json]
```

No shell; a new owned process group/session; stdout/stderr discarded; 180-second timeout. Every exit path after launch kills the owned group and reaps its leader, including successful completion. An inherited pipe read descriptor is in `PRIVATE_CHORD_PARENT_FD` and `pass_fds`; the parent's write descriptor remains open until cleanup. The provider must monitor EOF itself and terminate on parent death. Process-group cleanup plus this cooperative liveness mechanism is not protection against a malicious same-user provider.

Output is a JSON object with exactly these keys:

- `schema`: integer `1` (not boolean).
- `audio_sha256`: SHA-256 hex of the exact generated input WAV bytes.
- `duration_seconds`: finite waveform length divided by 22050, exactly matching input.
- `fps`: numeric `10`, not boolean.
- `roots`: exactly `['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']`.
- `qualities`: 16 distinct strings in the provider's **native order**, with exactly the set `{'maj','min','dim','aug','sus4','sus2','7','maj7','min7','dim7','hdim7','minmaj7','aug7','7sus4','maj6','min6'}`. No assumed alphabetical/index order.
- `quality_ids`: 12 root-conditioned rows of equal nonzero length T, integer values 0..15 (not booleans); T must be within two frames of `round(duration_seconds * 10)`.

Output is capped at 10 MiB. The quality for each subinterval is `qualities[quality_ids[root][min(T-1, floor(midpoint*10))]]`. Output labels are `NOTE:quality`. Any configuration/audio/process/protocol/refinement failure produces only a generic warning with no host paths and returns the identical baseline object, all-or-nothing.

## Limits and future use

Any future **commercial use whatsoever** requires a fresh license/provenance and deployment review, not merely charging subscription fees. Do not enable this private path for a commercial service, commercial internal workflow, monetized product, or distribution on the strength of this acknowledgment. External model/code/weight rights remain separate.

This optional method-transfer does **not** inherit the research fixed181 performance guarantee. The app baseline is maj/min/N/X, not research181. Existing private audit results do not establish production benefit; guitar full-quality severe errors worsened in that audit. Keep experimental and optional until application-specific validation and any necessary rights review.

## Tests and evidence

```sh
.venv/bin/python -B -m unittest discover -s tests -p test_private_chord_hybrid.py
```

Tests use synthetic audio/protocol output, including a real subprocess round-trip
and inherited descriptor check, not model inference.

## Installed local launch

Run `.venv/bin/python -B research/run_private_chords.py` from the application directory. The launcher reads the Git-ignored `.env.private-chords` configuration and binds only to the local loopback interface on port5017 (override with `--port`). The normal `server.py` launch remains unchanged, with the private experiment disabled. Existing pinned research-local models are used; the launcher does not download or bundle them.

Successful refinement supplies a result-specific `models_used.chords` description naming the private experimental quality backend. Fallback and default results retain the original description. This reports actual application use rather than pretending that expanded qualities came from the major/minor-only baseline.
