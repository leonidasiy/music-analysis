# Short-input validation repair

Status: 2026-10-21. **Applied and verified locally** in the approved combined
quality patch, after the frozen-source BabySlakh baseline and independent
verification finished. The project tree passes 144 Python tests and the frontend
harness. See the [application checks](../../output/approved-quality-application-2026-10-21/validation-report.md).
The standalone stage and 133-test/16-upload evidence below are preserved as
historical preparation; the original staged archive has not been overwritten.

The [unmocked input diagnostic](short_audio_repeatability.md#shared-dsp-rebase-and-real-upload-boundary)
found HTTP 500 for a valid 30 ms WAV: BEATs cannot fit its convolution patch.
The pinned checkpoint requires 16 filterbank frames. At 16 kHz, its existing
25 ms frame and 10 ms shift imply `400 + 15 × 160 = 2,800` decoded samples,
or 0.175 seconds. This is a model shape requirement, not a new musical-quality
threshold or a decision to pad short recordings.

## Behavior and reach

| Layer | Applied behavior |
| --- | --- |
| Shared BEATs scorer | Below 2,800 decoded samples, raise `AudioTooShortError`, a subclass of the existing `AudioValidationError`, before scorer inference/device selection or cache writes. |
| Local JSON CLI | Preserve any existing output and exit with code 4 for this specific error. Other validation errors retain exit code 3. |
| Flask upload route | Convert worker exit 4 to HTTP 422, `error_code: audio_too_short`, and “Audio is too short for analysis. Use a recording of at least 0.175 seconds.” |
| Existing frontend | Display the API message through its existing error path and permit another upload. No frontend change is needed. |

The patch changes `analyzer.py`, `generate_analysis.py`, `server.py`,
`tests/test_workflow.py` and `tests/test_window_reuse.py`. The cache namespace
fixture now uses 16,000 samples at each rate; identical start/end indices still
collide unless the cache correctly includes the rate. It continues to test the
same namespace invariant while using a supported BEATs input size.

This standalone repair had no HPSS repair, nullable-articulation change,
score/label change, model replacement, audio padding or saved-report rewrite.
The later combined patch separately includes the owner-approved nullable evidence
contract, relative RMS floor and chord timing changes. DSP-only tests that
replace the ensemble retain their existing behavior. The existing upload,
duration, processing-timeout and concurrency limits remain unchanged.

## Verification

- All **133 Python tests** pass in the isolated validation stage. New checks
  cover 0/1/2,799 samples failing before inference/cache writes, an exact
  2,800-sample input reaching the model unchanged, CLI exit 4 preserving an
  existing output, and the route releasing its lock and allowing retry.
- The existing complete Node frontend harness passes, including API errors,
  retry, report restoration, playback, corrections and exports.
- **16 real multipart uploads** pass through Flask and unmocked isolated
  workers using the existing pinned models offline: adjacent inputs around the
  decoded boundary for FLOAT WAV at 8/16/22.05/44.1/48 kHz, PCM16 mono at
  44.1 kHz, PCM16 stereo at 48 kHz, and encoded MP3 at 16 kHz.
- All eight below-boundary cases return 422 with the specific code/message;
  all eight supported cases return 200. Resampled sizes are checked from actual
  decoded samples. Both MP3 probes retain the expected 2,799/2,800 decoded
  samples. Every worker removes its temporary files and releases its lock.
- The exact original 175 ms input reproduces its complete earlier report,
  allowing only the documented contiguous equal-score row ordering across
  processes. No numeric tolerance or unequal-score reordering is introduced.
- An AST comparison shows the engine differs only by the short-input guard
  and exception subclass. All existing computation after that guard, and all
  other engine definitions, remain identical. The patch dry-applies and the
  five production files still equal their recorded pre-patch sources.

This repairs error handling for an input the current model already cannot
process. It does not establish musical accuracy, an aggregate improvement
percentage, serving-cost savings or convergence. Test timings include concurrent
local benchmark work and should not be used as latency estimates.

The initial upload verifier stopped after three completed checks because its
fresh FLOAT WAV had a different `PEAK` creation timestamp from the original
175 ms reference. The waveform was unchanged. The rerun reconstructs the exact
original header timestamp within the diagnostic's recorded execution interval,
verifies the original complete WAV SHA-256, and checks decoded samples exactly
before using those bytes. The original failed driver, log and partial artifact
remain intact. No application/candidate logic changed for this retry.

## Reviewable local artifacts

Ignored owner-only files under `output/`:

| Artifact | SHA-256 |
| --- | --- |
| `short-audio-validation-proposed.patch` | `e415d503be79ac54ffa3e9c0dca249e3a2e5b60b0221817a2de1e1ee85c164f5` |
| `short-audio-validation-source.json` | `7bfff440a60169891d1cb487d0b4b25926d2f18bb7b533a323167655f4945f23` |
| `short-audio-validation-tests.log` | `e3a04fd555a47f6625e28a3d2d091360fe6c9674f185194285f65088251c1d61` |
| `short-audio-validation-frontend.log` | `c6cbbec91a2cd47e99407dec4d2980ddb4c093a19091c58106bcc61136ddddf2` |
| `short-audio-validation-uploads-v2.json` | `b663da38efb0b2c5bb8ef34a3fe173d252b763b87245b71b06fb6d8377ecb902` |

The source and upload archives embed their complete drivers and source snapshots.
The upload archive retains complete responses, decoded sizes, input hashes and
cleanup/lock checks. All probe audio is generated locally. No deployment, new
dependency, paid service, training or production modification ran.
