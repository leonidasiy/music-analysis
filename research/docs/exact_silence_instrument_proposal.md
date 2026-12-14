# Exact-silence instrument evidence — approved and applied

Status: 2026-10-21. The owner approved this correction. Backend, benchmark
consumer, browser/print rendering and regression coverage are applied locally.
The previous [dynamics correction](exact_silence_dynamics_proposal.md) remains applied.

The earlier verified, ten-second generated-zero upload displayed Guiro
(0.280) and Drum kit (0.273), a section pizzicato suggestion (0.054), a Guiro
lead headline and a `mixed` articulation headline. The section articulation
details already correctly say unavailable. These are observations of one fixed
recording, not estimates of false-positive frequency on music.

The [complete upload archive](../../output/exact-silence-application-2026-10-21/workflow.json)
has SHA-256 `59fddfe11da6ad6229c71e6909451d053b9bc1973c6f8ef250be4a449245bd13`.
Its embedded analyzer SHA identifies the pre-change engine:
`db207e2308e40bb635a17eff363fe0200b217d4011042d3767018d34b6961e1d`.
The frontend sums section presence scores for the lead headline and maps a zero
global percussive/harmonic ratio to `mixed`; neither has signal evidence here.

## Applied change

For an entirely zero recording at **all four analysis sample rates only**, skip
the instrument models and report the absence of instrument evidence explicitly.
This is exact numeric zero, without an amplitude threshold. Keep the existing
minimum input duration, upload limits and timeout contract, including typed
short-audio rejection. Do not extend this rule to silent windows or sections
within an otherwise nonzero recording.

| Output | Previous generated-zero result | Applied new report |
| --- | --- | --- |
| Global/section instrument predictions | Guiro and Drum kit | Empty arrays; visible digital-silence explanation |
| Family groups and section family uncertainty | Model suggestions without signal | Empty arrays |
| Section tagger technique suggestions | Pizzicato | Empty arrays |
| Lead instrument headline | Guiro | `Unavailable` |
| Articulation headline | `mixed` | `Unavailable` |
| Instrument computation | Runs all three models | Skipped for exact silence |

New reports add `instrument_analysis: {"status": "unavailable", "reason": "digital_silence"}`
to new exact-zero reports so an empty list is distinguishable from a normal
recording with no detections. Mark instrument entries in `models_used` as not
run for digital silence. Diagnostics must identify skipped inference rather
than inventing model scores. The browser and print display use this explicit
status; saved reports without it retain their saved predictions and headlines.

Nonzero reports retain their existing fields, values, instrument ordering,
thresholds, fusion and lead calculation. This does not validate or change the
lead's intended main-melody/solo meaning. Existing dynamics, section boundaries,
key, tempo, meter, chords and section articulation stay unchanged. The global
DSP measurements remain numeric where physically defined; only the unsupported
articulation headline changes.

## Verification

- Generated exact-zero recordings at multiple supported rates and durations:
  empty prediction arrays, explicit status, zero instrument-model calls, valid
  JSON and the established short-input error below the model's minimum length.
- Very quiet nonzero recordings, isolated nonzero samples, nonzero DC and silent
  passages: exact pre-change reports and no new silence classification.
- Existing licensed nonzero recordings: complete report/scorer compatibility,
  with model/checkpoint/text-cache identities preserved.
- Actual local upload, browser restore, JSON export and screen/print rendering:
  no Guiro, pizzicato or `mixed` claims on the new generated-zero report; no
  reinterpretation of historical reports without the new status.

All **164 Python tests** and the Node frontend harness pass. The zero matrix
covers four sample rates and three durations, plus short-input rejection and
the accepted 2,800-sample boundary at 16 kHz. Five generated nonzero controls
(ordinary tone, tone 160 dB quieter, quiet DC, final-sample impulse and silent
passage) have exactly matching complete reports and model-call counts before
and after. For a 10.04-second zero control, only the approved instrument outputs,
metadata and headlines change; instrument ensemble calls fall from two to zero.

Three existing licensed recordings have exactly matching complete reports,
diagnostics and raw scorer outputs under the pinned local models. Actual Flask
uploads return 200 for silence, 422 for undersized silence and 200 for licensed
nonzero audio; temporary files are removed and the analysis lock is released.
Limits remain 50 MiB, five minutes of audio and ten minutes of processing.

Actual browser upload, JSON download, IndexedDB restoration and screen/print CSS
rendering pass, with no invented instrument or technique predictions. Historical
reports without the new status retain their saved output. Native OS PDF export
was not checked. The benchmark consumer counts explicitly skipped inference
separately for raw models and combined scores; the displayed product decision
can still be scored as an empty detection list.

An initial suite run exposed an existing 0.1-second chord fixture below the model
minimum. It now uses 0.18 seconds, preserving its single-frame coverage assertion;
the failed run is retained. No valid assertion was removed.

Evidence is local and ignored by Git:

- [Workflow archive](../../output/silent-instruments-application-2026-10-21/workflow.json),
  SHA-256 `8aa292e0511228833ecaf89a4b1b6734f960381600d3ed7ed55e6cb1b2770f40`.
- [Independent verification](../../output/silent-instruments-application-2026-10-21/independent-verification.json),
  all 15 checks pass; SHA-256 `61696b74176df9eaf8d339cba271352de71bf9cbbb60bf532cebed18e146fbdd`.
- [Validation record](../../output/silent-instruments-application-2026-10-21/validation.json),
  [screen](../../output/playwright/silent-instruments-screen.png) and
  [print rendering](../../output/playwright/silent-instruments-print.png).

Applied analyzer SHA-256:
`da05453679a7e6aec8dfdd0e8d4e3a3d179ae5e5cee754d9c2a061af8c9c3b5b`.
The runner verifies unchanged existing caches, but its archive stores a success
flag rather than both cache digests. Independent verification checks the current
cache against the earlier pin; it does not reconstruct unrecorded historical
digests or directly count calls inside the isolated upload worker.

This removes unsupported output and unnecessary model work on an exact edge case.
It supplies no general-music accuracy percentage, melody-role validation or
platform-wide stopping evidence. No new model, dependency, downloaded asset,
training, cloud deployment or spending was introduced.
