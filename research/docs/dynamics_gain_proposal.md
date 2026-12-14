# Relative dynamics on quiet inputs

Subsequent approved change: [exact-silence dynamics](exact_silence_dynamics_proposal.md)
now projects unavailable/null public dynamics for an entirely zero recording.
The numeric RMS helper and the historical experiment below remain unchanged;
nonzero audio, including silent passages within it, keeps the gain-relative behavior.

## Current status — approved and applied locally

On 2026-10-21, the owner explicitly approved three standards: nullable section
articulation and exact digital-silence handling, a peak-relative RMS floor, and
midpoint chord intervals including the documented final-endpoint convention.
They were prepared together in an isolated working copy, with the separately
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
synthetic timing score exactly on the combined-stage DSP. The exact patch is
now applied locally; all 144 Python tests and the Node harness pass in the
actual project tree. See the [application checks](../../output/approved-quality-application-2026-10-21/validation-report.md).
This status supersedes earlier approval and
next-action language in the historical proposal below.

The fourth instrument tie-policy proposal remains unapproved and is excluded
from the applied patch. Its current evaluation is lead-only for main melody/solo, with
other instrument ordering unchanged; this is distinct from the earlier lexical
proposal.

## Historical proposal record

Status at the time of the original proposal (2026-10-21): **prepared and
verified in an isolated copy; not applied.** The earlier approved chord-summary
and opening-coverage repairs remained applied then. This document records the
standalone RMS-floor experiment before the owner's approval of the combined
stage above.

## Proposed behavior

The current dynamics and section-articulation helpers both use
`librosa.amplitude_to_db(rms, ref=np.max)`. The library clips RMS and its
reference at an absolute amplitude of `1e-5`, before applying its 80 dB range
floor. Turning down a recording can therefore flatten its peak-relative curve.
The website already describes the dynamics as peak-normalized.

Normalize RMS by its positive peak before the existing conversion. Share that
calculation between the two current callers. The existing 80 dB range floor then
has the same relative meaning for quiet and normal recordings. Exact zero-RMS
input retains its existing behavior; no new silence or near-silence standard is
introduced. RMS windows, smoothing, onset settings, marking thresholds, models,
report field types and all other section rules stay the same.

Affected outputs are the dynamics chart, global/section dynamics, novelty-derived
section boundaries and articulation sustain fraction/derived terms. Changed
boundaries can also change per-section instrument inputs and estimates. This is
not an absolute or perceived-loudness measurement, musical structure recognition,
or a promise that every other estimator is invariant to gain.

## Controlled reproduction and frozen corpus

The actual `analyze()` DSP, with instrument inference mocked empty, processes the
same generated eight-second FLOAT WAV at original gain and at `1e-4` gain
(80 dB quieter). The current chart changes by up to **59 dB**; its reported range
collapses from **62 to 3 dB**. The staged candidate produces identical charts and
62 dB ranges for both inputs. See the [local comparison](../../output/dynamics-gain-approval.html).

Before corpus evaluation, the protocol freezes all 100 previously admitted,
individually CC BY 4.0 OpenMIC recordings, their actual decoded float32 waveforms,
and gains `1`, `0.01` and `0.0001`. Existing media, source grants and annotations
are reused locally; no recordings are acquired, redistributed or used for training.
These are **100 recordings with 300 correlated gain variants**, not 300 independent
songs. No new listening annotations or instrument ground truth are asserted.

The audit executes the actual engine's dynamics/segmentation statements extracted
from `analyze()`. It also evaluates articulation at the 121 original section
intervals with the actual captured model conditioning, rather than reconstructing
that conditioning from display rows. This helper audit is distinct from a fresh
full-model analysis of every changed boundary.

| Input gain | Current mean absolute dB error | Candidate error | Changed current-vs-candidate charts / boundary sets |
| --- | ---: | ---: | ---: |
| Original | 0.0000006953 | 0.0000003100 | 0 / 0 |
| 0.01 (−40 dB) | 0.0472219 | 0.0000003098 | 5 / 0 |
| 0.0001 (−80 dB) | 1.8395334 | 0.0000003105 | 96 / 18 |

Error is against the independent float64 equation `20 log10(RMS / positive peak)`,
clipped at −80 dB. Means weight each recording equally; each row includes 43,100
RMS frames. Both quieter-gain errors fall by **more than 99.99% relative**.
The original-level arithmetic difference is microscopic roundoff and is **not a
meaningful product improvement**, despite its large relative percentage.

All candidate chart points and section boundaries match its own original-level
versions exactly at both quieter gains. At original level, all 100 dynamics
charts, global/section dynamics and boundary sets, plus all 121 articulation
outputs, remain unchanged. At the quietest gain, 102/121 controlled sustain
fractions change; other helper metrics remain equal within each before/after pair.
This supports correcting numerical gain dependence, not a percentage improvement
in human musical accuracy or proof of whole-platform convergence.

## Verification and review artifacts

The staged engine passes **120 Python tests**, including four new regressions:
known relative dB levels across gains, input non-mutation, preserved zero-RMS
behavior, real analysis charts and section sustain consistency.

Three staged Flask multipart uploads run real isolated workers and all three
existing pinned models offline: the highest-error corpus case at normal/quiet
gain and the first changed-boundary quiet case. All return 200, match the audited
dynamics/boundaries, remove temporary worker directories and release the lock.
The normal report matches its original report allowing only contiguous equal-score
row ordering between processes. No production tie policy is changed. Quiet report
checks do not claim invariant key, tempo, chords or instrument predictions.

An independent verifier checks media/source hashes, all 300 waveforms, every
original/candidate dB frame, a separate float64 oracle, every chart point, section
boundary/marking, global measurement, sustain fraction and aggregate denominator.
It reconstructs the library's float32 power arithmetic without calling its dB API.

The first upload harness omitted an import used by the archived tie comparator;
the first independent verifier used algebraically equivalent amplitude arithmetic
instead of the library's float32 power arithmetic. Both failed attempts are
retained. Corrected harnesses pass; neither correction changes candidate logic.

Owner-only artifacts under ignored `output/`:

| Artifact | SHA-256 |
| --- | --- |
| `dynamics-gain-proposed.patch` | `3971f6b3e2c9ad47dede225f0a8bce18f2ad22e0c6df80e6aa4c835f2a428511` |
| `dynamics-gain-proposal-2026-10-21/comparison.json` | `7bfae2e9914302131f1cb5f78a48b9c2af10b9a3e052d7427656e03e500a616a` |
| `dynamics-gain-proposal-2026-10-21/verification.json` | `31c06bb4359820c5e00abf4e63d20bad4e5854b02d4c101cd2dbada34689afbd` |
| `dynamics-gain-proposal-2026-10-21/uploads-v2.json` | `79db62d1c15b21d62df605f926ebd171d947c269dd284ad4f7a562fd5b933c4a` |

The patch changes only `analyzer.py` and adds `tests/test_dynamics_gain.py`. It
dry-applies to current engine SHA-256
`1bbab83e1f5cb24a27d42550e73ff33b7e821b4e2ff07ab561c1414664e733a4`;
the staged engine is
`2981646cb7b372302738554f5ff98d90492c1c339ef57984a91ca489c50dc3ab`.
Production engine bytes and the absence of the new root test are verified.
The original next step was to apply this individual patch after approval. That
instruction is superseded by the combined stage above; staging is not production
application. This isolated experiment did not verify a combined application.

At the time of this standalone proposal, the
[nullable articulation/short-HPSS bundle](quality_repair_bundle.md) and
[fusion tie-policy proposal](fusion_repeatability.md) were separate. The nullable
evidence contract is now part of the combined stage, while the
instrument tie policy remains outside it and unapproved. Exact silence, other
gain-sensitive metrics, broader musical accuracy, runtime benefit, clean Docker
setup, commercial release clearance, hosted costs and reliability remain open.
No cloud work or training ran.
