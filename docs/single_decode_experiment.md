# Decode-once experiment

Status: 2026-10-21. **Rejected as a general performance refinement; application
unchanged.** Reusing one native-rate decode preserves the tested waveforms and
reports, but saves only **2.19% relative** on the fixed full-analysis workload,
below the predeclared greater-than-5% retention threshold.

This remains the historical standalone result. Native decoding is subsequently
retained as part of the separately measured [five-part DSP bundle](dsp_feature_reuse.md),
which reduces warm workload time 5.47% relative with exact measured outputs.

## One change and compatibility checks

The application currently calls `librosa.load` separately at 16, 22.05, 32 and
48 kHz. The isolated candidate decodes mono float32 audio once at its native
rate, then independently resamples it to each existing rate. It keeps the initial
16 kHz duration/finite-value check and the extra-second overflow probe. The
remaining native input is cropped exactly as the installed loader crops its
duration argument before the other three resamples. Native audio is released
afterward. There is no resampling cascade, new codec/dependency, relaxed limit,
model change, report change or pending quality proposal included.

The candidate is checked using the **actual `analyze()` decoding statements**,
extracted through the duration assignment. All four output arrays must match
bit-for-bit, or both engines must raise the same typed validation error/message.
The installed loader source is archived with the protocol.

- **136 existing recordings:** all 100 licensed OpenMIC clips and 36 licensed
  GuitarSet recordings. Every audio hash is checked; all four arrays match.
- **168 generated input-prefix cases:** eight native sample rates from 8 to
  192 kHz; zero, one and near-one-second frame counts; mono/stereo; bounded and
  unbounded reads; WAV PCM/float, FLAC, Vorbis and MP3; nonfinite and undecodable
  input. The 160 WAV cases include repeated files under two duration settings,
  rather than 160 independent signals. The other eight cover codecs/errors.
- Of the generated cases, 116 return matching arrays and 52 return matching
  validation errors. These are **decoder-prefix checks**, not successful
  full-upload claims for one-sample or other extremely short signals.
- Successful prefixes use one decode instead of four. Rejected prefixes retain
  their single initial decode. No new acceptance threshold is introduced.

The first harness failed on an empty generated input because the isolated engine
defines a distinct Python exception class. The corrected harness catches each
engine's specific `AudioValidationError`, then compares names/messages. Both
archives are retained; candidate logic is unchanged.

## Fixed full-analysis result

Before inference, freeze the same 20 recordings as earlier runtime experiments:
eight OpenMIC pilot, six follow-up and six GuitarSet cases. Both engines share
the original pinned evaluation-mode models/device, warm once each, then run
three AB/BA-alternating pairs per recording. Timing includes decoding, DSP and
inference with identical scorer instrumentation; loading and artifact writes
are excluded. No recording is selected by its timing result.

Every complete report, global model diagnostic and actual source-score/coverage
return matches **exactly** in all **60 measured pairs / 120 reports**, plus both
warmups. No numerical tolerance or tied-row canonicalization is used.

| Cohort | Recordings | Sum of per-recording median seconds, before | Candidate | Relative reduction |
| --- | ---: | ---: | ---: | ---: |
| OpenMIC pilot | 8 | 6.38534 | 6.14614 | 3.75% |
| OpenMIC follow-up | 6 | 3.24870 | 3.02981 | 6.74% |
| GuitarSet | 6 | 13.62974 | 13.57926 | 0.37% |
| Combined | 20 | **23.26378** | **22.75520** | **2.19%** |

Relative reduction is `(before − candidate) / before × 100`. Combined round-total
reductions are 1.82%, 2.32% and 2.14%. The follow-up cohort exceeds 5%, but the
predeclared whole-workload result does not. This supports avoiding repeated
decoding as a possible workload-specific future optimization, not retaining it
as the current general refinement or claiming a musical-accuracy improvement.

## Verification and evidence

The independent verifier checks all 304 archived waveform/error pairs and
decode-call counts, selection/media identities, all complete paired outputs,
execution order, medians and every cohort/round aggregate. AST comparison confirms
that only the decoding prefix changes; all downstream analysis statements and
other functions are identical. Production remains engine SHA-256
`1bbab83e1f5cb24a27d42550e73ff33b7e821b4e2ff07ab561c1414664e733a4`.

Owner-only artifacts under ignored `output/` embed complete protocols, engine and
runner sources, source identities, wave hashes/errors and paired predictions:

| Artifact | SHA-256 |
| --- | --- |
| `single-decode-preparation-v2-2026-10-21.json` | `d7f1c36d67f3308f285ae648ab6b86d240adb356032d2953f1d7d2e1cbce0e5d` |
| `single-decode-runtime-2026-10-21.json` | `811e5dabfc319a37772b284652332bb22859a0a9ed11beb330d7c1424c516f67` |
| `single-decode-verification-2026-10-21.json` | `43a86d4db30ee15e119b1cfad2070e658be7607cbd7bf107be0d682082340568` |

Local drivers are `output/prepare_single_decode.py`,
`output/evaluate_single_decode.py` and `output/verify_single_decode.py`. Exclusive
outputs preserve existing evidence; use new filenames when repeating.

No application tests, fresh browser review or real upload are claimed for this
rejected isolated candidate. No hosted cost, paired cold-start latency, peak
memory improvement, long-track runtime, representative musical accuracy or
whole-platform convergence is established. No new audio was acquired, uploaded,
redistributed or used for training. Generated codec files are temporary; existing
corpus grants/credits and limitations remain applicable. No cloud work, model
change or pending standards proposal is applied.
