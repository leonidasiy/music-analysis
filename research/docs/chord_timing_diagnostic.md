# Chord identity and timing diagnostic

## Current status — approved and applied locally

On 2026-10-21, the owner explicitly approved three standards: nullable section
articulation and exact digital-silence handling, a peak-relative RMS floor, and
midpoint chord intervals including the final-endpoint convention documented
below. They were prepared together in an isolated working copy, with the separately
verified short-input repair retained in the same bundle. Cleanup removed that
working copy; the frozen source, patch and validation records below remain.
The source archive
[`approved-quality-changes-source.json`](../../output/approved-quality-changes-source.json)
has SHA-256
`59471c15c5aff06583ed24c79a6fad4a4df4bcf64a9e6892c2d1bdfa4bd0289c`; the
combined patch [`approved-quality-changes.patch`](../../output/approved-quality-changes.patch)
has SHA-256
`0b472fd40f340182bbbf1ac7e4a4587c7aecebd6592e78ae952a2609a75a9f1c`. The
archive preserves its original `state=staged` and `applied=false`; the later
[application record](../../output/approved-quality-application-2026-10-21/application.json)
records the verified application. The staged validation
[`report`](../../output/approved-quality-validation-2026-10-21/validation-report.md)
(SHA-256 `72b3c06b1d843f85cd2fdc7927504a5a9b61dc37f963f911a06995db09a3f2be`)
records 144 Python tests, the Node frontend harness, offline model-asset checks
and three real staged uploads passing. The separate [192-case synthetic chord bridge](../../output/approved-quality-chord-replay.json)
now reproduces every approved candidate chord interval, progression summary and
synthetic timing score exactly on the current combined-stage DSP. No production
application is recorded. This status supersedes the original diagnostic's
approval and next-action language below.

The fourth instrument tie-policy proposal remains unapproved and is excluded
from the applied patch. Its current evaluation is lead-only for main melody/solo, with
other instrument ordering unchanged; this is distinct from the earlier lexical
proposal.

## Historical diagnostic record

Status at the time of this diagnostic: **current-engine comparison complete;
midpoint timing was experimental and unapplied.** The diagnostic itself did not
change the chord alphabet, real-music scoring policy or application code.

## Clean triads: no label or gain defect found

The real `analyze()` decoder/DSP processes 144 generated FLOAT WAVs: every
major/minor triad, three root-octave bands (MIDI 36–71), gains 1 and `0.0001`.
Each four-second signal has equal-amplitude sine fundamentals with a 20 ms
linear attack/release. Only instrument inference is mocked empty.

Using the **existing** benchmark's single-chord covered-time metric, all 144
recordings assign the expected chord for their complete duration. All 72 paired
normal/quiet chord timelines match exactly. These are 72 triads with gain variants,
not 144 independent songs. This rules out a basic transposition/gain failure on
these clean signals; it does not establish real-instrument, mixed-music or key
accuracy, and does not fix the separate pending RMS-floor problem.

## Transition timing: a promising convention change

The [librosa CQT source documentation](https://librosa.org/doc/latest/_modules/librosa/core/constantq.html)
describes centered-frame analysis. The actual installed 1.0.0 implementation
calls STFT without overriding its `center=True` default; both sources are retained.
The app currently assigns each chord frame to an interval starting at that frame's
center. With the 8,192-sample hop at 22,050 Hz, adjacent centers are about 372 ms
apart. **Our proposed interpretation**, not an upstream chord-evaluation rule,
places interval boundaries halfway between frame centers, keeping the beginning
at zero and extending the final interval to the precise recording end.

For an eight-second C-major/F-sharp-major alternating signal:

| Known change | Current interval start | Proposed start |
| ---: | ---: | ---: |
| 2.000 s | 2.229 s | 2.043 s |
| 4.000 s | 4.087 s | 3.901 s |
| 6.000 s | 6.316 s | 6.130 s |

After inspecting that example, the protocol freezes 192 recordings before candidate
inference: twelve roots × major/minor × four transition phases × two gains. Four
segments alternate triads six semitones apart. Each lasts two seconds; the first
adds 0, 2,048, 4,096 or 6,144 samples. Changes are abrupt and nonoverlapping,
with no fitted fades or shift. Both engines run actual complete DSP with empty
instrument results. Only the frame-to-interval conversion changes.

All 192 pairs retain the intended four-chord sequence, supplying 576 boundaries
per engine. The same motifs/phases at two gains are correlated controls, not
192 independent musical examples. All non-chord fields match exactly within pairs.

| Synthetic diagnostic | Current | Midpoint candidate | Relative change |
| --- | ---: | ---: | ---: |
| Mean absolute boundary error | 187.59 ms | 93.14 ms | **50.35% reduction** |
| Mean signed boundary error | +187.33 ms | +1.57 ms | Reported as bias, not accuracy |
| Maximum absolute boundary error | 365.35 ms | 191.93 ms | 47.47% reduction |
| Correctly labeled duration | 93.0765% | 96.5678% | **3.75% increase**, +3.49 percentage points |

The time-overlap diagnostic compares literal generated labels and exact reference
intervals with no musical boundary tolerance. It is not a newly adopted primary
metric or a reduction policy for real-music annotations. The boundary result is
above 5%; the relative labeled-duration gain is below it. Neither proves general
chord-recognition improvement, statistical significance or whole-platform convergence.
The reduced signed bias supports the interval-origin explanation. Filtering,
smoothing and transition construction can still contribute remaining errors.

## Real-recording effects and an endpoint caveat

All 36 existing licensed GuitarSet harmony-snapshot recordings are audited,
without selecting or reducing their annotations for scoring. Current chord runs
match the frozen original snapshot exactly. The candidate preserves all 36 chord
label sequences, all non-chord report fields, precise timeline coverage, repeated
phrase labels and repetition counts. Full-model instrument inference is not run.

All 36 progression-summary dictionaries differ numerically. Many differences are
floating-point arithmetic; the largest coverage-fraction change is 0.01290 and
the largest average-chord-duration change is 92.88 ms. These are consequences of
reassigning edge durations, not evidence of better musical summaries. Chord seek
positions, timeline widths and exported predictions would change after adoption.
Existing saved reports are not rewritten; the browser validates saved corrections
against each run's original index, timing and label.

Six extracted frame-loop checks cover short clips, exact-hop endings, partial
final hops and repeated labels. They reveal a material semantic difference:
when a final frame center equals the audio end, the current conversion discards
its zero-duration prediction; the proposed conversion can give it a half-hop
interval. This is intentionally recorded rather than claimed as a correctness
fix. That endpoint policy belongs in the owner's timing-convention decision.

## Verification and next action

Independent replay regenerates all synthetic waveforms/hashes, reconstructs
transition errors, uses a separate interval sweep for correctly labeled time,
checks midpoint shifts, all denominators and aggregates, and exercises the actual
frame-conversion loops at the endpoints. A second verifier checks all 36 real
audio/annotation identities, snapshot equality, preserved label sequences and
midpoint intervals. Production remains engine SHA-256
`1bbab83e1f5cb24a27d42550e73ff33b7e821b4e2ff07ab561c1414664e733a4`.

Owner-only evidence under ignored `output/` embeds the frozen protocols, complete
runner/engine sources, inputs or waveform recipes/hashes and predictions:

| Artifact | SHA-256 |
| --- | --- |
| `synthetic-chord-diagnostic-2026-10-21.json` | `2139e5beb8d7f15af742b341a97ad54dbb4c0bd2ec9674d7727bfb43d79cb73b` |
| `chord-midpoint-synthetic-2026-10-21.json` | `d46d1452ca25376a48dd66ce973064bdfc3b001b3db7bd2151d80c7ed6de6749` |
| `chord-timing-verification-2026-10-21.json` | `83d86a6abd8ebaa951aee7ef3415e7dc96af695ba8c403ce665b530bdf6bd1b7` |
| `chord-midpoint-real-audit-2026-10-21.json` | `b5a4c4e31ba841100467b7e7b33f4d94731b84a18b5352dca33dbec2d69d19cd` |
| `chord-midpoint-real-verification-2026-10-21.json` | `3a3e72b0f75846dc90c4f860a56db4137bea61bc792d3a17774fd6d2835247bd` |
| `chord-cqt-frame-source-2026-10-21.json` | `003a706710b04809411635c23222e1c7ba0fa6be9418b0ebdac21d291bbeba48` |

Local drivers: `evaluate_synthetic_chords.py`, `evaluate_chord_midpoints.py`,
`verify_chord_timing.py`, `audit_chord_midpoints_real.py` and
`verify_chord_midpoint_real.py`, all under `output/`. Outputs are exclusive;
preserve earlier artifacts and select new filenames when repeating.

The owner subsequently approved midpoint timing, including the endpoint policy,
as part of the combined stage above. The validation report linked above records
passing midpoint/endpoint unit regressions and three staged uploads. A separate
192-case synthetic chord-output bridge has also passed with exact candidate
intervals, summaries and scores; the combined patch is now applied locally.
Real-music timing accuracy still needs an agreed reference comparison and listening review;
this approval is not accuracy evidence. The diagnostic itself made no
application change and performed no training, dataset acquisition,
redistribution, cloud work, runtime comparison or hosted-cost measurement.
Existing GuitarSet attribution/license evidence and limitations remain
applicable; generated signals use no third-party recordings.
